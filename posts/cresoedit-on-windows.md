2026-12-22
CresoEdit runs on Windows
Version 4.0.0 brings a native Windows preview, with a setup program, signed updates and a list of what doesn’t work yet.

[CresoEdit 4.0.0](/changelog/4-0-0/) is the first release with Windows packages. It is the same Rust and GPUI editor as on macOS and Linux, drawn on your GPU: projects, Git, terminals, agent chats, Creso Pilot, SSH projects, the Remote Companion and native extensions. It needs Windows on x64, and it is a preview.

*Update, December 27, 2026:* since [4.6.0](/changelog/4-6-0/), CresoEdit for Windows is a regular release and no longer a preview. The rest of this post describes 4.0.0.

[Download the setup program or the portable ZIP](/download/#windows). Neither needs admin rights or a Visual C++ runtime. Setup installs for your user and asks before it adds an Explorer menu entry or touches your `PATH`.

## SmartScreen will ask

The packages have no Windows publisher certificate, so Windows may show “Windows protected your PC” before the first start. Choose **More info → Run anyway**. Every package has a SHA-256 file next to it if you want to check the download first.

In-app updates don’t rely on such a certificate either. The release key is pinned in the app. CresoEdit downloads the next setup program, checks its [minisign](https://jedisct1.github.io/minisign/) signature and accepts it only if the signature names exactly that file. An older setup program under a new name is refused, even though its own signature is valid. If an update fails halfway, setup puts the previous version back and CresoEdit tells you why on its next start.

## Saving a file is different here

On macOS and Linux, CresoEdit writes a temporary file and renames it over the old one. On Windows, a plain rename would drop the file’s own permissions, its creation date and extra data such as the “downloaded from the internet” mark. CresoEdit uses `ReplaceFile` instead, which keeps them.

The next surprise was a save that failed now and then because another program was using the file. A virus scanner or the search index can hold a file for a moment after it changes. CresoEdit now tries again for about a second and a half before it reports the file as locked. Local History, chats and extension installs do the same.

## Dictation was eleven times too slow

Installing CresoEdit, signing in to Claude and pairing a phone all worked in the first test on a real PC. Dictation did not: Whisper took far too long. The cause was one missing compiler flag. With the Visual Studio generator, the build replaced CMake’s release flags and lost `/O2`, so the speech model ran without optimization. In our virtual machine, a 3.5 second sentence took 30.5 seconds. With the flag back, it takes 2.7. The packaging script now refuses to build without it.

## In-app updates work

*Added on December 23, 2026.* When this post went up, no newer version existed to update to. Since then, an installed 4.0.0 has updated itself to [4.1.0](/changelog/4-1-0/) with the real release key. It checked the signature, restarted, and opened the same project and tabs.

## What doesn’t work yet

- **Some agents need a manual install.** CresoEdit installs Claude Code, Codex, Antigravity and Grok for you. It starts agent CLIs only as `.exe` files, so Cursor, Copilot, OpenCode, Qwen Code and Pi need a version with an `.exe` that you install yourself.
- **SSH projects log in for every operation.** OpenSSH for Windows can’t share one connection. Your password or passphrase is kept in memory, so you type it once, but each step takes a little longer. A host that wants a one-time code at every login needs a key instead.
- **Creso Pilot shows no desktop notifications.**
- **Some hardware is untested.** Monitors with different scaling, dead keys and input methods for languages such as Japanese have not been checked one by one.

The [Windows port notes](https://github.com/cresohq/cresoedit/blob/main/docs/windows-port.md) list every check and what is still open.

## Tell us what breaks

We tested in a Windows 11 virtual machine and on a PC with a dedicated graphics card. Your PC is different, and that is what the preview is for. If something looks wrong, [open an issue](https://github.com/cresohq/cresoedit/issues/new) with your Windows version, graphics card and display scaling.
