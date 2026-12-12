2026-12-09
From 385 to 250 MiB under terminal load
What changed when CresoEdit stopped loading every installed language at startup?

Installing a language pack and opening a file in that language are two different decisions. An editor can know that a Rust grammar is available without paying the cost of compiling it while you’re writing Markdown.

## A smaller starting set

With 28 packs installed, the grammars used to add about 334 MB at startup. Loading each Tree-sitter grammar on first use brought that down to about 5 MB. The release executable also shrank from 97.0 MiB to 58.7 MiB. Those numbers describe different resources, so adding them together would overstate the change.

## Put the terminal to work

To see what happened in a running editor, each build opened the CresoEdit workspace on an Apple M3 Pro. The integrated terminal ran `seq` for 15 seconds, three times per build. Median resident memory across those runs ranged from 383 to 385 MiB on 1.3.0 and from 249 to 250 MiB on 1.4.0.

The macOS memory footprint measurement tells a different part of the story. It moved from 427–428 MiB to about 383 MiB. The two metrics count memory differently. Keep the metric, machine and workload fixed when comparing releases.

## What the release budget measures

A busy terminal keeps producing new work. The idle budget, by contrast, measures the whole process tree after 30 seconds. The [performance guide](/docs/performance/) explains both tests and the render counts used to catch extra work during normal editing.
