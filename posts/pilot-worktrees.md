2026-12-11
From issue label to pull request
How Creso Pilot handles dependencies, provider limits and decisions that need a person.

Imagine two issues. One adds a configuration option. The second exposes it in Settings. Mark both with `agent:ready` and put `Depends on #42` in the second issue, where 42 is the first issue’s number. Even if the Settings work has priority, it waits until the dependency closes.

![Creso Pilot showing a blocked dependency](/media/creso-pilot.webp)

## A clean starting point

Each issue gets its own Git worktree. The agent can edit and test its changes while you keep your current checkout open. Pilot runs one issue at a time. Within the ready set it takes priority issues first, then the oldest issue. Open its chat to follow progress.

## Two kinds of interruption

An exhausted usage allowance is a scheduling problem. If another provider is configured, Pilot can continue the same issue there. If all providers are unavailable it waits and retries.

An unspecified default value needs a product decision. The agent asks on the issue and applies `agent:blocked`. Other ready issues can proceed while you decide.

## Keep the review step

Start with the pull request option. It leaves a diff, checks and manual test notes to inspect. Try the setting yourself, then merge. Once the first issue closes, the dependent issue can run against the updated base. [Configure your first queue](/docs/pilot/).
