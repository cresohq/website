## Requirements

Install Git for the Git panel and the GitHub CLI (`gh`) for Pilot and pull requests. Pi needs Node.js 22.19 or later. Claude Code needs Node.js and npm only if you install its adapter manually with npm. [Check the setup for your agent](/agents/).

## The cresocli command

`cresocli` chats with your agents in a terminal, with or without the editor, and shows the same chats. In CresoEdit, install it under **Settings → Application → Terminal Command**. With Homebrew on macOS or Linux:

```sh
brew install cresohq/tap/cresocli
```

If you installed `creso` 4.6.0 with Homebrew, `brew update && brew upgrade` replaces it.

[See what cresocli does, or download it for macOS, Linux or Windows](/cli/).

## Updates

**Linux** checks daily. AppImage and tarball installations verify the checksum and replace themselves. Debian installations download a new package for the system installer. pacman installations download the new package and show the command that installs it. AppImage managers such as AppManager, Gear Lever and AppImageUpdate can also update the AppImage, downloading only the changed parts. To check manually, choose **Check for Updates…** in the window menu.

**macOS** uses Sparkle to check hourly while the app is open. Choose **CresoEdit → Check for Updates…** to check manually.

**Windows** checks daily. A setup installation downloads the new setup program, checks its signature and installs it when you choose **Restart and Install**. To update the portable ZIP, quit CresoEdit and replace the unpacked folder. To check manually, choose **Check for Updates…** in the window menu.

On every platform, disable automatic checks under **Settings → Application → Updates**. Agent CLIs update on their own and have a switch in the same place. `cresocli` updates with `cresocli update`, or with Homebrew.

On start, CresoEdit also checks for newer versions of your installed extensions and offers to update them. Turn this off under **Settings → Extensions**.

## Uninstall

On Linux, delete the AppImage, remove the files extracted from the tarball or uninstall the package with `sudo apt remove cresoedit` on Debian and Ubuntu or `sudo pacman -R cresoedit` on Arch.

On Mac, remove CresoEdit from Applications or run `brew uninstall --cask cresoedit` for a Homebrew installation.

On Windows, uninstall CresoEdit under **Installed apps** in Windows Settings, or delete the unpacked folder of the portable ZIP.

To also remove your settings and data, back up anything you want to keep, including local history. The default folders are `~/.config/cresoedit`, `~/.local/share/cresoedit` and `~/.local/state/cresoedit` on Linux, `~/Library/Application Support/cresoedit` on Mac and `%APPDATA%\cresoedit` on Windows.

## Other platforms

[Build from source](/docs/build-from-source/) on Linux, macOS or Windows. For a system without a package, ask in [Discussions](https://github.com/cresohq/cresoedit/discussions).
