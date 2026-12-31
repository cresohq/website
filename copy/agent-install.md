# Install CresoEdit {version}

Instructions for a coding agent that installs CresoEdit, a native code editor, on the user's computer. A person finds the downloads at https://edit.creso.dev/download/.

## Rules

- Ask before you run anything with `sudo` or replace an existing file. If you cannot enter a password, give the user the exact command to run.
- Download only from the addresses below and compare the SHA-256 before you install. If it differs, delete the file and stop.
- Never turn off or work around a protection of the system (Gatekeeper, SmartScreen, Smart App Control). If one blocks CresoEdit, stop and explain it with the linked page.
- Do not install agent CLIs, Git, or other tools unless the user asks.

## 1. Look at the computer

Find out the operating system and processor (`uname -sm`; on Windows `$env:PROCESSOR_ARCHITECTURE`).

If CresoEdit is already installed (`cresoedit --version`, `~/.local/bin/cresoedit --version`, `/Applications/CresoEdit.app`, or `%LOCALAPPDATA%\Programs\CresoEdit`), do not install it a second time. Tell the user the version. CresoEdit updates itself with **Check for Updates…**, and a Homebrew installation with `brew upgrade --cask cresoedit`.

| System | Supported |
| --- | --- |
| macOS | 13 or later on Apple Silicon (`arm64`) |
| Linux | x86_64 and aarch64 with glibc 2.39 or later (`getconf GNU_LIBC_VERSION`), a desktop with Wayland or X11, and a driver for Vulkan or OpenGL ES |
| Windows | x64 |

On anything else, stop and say that there is no package for it.

## 2. Install

### macOS

With Homebrew:

```sh
brew install --cask cresohq/tap/cresoedit
```

Without Homebrew, download the ZIP, unpack it with `ditto -x -k`, and move `CresoEdit.app` to `/Applications`. Do not install Homebrew only for this.

### Linux

| Distribution | Package | Command |
| --- | --- | --- |
| Debian, Ubuntu, and relatives | `.deb` | `sudo apt install ./<file>` |
| Arch, Omarchy, and relatives | `.pkg.tar.zst` | `sudo pacman -U ./<file>` |
| Fedora, openSUSE, others, or without `sudo` | `.tar.gz` | `mkdir -p ~/.local && tar -xzf <file> -C ~/.local --strip-components=1` |

Use the AppImage only if the user asks for it: make it executable and run it from wherever they keep it.

After the `.tar.gz`, the program is `~/.local/bin/cresoedit`. The user starts it once with this full path, and then it is in the application menu. NixOS and distributions with musl, such as Alpine, cannot run these packages.

### Windows

Run the setup program. It needs no admin rights, and `--quiet` asks no questions. Add `--path` if the user wants the `cresoedit` command in terminals and `--explorer` for **Open with CresoEdit** in the Explorer menu.

```powershell
Start-Process -Wait .\<file> -ArgumentList '--quiet'
```

The package has no publisher certificate. What to do when Windows warns or blocks it: https://edit.creso.dev/windows/

## 3. Check

Run `cresoedit --version` (Linux: with the full path after the `.tar.gz`; Windows: only with `--path`, in a new terminal). It has to print {version}. On macOS, check that `/Applications/CresoEdit.app` exists.

Then tell the user what you installed and where, how to start it, and that **Settings → Providers** connects their coding agents. First steps: https://edit.creso.dev/docs/getting-started/

## Packages of {version}

{packages}
