![cresocli in a terminal: Claude Code found the cause of a flaky test and asks before it runs a command](/media/cli/approve.webp)

*A scripted sample chat in cresocli 5.0. The agent changed a test and asks before it runs the command.*

## One chat, wherever you are

Start a chat in the terminal, and it appears in the [CresoEdit app](/download/) and on your [phone](/phone/) while the agent is still answering. You can write from any of them. Messages share one queue, and a question from the agent is answered once.

On macOS and Linux, the agent keeps working when you close the terminal or lose the SSH connection. `cresocli --continue` brings you back to the chat. On Windows, agents work as long as CresoEdit or a `cresocli` is open.

## Start a chat

You need at least one [supported agent](/agents/), such as Claude Code or Codex, installed and signed in on that computer.

```sh
cd my-project
cresocli --list-providers      # installed agents and their accounts
cresocli --provider claude     # start a chat
cresocli --continue            # go on with the last chat of this project
```

## Switch the agent in the middle of a chat

`/provider`, `/profile` and `/model` change the agent, the account or the model. The next one gets the conversation so far. When you reach a usage limit, `cresocli` offers to switch.

![The provider list of cresocli, with Claude Code as the current agent](/media/cli/provider.webp)

## What it can do

- **Ask before anything runs:** every new chat starts in **Ask** mode. `Shift+Tab` changes to **Auto**, or to **Plan** with Claude Code. **Full Auto** has to be chosen by name.
- **Hand over subtasks:** with `--delegate`, the agent can give work to the other agents you allow, for example a review by another provider. You answer their questions in the same chat.
- **Find your chats again:** `/chats` searches the chats of the project, `/archive` puts the current one away and `/archived` finds it again.
- **Type less:** `/` suggests commands and the agent’s own skills, `@` suggests project files.

![The command list of cresocli after typing a slash](/media/cli/commands.webp)

## Your phone, without the editor

```sh
cresocli remote
```

This shows a QR code in the terminal. Scan it with your phone to follow and answer the chats of that computer, also on a server without a display. It works on your own network, over a VPN, or from anywhere with [Smart Connect](/smart-connect/) (beta) enabled, in which case the QR code and terminal output include the one-time invitation. It stays on after you close the terminal, until `cresocli remote off` or a restart. On Windows it needs an open `cresocli` or CresoEdit.

## Good to know

- `cresocli` is free and open source under GPL-3.0, like CresoEdit. It needs no account of its own. Your agents use their existing sign-ins and limits.
- Creso Pilot, routines and Live need the CresoEdit app to be open.
- API keys and your own model servers are set up in the app. `cresocli config` covers accounts, default models and delegation.

Read the [full guide](/docs/cli/) for all commands, keys and settings.
