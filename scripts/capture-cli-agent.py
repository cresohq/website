"""Scripted ACP agent for the website's pictures of cresocli. It never calls a model."""
import json, os, sys, time
provider, args = sys.argv[1], sys.argv[2:]
if "--version" in args or "-v" in args or "version" in args:
    print("99.0.0"); sys.exit(0)
if args and not any(a in ("--acp", "acp", "--stdio", "agent", "stdio") for a in args):
    sys.exit(1)
def send(**m):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", **m}) + "\n"); sys.stdout.flush()
state = {"mode": "default", "model": "opus", "effort": "high"}
def options():
    pick = lambda i, n, c, vs: {"id": i, "name": n, "category": c, "type": "select", "currentValue": state[i], "options": [{"value": v, "name": l} for v, l in vs]}
    return [pick("mode", "Mode", "mode", [("default", "Manual"), ("acceptEdits", "Accept edits"), ("plan", "Plan"), ("auto", "Auto"), ("bypassPermissions", "Bypass")]),
            pick("model", "Model", "model", [("opus", "opus"), ("sonnet", "sonnet"), ("haiku", "haiku")]),
            pick("effort", "Effort", "thought_level", [("low", "low"), ("medium", "medium"), ("high", "high")])]
FOUND = """The test waits a fixed 200 ms for the upload. On a busy machine that is too short.

I changed it to wait for the event instead:

```ts
await once(upload, "finished");
expect(upload.state).toBe("done");
```

Next I run the test **50 times** to be sure."""
DONE = "All 50 runs passed. The upload test no longer depends on how busy the machine is."
def turn(sid):
    up = lambda **u: send(method="session/update", params={"sessionId": sid, "update": u})
    up(sessionUpdate="session_info_update", title="Fix the flaky upload test")
    f = os.path.join(os.getcwd(), "src/upload/upload.test.ts")
    for i, (title, kind) in enumerate([("Read src/upload/upload.test.ts", "read"), ("Read src/upload/upload.ts", "read"), ("Edit src/upload/upload.test.ts", "edit")]):
        up(sessionUpdate="tool_call", toolCallId=f"t{i}", title=title, kind=kind, status="in_progress", locations=[{"path": f}])
        time.sleep(.2); up(sessionUpdate="tool_call_update", toolCallId=f"t{i}", status="completed")
    up(sessionUpdate="agent_message_chunk", content={"type": "text", "text": FOUND}); time.sleep(.3)
    call = {"toolCallId": "run", "title": "npm test -- upload --repeat 50", "kind": "execute", "status": "pending", "rawInput": {"command": "npm test -- upload --repeat 50"}}
    up(sessionUpdate="tool_call", **call)
    send(id="ask", method="session/request_permission", params={"sessionId": sid, "toolCall": call, "options": [
        {"optionId": "once", "name": "Allow", "kind": "allow_once"}, {"optionId": "always", "name": "Always allow", "kind": "allow_always"}, {"optionId": "no", "name": "Reject", "kind": "reject_once"}]})
sid = f"sample-{provider}"; waiting = None
for line in sys.stdin:
    try: m = json.loads(line)
    except ValueError: continue
    if m.get("id") == "ask" and "method" not in m:
        up = lambda **u: send(method="session/update", params={"sessionId": sid, "update": u})
        up(sessionUpdate="tool_call_update", toolCallId="run", status="completed"); time.sleep(.2)
        up(sessionUpdate="agent_message_chunk", content={"type": "text", "text": "\n\n" + DONE}); time.sleep(.2)
        send(id=waiting, result={"stopReason": "end_turn"}); continue
    if "id" not in m or "method" not in m: continue
    i, meth, p = m["id"], m["method"], m.get("params") or {}
    if meth == "initialize":
        send(id=i, result={"protocolVersion": 1, "agentInfo": {"name": provider, "version": "1.0.0"}, "agentCapabilities": {"loadSession": False, "promptCapabilities": {"image": True}}, "authMethods": []})
    elif meth == "session/new": send(id=i, result={"sessionId": sid, "configOptions": options()})
    elif meth == "session/set_config_option":
        state[p.get("configId")] = p.get("value"); send(id=i, result={"configOptions": options()})
    elif meth == "session/prompt": waiting = i; turn(sid)
    else: send(id=i, result={})
