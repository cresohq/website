2026-12-16
Splitting the UI crate
Six new crates, a quarter less code in creso-ui, and 14% faster clean release builds.

CresoEdit is a Rust workspace. The library crates (Git, terminal, agents, extensions, and the others) have never depended on the UI, but everything you see in the window lived in one crate: `creso-ui`. By 3.2.0 it held 735 source files and almost 170,000 lines of Rust. A crate is the unit the compiler works on, so a change in any of those files meant compiling the whole crate again, and a release build compiled it on a single core.

## Six crates out of one

[#505](https://github.com/cresohq/cresoedit/pull/505) moved six subsystems into crates of their own:

- shared UI actions and helpers
- extension views
- the terminal view
- the Git and GitHub views
- Creso Pilot and routines
- agent session integration

`creso-ui` keeps the window and the workspace that hold everything together. The new crates don't depend on it. When a Git view needs to open a file, it calls back into the workspace, so each crate can be compiled on its own and next to the others.

| Measured on Linux | Before | After | Difference |
| --- | ---: | ---: | ---: |
| Clean release build | 213.5 s | 183.1 s | −30.4 s (−14.2%) |
| Lines of Rust in `creso-ui` | 169,620 | 124,704 | −26.5% |
| Source files in `creso-ui` | 735 | 570 | −165 |

The rules that keep the UI fast came along to the new crates. The check that bans file access on the UI thread now covers all of them, and its limit stayed at 11 exceptions. All 50 render-count scenarios passed with no changes to their baselines, and screenshots of the Git sidebar, Extensions, terminal, agent dock and Pilot matched the old build byte for byte.

## One engine instead of two

[#499](https://github.com/cresohq/cresoedit/pull/499) found a second copy of the UI engine in the build. The default features of gpui-kit 1.0 pulled in the upstream `gpui` engine next to gpui-fast, the engine CresoEdit actually runs on. Nothing used it, and link-time optimization already removed it from the app, but every build still compiled it. Turning off the default features removed 32 crates from the Linux build. Release builds got only about a second faster, because the build waits on `creso-ui` anyway, but every check and test run has less to compile.

## Why it matters

The app itself doesn't change. Faster builds mean every change, from a person or from an agent working on an issue, gets through `check.sh` sooner, and smaller crates are easier for both to read. Most changes now touch one of the smaller crates, and `./scripts/check.sh --changed` only rebuilds the packages a change affects.

Both changes shipped in [3.3.0](/changelog/3-3-0/).
