2026-12-13
Your server, your editor
How CresoEdit opens folders over SSH without a remote server, and why it never falls back to your own computer.

Some projects only make sense on another machine: a build box with more cores, a server with the real data, a GPU workstation under the desk. With CresoEdit 3.0, **File → Connect to SSH Host…** opens a folder there as a normal project. Pick a host from your SSH config or type `user@host`, choose the folder, and edit, save, search, commit and chat with an agent as you would locally.

![A Python project on the host devbox: the file tree and an open file on the host, and a terminal running Git and Python there, with SSH: bcode@devbox in the status bar](/captures/espresso/ssh.webp)

## No server to install

Many editors copy a server program to the host before they can open anything. CresoEdit doesn't. It starts the `ssh` that is already on your computer, once per host, as an OpenSSH master connection. Your `~/.ssh/config`, keys, `ssh-agent`, jump hosts and `known_hosts` checks apply exactly as in a terminal, because it is the same program.

Everything after the login reuses that one connection through its control socket. Reading a folder, saving a file, running `git status` or opening a terminal is a short command over a channel that is already open, not a new login. The file operations are small POSIX `sh` scripts, so any Linux host or Mac works without installing anything. Project search uses `rg` when the host has it and `grep` when it doesn't.

Passwords, key passphrases and unknown host keys are asked in the CresoEdit window. `ssh` runs without a terminal, so it asks through `SSH_ASKPASS`. CresoEdit points that at itself and forwards the question to the window over a private socket. Answers stay in memory and are never written to disk or logs.

## Never on the wrong machine

The rule we cared about most: a command meant for the host never runs on your computer. A remote file is named `ssh://devbox/home/me/app/src/main.rs` inside the editor, and that name never matches a local file. Code that reads a file, runs Git or starts a terminal looks up the live connection for that host. When there is none, it reports "not connected" and stops.

That covers terminals, tasks, Git, project search, Quick Open and coding agents. An agent asked to run your tests in a remote project runs them on the host, or not at all.

## When the connection drops

Wi-Fi changes, laptops sleep, VPNs reconnect. When the connection is lost, the **SSH: user@host** item in the status bar turns red. Open tabs keep their unsaved changes, and saving shows the error instead of pretending to work. One click reconnects.

Saves are written to a temporary file next to the original and only moved over it once every byte has arrived. A save cut off halfway leaves the old file on the host as it was, never half a file.

## Changes made on the host

A local project notices outside changes through the file system. Over SSH, that would mean asking the host again and again, even while you're not looking. So CresoEdit offers to install a small helper script in `~/.cache/cresoedit` on the host and installs it only after you agree. It is a plain `sh` script you can read, and it reports changed files back over the existing connection. **Not Now** is remembered for that host. Without the helper, everything else still works. Outside changes only show up once the file tree is refreshed.

## Local projects stay local

None of this costs anything when you don't use it. Local projects never start `ssh`, and no connection or helper exists until you connect to a host. Try it with **Remote: Connect to SSH Host…** in the command palette, and tell us in [Discussions](https://github.com/cresohq/cresoedit/discussions) which hosts and setups you use it with.
