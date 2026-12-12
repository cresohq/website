2026-12-10
Who gets Super+I on Linux?
Porting a GPUI editor to Linux meant sharing keyboard shortcuts with the desktop.

![CresoEdit on Linux with its own title bar, a Rust file, the integrated terminal and the Files sidebar](/media/linux/editor.webp)

On a Mac, Cmd+I opens CresoEdit’s AI workspace. On KDE Plasma 6, Super+I opens System Settings, and CresoEdit never hears about it. That collision captures one of the harder parts of porting a native editor. The key event may never reach the window.

Most of the port was straightforward by comparison. [Issue #84](https://github.com/cresohq/cresoedit/issues/84) was opened around midday on December 6. [Pull request #90](https://github.com/cresohq/cresoedit/pull/90) merged that evening with 193 changed files, covering the title bar, launching, the clipboard, XDG folders, updates and packaging. AppImage, `.deb` and `.tar.gz` builds shipped in [2.2.0](/changelog/2-2-0/) the same day. The shortcuts needed more thought.

## One binding, two styles

CresoEdit writes its default shortcuts with a logical modifier called `secondary`. The shortcut style setting, asked for during onboarding, decides what it means. The Linux style, the default, maps it to Ctrl. People who switch between a Mac and a Linux desktop can choose the macOS style, which maps it to Super. Menu hints follow the choice, so they read Ctrl+Shift+P or Super+Shift+P. In the terminal, copy and paste stay on Ctrl+Shift+C and Ctrl+Shift+V so Ctrl+C can still interrupt a program.

## The desktop was there first

The macOS style runs straight into the desktop. Plasma 6 binds Super+L to lock the session, Super+E to open Dolphin and Super+V to show the clipboard. It also claims Super+P, the number keys and the arrows. Those combinations go to the compositor before any window sees them. Remapping them globally would change every other application too.

## Let the focused window opt in

With the macOS style on Wayland, **Capture desktop shortcuts** asks the compositor to pass key combinations to CresoEdit while its window has focus. It uses the keyboard shortcuts inhibit protocol, which needed a patch to GPUI’s Linux backend. The compositor applies the request only while the window is focused, so the desktop gets its shortcuts back in every other window.

Two details shaped the implementation. GNOME asks for permission in a dialog that takes the focus, so CresoEdit keeps its request across focus changes instead of cancelling it and the prompt with it. And while capture is active, Super+Tab goes to the editor too. Clicking another window is the easiest way out, and GNOME also offers Super+Esc. Capture starts disabled. X11 has no equivalent short of grabbing the whole keyboard, so the setting is unavailable there and on compositors without the protocol.

## When the key lies

Hardware adds a final wrinkle. Some keyboards with a Mac and a Windows mode send Alt from the key labeled Cmd while in Windows mode, and no Cmd shortcut works. `libinput debug-events` shows which key actually arrives. Switch the keyboard to its Mac mode, or swap Alt and Super in the desktop settings or with the XKB option `altwin:swap_alt_win`.

## Where testing helps

The Ctrl style and switching styles while the app runs have been checked on KDE Plasma. Capture desktop shortcuts is covered by unit tests, but still needs hands-on testing on real compositors. The [Linux port notes](/docs/linux/) list what has been verified and what hasn’t. If a binding goes missing, include your desktop, display server, keyboard model and shortcut style in a [bug report](https://github.com/cresohq/cresoedit/issues/new). Those details help narrow down which layer saw the key.
