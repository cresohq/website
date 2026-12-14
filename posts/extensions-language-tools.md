2026-12-14
Extensions can now do what a language server does
CresoEdit 3.1 lets Rust extensions offer Go to Definition, Find References, Rename, completions, formatting and live linting, and give agent chats their own tools.

CresoEdit has no built-in language server, and it will not get one. With 3.1.0 an extension can fill that gap instead, and it can do much more than a language server usually does.

## What an extension can add

A Rust extension can now offer **Go to Definition**, **Find References** and **Rename Symbol**, for example as a bridge to a language server. F12 and ⌘-click ask the extension first and fall back to CresoEdit's own symbol index when it has no answer within 1.5 seconds. Rename shows every file and change before it applies them, and files that changed in the meantime are left alone.

Extensions can also offer completions and format files. Their suggestions appear in the completion popup below CresoEdit's own, and the popup never waits more than 300 ms for them. As you type, an extension can check your files like a linter or spell checker: problems show as wavy underlines and gutter marks, and quick fixes undo as one step.

Decorations go further. Extensions can draw gutter icons, background highlights, underlines and short inline hints, for example test coverage or type hints. The hints sit between the characters without becoming part of the text, so the cursor, selections and copied text skip them.

## Tools for your agents

An extension can also give agent chats their own tools through MCP servers. You turn each one on under **Settings → Extensions**, and from then on new chats of every agent get its tools, without setting up each agent's CLI by hand.

## You stay in control

You can turn extension language tools off under **Settings → Editor → Extension language tools**, and single decoration sets in the status bar's context menu or all of them under **Settings → Editor → Extension decorations**. Waiting for an extension has a limit: the completion popup never waits more than 300 ms.

## Build your own

The easiest start is the template in `crates/creso-extension-api/template` and the TODO Lint example, which shows completions, formatting, linting and rename in one small extension. **Extensions → Load Extension Folder…** runs an extension straight from its folder with a **Reload** button after each build. Community extensions can join the signed online catalog by pull request to [cresoedit-addons](https://github.com/cresohq/cresoedit-addons).

The [extension guide](/docs/rust-extensions/) covers the details.
