## Open a project

Download CresoEdit for [Linux](/download/#linux), [macOS](/download/#mac) or [Windows](/download/#windows). Open a project folder you trust from the welcome screen.

Use Quick Open (`Ctrl+T` on Linux and Windows or `⌘T` on macOS) to find a file. To search the entire project, press `Ctrl+Shift+F` on Linux and Windows or `⌘⇧F` on macOS. If you chose the macOS shortcut style on Linux, use Super in place of ⌘ and Alt in place of ⌥.

## Give one agent a small task

1. In **Settings → Providers**, install a [supported agent](/agents/) and sign in.
2. Select a function and press `Ctrl+Shift+L` on Linux and Windows or `⌘⇧L` on macOS to attach it to a chat.
3. Ask the agent to explain one edge case and write a test for it without changing the function. Click a file in the list of changed files above the message box to check its diff.

## Run the test

Open the terminal with `Ctrl+J` on Linux and Windows or `⌘Y` on macOS and run your project’s tests. Save the command as a task to run it again with `Ctrl+Alt+R` on Linux and Windows or `⌘⌥R` on macOS.

## Try two agents

[Give Claude Code the fix and Codex the test](/guides/claude-code-and-codex/). Review each chat’s changes separately, then run the tests together before [staging files in Git](/docs/git/). For a queue of GitHub issues, [set up Creso Pilot](/docs/pilot/).
