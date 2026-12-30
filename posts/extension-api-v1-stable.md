2026-12-15
Extension API v1 is stable: sidebar panels, theme packages and N-1 compatibility
CresoEdit 3.2 stabilizes Extension API v1 and session protocol v1 under the N-1 rule, adds native sidebar panels and zero-code color theme packages, and caps misbehaving extensions.

CresoEdit 3.2.0 declares both Extension API v1 and session protocol v1 stable. From here on, breaking changes follow the N-1 rule: CresoEdit keeps a compatibility adapter for the immediately preceding version, so installed extensions keep working across editor updates instead of breaking on every release.

*Update, December 30, 2026:* the SDK is now on [crates.io](https://crates.io/crates/creso-extension-api), so the template no longer needs a git tag. The [extension guide](/docs/rust-extensions/) has the current version. Extension API v1 is still the stable version.

## Native sidebar panels

Extensions can now add their own sidebar panels alongside Explorer, Search and Git, with a header, a searchable list, a detail section and a form — for example a database browser or a task board. A panel can open project files, switch an open tab of its own custom editor, and show query results as a table or monospace text.

Like the rest of the extension system, a panel does nothing while it is closed. When it is open, scrolling or selecting rows redraws only the panel itself instead of the whole workspace.

## Zero-code color theme packages

Not every extension needs Rust code. A package with `kind = "theme"` holds only `extension.toml` and theme JSON files in the same format as the built-in themes — no executable, no background process, and no per-platform builds. Its themes appear right next to the built-in ones in the theme picker, marked **Extension**, and disappear cleanly if you disable or remove the package.

## Keeping the editor responsive

A misbehaving extension can no longer slow down CresoEdit. Refresh requests (20 per second), dialogs and progress updates (50 per second) and replies above 2 MiB are rate- and size-limited, with at most one note per minute in **Show Log**. An extension that keeps flooding for 10 seconds, sends a reply above 4 MiB or stops reading messages is stopped, and its tabs explain why while keeping unsaved edits recoverable.

## Easier to build and package

A single executable can now handle both one-shot commands and long-lived sessions via `extension::run_or_serve`, and commands can be scoped to context menus, match multiple file types with `when_any`, or ask for the focused file path.

The extension template now depends on `creso-extension-api` through a git tag and packages with a downloadable script, so you need no checkout of CresoEdit to start building. See the [extension guide](/docs/rust-extensions/) for the full walkthrough, or submit a community package to [cresoedit-addons](https://github.com/cresohq/cresoedit-addons).
