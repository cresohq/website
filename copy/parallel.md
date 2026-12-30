## Start two chats

1. [Install CresoEdit](/download/) and open a project you trust. Under **Settings → Providers**, enable [Claude Code](/agents/claude-code/) and [Codex](/agents/codex/). Sign in to each provider. Your existing plan limits apply.
2. Open the AI workspace with `Ctrl+I` on Linux and Windows or `⌘I` on macOS. Click the **+** button for Claude Code at the top to start a chat.
3. Send the first prompt below. While Claude works, click the **+** button for Codex to start a second chat in the same project. Switching the provider of the first chat would carry its recent conversation forward.

![Agent workspace](/media/agents.webp)

## Try a bug with a clear boundary

Suppose clearing a search field leaves the previous results on screen. Give each agent a different file to own. Adapt the prompts to your project.

> **Claude Code · implementation**
>
> When the search query becomes empty, clear the existing results. Edit only the search implementation. Leave the tests to Codex and show me your diff.

> **Codex · regression test**
>
> Write a test that searches for a known item, confirms the item appears, clears the query and expects an empty result list. Only edit the test file. Report what happens when you run it.

When both finish, check the changed files above the message box of each chat. Check that the test exercises the same behavior Claude changed, then run the test again against the combined edits. If the fix landed first, [check that the new test catches the original bug](/blog/test-before-the-fix/).

## What if both agents need the same file?

Chats in one checkout share the files on disk. Ask each agent to check `list_active_agents` before editing. [CresoEdit reports other agents’ activity](/blog/agents-see-each-other/), including files they have touched. This check does not lock files. For overlapping changes, use [separate Git worktrees](/alternatives/conductor/) and merge the branches after review.

## Can I undo just one reply?

Yes. Choose **Undo Changes** on that message. CresoEdit uses local history to preserve later edits where possible. If changes conflict, inspect the skipped files in **Local History**.

For work that can run one issue at a time, [queue GitHub issues with Creso Pilot](/pilot/).
