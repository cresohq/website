2026-12-12
Nineteen themes, nineteen icons
CresoEdit 2.9.0 replaces the </> icon with a hand-painted C and gives every theme its own version.

![The Impasto app icon in Creso Sand: a hand-painted C on a light sand tile](/media/icons/creso-sand.webp)

Until 2.9.0, CresoEdit had one icon: a `</>` on a dark tile. It looked like a placeholder, and it did not match any of the 19 themes. The new icon, Impasto, is a hand-painted C on a light sand tile. Every built-in theme now has its own version of it, and the editor can switch between them as you switch themes.

## Pick one, or let the theme pick

**Settings → Appearance → App icon** offers three choices. You can pick one icon and keep it for every theme. **Match theme** changes the icon together with the theme, so Espresso gets a copper C on dark brown and Sakura Night a pink one on black. **Legacy** brings back the old `</>` for anyone who misses it. A theme without its own icon, such as one you made yourself, shows Impasto Sand.

The [themes page](/themes/#app-icons) shows all of them side by side.

## Adding an icon takes no code

Each icon starts as a PNG named after its theme. A script turns the originals into small WebP files that are built into the app, so a new theme gets its icon by adding one image, with no change to the Rust code. The repository keeps only the two originals the build itself needs. The bundle and package icons are made from the final Impasto Sand.

## Getting it into the Dock and the taskbar

On macOS, the running app draws the picked icon on its Dock tile. Linux was harder. On Wayland an app cannot set its own taskbar icon, because the desktop takes it from the app's `.desktop` entry. So CresoEdit saves the picked icon as a PNG in its data folder and points the entry's `Icon=` line at it. If the entry was installed system-wide, CresoEdit writes a marked copy to `~/.local/share/applications` instead of touching system files. Picking Impasto Sand again restores the entry or removes the copy. These writes run in the background, one at a time, and only for the theme you commit to, not for every preview in the picker. Some bars only show the new icon after CresoEdit or the bar restarts.

This also fixes an older problem. An AppImage integration extracted the `</>` icon once and never updated it. It now follows your choice like the other packages.

## The phone follows along

The [Remote Companion](/docs/remote/) got the same idea. Its new **Desktop** appearance, now the default, uses the colors of the theme on your computer and changes when you switch themes there. **System** follows the phone's light or dark setting. **Choose** lists every theme installed in CresoEdit, including your own, so the phone can look different from the desktop. Buttons and highlights use the theme's accent color. The old fixed Dark and Light choices are gone.

## Try it

[Download CresoEdit 2.9.0](/docs/downloads/), or let the app update itself. The [release notes](/changelog/2-9-0/) list the rest of the release, including safer saves, agent chats that no longer get stuck while reopening, and new Linux folders for state and add-ons. If an icon looks wrong in your launcher or taskbar, [open an issue](https://github.com/cresohq/cresoedit/issues/new) and name your desktop and how you installed CresoEdit.
