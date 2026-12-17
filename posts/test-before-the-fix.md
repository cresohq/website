2026-12-17
Two agents, two passing tests. Which one caught the bug?
Run a small Python experiment to check whether a regression test would have failed before another coding agent fixed the implementation.

Claude Code is fixing a search box. Codex is writing the regression test in another chat. They finish a minute apart. Both tests pass on the first run.

Before merging, I'd ask Codex for one more result. **Run the same tests against the code we had before the fix.** In this example, only one of them can tell the two versions apart.

## Try it in a terminal

Save [search-check.py](/examples/search-check.py) and run `python3 search-check.py`. The example uses Python's standard library. You can try it without an editor, an agent account or a network connection after download.

```text
original test_partial_match PASS
original test_cleared_input FAIL
corrected test_partial_match PASS
corrected test_cleared_input PASS
```

The one failure is expected. The script runs both implementations in memory and checks the four outcomes. It exits successfully when you get the result above.

## Why the first test missed it

Here's the whole original search function.

```python
def original(query, items):
    return [item for item in items if query in item]
```

Type `tea` and you get both `tea` and `teapot`. The partial-match test checks that behavior and correctly excludes `cup`. It's worth keeping because a careless fix could break ordinary searches.

Now clear the field. This particular interface should hide all suggestions. Python considers the empty string a substring of every string, so the original function returns the entire list instead.

The second test passes an empty query **and a nonempty list**. That last detail matters. Try replacing `["tea", "cup"]` with `[]` in the test. The original implementation now passes too, and the script flags the unexpected result. Even a test named `test_cleared_input` can miss the bug.

## What to ask the second agent

When two chats share a checkout, the fix can reach disk before the test runs. A green first run tells you very little about the order of events. Here's a follow-up prompt for that situation.

> Take the new test unchanged. Run it against the original revision in a separate temporary checkout, then against the proposed fix. Report both revision IDs, the command and the failing assertion. Leave my working files untouched. If you can't reproduce the bug, explain why.

Check the reason for the failure. A missing dependency or an import error in the original checkout won't tell you whether clearing the field worked. Look for an assertion that shows the unexpected search results.

In CresoEdit, [start Claude Code and Codex in separate chats](/guides/claude-code-and-codex/) and inspect each diff under **Changed files**. If the timing is unclear, the [agent activity tool](/blog/agents-see-each-other/) can show which files another chat has touched. The comparison above answers the separate question that matters at review time. Would this test have caught the original bug?
