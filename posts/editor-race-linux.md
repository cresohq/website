2026-12-13
Half the RAM of Zed: three editors on one Linux desktop
CresoEdit, Zed and VS Code launched side by side on the same machine and project: launch time, memory and what is still slow.

<video style="width:100%;border-radius:12px;margin:24px 0" controls playsinline preload="none" width="1920" height="1080" poster="/blog/editor-race/poster.webp" src="/blog/editor-race/race.mp4" aria-label="CresoEdit, Zed and VS Code launch side by side, then memory counters show 128, 246 and 1,228 MiB"></video>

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
- **Launch:** each editor started three times with a warm cache, and the table shows the median. The clock starts at launch and stops when the file’s code is readable in the window. Both points come from screen captures at about 50 frames per second, recorded on a separate headless output so nothing else drew on it.
- **Memory:** proportional set size (PSS) of the editor and every process it started, read from `/proc/<pid>/smaps_rollup` 14 seconds after launch. PSS splits shared libraries fairly between processes, so helper processes are neither ignored nor counted twice. GPU memory is not included.
- **Setup:** dedicated test profiles with first-run screens dismissed. Zed ran without language servers, and VS Code ran without extensions. This compares the editors themselves, not a fully configured setup, where all three would use more.

## What is still slow

The table shows a warm start. The first launch after a driver update or with an empty shader cache tells a different story. CresoEdit took about 310 ms to its first window, while Zed and VS Code took under 290 ms.

Most of that time doesn’t go into the editor itself. CresoEdit’s own startup takes about 35 ms. The rest is Mesa compiling the renderer’s GPU pipelines for the first time, and the renderer initializing both the Vulkan and the OpenGL backend when it only needs one. The cache makes later launches fast, but the first impression counts. Starting a single backend and preparing pipelines on demand are the next steps.

Another cost shows up at every start. CresoEdit asks each installed agent CLI for its version on launch, even if you never open an agent chat. Some of those CLIs take 300 ms to answer, and one unpacks 360 MB into the cache the first time it runs. [Issue #309](https://github.com/cresohq/cresoedit/issues/309) moves those checks to the first time you use an agent.

## Try it yourself

Numbers from one machine are a starting point. The [performance guide](/docs/performance/) describes the budgets every release has to meet, and [CresoEdit for Linux](/download/) ships as an AppImage, `.deb` and `.tar.gz`.
