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

- Edit templates, styles, `copy/` and `posts/`. The sync step replaces `content/` and writes generated files under `data/`, `static/media/` and `static/og/`. Never store original content in these generated directories.
- In a post, put the ISO date, title and description on the first three lines, followed by Markdown. The blog and changelog each have an Atom feed.
- Run the sync step again after changing copy or the app checkout. The tour is a screen recording of CresoEdit with a scripted local ACP example. Replace static/demo.mp4 and its first frame static/demo.webp together. The sync script encodes AV1 for browsers that support it. Release sync rejects missing packages and checksum links. Cached GitHub metadata is used when the API is unavailable.
- The check validates local references, feeds, inline script and media budgets, and builds Cloudflare headers with script hashes. Test the download controls, docs search, theme filters, reduced motion and keyboard navigation before release.

## Deployment

The workflow builds on main, pull requests, manual runs, a daily schedule and the `app-release` repository dispatch event. Every 20 minutes a release check rebuilds the site once a new app release has all its packages and checksums and the live download page does not show it yet. The site uses the versioned release assets directly.

Public deployment starts disabled. Confirm the production URL in `config.toml` and complete and review both legal pages. The first main build creates the Cloudflare Pages direct-upload project `cresoedit` with production branch `main` if it is missing. Configure repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, then set the Actions variable `PAGES_ENABLED` to `true`. Dispatch the workflow. Same-repository pull requests use preview branches. Configure custom domains, redirects and search engine verification after DNS is available. The site ships without an analytics beacon.

The editor screenshots, icon and synchronized content come from the [GPL-3.0 CresoEdit project](https://github.com/cresohq/cresoedit/blob/main/LICENSE). Agent names belong to their respective owners.
