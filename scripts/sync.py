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
readme = (app / "README.md").read_text()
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
# The app moves its README links in a separate job, which can finish after this build.
readme = re.sub(rf"\[`([^`]*?)(\d+\.\d+\.\d+)([^`]*)`\]\({re.escape(repo)}/releases/download/v\2/\1\2\3\)",
                rf"[`\g<1>{v}\g<3>`]({repo}/releases/download/v{v}/\g<1>{v}\g<3>)", readme)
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
    readme = readme.replace(f"]({target})", f"]({route})")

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
    for line in readme.split(f"\n{level} {name}\n", 1)[1].splitlines():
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
    """Turn the README's row of phone screenshots into a responsive gallery."""
    labels = match[1].strip("|").split("|")
    images = re.findall(r"!\[([^]]*)\]\((/media/remote-mobile-[\w-]+\.webp)\)", match[2])
    if len(labels) != len(images):
        raise ValueError("Unexpected mobile screenshot table")
    cards = []
    for label, (alt, src) in zip(labels, images):
        cards.append(f'<figure><a href="{src}"><img loading="lazy" width="780" height="1688" src="{src}" '
                     f'alt="{html.escape(alt)}"></a><figcaption>{html.escape(label.strip())}</figcaption></figure>')
    return '<div class="gallery">' + "".join(cards) + '</div>'


def rewrite(md, folder=""):
    def link(match):
        target = match[1]
        absolute = posixpath.normpath(posixpath.join(folder, target))
        routes = {"docs/creso-pilot.md": "/docs/pilot/", "docs/performance.md": "/docs/performance/",
                  "docs/remote-companion.md": "/docs/remote/", "docs/linux-port.md": "/docs/linux/",
                  "extensions/README.md": "/docs/extensions/", "docs/extension-api.md": "/docs/rust-extensions/",
                  "docs/user/cli.md": "/docs/cli/",
                  "CHANGELOG.md": "/changelog/",
                  "CHANGELOG.md#140": "/changelog/#1-4-0"}
        if absolute.startswith("docs/media/"):
            return "](" + absolute[4:].replace(".png", ".webp") + ")"
        return "](" + routes.get(absolute, repo + "/blob/main/" + absolute) + ")"

    md = re.sub(r"\]\((?!https?://|/|#)([^)]+)\)", link, md)
    md = md.replace("](https://edit.creso.dev/phone/)", "](/phone/)")
    md = md.replace('src="docs/media/linux/editor.png"', 'src="/media/linux/editor.webp"')
    md = re.sub(r"^(\|.+\|)\n\|[ :|-]+\|\n(\| !\[.*?/media/remote-mobile-.*\|)$",
                gallery, md, flags=re.M)
    return md.replace("{{", "&#123;&#123;").replace("{%", "&#123;%")


def anchors(md):
    """GitHub keeps several hyphens in a heading's anchor, Zola only one."""
    return re.sub(r"\]\(#([^)]+)\)", lambda m: "](#" + re.sub("-+", "-", m[1]) + ")", md)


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


docs = []
scenes = {
    "agents": "A Claude Code chat with a search fix, next to a Codex chat in the chat list",
    "workspace": "Pilot retry code with an agent chat and the project tree",
    "creso-pilot": "Pilot with three sample issues in the queue",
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
    if path.startswith("docs/"):
        docs.append(dict(title=title, path=f"/{path}/"))
    front = dict(title=title, description=description, in_search_index=path.startswith("docs"))
    if path == "docs":
        front["template"] = "page.html"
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
    dest.write_text("+++\n" + "\n".join(lines) + "\n+++\n" + themed_shots(body) + "\n")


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
    ("features", "Inside the editor", "Jump to a definition, run tests and stage your changes in one workspace.", "Editor"),
    ("privacy-first", "What leaves your machine?", "A guide to every network connection the editor makes.", "Privacy"),
    ("performance", "How fast is CresoEdit?", "Startup, memory and CPU budgets, with a way to reproduce each measurement.", "Performance"),
    ("extensions", "Extensions", "Add languages, edit documents or build your own tools.", "Extensions"),
    ("remote", "Remote Companion", "Follow your agents, approve plans, attach images and check Git from your phone.", "Remote Companion"),
]:
    body = rewrite(section(name, "###" if name in ("Linux", "Windows") else "##"))
    if slug == "features":
        body = "![The editor, agents and project tree](/media/workspace.webp)\n\n" + body
        body += "\n\n![Git on Linux](/media/linux/git.webp)\n\n## Keyboard shortcuts\n\n" + section("Keyboard shortcuts")
    if slug == "linux":
        body = "[Looking for a Conductor alternative on Linux?](/alternatives/conductor/)\n\n" + body
        body = body.replace("#### Mac keyboards", "## Mac keyboards")
        body += "\n\n![Agent chat](/media/linux/agent-chat.webp)\n\n![Git](/media/linux/git.webp)\n\n![Themes](/media/linux/themes.webp)"
    if slug == "remote":
        body += ("\n\n## Choose a theme on your phone\n\n"
                 "Open **App Settings → Appearance**. Select **Desktop** to follow CresoEdit, "
                 "**System** to follow your phone, or **Choose** to pick a theme just for this device."
                 "\n\n![Theme selection in Remote Companion on a phone](/media/remote-mobile-themes.webp)")
        body += "\n\n## Desktop settings"
        body += "\n\n![Desktop Companion](/media/remote-desktop.webp)"
    if slug == "pilot":
        body = Path("copy/pilot.md").read_text() + "\n\n" + body
        body += "\n\n![Creso Pilot on a phone](/media/remote-mobile-pilot.webp)"
    if slug == "extensions":
        body += f"\n\n[Browse the catalog]({repo}-addons)"
    if slug == "performance":
        body += "\n\n" + Path("copy/benchmark.md").read_text()
    page(slug, title, intro, body)

custom = rewrite(next(line for line in readme.splitlines() if line.startswith("**Create your own theme.")))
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
page("docs", "Documentation", "From your first project to a custom extension.", Path("copy/start.md").read_text())
page("docs/git", "Git and branches", "Review changes, switch branches and publish your work.",
     Path("copy/git.md").read_text())
page("docs/downloads", "Install CresoEdit", "Choose the right package for your computer.",
     Path("copy/packages.md").read_text())
page("docs/agents", "Set up an agent", "Install a CLI and connect your account.", supported)
for slug, title, source, intro in [
    ("pilot", "Creso Pilot", "docs/creso-pilot.md", "Configure the queue, fallback providers and pull request review."),
    ("remote", "Remote Companion", "docs/remote-companion.md", "Pair a phone or install the Companion as a web app."),
    ("cli", "Terminal chat (cresocli)", "docs/user/cli.md", "Install cresocli and look up its commands, keys and settings."),
    ("linux", "Linux port", "docs/linux-port.md", "Platform differences and Linux development notes."),
    ("performance", "Measuring performance", "docs/performance.md", "Reproduce the benchmark and render counts."),
    ("rust-extensions", "Build a Rust extension", "docs/extension-api.md",
     "Add commands, status bar items, sidebar trees and editor tabs."),
    ("extensions", "Package extensions", "extensions/README.md", "Install, package and sign extensions and language packs."),
]:
    page("docs/" + slug, title, intro, anchors(rewrite((app / source).read_text().split("\n", 1)[1], posixpath.dirname(source))))
questions = json.loads(Path("copy/faq.json").read_text())
# The home page shows only the questions with a place in "home".
save("data/faq.json", [[item["q"], item["a"]] for item in sorted(
    (item for group in questions.values() for item in group if "home" in item), key=lambda item: item["home"])])
page("docs/faq", "Questions and answers", "Short answers about accounts, agents, setup and the phone app.",
     "\n\n".join(f"## {name}\n\n" + "\n\n".join(f"### {item['q']}\n\n{item['a']}" for item in group)
                 for name, group in questions.items()))
page("docs/themes", "Create a theme", "Customize editor, interface and terminal colors.", custom)
page("docs/shortcuts", "Keyboard shortcuts", "Default bindings for macOS, Linux and Windows and the Emacs preset.", section("Keyboard shortcuts"))
page("docs/build-from-source", "Build from source", "Compile the editor on Linux, macOS or Windows.",
     rewrite(section("Build from source")) +
     f"\n\nTo send a change, read the [contributing guide]({repo}#contributing).")
save("data/docs.json", docs)
for slug, title in [("imprint", "Imprint · Impressum"), ("privacy", "Privacy · Datenschutz")]:
    page("legal/" + slug, title, "CresoEdit website · " + title, Path("copy/" + slug + ".md").read_text())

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
