2026-12-12
Two weeks, 23 releases
What it looks like when an editor is built in public, one issue at a time.

CresoEdit 1.0.0 was tagged on November 29. Two weeks later, the [changelog](/changelog/) lists 23 releases, the latest being 2.8.1. The repository has 508 commits, 234 closed issues and 33 merged pull requests. All of it is public on [GitHub](https://github.com/cresohq/cresoedit).

## A few pull requests worth opening

- [#79](https://github.com/cresohq/cresoedit/pull/79) added the pull request view and Creso Pilot, with Pilot controls in the Remote Companion. It touched 118 files and shipped in [2.0.0](/changelog/2-0-0/).
- [#90](https://github.com/cresohq/cresoedit/pull/90) ported the editor to Linux. It merged the same day its issue was opened, and the packages shipped in [2.2.0](/changelog/2-2-0/). [Who gets Super+I on Linux?](/blog/porting-gpui-to-linux/) covers the hardest part.
- [#92](https://github.com/cresohq/cresoedit/pull/92) licensed CresoEdit under GPL-3.0-or-later.
- [#171](https://github.com/cresohq/cresoedit/pull/171) came from Pilot itself, about two and a half hours after its issue was opened. [From issue label to pull request](/blog/pilot-worktrees/) follows that path.
- [#181](https://github.com/cresohq/cresoedit/pull/181) made cursor movement rebindable and added an optional Emacs keymap.

Some of the work landed outside the repository. Ten patches went into gpui-kit and gpui-fast, the libraries CresoEdit is built on, including one that cut long-line shaping from 4.3 ms to 0.26 ms per frame. [Fixing it upstream](/blog/fixing-it-upstream/) lists them.

## What a pull request contains

Most descriptions follow the same shape: what changed, new settings, performance, risk and manual test steps. If something hasn’t been tested by hand, the description says so. Bug fixes often arrive in batches, with one pull request closing five related issues and a manual test for each.

The same checks run on every change. Formatting, Clippy, tests and docs come first. A render-count check then fails when a view starts redrawing while you type or scroll. Release builds have budgets for startup time, idle memory, idle CPU and binary size. [From 385 to 250 MiB under terminal load](/blog/memory-under-load/) shows how those measurements tracked the work in 1.4.0.

## Follow along

Issues labeled `agent:ready` are written so that a person or an agent could pick them up without asking. [Download CresoEdit](/docs/downloads/), and if something breaks, [open an issue](https://github.com/cresohq/cresoedit/issues/new).
