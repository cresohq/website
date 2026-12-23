2026-12-23
Git status in 11 ms with 100,000 files
How CresoEdit 4.1.0 got faster in large projects: ask Git less, open files with fewer threads and lay out only what you see.

Most of the performance work in [CresoEdit 4.1.0](/changelog/4-1-0/) follows one idea: when one file changes, look at one file. Several parts of the editor did more than that. In a small project you would never notice. With 30,000 or 100,000 files, you do.

| Measured on a MacBook Pro with M3 Pro | 4.0.0 | 4.1.0 |
| --- | ---: | ---: |
| Git status after a save, 100,000 files | 154 ms | 11 ms |
| CPU time per regular check with the Git panel open, 100,000 files | 1,133 ms | 12 ms |
| Project search, 30,000 files | 626 ms | 170 ms |
| Building the symbol index, 30,000 files | 355 ms | 113 ms |
| CPU time per key with Autosave on, 30,000 files | 510 ms | 161 ms |
| Memory after opening a project, 30,000 files | 112 MiB | 95 MiB |

Small projects gain less, because they were fast before.

## Ask Git about one file

`git status` compares every tracked file with the index and walks every folder to find new ones. CresoEdit ran it after every save. But as long as the index, the commit and the ignore rules stay the same, a save can only change the entry of the saved file. So CresoEdit now passes Git just the changed paths and merges the answer into the last full status.

The hard part is knowing when that shortcut is wrong. CresoEdit goes back to a full status when:

- the index, the checked-out commit or a rule file such as `.gitignore` changed
- more than 50 files changed at once
- the repository has submodules
- the last full status is more than 30 seconds old

The tests make a change, take the shortcut and compare the result with a full `git status`. A fast status that is wrong would be worse than a slow one.

Two smaller changes help as well. Branches, history and stashes are read again only when a ref changed, so most refreshes start one or two processes instead of ten. And with Autosave on, refreshes for saved files run at most twice a second, however fast you type.

## Half the threads, a quarter of the time

Project search used one thread per core. That sounds right, and on macOS it was the problem. Threads that open files at the same time wait for each other in the kernel. Reading 30,000 small files with one thread per core took four times as long as with half as many threads, and used twelve times the CPU time.

On macOS, CresoEdit now uses half as many threads as there are cores, and never more than six. Search, Replace All, the TODO list and the symbol index all read files this way. Linux and Windows still use one thread per core.

## Starting Git without copying the editor

CresoEdit starts Git often, so the cost of starting a process adds up. Rust’s standard library has a fast way to do it. But when a program is given only by name and the `PATH` was changed, it falls back to `fork`, which first copies the memory layout of the whole editor. CresoEdit now looks up the full path of `git` itself, and the fast way works again on macOS and Linux.

## Long answers stay smooth

An agent’s answer arrives in small pieces, and each piece used to lay out and paint the whole answer again. The longer it got, the slower each update became.

Now each block of text, such as a paragraph, remembers its height once it has been laid out. Blocks outside the visible area only take up their space. For an answer that has been streaming for 45 seconds, that is about a quarter of the work.

## A faster first start on Linux

When we [compared three editors on Linux](/blog/editor-race-linux/), the first launch with an empty shader cache was on the list of things that were still slow. The graphics driver compiled the renderer’s nine pipelines one after another. They now compile at the same time, so the slowest one sets the pace, and further windows reuse the result.

On a desktop with a Core Ultra 9 285K, the median of seven starts with an empty cache fell from 308 to 168 ms. With a warm cache, it fell from 160 to 138 ms.

## If your project is still slow

These numbers come from one Mac and one Linux desktop, and your repository may stress something we haven’t measured. If CresoEdit feels slow in it, [open an issue](https://github.com/cresohq/cresoedit/issues/new) with the number of files and what you were doing. The [performance guide](/docs/performance/) describes the checks every release has to pass, and [4.1.0 is ready to download](/download/).
