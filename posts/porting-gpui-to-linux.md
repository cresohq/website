2026-12-10
Porting a GPUI editor to Linux
What happens when the same keyboard shortcut belongs to both the editor and the desktop?

![A Rust workspace running under Wayland](/media/linux/editor.webp)

Press Super+I on a KDE desktop and you might open System Settings. Press the equivalent shortcut on a Mac in CresoEdit and you get the agent workspace. That collision captures one of the harder parts of porting a native editor. The key event may never reach the window.

## One binding, two layouts

CresoEdit stores the common shortcuts with a logical modifier called `secondary`. On Linux, onboarding maps it to Ctrl by default. People who switch between a Mac and a Linux desktop can choose Super instead. The setting affects both the keys and the hints printed in menus.

That still leaves the desktop in charge. Super+L can lock a session, and Super+E can open a file manager. Remapping those bindings globally would affect every other application.

## Let the focused window opt in

With the macOS layout selected on Wayland, **Capture desktop shortcuts** asks a supporting compositor to send combinations to the editor while it has focus. This includes Super+Tab, so clicking another window is the easiest way out. Capture starts disabled and is unavailable under X11.

Hardware adds a final wrinkle. Some keyboards with a Windows mode send Alt from the key labeled Cmd. Switching the keyboard to Mac mode fixes the mapping before the event even reaches the compositor.

## Where testing helps

The [Linux port notes](/docs/linux/) distinguish checks run on KDE Plasma from behavior still awaiting hands-on testing. If a binding goes missing, include your desktop, display server, keyboard model and shortcut style in a [bug report](https://github.com/cresohq/cresoedit/issues/new). Those details help narrow down which layer saw the key.
