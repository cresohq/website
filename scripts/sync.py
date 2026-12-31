"""Translate the app's public release, documentation and themes into Zola content."""
import hashlib
import html
import json
import posixpath
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

app = Path(sys.argv[1])
repo = "https://github.com/cresohq/cresoedit"
# The long texts about each topic, with links relative to docs/. The app's README only links here.
texts = (app / "docs/website.md").read_text()
texts = re.sub(r"\]\((?!https?://|/|#)([^)]+)\)",
                lambda match: f"]({posixpath.normpath(posixpath.join('docs', match[1]))})", texts)
texts = texts.replace('src="media/', 'src="docs/media/')
if Path.cwd() != Path(__file__).resolve().parents[1]:
    raise SystemExit("Run from the website root")
content = Path("content")
if content.exists():
    shutil.rmtree(content)
content.mkdir()
Path("static/og").mkdir(parents=True, exist_ok=True)


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2))


def cache(key):
    return json.loads(Path(f".cache/{key}.json").read_text())


release = cache("latest")
tag = release["tag_name"]
v = tag.removeprefix("v")
assets = {a["name"]: a for a in release["assets"]}
redirects = {}


def package(label, name, route, checksum=True):
    asset = assets[name]
    url = f"/get/{route}"
    target = asset["browser_download_url"]
    if url in redirects or target != f"{repo}/releases/download/{tag}/{name}":
        raise ValueError(f"Invalid download mapping: {url} -> {target}")
    redirects[url] = target
    return dict(name=name, label=label, url=url,
                size=f"{asset['size']/1e6:.1f} MB",
                checksum=assets[name + ".sha256"]["browser_download_url"] if checksum else "")


linux = []
for arch, deb in [("x86_64", "amd64"), ("aarch64", "arm64")]:
    linux.append(dict(arch=arch, packages=[
        package("AppImage", f"CresoEdit-{v}-{arch}.AppImage", "linux" if arch == "x86_64" else "linux/arm64"),
        package("Debian / Ubuntu", f"cresoedit_{v}_{deb}.deb", f"linux/{deb}/deb"),
        package("Arch / Omarchy", f"cresoedit-{v}-1-{arch}.pkg.tar.zst", f"linux/{deb}/pacman"),
        package("Tarball", f"cresoedit-{v}-linux-{arch}.tar.gz", f"linux/{deb}/tar")
    ]))
# The first release with Windows packages is 4.0.0.
windows = None
if tuple(map(int, v.split("."))) >= (4, 0, 0):
    windows = dict(setup=package("Setup", f"cresoedit-{v}-windows-x86_64-setup.exe", "windows"),
                   zip=package("Portable ZIP", f"cresoedit-{v}-windows-x86_64.zip", "windows/zip"))
# cresocli for the terminal. A release may lack it for a system, which is then left out.
cli = []
for system, label, route, name in [
    ("mac", "Apple Silicon", "cli/macos", f"cresocli-{v}-macos-arm64.tar.gz"),
    ("linux", "x86_64", "cli/linux", f"cresocli-{v}-linux-x86_64.tar.gz"),
    ("linux", "ARM64", "cli/linux/arm64", f"cresocli-{v}-linux-aarch64.tar.gz"),
    ("windows", "x64 ZIP", "cli/windows", f"cresocli-{v}-windows-x86_64.zip"),
]:
    if name in assets and name + ".sha256" in assets:
        cli.append(dict(os=system, **package(label, name, route)))
shutil.copytree("assets/cli", "static/media/cli", dirs_exist_ok=True)
# The download links in the app's texts name the version they were written for.
texts = re.sub(rf"\[`([^`]*?)(\d+\.\d+\.\d+)([^`]*)`\]\({re.escape(repo)}/releases/download/v\2/\1\2\3\)",
                rf"[`\g<1>{v}\g<3>`]({repo}/releases/download/v{v}/\g<1>{v}\g<3>)", texts)
delegation = tuple(map(int, v.split("."))) > (3, 6, 0)
demo = Path("static/media/delegation")
if demo.exists():
    shutil.rmtree(demo)
if delegation:
    shutil.copytree("assets/delegation", demo)
# The film ends with the three systems, so it needs a release for all of them.
film = Path("static/media/film")
if film.exists():
    shutil.rmtree(film)
if windows:
    shutil.copytree("assets/film", film)
save("data/release.json", dict(tag=tag, delegation=delegation, date=release["published_at"][:10],
     mac=package("macOS", f"CresoEdit-{tag}-macOS-arm64.zip", "macos", checksum=False), linux=linux, windows=windows, cli=cli,
     stars=cache("repo")["stargazers_count"]))
Path("static/_redirects").write_text("".join(
    f"{route} {target} 302\n" for route, target in redirects.items()))
for route, target in redirects.items():
    texts = texts.replace(f"]({target})", f"]({route})")

themes = []
icons = []
icon_sources = {p.name: p for folder in (Path("assets/icons"), app / "crates/creso-ui/assets/app-icons")
                for p in folder.glob("*.webp")}
icon_out = Path("static/media/icons")
if icon_out.exists():
    shutil.rmtree(icon_out)
icon_out.mkdir(parents=True)
for path in sorted((app / "crates/creso-ui/themes").glob("*.json")):
    theme = json.loads(path.read_text())["themes"][0]
    colors = theme["colors"]
    slug = path.stem.removeprefix("creso-")
    icon = icon_sources.get(path.stem + ".webp")
    if icon:
        icons.append(dict(name=theme["name"].removeprefix("Creso "), file=icon.name))
    matte = slug in {"linen", "mist", "sage", "dusk-rose", "e-ink", "sand"}
    themes.append(dict(name=theme["name"].removeprefix("Creso "), mode=theme["mode"],
                       matte=matte, contrast=slug.endswith("-hc"),
                       bg=colors["background"], fg=colors["foreground"],
                       accent=colors["primary.background"]))
save("data/themes.json", themes)
icons.sort(key=lambda icon: icon["file"] != "creso-sand.webp")
if "legacy.webp" in icon_sources:
    icons.append(dict(name="Legacy", file="legacy.webp"))
icon_urls = {}
for icon in icons:
    source = icon_sources[icon["file"]]
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()[:12]
    hashed = f"{source.stem}-{digest}.webp"
    icon_urls[f"/media/icons/{icon['file']}"] = f"/media/icons/{hashed}"
    icon["file"] = hashed
    (icon_out / hashed).write_bytes(raw)
    png = subprocess.check_output([shutil.which("magick") or "convert", str(source),
                                   "-resize", "64x64", "-strip", "PNG32:-"])
    icon["favicon"] = f"{source.stem}-{digest}.png"
    (icon_out / icon["favicon"]).write_bytes(png)
save("data/icons.json", icons)


def section(name, level="##"):
    lines = []
    fenced = False
    for line in texts.split(f"\n{level} {name}\n", 1)[1].splitlines():
        if line.startswith("```"):
            fenced = not fenced
        # A shell comment inside a code block is not a heading.
        elif not fenced and re.match(rf"#{{1,{len(level)}}} ", line):
            break
        lines.append(line)
    return "\n".join(lines).strip()


def release_summary(version, changes):
    """Describe a release for search results: its highlight, or its first bullets."""
    text = highlights.get(version)
    if not text:
        bullets = [" ".join(b.split()) for b in re.findall(r"^- (.+(?:\n  .+)*)", changes, flags=re.M)]
        text = " ".join(bullets) or changes
        text = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", text)
        text = " ".join(re.sub(r"[*`#>]", "", text).split())
    return textwrap.shorten(f"CresoEdit {version}: {text}", 158, placeholder="…")


def gallery(match):
    """Turn the row of phone screenshots into a responsive gallery."""
    labels = match[1].strip("|").split("|")
    images = re.findall(r"!\[([^]]*)\]\((/media/remote-mobile-[\w-]+\.webp)\)", match[2])
    if len(labels) != len(images):
        raise ValueError("Unexpected mobile screenshot table")
    cards = []
    for label, (alt, src) in zip(labels, images):
        cards.append(f'<figure><a href="{src}"><img loading="lazy" width="780" height="1688" src="{src}" '
                     f'alt="{html.escape(alt)}"></a><figcaption>{html.escape(label.strip())}</figcaption></figure>')
    return '<div class="gallery">' + "".join(cards) + '</div>'


def headings(md):
    """Yield (line number, level, text) of every heading outside code blocks."""
    fence = ""
    for number, line in enumerate(md.splitlines()):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark and (not fence or line.strip().startswith(fence)):
            fence = "" if fence else mark[1]
        elif not fence and (match := re.match(r"(#{1,6}) +(.+?)\s*$", line)):
            yield number, len(match[1]), match[2]


def cut(md, name):
    """Split Markdown into the section below a heading and everything around it."""
    lines = md.splitlines()
    found = list(headings(md))
    start, level = next(((number, level) for number, level, text in found if text == name), (None, 0))
    if start is None:
        print(f"No section {name}", file=sys.stderr)
        return "", md, ""
    end = next((number for number, depth, _ in found if number > start and depth <= level), len(lines))
    return "\n".join(lines[start + 1:end]).strip(), "\n".join(lines[:start]), "\n".join(lines[end:])


def anchor_map(md, page):
    """Map the anchors GitHub gives the headings of a file to the ones Zola gives them on a page."""
    links, seen = {}, {}
    for _, _, text in headings(md):
        text = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", text)
        slugs = [re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-"),
                 re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")]
        count = seen.get(slugs[0], 0)
        seen[slugs[0]] = count + 1
        links["-".join([slugs[0]] + [str(count)] * bool(count))] = (
            page + "#" + "-".join([slugs[1]] + [str(count)] * bool(count)))
    return links


# The order of the documentation. Every guide from docs/user/ belongs to it: one that is
# still missing appears under "More", so that a release never waits for this list.
doc_groups = json.loads(Path("copy/docs-nav.json").read_text())
listed = {entry.get("source") for group in doc_groups for entry in group["pages"]}
unlisted = [path for path in sorted((app / "docs/user").glob("*.md"))
            if path.name != "README.md" and f"docs/user/{path.name}" not in listed]
if unlisted:
    print("Not in copy/docs-nav.json:", ", ".join(path.name for path in unlisted), file=sys.stderr)
    doc_groups.append(dict(name="More", pages=[
        dict(slug=path.stem, title=path.read_text().split("\n", 1)[0].lstrip("# "),
             intro="", source=f"docs/user/{path.name}") for path in unlisted]))
doc_pages = [entry for group in doc_groups for entry in group["pages"]]
doc_titles = {}
doc_anchors = {}
# Files of the app whose topic has a page here, with the page to open without an anchor.
routes = {"docs/creso-pilot.md": "/docs/pilot/", "docs/remote-companion.md": "/docs/remote/",
          "docs/user/README.md": "/docs/", "CHANGELOG.md": "/changelog/"}
for entry in doc_pages:
    entry["path"] = f"/docs/{entry['slug']}/"
    if source := entry.get("source"):
        text = (app / source).read_text()
        if "sections" in entry:
            text = "\n".join(f"## {name}\n{cut(text, name)[0]}" for name in entry["sections"])
        links = anchor_map(text, entry["path"])
        for name, title in entry.get("sections", {}).items():
            links[next(iter(anchor_map("## " + name, "")))] = next(iter(anchor_map("## " + title, entry["path"]).values()))
        doc_anchors.setdefault(source, {}).update(links)
        routes.setdefault(source, entry["path"])
        if source.startswith("docs/user/") or source == "docs/extension-api.md":
            doc_titles[Path(source).stem] = (entry["title"], entry["path"])


def doc_route(target):
    """Return the address on this site for a file of the app, or None."""
    source, _, anchor = target.partition("#")
    if source == "CHANGELOG.md" and re.fullmatch(r"\d{3}", anchor):
        return "/changelog/#" + "-".join(anchor)
    if source not in routes:
        return None
    if not anchor:
        return routes[source]
    known = doc_anchors.get(source, {}).get(anchor)
    if not known and source.startswith("docs/user/"):
        print(f"No heading for {target}", file=sys.stderr)
    return known or routes[source]


def site_links(md):
    """Point links to the app's files on GitHub at the pages of this site."""
    def github(match):
        route = doc_route(match[1])
        return f"]({route})" if route else match[0]
    md = re.sub(r"\]\(" + re.escape(repo) + r"/(?:blob|tree)/main/([^)\s]+)\)", github, md)
    return md.replace("](https://edit.creso.dev/", "](/")


def rewrite(md, folder="", source=""):
    def link(match):
        target = match[1]
        if target.startswith("#"):
            return f"]({doc_route(source + target)})" if source else match[0]
        absolute = posixpath.normpath(posixpath.join(folder, target))
        if absolute.startswith("docs/media/"):
            return "](" + absolute[4:].replace(".png", ".webp") + ")"
        return "](" + (doc_route(absolute) or repo + "/blob/main/" + absolute) + ")"

    md = re.sub(r"\]\((?!https?://|/)([^)]+)\)", link, md)
    md = site_links(md)
    md = md.replace('src="docs/media/linux/editor.png"', 'src="/media/linux/editor.webp"')
    md = re.sub(r"^(\|.+\|)\n\|[ :|-]+\|\n(\| !\[.*?/media/remote-mobile-.*\|)$",
                gallery, md, flags=re.M)
    return md.replace("{{", "&#123;&#123;").replace("{%", "&#123;%")


def guide(entry):
    """Turn a document of the app into the body of its page."""
    source = entry["source"]
    text = (app / source).read_text()
    if "sections" in entry:
        # The parts become chapters of their own page, so their headings move up.
        parts = []
        for name, heading in entry["sections"].items():
            body = cut(text, name)[0]
            depth = min([level for _, level, _ in headings(body)], default=3)
            lines = body.splitlines()
            for number, level, title in headings(body):
                lines[number] = "#" * (level - depth + 3) + " " + title
            parts.append(f"## {heading}\n\n" + re.sub(r"\n+---\s*$", "", "\n".join(lines)))
        text = "\n\n".join(parts)
    else:
        text = text.split("\n", 1)[1]
    if source == "docs/user/getting-started.md":
        # The page "Install" shows this part.
        _, before, after = cut(text, "Install")
        text = f"{before}\n## Install\n\n[Choose a package and install CresoEdit](/docs/downloads/).\n\n{after}"
    for name, scene in entry.get("pictures", {}).items():
        text = re.sub(rf"^(#+ {re.escape(name)}\n\n.+\n)", rf"\1\n![{scenes[scene]}](/media/{scene}.webp)\n",
                      text, count=1, flags=re.M)
    # Agents read the guides as "topics". Here they are pages.
    def topic(match):
        title, path = doc_titles.get(match[1], (None, None))
        return f"[{title}]({path}) page" if title else match[0]
    text = re.sub(r"`([a-z-]+)` topic\b", topic, text)
    text = text.replace(" `docs/extension-api.md` in the CresoEdit repository", " [Build a Rust extension](/docs/rust-extensions/)")
    return rewrite(text, posixpath.dirname(source), source)


def credits(md):
    """Link GitHub logins and issue numbers in changelog prose, leaving code spans alone."""
    def prose(text):
        text = re.sub(r"(?<![\w@/.`])@([A-Za-z0-9](?:-?[A-Za-z0-9]){0,38})\b(?![/@])",
                      r"[@\1](https://github.com/\1)", text)
        issue = lambda m: f"[#{m[1]}]({repo}/issues/{m[1]})"
        return re.sub(r"\(#\d+(?:, #\d+)*\)", lambda m: re.sub(r"#(\d+)", issue, m[0]), text)
    parts = re.split(r"(`+[^`]*`+)", md)
    return "".join(part if i % 2 else prose(part) for i, part in enumerate(parts))


def og(key, title):
    out = f"static/og/{key}.png"
    lines = "\n".join(textwrap.wrap(title, 19 if key == "home" else 30))
    subprocess.run([shutil.which("magick") or "convert", "static/dusk.webp", "-resize", "1200x630^", "-gravity",
                    "center", "-extent", "1200x630", "-fill", "#06061980", "-colorize", "60",
                    "static/media/impasto-apple.png", "-gravity", "north", "-geometry", "+0+48", "-composite",
                    "-font", "Liberation-Sans-Bold", "-pointsize", "55", "-fill", "white",
                    "-annotate", "+0+245", lines, "-pointsize", "33", "-annotate", "+0+515",
                    "CresoEdit", "-colors", "256", out], check=True)


scenes = {
    "agents": "A Claude Code chat with a search fix, next to a Codex chat in the chat list",
    "workspace": "TypeScript code with an agent chat and the project tree",
    "creso-pilot": "Pilot working on a sample issue, with three more in the queue",
    "pull-requests": "Sample pull requests with review and check status",
    "git-branch-switcher": "Git branch search and local branches",
    "language-extensions": "Rust in the Extensions sidebar",
    "tables": "A CSV file in Creso Tables next to TypeScript code",
    "remote-desktop": "Remote Companion settings on desktop",
    "linux/editor": "CresoEdit on Linux with a Rust file and the project tree",
    "linux/agent-chat": "Agent chat alongside the Rust editor on Linux",
    "linux/git": "Git changes and an inline diff on Linux",
    "linux/themes": "Appearance settings on Linux",
}


def themed_shots(body):
    for old, new in icon_urls.items():
        body = body.replace(old, new)
    body = body.replace("/media/remote-mobile-", "/captures/espresso/remote-mobile-")
    for scene, alt in scenes.items():
        src = f"/media/{scene}.webp"
        if src not in body:
            continue
        url = f"/captures/espresso/{scene}.webp"
        body = re.sub(r"!\[[^\]]*\]\(" + re.escape(src) + r"\)", f"![{alt}]({url})", body)
        body = re.sub(r'<img [^>]*src="' + re.escape(src) + r'"[^>]*>',
                      f'<img src="{url}" width="800" alt="{alt}">', body)
    return body


def page(path, title, description, body="", **extra):
    key = path.replace("/", "-")
    dest = content / ("docs/_index.md" if path == "docs" else path + ".md")
    dest.parent.mkdir(parents=True, exist_ok=True)
    og(key, title)
    front = dict(title=title, description=description, in_search_index=path.startswith("docs"))
    if path == "docs":
        front["template"] = "docs.html"
    elif path.startswith("docs/"):
        front["template"] = "docs.html"
    if path.startswith("blog/"):
        front["authors"] = ["CresoEdit"]
    if "date" in extra:
        front["date"] = extra.pop("date")
    meta = {**front, "[extra]": None, "key": key, **extra}
    lines = [k if val is None else k + " = " + json.dumps(val, ensure_ascii=False)
             for k, val in meta.items()]
    if path in ("docs/shortcuts", "features"):
        # A trailing backslash in Markdown would escape the closing tag.
        body = re.sub(r"`([⌘⌥⇧][^`]*|Ctrl[^`]*|F12)`",
                      lambda m: "<kbd>" + html.escape(m[1]).replace("\\", "&#92;") + "</kbd>", body)
    dest.write_text("+++\n" + "\n".join(lines) + "\n+++\n" + site_links(themed_shots(body)) + "\n")


def feed_section(path, title):
    folder = content / path
    folder.mkdir()
    (folder / "_index.md").write_text(f'''+++
title = "{title}"
generate_feeds = true
sort_by = "date"
in_search_index = false
+++''')


(content / "_index.md").write_text("+++\n+++\n")
og("home", "One editor. Multiple AI agents.")
page("download", "Download CresoEdit", "For Linux on x86_64 or aarch64, macOS 13 or later on Apple Silicon and Windows on x64.",
     Path("copy/install.md").read_text())
page("phone", "CresoEdit for iPhone & Android",
     "Follow and answer your coding agents, approve plans, talk with Live and control Creso Pilot from your phone or tablet. Free, open source, no account and no ads.",
     Path("copy/phone.md").read_text())
page("cli", "Your coding agents in the terminal",
     "cresocli chats with Claude Code, Codex and your other agents, without the editor and over SSH. It uses the accounts you already have.",
     Path("copy/cli.md").read_text(), seo="cresocli, agent chat for the terminal")
page("alternatives/conductor", "A Conductor alternative for Linux",
     "Run parallel coding agents in a native Linux editor. Use Git worktrees to separate changes and review the diffs in CresoEdit.",
     Path("copy/conductor.md").read_text())
page("guides/claude-code-and-codex", "Run Claude Code and Codex side by side",
     "Give Claude Code a bug to fix and Codex a test to write. Try both in one Git repository on Linux, macOS or Windows.",
     Path("copy/parallel.md").read_text())
for slug, title, intro, name in [
    ("pilot", "Automate GitHub issues with Creso Pilot", "Turn a GitHub issue into a pull request with Claude Code, Codex or another agent. You choose which issues to queue and when to merge.", "Creso Pilot"),
    ("linux", "CresoEdit on Linux", "A native workspace for Wayland and X11 on Intel, AMD and ARM.", "Linux"),
    ("windows", "CresoEdit on Windows", "The native editor for Windows x64, with a setup program that needs no admin rights.", "Windows"),
    ("features", "Inside the editor", "Write code, run tests, review changes and work on remote machines in one native window.", "Editor"),
    ("privacy-first", "What leaves your machine?", "A guide to every network connection the editor makes.", "Privacy"),
    ("performance", "How fast is CresoEdit?", "CresoEdit 5.0 next to Zed and VS Code, what changed since 4.6, and how to measure it yourself.", "Performance"),
    ("extensions", "Extensions", "Add languages, edit documents or build your own tools.", "Extensions"),
    ("remote", "Remote Companion", "Reach your agents from a phone, a browser or another computer.", "Remote Companion"),
]:
    if slug in ("features", "performance", "remote"):
        body = Path("copy/" + slug.replace("features", "editor") + ".md").read_text()
        body = body.replace("{themes}", str(len(themes)))
        body = body.replace("{gallery}", next((part for part in rewrite(section(name)).split("\n\n")
                                               if part.startswith('<div class="gallery">')), "") if slug == "remote" else "")
    else:
        body = rewrite(section(name, "###" if name in ("Linux", "Windows") else "##"))
    if slug == "linux":
        body = "[Looking for a Conductor alternative on Linux?](/alternatives/conductor/)\n\n" + body
        body = body.replace("#### Mac keyboards", "## Mac keyboards")
        body += "\n\n![Agent chat](/media/linux/agent-chat.webp)\n\n![Git](/media/linux/git.webp)\n\n![Themes](/media/linux/themes.webp)"
    if slug == "pilot":
        body = Path("copy/pilot.md").read_text() + "\n\n" + body
        body += "\n\n![Creso Pilot on a phone](/media/remote-mobile-pilot.webp)"
    if slug == "extensions":
        body += f"\n\n[Browse the catalog]({repo}-addons)"
    page(slug, title, intro, body)

custom = rewrite(next(line for line in texts.splitlines() if line.startswith("**Create your own theme.")))
page("themes", f"{len(themes)} built-in themes", "Try a theme on this website. In CresoEdit, press Ctrl+Shift+K on Linux and Windows or ⌘⇧K on macOS to change the editor and terminal together.", custom)
agents = []
aliases = {"OpenAI Codex": "Codex", "Google Antigravity": "Antigravity", "Cursor Agent": "Cursor",
           "xAI Grok Build": "Grok", "GitHub Copilot": "GitHub Copilot"}
supported = section("Supported agents", "###")
for row in supported.split("| --- | --- | :---: | --- |")[1].strip().split("\n\n")[0].splitlines():
    provider, cli, profiles, notes = [part.strip() for part in row.strip("|").split("|")]
    name = aliases.get(provider, provider)
    slug = name.lower().replace("github ", "").replace(" ", "-")
    agents.append(dict(name=name, slug=slug))
    supported = supported.replace("| " + provider + " |", f"| [{provider}](/agents/{slug}/) |")
    profile = {"✓": "Use isolated profiles to switch accounts from the chat header.",
               "": "Account switching is managed through the provider CLI.",
               "via browser sign-in": "Use browser sign-in to change accounts."}[profiles]
    # CresoEdit installs these CLIs on Windows; the others need a manual install with an .exe.
    on_windows = slug in ("claude-code", "codex", "antigravity", "grok")
    systems = ["Linux", "macOS"] + ["Windows"] * on_windows
    either, both = (f"{', '.join(systems[:-1])} {word} {systems[-1]}" for word in ("or", "and"))
    windows_note = "" if on_windows else (
        f"On Windows, CresoEdit cannot install {name} yet. Install a version with an `.exe` yourself and restart CresoEdit.\n\n")
    body = Path("copy/agent.md").read_text().format(**locals())
    if slug in ("claude-code", "codex"):
        body = "[Run Claude Code and Codex side by side](/guides/claude-code-and-codex/)\n\n" + body
    page(f"agents/{slug}", f"{name}, with a real editor around it",
         f"Set up {provider} in CresoEdit on {either} and start a chat beside your code.", body,
         seo=f"Use {name} on {both}")
save("data/agents.json", agents)
page("agents", "Coding agents", "Keep your accounts and switch providers without losing your place.",
     "[Try Claude Code and Codex together](/guides/claude-code-and-codex/) · "
     "[Coming from Conductor on Linux?](/alternatives/conductor/)\n\n" +
     rewrite(section("Agents").split("### Supported agents")[0]) + "\n## Supported agents\n" + supported +
     "\n\n![Agent chat on Linux](/media/linux/agent-chat.webp)")
# The steps for a first project move below one heading of the start page.
page("docs", "Documentation", "How to use CresoEdit, cresocli and the phone app, and how to extend them.",
     "## First steps\n\n" + re.sub(r"^## ", "### ", Path("copy/start.md").read_text(), flags=re.M),
     start=Path("copy/docs-start.md").read_text().strip())
questions = json.loads(Path("copy/faq.json").read_text())
# The home page shows only the questions with a place in "home".
save("data/faq.json", [[item["q"], item["a"]] for item in sorted(
    (item for group in questions.values() for item in group if "home" in item), key=lambda item: item["home"])])
special = {
    "faq": "\n\n".join(f"## {name}\n\n" + "\n\n".join(f"### {item['q']}\n\n{item['a']}" for item in group)
                       for name, group in questions.items()),
    "agents": supported + "\n\nAccounts, profiles and custom servers are described under "
                          "[Agent chats](/docs/agent-chats/#providers-and-accounts).",
    "build": rewrite(section("Build from source")) +
             f"\n\nTo send a change, read the [contributing guide]({repo}#contributing).",
}
for number, entry in enumerate(doc_pages):
    if "special" in entry:
        body = special[entry["special"]]
    elif "copy" in entry:
        body = Path("copy", entry["copy"]).read_text()
    else:
        body = guide(entry)
    if entry["slug"] == "downloads":
        install = cut((app / "docs/user/getting-started.md").read_text(), "Install")[0]
        body += "\n\n## Details for each package\n\n" + rewrite(install, "docs/user", "docs/user/getting-started.md")
    near = {}
    if number:
        near["prev"] = [doc_pages[number - 1][key] for key in ("path", "title")]
    if number + 1 < len(doc_pages):
        near["next"] = [doc_pages[number + 1][key] for key in ("path", "title")]
    page("docs/" + entry["slug"], entry["title"], entry["intro"], body, **near)
save("data/docs.json", [dict(name=group["name"], pages=[
    {key: entry[key] for key in ("path", "title", "intro")} for entry in group["pages"]]) for group in doc_groups])
for slug, title in [("imprint", "Imprint · Impressum"), ("privacy", "Privacy · Datenschutz")]:
    page("legal/" + slug, title, "CresoEdit website · " + title, Path("copy/" + slug + ".md").read_text())

# Texts for coding agents: how to install CresoEdit, how to build an extension, and what the site has.
rows = ["| System | Package | SHA-256 |", "| --- | --- | --- |"]
for system, name in [("macOS arm64", f"CresoEdit-{tag}-macOS-arm64.zip")] + [
        (f"Linux {arch['arch']}", pkg["name"]) for arch in linux for pkg in arch["packages"]] + [
        ("Windows x64", windows["setup"]["name"])] * bool(windows):
    digest = assets[name]["digest"].removeprefix("sha256:")
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError(f"No SHA-256 for {name}")
    rows.append(f"| {system} | {assets[name]['browser_download_url']} | `{digest}` |")
Path("static/install.md").write_text(
    Path("copy/agent-install.md").read_text().replace("{version}", v).replace("{packages}", "\n".join(rows)))
shutil.copy(app / "skills/cresoedit-extension/SKILL.md", "static/extension-skill.md")
site = "https://edit.creso.dev"
overview = ["# CresoEdit", "", "> A native, open-source code editor for Linux, macOS and Windows that runs Claude Code, "
            "Codex and other coding agents side by side.", "", "## For agents", "",
            f"- [Install CresoEdit]({site}/install.md): steps, packages and checksums of the current version",
            f"- [Build an extension]({site}/extension-skill.md): skill for the Rust extension SDK"]
for group in doc_groups:
    overview += ["", f"## {group['name']}", ""]
    overview += [f"- [{entry['title']}]({site}{entry['path']})" + f": {entry['intro']}" * bool(entry["intro"])
                 for entry in group["pages"]]
overview += ["", "## More", "", f"- [Download]({site}/download/)", f"- [Performance]({site}/performance/)",
             f"- [What leaves your machine]({site}/privacy-first/)", f"- [Changelog]({site}/changelog/)", f"- [Source code]({repo})"]
Path("static/llms.txt").write_text("\n".join(overview) + "\n")

feed_section("blog", "Blog")
for post in sorted(Path("posts").glob("*.md")):
    date, title, summary, body = post.read_text().split("\n", 3)
    page("blog/" + post.stem, title, summary, body, date=date)
feed_section("changelog", "Changelog")
dates = {r["tag_name"].lstrip("v"): r["published_at"] for r in cache("history") if r["published_at"]}
dates[v] = release["published_at"]
highlights = json.loads(Path("copy/release-highlights.json").read_text())
entries = re.split(r"^## (\d+\.\d+\.\d+)\s*$", (app / "CHANGELOG.md").read_text(), flags=re.M)
if v not in entries:
    raise ValueError(f"No changelog for {v}")
for version, changes in zip(entries[1::2], entries[2::2]):
    if tuple(map(int, version.split("."))) > tuple(map(int, v.split("."))):
        continue
    path = content / "changelog" / (version.replace(".", "-") + ".md")
    date = "date = " + dates[version] if version in dates else ""
    path.write_text(f'+++\ntitle = "{version}"\nauthors = ["CresoEdit"]\n{date}\nin_search_index = false\n'
                    f'[extra]\nsummary = {json.dumps(release_summary(version, changes), ensure_ascii=False)}\n+++\n' + credits(rewrite(changes)))
og("changelog", "Changelog")
og("blog", "Engineering notes")
