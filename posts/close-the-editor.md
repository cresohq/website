2026-12-30
Close the editor. Your agents keep working.
CresoEdit 5.0 moves agent chats out of the window and into a program of their own, shared by the editor, the terminal and your phone.

You give an agent a long task, and then CresoEdit offers an update. Until now you had to choose: wait for the agent, or restart and lose the rest of its answer. An agent lived inside the editor, so it ended with the editor.

With [CresoEdit 5.0](/changelog/5-0-0/) you can quit, update or restart on macOS and Linux while an agent works. When you come back, the chat shows everything that happened in between. If the agent needs an answer while no window is open, a system notification tells you, and a click opens the chat.

## One chat, three places

Agents now run in the chat manager, a small program without a window. CresoEdit starts it when it’s needed, and it ends by itself when nothing is left to do. The editor no longer owns your chats. It shows them, and so can other programs:

- **The editor**, in as many windows as you like.
- **`cresocli`**, our chat for the terminal. It saves its chats now, has a full terminal interface, runs on Windows too, and is no longer a beta.
- **Your phone**, through the [Remote Companion](/remote/).

Start a chat in the terminal and it appears in the editor while the agent is still typing. Messages from all three share one queue. A question from the agent shows up everywhere, and the first answer counts.

None of this needs the editor. On a server without a display, `cresocli remote` prints a QR code in the terminal. Scan it, and you can follow and answer the chats of that machine from your phone, even after you close the SSH connection. The [`cresocli` guide](https://github.com/cresohq/cresoedit/blob/main/docs/user/cli.md) shows how to set it up.

Much of the new `cresocli` comes from [@triadwoozie](https://github.com/triadwoozie), who contributed the terminal interface, switching providers in the middle of a chat, and handing subtasks to other agents. Thank you!

## What if the manager crashes?

Putting every chat into one program means that one crash affects them all. So we decided early what may happen then, and what may not.

A message counts as sent only once it is saved. If the manager dies while it hands a message to the agent, nobody can know whether the agent got it. Sending it again could run a task twice. CresoEdit therefore doesn’t guess: it shows you the message with two buttons, **Send again** and **It arrived**.

One of our tests starts a real manager, sends it a message and kills it at a random moment, twelve times in a row. Afterwards, every message that was confirmed has to be there exactly once, and none may have reached the agent twice. The half-written answer is marked as interrupted, and at most its last 15 seconds are missing.

Each chat also has its own file now, so a damaged one no longer affects the others. Your old chats are taken over when you open their project. The old folder stays untouched, so you can still go back to 4.6.

## Updating around a working agent

An update replaces the editor at once, but the manager can’t be replaced while it runs an agent. So the old one keeps going, and the new editor talks to it. As soon as no agent works or waits for your answer, the new version takes over. A notice names the chat it’s waiting for, and **Stop and update now** is there if you don’t want to wait.

## Two programs, less memory

A second program sounds like more memory. In fact, CresoEdit 5.0 needs much less than 4.6. This is what it takes with its own source code open, manager included:

| System | 4.6.0 | 5.0.0 |
| --- | ---: | ---: |
| macOS, with a chat | 269 MB | 146 MB |
| Linux | 207 MiB | 81 MiB |

The two rows were measured differently, so compare the versions, not the systems. Much of the saving comes from work on `creso-kit`, the UI kit we now maintain ourselves. On the Mac, most of it came down to [a blinking cursor](/blog/blinking-cursor/).

## What doesn’t work yet

- **On Windows,** agents still end when you close the last CresoEdit or `cresocli`.
- **Creso Pilot, routines and Live** need an open editor. Without one they start nothing new, but an agent that already works for them finishes its answer.
- **Logging out or shutting down** ends all agents.

## Also in 5.0

CresoEdit can now [open the projects of another computer](/docs/remote/) that runs CresoEdit, with its chats, Creso Pilot and routines. The [phone app](/phone/) is in the App Store for iPhone and iPad, and in testing on Google Play. The [changelog](/changelog/5-0-0/) has the rest.

[Download CresoEdit 5.0](/download/), give an agent something long to do, and quit. If something is missing when you come back, [tell us](https://github.com/cresohq/cresoedit/discussions).
