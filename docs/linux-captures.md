# Recording captures on Linux

How to record the desktop captures (`static/captures/<theme>/*.webp`) on Linux with Hyprland (0.57, Lua config) without touching the real screen or CresoEdit profile. First used on 2026-12-14 for `ssh.webp` in all 19 themes.

## Screen

```sh
hyprctl output create headless SSHCAP
hyprctl eval 'hl.monitor({ output = "SSHCAP", mode = "2880x1620@60", position = "0x3000", scale = 2 })'
```

Set the mode again before every shot: a config reload silently drops it back to 1920x1080. Take the picture with `grim` and scale it down to 1440x810. Remove the output afterwards with `hyprctl output remove SSHCAP`.

## CresoEdit

- Start the AppImage with its own `XDG_*` folders and its own `XDG_RUNTIME_DIR`. Otherwise it hands over to the running instance.
- Open it silently on the workspace of the headless output, then make it fullscreen by window address.
- Copy `last-launched-release` into the profile to skip "What's Changed".
- Send keys without taking the focus: `hl.dsp.send_shortcut({ mods = "", key = "Return", window = "address:0x..." })`.

## SSH scenes

- The host is a Podman container with `sshd`. `CRESO_SSH_CONFIG` points CresoEdit at a private SSH config.
- Use `ProxyCommand socat - TCP:127.0.0.1:2222` without a `HostName`, so the status bar shows `SSH: <user>@devbox`.
- Install `~/.cache/cresoedit/remote-helper.sh` in the container first (from `creso-ssh/src/helper.rs` in the app repository), so no helper prompt appears.
- A `ssh://` project in `session.toml` opens a filled-in Connect dialog; Enter confirms it.

## Building the site

Use Zola 0.21.0. Version 0.23 fails on `{% import %}`.
