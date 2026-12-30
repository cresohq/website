#!/usr/bin/env python3
"""Take the iPhone app's screenshots in every theme, in the simulator and without opening a window.

    python3 scripts/capture-ios.py <app checkout> <tag> [<theme> ...]

The tag names the released app to show, for example mobile-v1.0.1, so the site never shows a feature
that is not in the App Store. The pictures show only the app's built-in demo: the script writes the
state that the app itself saves (demo computer, open screen, chosen theme) and starts the app. They go
to static/captures/<theme>/phone-<scene>.webp. Needs a Mac with Xcode, an iOS simulator and
ImageMagick. The simulators are made for this run and deleted afterwards.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

SITE = pathlib.Path(__file__).resolve().parent.parent
APP_ID = "dev.creso.edit"
DEVICE = "com.apple.CoreSimulator.SimDeviceType.iPhone-17-Pro"
SIMULATORS = 2
FREE_GB = 5  # each simulator takes about 2 GB; stop before the disk is full
WIDTH = 804  # two thirds of the 1206 pixels of the phone
# Name of the picture: tab, open chat. Names as in DemoContent.kt and ComputerSession.kt of the app.
SCENES = {
    "chats": ("Chats", None),
    "approve": ("Chats", "upload"),
    "plan": ("Chats", "plan"),
    "git": ("Git", None),
    "pilot": ("Pilot", None),
}


def run(*args, data=None):
    done = subprocess.run([str(arg) for arg in args], input=data, capture_output=True, timeout=180)
    if done.returncode:
        raise RuntimeError(f"{' '.join(map(str, args[:4]))}: {done.stderr.decode(errors='replace')[-800:]}")
    return done.stdout


def simctl(*args):
    return run("xcrun", "simctl", *args).decode()


def host_theme(file):
    """The colors a computer sends to the phone (creso-ui/src/remote_bridge/host_theme.rs)."""
    theme = json.loads(file.read_text())["themes"][0]
    c = theme["colors"]
    accent = theme.get("active_tab_accent") or c["ring"]
    r, g, b = (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
               for v in (int(accent[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return {
        "id": file.stem, "name": theme["name"], "dark": theme["mode"] == "dark",
        "background": c["sidebar.background"], "surface": c["background"],
        "surface_elevated": c["muted.background"], "surface_hover": c["secondary.hover.background"],
        "border": c["border"], "text": c["foreground"], "text_muted": c["muted.foreground"],
        "accent": accent, "accent_text": "#000000" if .2126 * r + .7152 * g + .0722 * b > .179 else "#ffffff",
        "ok": c["success.background"], "warn": c["warning.background"], "danger": c["danger.background"],
    }


def slug(theme):
    return theme["name"].removeprefix("Creso ").lower().replace(" ", "-")


def build(app, tag):
    """Builds the released app from a copy of its tag, so the checkout stays as it is."""
    folder = app / "target" / "site-iphone" / tag
    bundle = folder / "build/Build/Products/Release-iphonesimulator/CresoEdit.app"
    if bundle.exists():
        return bundle
    source = folder / "source"
    source.mkdir(parents=True, exist_ok=True)
    run("tar", "-x", "-C", source, data=run("git", "-C", app, "archive", tag))
    local = app / "mobile/local.properties"
    if local.exists():
        (source / "mobile/local.properties").write_bytes(local.read_bytes())
    print(f"Building {tag}; the log is {folder / 'build.log'}", flush=True)
    with open(folder / "build.log", "wb") as log:
        subprocess.run(["xcodebuild", "build", "-project", source / "mobile/iosApp/CresoEdit.xcodeproj",
                        "-scheme", "CresoEdit", "-configuration", "Release", "-destination",
                        "generic/platform=iOS Simulator", "-derivedDataPath", folder / "build"],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    return bundle


def launch(phone):
    """Starts the app in a time zone where it is 9:41 now, as in the status bar."""
    now = time.gmtime()
    ahead = (9 * 60 + 41 - now.tm_hour * 60 - now.tm_min + 720) % 1440 - 720
    zone = f"GMT{'-' if ahead < 0 else '+'}{abs(ahead) // 60:02}{abs(ahead) % 60:02}"
    subprocess.run(["xcrun", "simctl", "launch", phone, APP_ID], capture_output=True, check=True,
                   env={**os.environ, "SIMCTL_CHILD_TZ": zone})


def write_state(file, theme, tab, chat):
    place = {"saved_at": int(time.time()), "workspace": "demo-shop", "tab": tab}
    if chat:
        place["chat"] = {"workspace": "demo-shop", "chat": chat}
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps({
        "computers": json.dumps([{"id": "demo", "address": "demo://creso", "host_name": "Demo Computer"}]),
        "selected_computer": "demo",
        "place.demo": json.dumps(place),
        "theme_mode": "Chosen",
        "chosen_theme": json.dumps(theme),
        "message_times": "off",  # the clock in the status bar is fixed
    }))


def picture_at_rest(phone, theme, file):
    """Waits until two pictures in a row are the same and the app shows the theme."""
    colors = [tuple(int(theme[key][i:i + 2], 16) for i in (1, 3, 5)) for key in ("background", "surface")]
    last = None
    for _ in range(25):
        time.sleep(.7)
        simctl("io", phone, "screenshot", "--type=png", "--mask=ignored", file)
        now = file.read_bytes()
        if now == last:
            # The second place is the camera, which the simulator draws in black now and then.
            pixels = [run("magick", file, "-colorspace", "sRGB", "-depth", "8", "-crop", place, "rgb:-")
                      for place in ("1x1+8+300", "1x1+603+96")]
            if all(any(max(abs(a - b) for a, b in zip(pixel, color)) <= 2 for color in colors) for pixel in pixels):
                return
        last = now
    raise RuntimeError(f"{theme['name']}: the screen never came to rest in the theme's colors")


def photograph(phone, bundle, themes):
    try:
        simctl("bootstatus", phone, "-b")
    except subprocess.TimeoutExpired:
        pass  # it sometimes waits forever for a phone that has started; the steps below tell
    simctl("status_bar", phone, "override", "--time", "9:41", "--batteryState", "discharging", "--batteryLevel", "100",
           "--dataNetwork", "wifi", "--wifiMode", "active", "--wifiBars", "3", "--cellularMode", "active",
           "--cellularBars", "4", "--operatorName", "")
    simctl("install", phone, bundle)
    data = pathlib.Path(simctl("get_app_container", phone, APP_ID, "data").strip())
    raw = data / "tmp" / "site.png"
    raw.parent.mkdir(exist_ok=True)
    for theme in themes:
        if shutil.disk_usage(SITE).free < FREE_GB * 10**9:
            raise RuntimeError(f"less than {FREE_GB} GB free; stopped before {slug(theme)}")
        simctl("ui", phone, "appearance", "dark" if theme["dark"] else "light")
        folder = SITE / "static/captures" / slug(theme)
        for scene, (tab, chat) in SCENES.items():
            subprocess.run(["xcrun", "simctl", "terminate", phone, APP_ID], capture_output=True)
            write_state(data / "Library/Application Support/NotInBackups/settings.json", theme, tab, chat)
            launch(phone)
            picture_at_rest(phone, theme, raw)
            # The simulator leaves a black dot in the corner: cover it with the pixels next to it.
            run("magick", raw, "-alpha", "off", "(", "+clone", "-crop", "12x12+20+0", "+repage", ")",
                "-geometry", "+0+0", "-composite", "-resize", f"{WIDTH}x", "-strip", "-quality", "90",
                folder / f"phone-{scene}.webp")
        print(slug(theme), flush=True)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    app, tag, wanted = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]
    themes = [host_theme(file) for file in sorted((app / "crates/creso-ui/themes").glob("*.json"))]
    unknown = set(wanted) - {slug(theme) for theme in themes}
    if unknown:
        sys.exit(f"unknown themes: {', '.join(sorted(unknown))}")
    themes = [theme for theme in themes if not wanted or slug(theme) in wanted]
    bundle = build(app, tag)
    runtimes = re.findall(r"^iOS .* - (com\.apple\.\S+)", simctl("list", "runtimes", "available"), re.M)
    if not runtimes:
        sys.exit("no iOS simulator is installed (Xcode, Settings, Components)")
    phones = []
    try:
        for number in range(min(SIMULATORS, len(themes))):
            phones.append(simctl("create", f"CresoEdit site {number + 1}", DEVICE, runtimes[-1]).strip())
        with ThreadPoolExecutor(len(phones)) as pool:
            jobs = [pool.submit(photograph, phone, bundle, themes[i::len(phones)]) for i, phone in enumerate(phones)]
            for job in jobs:
                job.result()
    finally:
        for phone in phones:
            subprocess.run(["xcrun", "simctl", "shutdown", phone], capture_output=True)
            subprocess.run(["xcrun", "simctl", "delete", phone], capture_output=True)


if __name__ == "__main__":
    main()
