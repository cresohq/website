"""Stand-ins for the programs CresoEdit talks to in the desktop captures: agents and `gh`.

Loaded by nothing: capture-desktop.py puts it into the sandbox. `stub.py agent PROVIDER …` speaks ACP
or the Codex app server and answers from a script, `stub.py gh …` answers from /home/demo/.gh.json.
No model, no account, and no network is involved.
"""
import json, os, pathlib, sys, threading, time

HOME = pathlib.Path.home()
lock = threading.Lock()


def send(**message):
    with lock:
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        sys.stdout.flush()


# --- what the agents do ----------------------------------------------------------------------

OLD_SEARCH = '''  if (needle === "") return [];
'''
NEW_SEARCH = '''  if (needle === "") {
    results.clear();
    return [];
  }
'''
SEARCH_REPLY = """The list kept its old entries because `search` returned early on an empty query, before it touched `results`. An empty query now clears the results first:

```ts
if (needle === "") {
  results.clear();
  return [];
}
```

I only changed `src/search.ts`. The ranking is the same as before."""
SHORT_REPLY = """An empty query returned before the old results were removed. Now it clears them first:

```ts
if (needle === "") {
  results.clear();
  return [];
}
```"""
NEW_TEST = '''
test("clearing the query removes the old results", () => {
  const results = new ResultList();
  search(products, "lamp", results);
  assert.equal(results.items.length, 2);

  search(products, "", results);
  assert.deepEqual(results.items, []);
});
'''
TEST_REPLY = """I added a test that searches for "lamp", clears the query and expects an empty list. I would like to run it now."""
RANK_REPLY = """A name that starts with the query scores 3, a name that contains it 2, and a matching category 1. The best score comes first."""
BERTH_REPLY = """Ships longer than 120 m are never docked, even when a longer berth is free. `dock` compares every ship with the same fixed number.

- Give each berth its own `length`.
- Compare the ship with that berth in `dock`.

The change is small: one field and one condition."""


def edit(path, old, new):
    before = path.read_text()
    after = before.replace(old, new) if old else before + new
    path.write_text(after)
    return before, after


def script(prompt, cwd):
    """The steps of a turn: ("tool", kind, title, path, output), ("edit", path, old, new), ("ask", command),
    ("title", text), ("say", text), ("stay",)."""
    if "[pilot]" in prompt or "agent:working" in prompt or "Creso Pilot" in prompt:
        return [("title", "Pilot #18"), ("tool", "read", "AGENTS.md", "AGENTS.md", ""),
                ("tool", "read", "src/products.ts", "src/products.ts", ""), ("say", "I start with the price filter."), ("stay",)]
    if "clear" in prompt.lower() and "test" not in prompt.lower():
        return [("title", "Clear stale results"), ("tool", "read", "src/search.ts", "src/search.ts", ""),
                ("edit", "src/search.ts", OLD_SEARCH, NEW_SEARCH),
                ("tool", "execute", "npm test", None, "# pass 4\n# fail 0"),
                ("say", SEARCH_REPLY if "Edit only" in prompt else SHORT_REPLY)]
    if "test" in prompt.lower():
        return [("title", "Test the empty query"), ("edit", "test/search.test.ts", "", NEW_TEST),
                ("say", TEST_REPLY), ("ask", "npm test")]
    if "berth" in prompt.lower():
        return [("title", "Berth lengths"), ("tool", "read", "src/main.rs", "src/main.rs", ""), ("say", BERTH_REPLY)]
    return [("title", "How ranking works"), ("tool", "read", "src/search.ts", "src/search.ts", ""), ("say", RANK_REPLY)]


# --- Agent Client Protocol -------------------------------------------------------------------

def acp_turn(number, session, prompt, cwd):
    def update(**body):
        send(method="session/update", params={"sessionId": session, "update": body})

    for index, step in enumerate(script(prompt, cwd)):
        call = f"c{index}"
        time.sleep(0.15)
        if step[0] == "title":
            update(sessionUpdate="session_info_update", title=step[1])
        elif step[0] == "say":
            update(sessionUpdate="agent_message_chunk", content={"type": "text", "text": step[1]})
        elif step[0] == "tool":
            _, kind, title, path, output = step
            title = {"read": "Read ", "execute": ""}[kind] + title
            where = [{"path": str(cwd / path)}] if path else []
            update(sessionUpdate="tool_call", toolCallId=call, title=title, kind=kind, status="in_progress", locations=where)
            time.sleep(0.15)
            content = [{"type": "content", "content": {"type": "text", "text": output}}] if output else []
            update(sessionUpdate="tool_call_update", toolCallId=call, status="completed", content=content)
        elif step[0] == "edit":
            path = cwd / step[1]
            where = [{"path": str(path)}]
            update(sessionUpdate="tool_call", toolCallId=call, title=f"Edit {step[1]}", kind="edit", status="in_progress", locations=where)
            before, after = edit(path, *step[2:])
            time.sleep(0.4)
            update(sessionUpdate="tool_call_update", toolCallId=call, status="completed", locations=where,
                   content=[{"type": "diff", "path": str(path), "oldText": before, "newText": after}])
            time.sleep(0.3)
        elif step[0] == "stay":
            time.sleep(86400)
    send(id=number, result={"stopReason": "end_turn"})


def acp(provider):
    mode, cwd = "default", pathlib.Path.cwd()
    model = {"claude": "Opus", "opencode": "Sonnet"}.get(provider, "Default")

    def options():
        modes = (("default", "Manual"), ("acceptEdits", "Accept edits"), ("plan", "Plan"), ("auto", "Auto"),
                 ("bypassPermissions", "Bypass"))
        return [{"id": "mode", "name": "Mode", "category": "mode", "type": "select", "currentValue": mode,
                 "options": [{"value": value, "name": name} for value, name in modes]},
                {"id": "model", "name": "Model", "category": "model", "type": "select", "currentValue": "m",
                 "options": [{"value": "m", "name": model}]}]

    for line in sys.stdin:
        request = json.loads(line)
        number, method, params = request.get("id"), request.get("method"), request.get("params") or {}
        if number is None or method is None:
            continue
        if method == "initialize":
            send(id=number, result={"protocolVersion": 1, "agentInfo": {"name": provider, "version": "1.0.0"},
                                    "agentCapabilities": {"promptCapabilities": {"image": True}}, "authMethods": []})
        elif method == "session/new":
            cwd = pathlib.Path(params.get("cwd") or cwd)
            send(id=number, result={"sessionId": f"sample-{os.getpid()}", "configOptions": options()})
        elif method == "session/set_config_option":
            if params.get("configId") == "mode":
                mode = params.get("value")
            send(id=number, result={"configOptions": options()})
        elif method == "session/prompt":
            prompt = "\n".join(part.get("text", "") for part in params.get("prompt", []))
            threading.Thread(target=acp_turn, args=(number, params["sessionId"], prompt, cwd), daemon=True).start()
        else:
            send(id=number, result={})


# --- Codex app server ------------------------------------------------------------------------

def codex_turn(thread, prompt, cwd):
    def tell(method, **body):
        send(method=method, params={"threadId": thread, "turnId": "turn-1", **body})

    tell("turn/started", turn={"id": "turn-1"})
    for index, step in enumerate(script(prompt, cwd)):
        call = f"i{index}"
        time.sleep(0.15)
        if step[0] == "title":
            tell("thread/name/updated", threadName=step[1], name=step[1])
        elif step[0] == "say":
            tell("item/agentMessage/delta", itemId=call, delta=step[1])
            tell("item/completed", item={"id": call, "type": "agentMessage", "text": step[1]})
        elif step[0] == "tool":
            command = f"sed -n 1,80p {step[3]}" if step[1] == "read" else step[2]
            item = {"id": call, "type": "commandExecution", "command": command, "aggregatedOutput": step[4]}
            tell("item/started", item={**item, "status": "inProgress"})
            time.sleep(0.15)
            tell("item/completed", item={**item, "status": "completed"})
        elif step[0] == "edit":
            path = cwd / step[1]
            edit(path, *step[2:])
            diff = "@@\n" + "".join(f"+{line}\n" for line in step[3].splitlines())
            item = {"id": call, "type": "fileChange", "changes": [{"path": str(path), "kind": {"type": "update"}, "diff": diff}]}
            tell("item/started", item={**item, "status": "inProgress"})
            time.sleep(0.4)
            tell("item/completed", item={**item, "status": "completed"})
        elif step[0] == "ask":
            item = {"id": call, "type": "commandExecution", "command": step[1], "status": "inProgress"}
            tell("item/started", item=item)
            send(id=9000 + index, method="item/commandExecution/requestApproval", params={
                "threadId": thread, "turnId": "turn-1", "itemId": call, "command": step[1], "cwd": str(cwd),
                "reason": "Run the tests of this project", "availableDecisions": ["accept", "decline"]})
            time.sleep(86400)
        elif step[0] == "stay":
            time.sleep(86400)
    tell("turn/completed", turn={"id": "turn-1", "status": "completed"})


def codex():
    cwd = pathlib.Path.cwd()
    for line in sys.stdin:
        request = json.loads(line)
        number, method, params = request.get("id"), request.get("method"), request.get("params") or {}
        if number is None or method is None:
            continue
        if method in ("thread/start", "thread/resume"):
            cwd = pathlib.Path(params.get("cwd") or cwd)
            send(id=number, result={"thread": {"id": f"sample-{os.getpid()}"}, "model": "m", "cwd": str(cwd),
                                    "approvalPolicy": params.get("approvalPolicy"), "sandbox": params.get("sandbox")})
        elif method == "model/list":
            send(id=number, result={"data": [{"id": "m", "model": "m", "displayName": "GPT-5.6", "isDefault": True, "hidden": False}]})
        elif method == "account/read":
            send(id=number, result={"account": None, "requiresOpenaiAuth": False})
        elif method == "config/read":
            send(id=number, result={"config": {}})
        elif method == "turn/start":
            send(id=number, result={"turn": {"id": "turn-1"}})
            prompt = "\n".join(part.get("text", "") for part in params.get("input", []))
            threading.Thread(target=codex_turn, args=(params.get("threadId"), prompt, cwd), daemon=True).start()
        elif method.startswith("account/rateLimits"):
            send(id=number, error={"code": -32601, "message": "not available"})
        else:
            send(id=number, result={})


# --- gh --------------------------------------------------------------------------------------

def gh(args):
    store = HOME / ".gh.json"
    data = json.loads(store.read_text())
    words = " ".join(args[:2])
    log = (HOME / "gh.log").open("a")
    log.write(" ".join(args)[:300] + "\n")

    def option(name):
        return [args[i + 1] for i, word in enumerate(args[:-1]) if word == name]

    if args[0] == "--version":
        print("gh version 2.80.0 (2026-01-01)")
    elif words == "auth status":
        print("github.com\n  ✓ Logged in to github.com account demo (keyring)")
    elif words == "issue list":
        wanted = option("--label")
        print(json.dumps([issue for issue in data["issues"] if issue["state"] == "OPEN"
                          and all(any(label["name"] == want for label in issue["labels"]) for want in wanted)]))
    elif words == "issue view":
        print(json.dumps(next(issue for issue in data["issues"] if str(issue["number"]) == args[2])))
    elif words == "issue edit":
        issue = next(issue for issue in data["issues"] if str(issue["number"]) == args[2])
        names = [label["name"] for label in issue["labels"] if label["name"] not in option("--remove-label")]
        issue["labels"] = [{"name": name} for name in names + option("--add-label")]
        store.write_text(json.dumps(data))
    elif words == "api graphql":
        print(json.dumps({"data": {"repository": {"issue": {"timelineItems": {"nodes": [
            {"__typename": "LabeledEvent", "id": "LE_1", "label": {"name": "agent:working"}}]}}}}}))
    elif words in data["answers"]:
        print(data["answers"][words])
    elif args[0] == "api":
        print("[]")
    # Everything else (labels, comments) worked and says nothing.


def main():
    kind, *rest = sys.argv[1:]
    if kind == "gh":
        return gh(rest)
    provider, args = rest[0], rest[1:]
    if any(word in args for word in ("--version", "-v", "version")):
        print("99.0.0")
    elif "app-server" in args:
        codex()
    elif not args or any(word in ("--acp", "acp", "--stdio", "agent", "stdio") for word in args):
        acp(provider)
    else:
        sys.exit(1)


main()
