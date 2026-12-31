With the same project open, CresoEdit 5.0 needs 97 MiB of memory, Zed 258 MiB and VS Code 1,195 MiB. The code is on screen after 0.18 seconds.

## Compared with other editors

The same Linux PC, the same project with 3,608 Rust files, one file opened on start:

| Editor | Code on screen | Memory after 14 s |
| --- | ---: | ---: |
| CresoEdit 5.0.0 | 0.18 s | 97 MiB |
| Zed 1.33.0 | 0.24 s | 258 MiB |
| VS Code 1.151.1 | 0.69 s | 1,195 MiB |

Then a bit of real work with ten files open:

| | CresoEdit | Zed | VS Code |
| --- | ---: | ---: | ---: |
| Project and ten files open | 106 MiB | 276 MiB | 1,266 MiB |
| After two million lines in the terminal | 147 MiB | 324 MiB | 967 MiB |
| After a project search | 164 MiB | 1,514 MiB | 968 MiB |
| One minute later | 164 MiB | 1,514 MiB | 962 MiB |

How to read this:

- **Machine:** Intel Core Ultra 9 285K, 62 GB of memory, everything drawn by the integrated Intel graphics in a 1920 × 1080 window. Each value is the median of five starts or three work runs after a warm-up, measured on December 30, 2026.
- **Memory** is the proportional set size of all processes an editor started, without graphics memory. In CresoEdit, that includes the program that runs your agents.
- **Not the numbers from below:** these come from a separate setup with a file open, so CresoEdit needs a little more here than in the comparison with 4.6.
- **Setup:** fresh profiles with default layouts. Zed ran without language servers, VS Code without extensions and AI features. With them, both need more, and they can do things CresoEdit doesn’t.
- **Search:** CresoEdit lists at most 200 matches. Zed and VS Code listed all 1,100, and Zed opens every one of them with the code around it, ready to edit.

An [older comparison with a video](/blog/editor-race-linux/) shows CresoEdit 2.9.0 and explains where the differences come from.

## From 4.6 to 5.0

CresoEdit 5.0 needs less than half the memory of 4.6 on Linux and almost half on a Mac, although your agents now run in a second program that is included here.

<svg viewBox="0 0 540 236" role="img" aria-label="Memory with CresoEdit’s own source code open. Linux: 207 MiB in 4.6.0 and 81 MiB in 5.0.0. macOS with a chat: 269 MB in 4.6.0 and 146 MB in 5.0.0." fill="currentColor"><text y="16" font-weight="600">Linux</text><text y="46">4.6.0</text><text y="82">5.0.0</text><path fill="var(--muted)" d="M56 28h277v24H56z"/><path fill="var(--primary)" d="M56 64h108v24H56z"/><text x="344" y="46">207 MiB</text><text x="175" y="82">81 MiB</text><text y="132" font-weight="600">macOS, with a chat</text><text y="162">4.6.0</text><text y="198">5.0.0</text><path fill="var(--muted)" d="M56 144h360v24H56z"/><path fill="var(--primary)" d="M56 180h195v24H56z"/><text x="427" y="162">269 MB</text><text x="262" y="198">146 MB</text></svg>

*Memory with CresoEdit’s own source code open. The two systems count memory differently, so compare the versions, not the systems.*

| | 4.6.0 | 5.0.0 |
| --- | ---: | ---: |
| Memory on Linux, no project | 177 MiB | 61 MiB |
| Memory on Linux, CresoEdit’s source code | 207 MiB | 81 MiB |
| Memory on Linux, a 10 MB file | 268 MiB | 130 MiB |
| Memory on macOS, source code and a chat | 269 MB | 146 MB |
| Graphics memory on Linux, source code | 129 MB | 85 MB |
| Start to the window on Linux | 115 ms | 70 ms |

Measured on a Linux PC with an Intel and an NVIDIA graphics card and on a Mac with an M3 Pro. The [changelog](/changelog/5-0-0/) lists every change.

## Where the savings come from

- **A window at rest draws nothing.** On a Mac, a blinking text cursor alone kept [104 MiB in the graphics driver](/blog/blinking-cursor/).
- **A key press draws the window once,** not three or four times. On Linux, the graphics card works about 60 % less while you type.
- **Code in use lies together.** On x86-64 Linux, the system loads much less of the program into memory.
- **Freed memory goes back** after a project was indexed, a tab closed or a chat archived.
- **Heavy parts wait until you need them.** Grammars and speech models load on first use.

CresoEdit draws its interface on the GPU with its own UI kit in Rust, [`creso-kit`](https://github.com/cresohq/cresoedit/blob/main/kit/README.md). It grew out of [GPUI](https://gpui.rs/), [gpui-fast](https://github.com/longbridge/gpui-fast) and [gpui-kit](https://github.com/longbridge/gpui-kit). Having the kit in our own hands made most of these changes possible.

## What every release has to pass

| Check | Limit |
| --- | ---: |
| Start to first window | ≤ 800 ms |
| Idle memory, all processes | ≤ 220 MiB |
| Idle CPU | ≤ 2 % |
| Program size on macOS | ≤ 75 MiB |

These are upper limits that catch mistakes, not typical values. A second check counts how often each part of the window is drawn while you type and scroll, and fails when it becomes more.

You can repeat all of this yourself: the [performance guide](/docs/performance/) has the scripts and the full measurements.
