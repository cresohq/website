2026-12-19
Agents that set up the editor and hand off work
CresoEdit 3.6.0 lets agent chats explain and configure CresoEdit, delegate subtasks to other agents, and use your own MCP servers.

Until now, an agent chat in CresoEdit could work on your code but knew nothing about the editor around it. Asking "how do I turn on sticky scroll?" got a guess. Asking for a review from a second agent meant opening a second chat and pasting the diff yourself. CresoEdit 3.6.0 changes both.

*Update, December 30, 2026:* the delegation settings are now under **Settings → AI → Delegation**, and the switch in a chat’s header is an icon with two linked boxes. If you allow it, agents can also propose new MCP servers. The [agent guide](https://github.com/cresohq/cresoedit/blob/main/docs/user/agents.md#subagents-and-delegation) describes the current version.

## Ask the editor's own docs

CresoEdit now ships its user documentation inside the app: every setting with its `config.toml` key and default, the keyboard shortcuts, agents, [Creso Pilot](/pilot/), routines, extensions, Git, Local History, [Remote Companion](/remote/), SSH projects, speech input and updates. The built-in MCP server that [lets agents see each other](/blog/agents-see-each-other/) has two new read-only tools, `search_docs` and `get_doc`. An agent answers from these files instead of guessing.

## Set it up for me, with your approval

Turn on **Allow agents to propose changes to CresoEdit** under **Settings → Agents** and ask for what you want: "turn on a light theme", "install the Python extension", "add a snippet for tests", "create a routine that reviews yesterday's commits". The agent does not change anything itself. It sends its proposals to CresoEdit, which shows them in one dialog with the current and the new value of each change. Only the changes you leave checked are applied.

Some settings stay out of reach on purpose: Remote Companion access, Git identity, permissions, MCP servers, environment variables, secrets and updates. The setting is off by default.

## Hand a subtask to another agent

A chat can now delegate focused work to other agents: a review to Codex, a quick search to a fast Claude model. You decide which agents are allowed under **Settings → Agents → Delegation**: provider, account, optional model, and role tags like `fast` or `review`, plus how many may run at once and a time limit. Then turn on **Delegation** in a chat's header.

Each subagent shows up as its own card in the conversation with its role, task, status, number of tool calls and latest step. Expand it to read its prompt, its tool calls and its answer, or stop it on its own. Subagents work in the same folder with the chat's approval mode, ask for permission in the chat, cannot delegate further, and stop when the chat's turn stops. Delegation is off by default.

## Your own MCP servers

Add MCP servers for agent chats under **Settings → MCP Servers**: a name, a command such as `npx @modelcontextprotocol/server-postgres`, arguments and environment variables, for all projects or just one. Secret variables are stored outside `config.toml` and never appear in logs or chats. In the chat, MCP tool calls now read like "GitHub · list issues" instead of `mcp__github__list_issues`, with readable arguments and results.

## Free when off

Like every CresoEdit feature, none of this costs anything while you don't use it. The docs tools do nothing until an agent calls them, delegation starts no process until a chat delegates, and the settings dialog only opens when an agent proposes a change.

The full list of changes, including the reorganized Settings and one clear permission control for Claude Code chats, is in the [3.6.0 release notes](/changelog/3-6-0/). [Download CresoEdit](/docs/downloads/) and ask an agent to set it up for you.
