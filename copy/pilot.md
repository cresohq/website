## Try one issue first

> **Clear stale results when the search field is empty**
>
> Reproduce the bug by typing a query and deleting it. Clear the list immediately, add a regression test and run the search tests. Leave the ranking logic unchanged.

1. Open a trusted GitHub clone with a GitHub `origin`. Under **Settings → Providers**, set up [Claude Code](/agents/claude-code/) or [Codex](/agents/codex/). Check that the GitHub CLI is signed in under **Settings → Git & GitHub**.
2. In **Settings → Creso Pilot**, add the provider, pick its model and keep **Open a PR** so you can review the result before merging. Choose **Save**. Check that only your intended issue has the label `agent:ready`.
3. Open **Creso Pilot** in the AI workspace, press **Play** and read the full-auto warning. The agent can run commands and push branches without asking for each action. Only queue issues you trust.

## From label to pull request
