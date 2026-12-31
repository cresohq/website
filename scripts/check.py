"""Verify the generated site and derive Cloudflare's CSP from the final HTML."""
import base64
import gzip
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

root = Path("public")
base = "https://edit.creso.dev/"
scripts = set()
errors = []
links = []
ids = {}


class Check(HTMLParser):
    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if "id" in info:
            if info["id"] in ids[path]:
                errors.append(f"{path}: duplicate id {info['id']}")
            ids[path].add(info["id"])
        for attr in ("src", "poster", "href", "data-mac", "data-linux", "data-windows"):
            if attr in info:
                links.append((path, info[attr]))
        if info.get("property") == "og:image":
            links.append((path, info["content"]))
        if "srcset" in info:
            for variant in info["srcset"].split(","):
                links.append((path, variant.strip().split()[0]))
        if tag == "img" and "alt" not in info:
            errors.append(f"{path}: missing alt text")


for path in root.rglob("*.html"):
    html = path.read_text()
    ids[path] = set()
    Check().feed(html)
    if html.count("<h1") != 1:
        errors.append(f"{path}: expected one h1")
    size = 0
    for attrs, code in re.findall(r"<script([^>]*)>(.*?)</script>", html, re.S):
        if "ld+json" in attrs:
            json.loads(code)
        else:
            size += len(code.encode())
            digest = hashlib.sha256(code.encode()).digest()
            scripts.add("'sha256-" + base64.b64encode(digest).decode() + "'")
    if size > 5120:
        errors.append(f"{path}: inline JS exceeds 5 KiB")

release = json.loads(Path("data/release.json").read_text())
packages = [release["mac"]] + [p for arch in release["linux"] for p in arch["packages"]]
packages.extend((release["windows"] or {}).values())
editor_routes = {p["url"] for p in packages}
packages.extend(release["cli"])
prefix = f"https://github.com/cresohq/cresoedit/releases/download/{release['tag']}/"
rules = (root / "_redirects").read_text().splitlines()
assert sorted(rules) == sorted(f"{p['url']} {prefix}{p['name']} 302" for p in packages)
routes = {p["url"] for p in packages}
assert len(routes) == len(packages)
for path, link in links:
    url = urlsplit(urljoin(base + str(path.relative_to(root)), link))
    if link in routes:
        continue
    if url.hostname != urlsplit(base).hostname:
        continue
    target = root / url.path.lstrip("/")
    if target.is_dir():
        target = target / "index.html"
    if not target.is_file() or (url.fragment and url.fragment not in ids.get(target, set())):
        errors.append(f"{path}: broken link {link}")

for path in ["sitemap.xml", "blog/atom.xml", "changelog/atom.xml"]:
    doc = ElementTree.parse(root / path)
    if path.endswith("atom.xml"):
        authors = doc.findall(".//{*}author/{*}name")
        assert authors and all((a.text or "").strip() not in ("", "Unknown") for a in authors), path
featured = tuple(map(int, release["tag"].lstrip("v").split("."))) > (3, 6, 0)
assert ("delegation" in ids[root / "index.html"]) == featured
assert (root / "media/delegation").exists() == featured
if featured:
    for layout in ("wide", "portrait"):
        assert 0 < (root / f"media/delegation/{layout}.mp4").stat().st_size < 7_000_000
assert ("film" in ids[root / "index.html"]) == bool(release["windows"])
if release["windows"]:
    # Cloudflare Pages refuses files over 25 MiB.
    for layout in ("wide", "portrait"):
        assert 0 < (root / f"media/film/{layout}.mp4").stat().st_size < 25_000_000
assert release["tag"].lstrip("v") in (root / "changelog/index.html").read_text()
assert editor_routes <= {link for path, link in links if path == root / "download/index.html"}
assert routes - editor_routes <= {link for path, link in links if path == root / "cli/index.html"}
assert sum(len(gzip.compress((root / p).read_bytes())) for p in ("index.html", "site.css")) <= 40960
# Theme switching rewrites /captures/espresso/… to the active theme. Every WebP
# under espresso must therefore exist (non-empty) in every other theme folder,
# including scenes linked only from blog posts or copy/features.json.
espresso_shots = {
    path.relative_to(root / "captures" / "espresso").as_posix()
    for path in (root / "captures" / "espresso").rglob("*.webp")
}
assert espresso_shots, "espresso captures missing"
feature_shots = {
    f"{row[-1]}.webp" for row in json.loads(Path("copy/features.json").read_text()) if len(row) > 4
}
assert feature_shots <= espresso_shots, sorted(feature_shots - espresso_shots)
for theme in json.loads(Path("data/themes.json").read_text()):
    slug = theme["name"].lower().replace(" ", "-")
    folder = root / "captures" / slug
    shots = {path.relative_to(folder).as_posix() for path in folder.rglob("*.webp")}
    missing = espresso_shots - shots
    assert not missing, (slug, sorted(missing))
    assert all((folder / shot).stat().st_size > 0 for shot in espresso_shots), slug
assert "Build from source</h2>" not in (root / "linux/index.html").read_text()
assert "cargo run" in (root / "docs/build-from-source/index.html").read_text()
assert {"linux", "mac", "windows"} <= ids[root / "download/index.html"]
assert all("/docs/" in url or url == base for url in
           json.loads((root / "search_index.en.json").read_text())["documentStore"]["docs"])
# Every page of the documentation is listed once, and no page sends readers to GitHub for a guide.
guides = [p["path"] for group in json.loads(Path("data/docs.json").read_text()) for p in group["pages"]]
assert len(guides) == len(set(guides))
assert set(guides) == {f"/docs/{p.name}/" for p in (root / "docs").iterdir() if p.is_dir()}
assert set(guides) <= {link for path, link in links if path == root / "docs/index.html"}
errors.extend(f"{path}: {link} has a page on this site" for path, link in links
              if re.match(r"https://github\.com/cresohq/cresoedit/(blob|tree)/main/docs/user/", link))
# Coding agents follow these texts word for word.
release = json.loads(Path("data/release.json").read_text())
install = (root / "install.md").read_text()
assert release["tag"].removeprefix("v") in install and not re.search(r"\{\w+\}", install)
assert all(pkg["name"] in install for arch in release["linux"] for pkg in arch["packages"])
assert (root / "extension-skill.md").read_text().startswith("---\nname: ")
assert all(f"https://edit.creso.dev{path}" in (root / "llms.txt").read_text() for path in guides)
# The search index loads on the first use of the field.
assert len(gzip.compress((root / "search_index.en.json").read_bytes())) <= 400_000
if errors:
    raise SystemExit("\n".join(errors))
(root / "_headers").write_text(f"""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; script-src 'self' {' '.join(sorted(scripts))}; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'
/processed_images/*
  Cache-Control: public, max-age=31536000, immutable
/media/*
  Cache-Control: public, max-age=86400
""")
print(f"Verified {len(ids)} pages, {len(links)} references, feeds, downloads and size budgets.")
