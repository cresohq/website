[Conductor’s setup guide](https://www.conductor.build/Docs) starts on a Mac. If your development machine runs Linux, you can get a similar workflow in CresoEdit. Open a local repository, give each task a branch and check the results in the same editor you use to write code.

![Agent chat on Linux](/media/linux/agent-chat.webp)

## What carries over from Conductor?

| What you want to do | How it works in CresoEdit |
| --- | --- |
| Isolate two tasks | Open a separate Git worktree for each task. [Creso Pilot](/pilot/) creates one automatically for each issue it picks up. |
| Run agents in parallel | Start separate chats with [Claude Code and Codex](/guides/claude-code-and-codex/). Each uses its own provider account. |
| Review the result | Click a changed file above the message box to see its diff. Stage individual files in the [Git sidebar](/docs/git/). |

You can keep your Git branches. Start fresh chats in CresoEdit and bring over any instructions the agents still need. CresoEdit runs on your machine. Agents keep working when you close the window, but not while the computer sleeps. On external power, CresoEdit keeps it awake while they work, if your desktop supports that. Your chosen agents can still send code to their providers. [See what leaves your machine](/privacy-first/).

## Try it on Linux

1. [Choose a Linux package](/download/#requirements) for x86_64 or aarch64. Check the graphics and glibc requirements first. Both Wayland and X11 are supported.
2. From a clean Git checkout, create a sibling worktree for a small fix. Choose an unused branch name and directory.

   ```sh
   git worktree add -b fix-empty-search ../search-fix HEAD
   ```

3. Open `../search-fix` in CresoEdit. Connect an agent under **Settings → Providers**, then press `Ctrl+L` to ask for the fix. Your original checkout stays on its current branch.

![Git diff on Linux](/media/linux/git.webp)

## Will it fit my setup?

CresoEdit is free and open source. Provider fees and usage limits still apply. CresoEdit is used every day on Linux and tested on Omarchy. Check the [Linux port notes](/docs/linux/) for desktop and keyboard differences.

*CresoEdit is independent of Conductor.*
