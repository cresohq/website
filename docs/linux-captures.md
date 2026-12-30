# Recording captures on Linux

`scripts/capture-desktop.py` takes the desktop pictures (`static/captures/<theme>/*.webp`) of all scenes in all themes. Its first lines explain the options.

- Every scene runs in its own headless Sway and a sandbox with the home folder `/home/demo`. Nothing appears on the desktop, and the installed CresoEdit, its chats and its settings stay untouched.
- Agents and `gh` are scripted by `scripts/capture-desktop-stub.py`: no accounts, no cost. App and CLI updates are off. Only the extensions scene uses the network, for the public catalog.
- Use `--scene` and `--theme` to try one picture first, and look at it in full size in a dark and a light theme.
- Afterwards run `bash scripts/import-captures.sh <out folder>`, then rebuild and run `python3 scripts/check.py`.
- The app repository uses the same pictures in the Paper theme in `docs/media/`, and `workspace` of every theme as `theme-*.webp`.

## Building the site

Use Zola 0.21.0. Version 0.23 fails on `{% import %}`.
