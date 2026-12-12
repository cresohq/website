## Requirements

Install Git for the Git panel and the GitHub CLI (`gh`) for Pilot and pull requests. Claude Code and Pi need Node.js and npm. Pi requires Node.js 22.19 or later. [Check the setup for your agent](/agents/).

## Updates

On Mac, Sparkle checks hourly while the app is open. Choose **CresoEdit → Check for Updates…** to check manually. Linux checks daily. AppImage and tarball installations verify the checksum and replace themselves. Debian installations download a new package for the system installer. Disable automatic checks in **Settings → Application**.

## Uninstall

On Mac, remove CresoEdit from Applications or run `brew uninstall --cask cresoedit` for a Homebrew installation. On Linux, delete the AppImage, remove the files extracted from the tarball or run `sudo apt remove cresoedit` for a Debian package.

To also remove your settings and data, back up anything you want to keep, including local history. The default folders are `~/Library/Application Support/cresoedit` on Mac and `~/.config/cresoedit`, `~/.local/share/cresoedit` and `~/.local/state/cresoedit` on Linux.

## Other platforms

[Build from source](/docs/build-from-source/) on macOS or Linux. Windows support is planned. Follow progress in [Discussions](https://github.com/cresohq/cresoedit/discussions).
