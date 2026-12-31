# CresoEdit website

A static Zola site for [CresoEdit](https://github.com/cresohq/cresoedit). The build uses the public app checkout for documentation, screenshots, release notes, provider setup and theme colors. GitHub supplies the version, dates, package URLs, checksums and star count.

## Local development

Use Zola **0.21.0**, Python 3.11+, ImageMagick with WebP and Liberation Sans Bold, FFmpeg with libx264 and libaom-av1, and an authenticated GitHub CLI. The CI workflow pins the Linux build tools. Use a sibling checkout of the app or pass another checkout path.

```sh
./scripts/sync-from-app.sh ../cresoedit
zola build
python3 scripts/check.py
python3 -m http.server 8432 --bind 127.0.0.1 --directory public
```

Open [the local site](http://127.0.0.1:8432/). Use `zola serve` for live template changes. For an audit, stop the local server and run `bash scripts/lighthouse.sh` with Chrome, Node.js and npm installed.

The browser checks use the same local server. Run `node scripts/browser.cjs` with `playwright-core` available, or set `TEST_SITE` to an existing deployment. Set `CHROME_PATH` to your Chrome executable if it differs from the default. CI runs these tests before Lighthouse.

## Editing

- `copy/agent-install.md` becomes `/install.md`, the instructions for coding agents, with the packages and checksums of the release. `/extension-skill.md` is a copy of `skills/cresoedit-extension/SKILL.md` in the app repository, and `/llms.txt` lists the documentation.
- Edit templates, styles, `copy/` and `posts/`. The sync step replaces `content/` and writes generated files under `data/`, `static/media/` and `static/og/`. Never store original content in these generated directories.
- In a post, put the ISO date, title and description on the first three lines, followed by Markdown. The blog and changelog each have an Atom feed.
- The homepage previews the three newest releases from the app changelog. Optionally add a short summary keyed by version without the leading `v` in `copy/release-highlights.json`. Otherwise the preview uses the first bullet or an excerpt from the notes.
- The pages about Creso Pilot, agents, themes, extensions, privacy, Linux, Windows and building from source take their text from `docs/website.md` in the app repository.
- `/docs/` shows the user guides of the app repository. `copy/docs-nav.json` holds their groups, order, titles and intros. A new guide that is missing there appears under “More”.
- `copy/products.json` fills the Product menu and `copy/editor.md` and `copy/remote.md` the pages `/features/` and `/remote/`.
- Questions and answers live in `copy/faq.json`. All of them appear on `/docs/faq/`. Those with a number in `home` are also on the home page, in that order: keep them few, short and useful before a download.
- Run the sync step again after changing copy or the app checkout. Release sync rejects missing packages and checksum links. Cached GitHub metadata is used when the API is unavailable.
- Desktop and mobile captures live in `static/captures/<theme>/`. The system light and dark defaults use Linen and Espresso. The recordings use a local sample project, scripted ACP chat and sample GitHub data.
- Run `node scripts/capture-mobile.cjs ../cresoedit` with Playwright Core, Chrome and ImageMagick to capture the Remote Companion UI with local sample data. Append theme slugs to refresh individual themes. The script uses a 390 × 844 phone viewport at 2× scale and does not pair with a real device.
- Run `python3 scripts/capture-ios.py ../cresoedit mobile-v1.2.1` on a Mac with Xcode to take the pictures of the iPhone app (`phone-*.webp`) from its demo, in the simulator and without a window. Name the tag of the version that is in the App Store. Append theme slugs to refresh individual themes. The first run builds the app and needs about 10 GB of free disk space.
- The pictures of `cresocli` live in `assets/cli/`. `scripts/capture-cli.sh` takes them on Linux with a released `cresocli`, a scripted agent and a throwaway profile, in a sway without a window. Its first lines say what it needs.
- Run `bash scripts/import-captures.sh /path/to/sessions` to import recordings. Each completed theme folder contains a `done` marker and 1440×810 PNGs named after the scenes in the script. Partial sessions can update individual scenes. The importer creates WebP images. Rebuild and run `python3 scripts/check.py` to verify every theme.
- To record desktop captures on Linux, follow [docs/linux-captures.md](docs/linux-captures.md).
- The check validates local references, feeds, inline script and media budgets, and builds Cloudflare headers with script hashes. Test the download controls, docs search, theme filters, reduced motion and keyboard navigation before release.

## Deployment

The workflow builds on main, pull requests, manual runs, a daily schedule and the `app-release` repository dispatch event. Every 20 minutes a release check rebuilds the site once a new app release has all its packages and checksums and the live download page does not show it yet.

The sync step generates Cloudflare Pages 302 rules in `static/_redirects` for the current release. Filter HTTP requests on `edit.creso.dev` by paths starting with `/get/`. Use exact paths for individual packages. Windows setup uses `/get/windows`, the portable ZIP uses `/get/windows/zip`, and the Apple Silicon ZIP uses `/get/macos`. The x64 and ARM64 AppImages use `/get/linux` and `/get/linux/arm64`. Debian packages, pacman packages and tar archives use `/get/linux/{amd64,arm64}/{deb,pacman,tar}`. Checksums link directly to GitHub. Counts include bots and repeat requests and exclude direct GitHub downloads. They cannot establish installations. Local Zola and Python servers do not execute Pages redirects.

Public deployment starts disabled. Confirm the production URL in `config.toml` and complete and review both legal pages. The first main build creates the Cloudflare Pages direct-upload project `cresoedit` with production branch `main` if it is missing. Configure repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, then set the Actions variable `PAGES_ENABLED` to `true`. Dispatch the workflow. Same-repository pull requests use preview branches. Configure custom domains, redirects and search engine verification after DNS is available. The site ships without an analytics beacon.

The editor screenshots, icon and synchronized content come from the [GPL-3.0 CresoEdit project](https://github.com/cresohq/cresoedit/blob/main/LICENSE). Agent names belong to their respective owners.
