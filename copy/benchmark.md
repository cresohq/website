## Memory under terminal load

Each version ran three 15-second tests in the integrated terminal with the CresoEdit workspace open on an Apple M3 Pro. The bars show the upper end of the run medians for resident memory.

<svg viewBox="0 0 540 106" role="img" aria-label="1.3.0 used 385 MiB and 1.4.0 used 250 MiB" fill="currentColor"><text y="30">1.3.0</text><text y="80">1.4.0</text><path fill="var(--primary)" d="M56 12h385v24H56zm0 50h250v24H56z"/><text x="452" y="30">385 MiB</text><text x="317" y="80">250 MiB</text></svg>

## Reproduce the checks

From the repository on macOS, run `./scripts/bench.sh --check-budgets`. Check the reports in `target/bench/`. Startup measures the time from launch to first window. Idle memory includes child processes after 30 seconds.

For a separate check, `./scripts/perf-check.sh` counts how often views render during typing, cursor movement and scrolling. GPUI can reuse unchanged views between frames. The check catches edits that make unrelated panels redraw. [Read the measurements](/docs/performance/).
