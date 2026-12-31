![The editor with a project and an agent chat](/media/workspace.webp)

## Switch to CresoEdit

1. [Download CresoEdit](/download/) and open it. On the **Project** step, select the local projects you want to bring over from Claude Code, Codex, or Antigravity.
2. Finish setup. CresoEdit imports earlier chats into each project's archive in the background. Your original chats stay where they are.
3. Click **Show** in the import notice. Restore a chat from the archive and continue with any agent you’ve enabled.

Already set up? Choose **Help → Run Setup Again** to find projects. For a project already in CresoEdit, click **Import chats** beside its name in the **Projects** sidebar and choose the conversations you want.

## Find your way

- **Quick Open:** press `Ctrl+T` on Linux and Windows or `⌘T` on macOS and type part of a file name. `:42` jumps to a line, `@name` to a symbol in the file, `#name` to a symbol in the project and `>` runs a command.
- **Go to definition works without a language server.** Press `F12` or Ctrl-click (`⌘`-click on macOS) on a function, class or import. Hover over it for a preview.
- **Outline and minimap** show the whole file. Large logs and SQL dumps scroll smoothly, too.

## Write code

- **Multiple cursors:** `Ctrl+D` or `⌘D` selects the next match.
- **Edit with Agent:** select code, press `Ctrl+Shift+I` or `⌘⇧I` and describe the change. You see the diff before it is applied.
- **The usual tools** are there as well: snippets, folding, format on save, split view, `.editorconfig` and an optional Emacs keymap.
- **Language packs** add syntax colors. CresoEdit offers the right one when you open a file. [Extensions](/extensions/) add spreadsheets, PDFs, images and more.

## Commit and review

Stage, commit and publish from the sidebar, or let your agent write the commit message. Blame is shown next to the line. When a merge conflicts, take one side or ask an agent for a solution. Pull requests and failed GitHub Actions open in the same window.

![Search and switch Git branches](/media/git-branch-switcher.webp)

[Git and GitHub guide](/docs/git/)

## Run and test

Open the terminal with `Ctrl+J` or `⌘Y`. Ctrl-click a `file:line` in its output to open the place. Save commands such as `cargo test` as tasks, and switch between environments such as Staging and Production per project.

[Tasks and environments](/docs/routines/)

## Work on another machine

**File → Connect to SSH Host…** opens a folder with your own SSH config and keys. Terminals, search, Git and agents run there. Unsaved changes survive a dropped connection.

![A project opened over SSH](/captures/espresso/ssh.webp)

[SSH guide](/docs/ssh/)

## Go back

Local history keeps earlier versions of your files, even without a commit. You can also undo everything a single agent message changed.

[Local history guide](/docs/local-history/)

## Make it yours

Choose one of [{themes} themes](/themes/) or have an agent create one. Fonts, file icons, sidebar and [every shortcut](/docs/shortcuts/) can be changed, and workspace profiles remember the layout per project.
