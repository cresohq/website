2026-12-30
The blinking cursor that cost 104 MiB
On a Mac, half of CresoEdit’s memory belonged to the graphics driver. It stayed because a text cursor blinked.

With its own source code and one chat open, CresoEdit needed 225 MiB on a Mac. We wanted to get below 120. Before changing anything, we looked at where the memory went, using Apple’s `footprint` tool:

| Part | Memory |
| --- | ---: |
| Graphics driver | 107 MiB |
| Heap | 52 MiB |
| Window images | 40 MiB |
| Metal textures and buffers | 12 MiB |
| Everything else | 13 MiB |

The heap holds the files, the symbol index and the chat, which is what you’d expect to be large. But the biggest entry was memory we had never asked for.

## A loan from the driver

macOS charges a program about 104 MiB with its very first Metal command, however small that command is. It also takes the memory back, about one second after the last command has finished.

CresoEdit draws its whole interface with Metal, so it can’t avoid the first part. It should have benefited from the second, because an editor that nobody touches has nothing to draw. Except for the text cursor. It changed twice a second, and each time we drew a frame. The driver never got its quiet second, so it never took the memory back.

## Blinking without drawing

The cursor had to keep blinking and look exactly as before. So we moved it out of the frame.

Once a window has rested for 250 milliseconds, CresoEdit draws one last frame without the cursor. A small layer the size of the cursor sits above the window, filled with its color. To blink, CresoEdit shows and hides that layer. macOS does this without a new frame from us, and the driver takes its memory back.

To know that only the cursor changed, CresoEdit remembers the last frame of a resting window and compares the next one with it:

- **Nothing changed:** nothing is drawn.
- **Only a cursor was added:** the layer is shown.
- **Anything else changed:** the frame is drawn as usual.

The layer has to look identical to a drawn cursor, so the shortcut only applies to a plain rectangle in one opaque color with nothing on top of it. In all other cases we draw. While you type or scroll, frames follow each other too quickly for a window to rest, and nothing is compared at all.

## The result

| Memory footprint | Before | After | Window hidden |
| --- | ---: | ---: | ---: |
| No project | 78 MiB | 77 MiB | 56 MiB |
| CresoEdit’s source code | 211 MiB | 98 MiB | 76 MiB |
| Source code and a chat | 225 MiB | 113 MiB | 91 MiB |
| A 10 MB Rust file | 289 MiB | 176 MiB | 155 MiB |

These are medians of seven alternating runs on an Apple M3 Pro. The memory footprint is what Activity Monitor shows as *Memory*. Start, typing and scrolling stayed as fast as before.

Nearly all of the gain is the cursor. On its own, that change took the source code and a chat from 222 to 110 MiB. Smaller first buffers brought another 1.5 MiB. The last column has a different reason: a window that has been hidden for five seconds gives back one of its two images.

The first row shows it from the other side. Without a project, nothing kept redrawing the window, so the driver’s memory wasn’t there to begin with.

## What didn’t help

We had just reduced memory on Linux and tried the same ideas here. Placing the functions we use next to each other in the program saved a lot there. On the Mac it changed nothing, because program code isn’t part of the footprint. Handing freed memory back to the system had no effect either, since macOS already does that. A smaller first texture for glyphs even needed more memory, because one window’s glyphs didn’t fit and a second texture was added.

## When the memory comes back

The driver still charges its 104 MiB whenever CresoEdit draws. While you type, while something is animated or while an agent is writing, the memory is there, and about a second later it’s gone again. The numbers above describe a window at rest, which is how an editor spends much of its day.

That gives us a rule for everything we add: nothing may redraw a resting window at regular intervals. A clock that changes one pixel every second would cost 104 MiB.

If you build a Mac app that draws with Metal, run `footprint` on it while it’s idle. If the driver’s share is large, look for something that blinks.

The change is part of [CresoEdit 5.0](/changelog/5-0-0/), which also [keeps your agents working when you close the editor](/blog/close-the-editor/). You can read [the code](https://github.com/cresohq/cresoedit/blob/main/kit/creso-kit-apple/src/fast/rest.rs), and the [performance guide](/docs/performance/) explains how to repeat the measurements.
