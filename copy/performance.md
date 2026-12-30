CresoEdit 5.0 needs less than half the memory of 4.6 on Linux and almost half on a Mac, although your agents now run in a second program that is included here.

<svg viewBox="0 0 540 236" role="img" aria-label="Memory with CresoEdit’s own source code open. Linux: 207 MiB in 4.6.0 and 81 MiB in 5.0.0. macOS with a chat: 269 MB in 4.6.0 and 146 MB in 5.0.0." fill="currentColor"><text y="16" font-weight="600">Linux</text><text y="46">4.6.0</text><text y="82">5.0.0</text><path fill="var(--muted)" d="M56 28h277v24H56z"/><path fill="var(--primary)" d="M56 64h108v24H56z"/><text x="344" y="46">207 MiB</text><text x="175" y="82">81 MiB</text><text y="132" font-weight="600">macOS, with a chat</text><text y="162">4.6.0</text><text y="198">5.0.0</text><path fill="var(--muted)" d="M56 144h360v24H56z"/><path fill="var(--primary)" d="M56 180h195v24H56z"/><text x="427" y="162">269 MB</text><text x="262" y="198">146 MB</text></svg>

*Memory with CresoEdit’s own source code open. The two systems count memory differently, so compare the versions, not the systems.*

## From 4.6 to 5.0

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

## Compared with other editors

We last compared editors in December 2026, with **CresoEdit 2.9.0**. It used 128 MiB 14 seconds after launch, Zed 246 MiB and VS Code 1,228 MiB, all on the same Linux PC with the same project. CresoEdit and Zed started about equally fast. We haven’t repeated this with 5.0 yet, so don’t mix these numbers with the ones above. [Video, method and what is still slow](/blog/editor-race-linux/).

## What every release has to pass

| Check | Limit |
| --- | ---: |
| Start to first window | ≤ 800 ms |
| Idle memory, all processes | ≤ 220 MiB |
| Idle CPU | ≤ 2 % |
| Program size on macOS | ≤ 75 MiB |

These are upper limits that catch mistakes, not typical values. A second check counts how often each part of the window is drawn while you type and scroll, and fails when it becomes more.

You can repeat all of this yourself: the [performance guide](/docs/performance/) has the scripts and the full measurements.
