2026-12-13
Half the RAM of Zed: three editors on one Linux desktop
CresoEdit, Zed and VS Code launched side by side on the same machine and project: launch time, memory and what is still slow.

<video style="width:100%;border-radius:12px;margin:24px 0" controls playsinline preload="none" width="1920" height="1080" poster="/blog/editor-race/poster.webp" src="/blog/editor-race/race.mp4?v=launch" aria-label="CresoEdit, Zed and VS Code launch side by side, then memory counters show 128, 246 and 1,228 MiB 14 seconds after launch"></video>

Three editors, one desktop, one project. Each one launches into the same Rust file, and a counter tracks its memory for the next 14 seconds. CresoEdit settles at 128 MiB, Zed at 246 MiB and VS Code at 1,228 MiB. Code appears on screen in about the same time in CresoEdit and Zed, and VS Code needs about a second.

## Results

| Editor | Code on screen | Memory after 14 s |
| --- | ---: | ---: |
| CresoEdit 2.9.0 | 0.29 s | 128 MiB |
| Zed (stable, December 12) | 0.27 s | 246 MiB |
| VS Code 1.150 | 0.99 s | 1,228 MiB |

Launch time is a tie. Zed shows code 20 ms earlier, about one frame of the 50-frames-per-second recording. Memory is where the editors differ. CresoEdit uses about half of Zed’s memory and less than a ninth of VS Code’s.

Idle CPU stayed low for both native editors. Measured in separate runs, CresoEdit and Zed used 0.1% of one core with the project open, and VS Code used 2.0%.

## How it was measured

- **Machine:** a Linux desktop with an Intel Core Ultra 9 285K and 62 GB of RAM, running Hyprland. The compositor and all three editors drew on the integrated Intel GPU.
- **Launch:** each editor started three times with a warm cache, and the table shows the run with the median time to readable code. Memory comes from that same run. The clock starts at launch and stops when the file’s code is readable in the window. Both points come from screen captures at about 50 frames per second, recorded on a separate headless output so nothing else drew on it.
- **Memory:** proportional set size (PSS) of the editor and every process it started, read from `/proc/<pid>/smaps_rollup` 14 seconds after launch. PSS splits shared libraries fairly between processes, so helper processes are neither ignored nor counted twice. GPU memory is not included.
- **Setup:** dedicated test profiles with first-run screens dismissed. Zed ran without language servers, and VS Code ran without extensions. This compares the editors themselves, not a fully configured setup, where all three would use more.

## After a few minutes of real work

A launch shows the baseline. To see whether the gap survives actual use, each editor opened the whole CresoEdit repository (about 1,100 Rust files) with ten large files in tabs. Then it ran `seq 1 2000000` in its integrated terminal, closed the terminal panel with the shell still running, searched the project for `fn new`, and sat idle for a minute. Each editor did this three times after a warm-up run, and the table shows the median memory after each step, measured the same way as above.

| Step | CresoEdit | Zed | VS Code |
| --- | ---: | ---: | ---: |
| Project and 10 files open | 165 MiB | 275 MiB | 1,029 MiB |
| After the terminal run | 196 MiB | 307 MiB | 908 MiB |
| After the project search | 203 MiB | 1,458 MiB | 898 MiB |
| Idle one minute later | 203 MiB | 1,458 MiB | 900 MiB |

**Correction, December 13.** In the original CresoEdit runs, the search box kept the previous query and the script appended `fn new` again. The search returned no matches. The original video and table reported 214 MiB after that search. The CresoEdit column above now uses a separate rerun with the correct query, which reached the 200-result limit. The video now shows only the independent launch comparison. Its numbers are unchanged.

With ten files open, CresoEdit uses 60% of Zed’s memory on this machine. The search changes the picture. Zed shows every match in a results tab that holds the matching files, and its memory grew by about 1.15 GB and stayed there while the tab was open. One caveat: CresoEdit lists at most 200 matches, while Zed and VS Code found all 998. The next section explains why that limit barely affects memory.

Language servers are left out on purpose. With its default rust-analyzer, Zed used about 6.5 GB for this repository, almost all of it in rust-analyzer. That is the price of the language features rust-analyzer provides, which CresoEdit doesn’t offer, so it isn’t a fair point in CresoEdit’s favor.

## Where the difference comes from

To see where the memory goes, the main process of each editor was broken down by mapping type, 35 seconds after it opened the repository with ten files.

| | CresoEdit | Zed |
| --- | ---: | ---: |
| The editor’s own binary in memory | 63 MiB | 124 MiB |
| Heap and other allocations | 74 MiB | 92 MiB |
| System libraries | 25 MiB | 26 MiB |
| Binary size on disk | 104 MB | 238 MB |

Most of the gap at launch is the size of the program. Zed’s binary is more than twice as large, and after startup 101 MiB of its machine code is in memory, compared with 52 MiB for CresoEdit. Zed builds in a lot that CresoEdit doesn’t have, such as language server support, a debugger and collaboration. CresoEdit keeps syntax grammars in language packs and loads each one the first time you open a file in that language. The memory the editors use for their actual data, the heap, differs by only 18 MiB.

The search shows a difference in design. For each match, CresoEdit keeps a single preview line of at most 120 characters. Zed’s results tab opens every file with a match as a full editor buffer, 554 files in this search. Even all 998 matches would take less than 1 MiB of previews in CresoEdit, so the 200-match limit isn’t what keeps its memory low. In return, Zed’s results tab can do more: you can edit matches in place, with context and syntax highlighting around them.

## What is still slow

The table shows a warm start. The first launch after a driver update or with an empty shader cache tells a different story. CresoEdit took about 310 ms to its first window, while Zed and VS Code took under 290 ms.

Most of that time doesn’t go into the editor itself. CresoEdit’s own startup takes about 35 ms. The rest is Mesa compiling the renderer’s GPU pipelines for the first time, and the renderer initializing both the Vulkan and the OpenGL backend when it only needs one. The cache makes later launches fast, but the first impression counts. Starting a single backend and preparing pipelines on demand are the next steps.

Another cost shows up at every start. CresoEdit asks each installed agent CLI for its version on launch, even if you never open an agent chat. Some of those CLIs take 300 ms to answer, and one unpacks 360 MB into the cache the first time it runs. The short-lived check processes also push memory to about 300 MiB for the first second. [Issue #309](https://github.com/cresohq/cresoedit/issues/309) moves those checks to the first time you use an agent.

## Try it yourself

Numbers from one machine are a starting point. The [performance guide](/docs/performance/) describes the budgets every release has to meet, and [CresoEdit for Linux](/download/) ships as an AppImage, `.deb` and `.tar.gz`.
