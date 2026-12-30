2026-12-11
From issue label to pull request
How Creso Pilot handles dependencies, provider limits and decisions that need a person.

Take a small command-line tool with four open issues. One marks tasks as done, another rejects empty task titles, a third adds JSON output. The fourth adds a summary line to the task list, and it only makes sense once tasks can be done. Label all four `agent:ready` and write `Depends on #1` in the fourth. Creso Pilot works through the first three and holds the fourth back until issue #1 is closed.

*Update, December 30, 2026:* since [3.5.0](/changelog/3-5-0/), Pilot can work on up to four issues at the same time. One is still the default. Providers can have priorities, and `platform:windows` works like the other platform labels. The [Pilot guide](/docs/pilot/) describes the current version.

![Creso Pilot working on issue #3 while issue #4 waits for #1, with manual test notes from two finished issues](/media/creso-pilot.webp)

## Which issue comes next

Pilot runs one issue at a time. It loads the open issues with the pickup label, takes those labeled `priority` first and then the oldest. A dependency outranks priority. An urgent issue still waits for the issue it depends on. Issues labeled `platform:linux` or `platform:macos` wait in the queue for a Pilot running on that system.

## A clean starting point

Before the agent starts, the issue changes from `agent:ready` to `agent:working`. Pilot fetches the base branch and creates a Git worktree on a new branch such as `pilot/3-add-json-output-to-tally-list`, outside your project folder. The agent edits, tests and commits there while your checkout and open editors stay untouched. Open the chat named “Pilot #3: …” to follow along, or leave and wait for the desktop notification.

## Two kinds of interruption

A usage limit is a scheduling problem. When a provider stops, the next one in your list continues the same issue in the same worktree and learns what happened, so the work done so far is kept. If every provider is unavailable, Pilot waits until a provider’s reported reset time, or five minutes by default, and tries again.

A missing product decision is a different matter. If the issue doesn’t say what a new option should default to, the agent asks in a comment and applies `agent:blocked`. Pilot moves on to the next ready issue while you decide. An issue that can’t be finished gets `agent:failed` and a comment with the reason. Put the pickup label back to retry it.

## Keep the review step

Pilot runs agents in full-auto mode. Commands, edits and pushes need no approval, which is why the default finish is a pull request. Each one arrives with a diff, check results and manual test notes that Pilot collects in a checklist. Try the change yourself, then merge. Once #1 closes, the dependent summary line runs against the updated base branch.

## Pilot on CresoEdit

CresoEdit runs Pilot on its own repository. [Issue #170](https://github.com/cresohq/cresoedit/issues/170) asked for selected text to be wrapped when you type a quote or bracket. It was opened on December 9, and [pull request #171](https://github.com/cresohq/cresoedit/pull/171) was merged two and a half hours later: 569 added lines across 13 files, 14 new tests, a setting to turn the behavior off and seven manual test steps. The description also noted that the change hadn’t been tried by hand yet. That’s the kind of note you want before you merge.

Merging straight into the base branch is available too. Start with pull requests until you trust the issues you write. [Configure your first queue](/docs/pilot/).
