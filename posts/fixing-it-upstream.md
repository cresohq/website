2026-12-12
Fixing it upstream
Ten CresoEdit patches merged into gpui-kit and gpui-fast, from long-line shaping to indent guides.

CresoEdit’s editor and most of its controls come from [gpui-kit](https://github.com/longbridge/gpui-kit), the component library for GPUI, and from [gpui-fast](https://github.com/longbridge/gpui-fast), which adds retained views on top. When CresoEdit needs a change in one of them, the change starts as a small patch in the repository. Each patch is marked in the code and documented with its reason and a way to test it, so it can be offered upstream. Ten of them have been merged so far.

*Update, December 30, 2026:* CresoEdit now has its own UI kit, `creso-kit`, which grew out of GPUI, gpui-fast and gpui-kit and is part of its repository. It no longer carries patches for these libraries, so the list linked at the end is empty. [Where `creso-kit` comes from](https://github.com/cresohq/cresoedit/blob/main/kit/ORIGIN.md) names every part.

## Long lines, one window at a time

Open a SQL dump without soft wrap, and every visible line used to be shaped in full on every frame. With 60 visible rows of 6–69 KB each, a frame shaped and walked about 400,000 glyphs to show about 200 columns per row. Fast scrolling reshaped almost every row on every frame and stuttered.

[gpui-kit#4348](https://github.com/longbridge/gpui-kit/pull/4348) shapes long monospace lines only around the visible range. The rest of the line is measured on the character grid, so carets, selections, search matches and clicks stay exact anywhere on the line. Shaping a 60-row viewport of real rows fell from 4.3 ms to 0.26 ms in Core Text. Proportional fonts, soft wrap, tabs and right-to-left text keep the existing path.

## Two fixes for soft wrap

Soft wrap has a fast path that adds up character widths instead of asking the text shaper. Two cases fell off it.

- [gpui-kit#4572](https://github.com/longbridge/gpui-kit/pull/4572) accepts tiny rounding differences when checking whether a font is monospace. JetBrains Mono differed in the last digits of an `f32` and was rejected, so every long wrapped line was shaped again at every new width.
- [gpui-kit#4573](https://github.com/longbridge/gpui-kit/pull/4573) lets arrows, key symbols such as ⌘ and box drawing characters take the fast path. Before, resizing a panel next to a Markdown changelog spent nearly all of its frame time in Core Text.

## A click shouldn’t redraw everything

In gpui-fast, pressing and releasing an element refreshed the whole window, and a refreshed frame skips every retained view. Every click anywhere rebuilt every view twice, once for the press and once for the release. [gpui-fast#246](https://github.com/longbridge/gpui-fast/pull/246) handles the press without that refresh, and buttons still show their pressed look. [gpui-kit#4475](https://github.com/longbridge/gpui-kit/pull/4475) does the same for tooltip triggers.

## Smaller things you notice every day

- Indent guides run through blank and wrapped lines instead of breaking ([#4485](https://github.com/longbridge/gpui-kit/pull/4485)), and the guide of the block at the cursor is highlighted ([#4488](https://github.com/longbridge/gpui-kit/pull/4488)).
- Cmd-hover and Cmd-click on links keep working after a Cmd-click has opened the browser and the editor window is inactive ([#4489](https://github.com/longbridge/gpui-kit/pull/4489)).
- `TextViewState::is_parsing` lets a chat keep a long answer’s height provisional until its Markdown is parsed ([#4474](https://github.com/longbridge/gpui-kit/pull/4474)), and a public indent getter lets hosts read the editor’s tab size ([#4473](https://github.com/longbridge/gpui-kit/pull/4473)).

## Why bother

A patch that only lives in CresoEdit has to be carried through every upgrade. A merged one is reviewed by the people who know the code best, and once it’s released every GPUI app built on these crates gets it. All ten were merged after the latest releases of both crates, so they ship with the next ones. CresoEdit keeps the [list of patches](https://github.com/cresohq/cresoedit/blob/main/vendor/README.md), including the ones that are still local, in its repository.
