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
        for attr in ("src", "poster", "href", "data-mac", "data-linux"):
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

for path, link in links:
    url = urlsplit(urljoin(base + str(path.relative_to(root)), link))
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
release = json.loads(Path("data/release.json").read_text())
assert release["tag"].lstrip("v") in (root / "changelog/index.html").read_text()
assert all(x["url"] in (root / "download/index.html").read_text()
           for x in [release["mac"]] + [p for arch in release["linux"] for p in arch["packages"]])
assert sum(len(gzip.compress((root / p).read_bytes())) for p in ("index.html", "site.css")) <= 40960
for theme in json.loads(Path("data/themes.json").read_text()):
    slug = theme["name"].lower().replace(" ", "-")
    folder = root / "captures" / slug
    for scene in ("workspace", "agents", "creso-pilot", "pull-requests", "git-branch-switcher",
                  "language-extensions", "remote-desktop", "ssh", "linux/editor", "linux/agent-chat",
                  "linux/git", "linux/themes", "poster", "remote-mobile-chat", "remote-mobile-chats",
                  "remote-mobile-git", "remote-mobile-new-chat", "remote-mobile-pilot", "remote-mobile-themes"):
        assert (folder / f"{scene}.webp").stat().st_size > 0, (slug, scene)
    videos = [(folder / f"tour.{ext}").stat().st_size for ext in ("mp4", "webm")]
    assert min(videos) > 0 and sum(videos) <= 3000000, slug
assert "Build from source</h2>" not in (root / "linux/index.html").read_text()
assert {"linux", "mac"} <= ids[root / "download/index.html"]
assert all("/docs/" in url or url == base for url in
           json.loads((root / "search_index.en.json").read_text())["documentStore"]["docs"])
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
