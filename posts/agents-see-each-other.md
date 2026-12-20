2026-12-16
Agents that know who else is working
CresoEdit 3.3.0 gives agent chats a read-only view of the editor and of the other agents in the same repository.

Running several agents on one repository is normal in CresoEdit: a Claude Code chat on a bug, a Codex chat on a feature in a worktree, a [Creso Pilot](/blog/pilot-worktrees/) run on an issue. Until now, none of them knew about the others. Two of them could edit the same file, and an agent that found a broken build had no way to tell whether another chat had just caused it.

CresoEdit 3.3.0 ships a small MCP server inside the editor. Every agent chat gets it automatically, and it answers three questions.

## Three read-only tools

- **`list_active_agents`** lists the chats working in the same repository, including chats in linked worktrees and Pilot runs. For each one it returns the agent and model, its status, its branch, the files it has edited, and when it was last active. Message contents are never included.
- **`get_editor_state`** returns the file open in the focused pane, the cursor, the selection, and the open tabs with their unsaved state. "Fix the function I selected" now works without pasting anything.
- **`get_diagnostics`** returns the current errors and warnings for the open files, or for one file.

Nothing in the server changes anything. All three tools are marked read-only, so CresoEdit approves them without asking, even in Ask mode. Every other tool still asks as before.

## What agents do with it

CresoEdit's own [AGENTS.md](https://github.com/cresohq/cresoedit/blob/main/AGENTS.md) now tells agents to call `list_active_agents` before editing files in a shared checkout, and whenever a check fails outside their own changes. An agent that sees another chat editing the same module leaves those files alone. An agent that sees an unrelated Clippy failure reports it and moves on, instead of "fixing" another agent's half-finished work. You can add the same rule to your own project's instructions.

## Private and free when off

The server runs on a local socket that only your user can open, and each chat gets its own random token. The token is revoked when you archive the chat, switch its provider, or leave it parked. Remote SSH sessions don't get the server.

The server is on by default, and you can turn it off under **Settings → MCP Servers → Let agents see the editor and other agents** or in the setup wizard. When it is off, there is no socket, no background thread and no work at all. When it is on, it does nothing until an agent calls a tool. The render-count checks passed with no changes to their baselines.

[Download CresoEdit](/docs/downloads/) and ask an agent who else is working on your repository.
