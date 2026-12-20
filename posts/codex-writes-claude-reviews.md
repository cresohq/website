2026-12-20
Codex writes the code, Claude reviews it
CresoEdit 3.7.0 lets one agent ask an agent from another provider for a read-only review, run subagents in the background, and switch providers from your phone.

A second pair of eyes catches more when it is a different pair. A review by the same model that wrote the code tends to agree with itself. With CresoEdit 3.7.0, a Codex chat can hand its diff to Claude Code for review, or the other way round, and you see the whole exchange in the conversation you started.

## A review from another provider

Open **Settings → AI → Delegation**, turn on **Let chats delegate to other agents** and add the agents you want to allow: Claude Code and Codex, each with an account and an optional model. Give the reviewer the read-only **review** role. Then turn on **Delegation** in a chat's header.

When the chat's agent asks for a review, CresoEdit picks the reviewer and prefers one from another provider, so a review in a Codex chat goes to Claude when Claude is ready. The review shows up as its own card in the chat: the request, the checks the reviewer ran, and its verdict. The reviewer works in the provider's restricted mode, so it reads and runs tests but does not change your files.

To get a review after every change, add one line to the project's `AGENTS.md`:

> Always use a subagent to review your changes.

## When nobody is free

Usage limits are part of daily work with agents. CresoEdit skips accounts it knows are at their limit when it picks a reviewer. If a limit interrupts a running review, it retries once with the next ready agent on the same card. If no agent can take the task, the card shows **Skipped** with the reason, for example which account is waiting for its reset, and the chat's agent does the review with its own subagent and tells you so.

## Background work and follow-ups

Subagents no longer have to block the chat. Ask "search for callers in the background while you review the diff" and the agent keeps working while the search runs. It can check progress, wait for results or stop a run. By default, CresoEdit starts a new turn when the last background task finishes, so nothing waits on you.

Ask a follow-up within ten minutes and the same subagent answers with the context it already has. The new answer appears below the previous one on the same card. Define your own roles under **Settings → AI → Delegation**, with a description and a read-only switch.

## Switch providers from your phone

The [Remote Companion](/remote/) can now switch an existing chat to another provider or account, for example when an account hits its usage limit while you are away from your desk. The chat keeps its messages, and the new agent gets the recent conversation with your next message.

## Also in 3.7.0

- CresoEdit tells you on start when your installed extensions have updates, with **Update all** in one click.
- The AppImage carries update information, so AppManager, Gear Lever and AppImageUpdate update it with a small download of only the changed parts.
- See and redeem free usage-limit resets for Codex accounts under **Settings → Providers**.
- Agent chats can propose new MCP servers for your approval, with secret values left for you to enter.

Delegation is off by default and costs nothing until a chat delegates. The full list is in the [3.7.0 release notes](/changelog/3-7-0/). [Download CresoEdit](/docs/downloads/) and let Claude check Codex's next change.
