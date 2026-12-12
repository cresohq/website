2026-12-09
From 385 to 250 MiB under terminal load
How on-demand grammars, a smaller binary and a frame-limited terminal cut CresoEdit’s memory in 1.4.0.

Installing a language pack and opening a file in that language are two different decisions. Until [1.4.0](/changelog/1-4-0/), released four days after 1.0, CresoEdit treated them as one. Every installed grammar was compiled at startup, even if you spent the whole day writing Markdown.

## Grammars on first use

Language packs ship their Tree-sitter grammars as WebAssembly. At startup the editor now registers each pack’s metadata and syntax queries. It compiles the parser the first time you open a file in that language. With all 28 packs installed, grammar memory at startup fell from about 334 MB to about 5 MB. Loading time fell from about 2 seconds to about 10 ms. Editor add-ons now share one WebAssembly engine instead of each creating their own.

## A smaller binary

Unused branding variants moved out of the bundle, and the embedded app icon was optimized. The macOS ARM64 binary shrank from 97.0 MiB to 58.7 MiB, and logo texture memory fell from about 16 MB to about 256 KB. Disk size and startup memory are different resources, so adding these numbers together would overstate the change.

## A terminal that keeps pace

Startup savings alone don’t explain the result under load. A program like `seq` writes to the terminal far faster than any screen can show. In 1.4.0 the terminal prepares its frames on a background thread and refreshes the visible tab at most every 33 ms, about 30 times per second. Plain text is drawn in runs. You can keep typing in the editor while output streams.

## Measuring under load

Each build opened the CresoEdit workspace on an Apple M3 Pro. The integrated terminal ran `seq` for 15 seconds, three times per build.

| Metric | 1.3.0 | 1.4.0 |
| --- | ---: | ---: |
| Resident memory, per-run medians | 383–385 MiB | 249–250 MiB |
| macOS memory footprint | 427–428 MiB | ≈383 MiB |
| App CPU, share of one core | 109–110% | 105–106% |

Both builds processed about 22 million numbers in the final run. The lower memory use doesn’t come from doing less work.

The two memory rows tell different parts of the story. Resident memory counts the pages in RAM right now. The memory footprint, which Activity Monitor shows as *Memory*, counts memory differently, so its drop is smaller. Keep the metric, machine and workload fixed when comparing releases.

## Budgets that stay in place

A load test captures one moment. To guard against regressions, `./scripts/bench.sh --check-budgets` fails a release build when median startup exceeds 800 ms, idle memory of the whole process tree after 30 seconds exceeds 220 MiB, idle CPU exceeds 2% or the binary exceeds 75 MiB. A separate render-count check runs with every test suite and catches views that start redrawing while you type or scroll. The [performance guide](/docs/performance/) explains both checks and how to reproduce the numbers.
