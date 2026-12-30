#!/usr/bin/env python3
"""Takes the desktop pictures of the website in every theme (Linux).

    python3 -I capture-desktop.py --app SQUASHFS_ROOT --tools FOLDER --packs FOLDER --project FOLDER
                                  --out FOLDER [--scene NAME] [--theme NAME]

--app    the AppImage of the release, unpacked with --appimage-extract
--tools  `scripts/` of the app repository at the same version: its private headless Sway is used here
--packs  languages/*.zip and creso.tables.zip
--project the sample shop (package.json, src/, test/, data/)
--out    gets <theme>/<scene>.png and <theme>/done; import-captures.sh takes it from there

Every scene opens in its own headless Sway and a sandbox with the home folder /home/demo, so nothing
appears on the desktop, and neither the profile of an installed CresoEdit nor its chat manager is
touched. Everything ends with the sandbox. Agents and `gh` are capture-desktop-stub.py.
"""
import argparse, hashlib, importlib.util, json, os, shlex, shutil, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1440, 810
HOME = Path("/home/demo")
STORE, HARBOR, INGEST = HOME / "storefront", HOME / "harbor", HOME / "ingest"
THEMES = ("abyssal arctic carbon-hc daylight dusk-rose e-ink forest graphite linen matcha-light mist neon-noir "
          "obsidian one-dark paper sage sakura-night sand espresso").split()
PROVIDERS = "antigravity codex cursor claude opencode pi copilot qwen grok".split()
TOOLS = ("git sh bash env cat uname true ls sed grep head tail find sort mkdir rm mv cp ln chmod stat readlink dirname "
         "basename mktemp tr cut wc id date test printf python3 ssh ssh-keygen sshd node sleep touch base64 od awk "
         "cksum sha256sum tty dircolors tput dd tee xargs hostname realpath").split()
CONFIG = """schema_version = 1
onboarding_completed = true
auto_check_updates = false
auto_update_agent_clis = false
auto_check_extension_updates = false
suggest_language_packs = false
agent_chat_tips = false
agent_message_times = false
keep_awake = "off"
editor_font_family = "JetBrainsMono Nerd Font"
theme_id = "creso-{theme}"
ui_scale = {scale}
sidebar_width = 230.0
agent_dock_width = 340.0
show_tab_close_button = false
remote_helper_declined = ["devbox"]
git = {{ inline_blame = false }}
status_bar = {{ git_branch = true, settings = true, status_message = false, file_path = false, git_identity = false }}
"""


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# --- sample data -----------------------------------------------------------------------------

def git(folder, *args, days=0):
    date = (datetime.now(timezone.utc) - timedelta(days=days, hours=2)).strftime("%Y-%m-%dT%H:%M:%S+0000")
    who = {f"GIT_{role}_{key}": value for role in ("AUTHOR", "COMMITTER")
           for key, value in (("NAME", "Demo"), ("EMAIL", "demo@example.com"), ("DATE", date))}
    subprocess.run(["git", "-C", str(folder), *args], check=True, capture_output=True,
                   env={"PATH": os.environ["PATH"], "HOME": str(folder), "GIT_CONFIG_NOSYSTEM": "1", **who})


def repository(folder, name):
    git(folder, "init", "-q", "-b", "main")
    for key, value in (("user.name", "Demo"), ("user.email", "demo@example.com"), ("gc.auto", "0")):
        git(folder, "config", key, value)
    git(folder, "remote", "add", "origin", f"https://github.com/example/{name}.git")


def commit(folder, text, days, *names):
    git(folder, "add", *(names or ["-A"]))
    git(folder, "commit", "-q", "--allow-empty", "-m", text, days=days)


def track(folder, branch="main", at="HEAD"):
    git(folder, "update-ref", f"refs/remotes/origin/{branch}", at)
    git(folder, "config", f"branch.{branch}.remote", "origin")
    git(folder, "config", f"branch.{branch}.merge", f"refs/heads/{branch}")


def write_storefront(stage, home):
    folder = home / "storefront"
    shutil.copytree(stage.project, folder)
    repository(folder, "storefront")
    commit(folder, "Load the products from a CSV file", 12, "package.json", "README.md", "data", "src/products.ts")
    commit(folder, "Add product search", 6)
    for days, branch, text in ((4, "fix/empty-query", "Clear the results of an empty query"),
                               (3, "feature/price-filter", "Filter products by price"),
                               (1, "feature/stock-badge", "Show when a product is sold out")):
        git(folder, "checkout", "-q", "-b", branch, "main")
        commit(folder, text, days)
    git(folder, "checkout", "-q", "main")
    track(folder)
    git(folder, "checkout", "-q", "--detach")
    commit(folder, "Describe the CSV columns", 2)
    csv = subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    git(folder, "checkout", "-q", "main")
    # What a fetch from "GitHub" finds: main and one branch that is only there.
    subprocess.run(["git", "clone", "-q", "--bare", "--single-branch", str(folder), str(home / ".origin/storefront.git")], check=True)
    git(folder, "push", "-q", str(home / ".origin/storefront.git"), f"{csv}:refs/heads/docs/csv-columns")
    git(folder, "update-ref", "refs/remotes/origin/docs/csv-columns", csv)


def write_harbor(stage, home):
    views, folder = stage.views, home / "harbor"
    files = {name: text for name, text in views.FILES.items() if "notes" not in name and ".cresoedit" not in name}
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    repository(folder, "harbor")
    git(folder, "reset", "-q")
    for days, text, names in ((9, "Plan the first berths", ("Cargo.toml", "README.md", ".gitignore", "logo.svg")),
                              (7, "List the berths of the harbor", ("berths.csv",)),
                              (5, "Add the time between two tides", ("src/tides.rs",)),
                              (2, "Dock ships at the first free berth", ("src/main.rs",))):
        commit(folder, text, days, *names)
    track(folder)


DOCK_OLD = '''            if berth.is_none() && ship.length < 120.0 {
                if ship.cargo.is_empty() {
                    return Err(format!("{} carries nothing", ship.name));
                }
                *berth = Some(ship);
                return Ok(*number);
            }
'''
DOCK_NEW = '''            if ship.cargo.is_empty() {
                return Err(format!("{} carries nothing", ship.name));
            }
            if berth.is_none() && ship.length < MAX_LENGTH {
                *berth = Some(ship);
                return Ok(*number);
            }
'''


def write_harbor_changes(stage, home):
    write_harbor(stage, home)
    folder = home / "harbor"
    main = folder / "src/main.rs"
    text = main.read_text()
    changed = text.replace(DOCK_OLD, DOCK_NEW).replace(
        "/// All berths, sorted by number.", "/// Longer ships wait at anchor.\nconst MAX_LENGTH: f32 = 120.0;\n\n/// All berths, sorted by number.")
    assert changed.count("MAX_LENGTH") == 2
    main.write_text(changed.replace("        // TODO: let the ship wait at anchor\n", ""))
    (folder / "README.md").write_text((folder / "README.md").read_text().replace("Long ships wait.", "Ships over 120 m wait at anchor."))
    (folder / "Cargo.toml").write_text((folder / "Cargo.toml").read_text().replace("0.1.0", "0.2.0"))
    git(folder, "add", "Cargo.toml")
    (folder / "src/anchor.rs").write_text("pub struct Anchor;\n")


INGEST_FILES = {
    "README.md": "# Ingest\n\nCollects sensor readings and stores hourly rollups.\n",
    "pyproject.toml": '[project]\nname = "ingest"\nversion = "1.4.0"\nrequires-python = ">=3.12"\n',
    "ingest/__init__.py": "",
    "ingest/api.py": "from .rollup import rollup\n",
    "ingest/config.py": 'DATABASE = "readings.db"\n',
    "ingest/models.py": '''from dataclasses import dataclass
from datetime import datetime


@dataclass
class Reading:
    sensor_id: str
    taken_at: datetime
    value: float | None


@dataclass
class Rollup:
    sensor_id: str
    hour: datetime
    mean: float
    samples: int
''',
    "ingest/rollup.py": '''from collections import defaultdict
from datetime import datetime, timezone
from statistics import fmean

from .models import Reading, Rollup


def hour_of(ts: datetime) -> datetime:
    """Truncate a timestamp to its hour."""
    ts = ts.astimezone(timezone.utc)
    return ts.replace(minute=0, second=0, microsecond=0)


def rollup(readings: list[Reading]) -> list[Rollup]:
    """Group readings by sensor and hour and summarize each group."""
    groups: dict[tuple[str, datetime], list[float]] = defaultdict(list)
    for reading in readings:
        if reading.value is None:
            continue
        groups[(reading.sensor_id, hour_of(reading.taken_at))].append(reading.value)
    return [
        Rollup(sensor, hour, fmean(values), len(values))
        for (sensor, hour), values in sorted(groups.items())
    ]
''',
    "tests/__init__.py": "",
    "tests/test_rollup.py": '''import unittest
from datetime import datetime, timezone

from ingest.models import Reading
from ingest.rollup import hour_of, rollup

AT = datetime(2026, 12, 1, 9, 42, tzinfo=timezone.utc)


class RollupTest(unittest.TestCase):
    def test_hour(self):
        self.assertEqual(hour_of(AT).minute, 0)

    def test_groups_by_hour(self):
        found = rollup([Reading("a", AT, 1.0), Reading("a", AT, 3.0)])
        self.assertEqual([(r.mean, r.samples) for r in found], [(2.0, 2)])

    def test_skips_gaps(self):
        self.assertEqual(rollup([Reading("a", AT, None)]), [])
''',
}


def write_ingest(stage, home):
    folder = home / "ingest"
    for name, text in INGEST_FILES.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    repository(folder, "ingest")
    commit(folder, "Hourly rollups", 2)
    track(folder)
    path = folder / "ingest/rollup.py"
    path.write_text(path.read_text().replace("to its hour.", "to the start of its hour in UTC."))
    # `ssh devbox` talks to an sshd that ssh itself starts: no network, no open port.
    ssh = home / ".ssh"
    ssh.mkdir(mode=0o700)
    for name in ("host", "id_ed25519"):
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "demo", "-f", str(ssh / name)], check=True)
    shutil.copy(ssh / "id_ed25519.pub", ssh / "authorized_keys")
    (ssh / "known_hosts").write_text("devbox " + (ssh / "host.pub").read_text())
    (ssh / "sshd_config").write_text(f"HostKey {HOME}/.ssh/host\nAuthorizedKeysFile {HOME}/.ssh/authorized_keys\nStrictModes no\n"
                                     "UsePAM no\nPidFile none\nPrintMotd no\nPrintLastLog no\nSubsystem sftp internal-sftp\n")
    (ssh / "config").write_text(f"Host devbox\n  User demo\n  ProxyCommand /usr/bin/sshd -i -f {HOME}/.ssh/sshd_config\n")
    for path in ssh.iterdir():
        path.chmod(0o600)


def pull(number, title, branch, days, review, checks="SUCCESS", **more):
    day = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT09:00:00Z")
    return {"number": number, "title": title, "author": {"login": "demo"}, "headRefName": branch, "baseRefName": "main",
            "isDraft": False, "reviewDecision": review, "url": f"https://github.com/example/storefront/pull/{number}",
            "statusCheckRollup": [{"__typename": "CheckRun", "name": "test", "status": "COMPLETED", "conclusion": checks, "detailsUrl": ""}],
            "updatedAt": day, "state": "OPEN", "isCrossRepository": False, **more}


def issue(number, title, label="agent:ready", body="", state="OPEN"):
    return {"number": number, "title": title, "body": body, "labels": [{"name": label}], "state": state,
            "createdAt": f"2026-12-{number:02}T10:00:00Z", "url": f"https://github.com/example/storefront/issues/{number}"}


GITHUB = {
    "issues": [issue(18, "Filter products by price"), issue(19, "Remember the last search"),
               issue(21, "Show the price filter on small screens", body="Depends on #18"),
               issue(22, "Sort products by stock")],
    "answers": {
        "pr list": json.dumps([
            pull(27, "Show when a product is sold out", "feature/stock-badge", 1, "APPROVED"),
            pull(26, "Filter products by price", "feature/price-filter", 1, "REVIEW_REQUIRED"),
            pull(25, "Clear the results of an empty query", "fix/empty-query", 2, "APPROVED"),
            pull(24, "Load products in the background", "feature/background-load", 3, "CHANGES_REQUESTED", "FAILURE"),
            pull(23, "Describe the CSV columns", "docs/csv-columns", 4, "", isDraft=True),
            pull(20, "Keep the order of equal matches", "fix/stable-order", 6, "REVIEW_REQUIRED")]),
        "run list": "[]", "workflow list": "[]",
        "repo view": json.dumps({"nameWithOwner": "example/storefront", "defaultBranchRef": {"name": "main"}}),
    },
}


def write_pilot(stage, home):
    write_storefront(stage, home)
    name = f"{STORE.name}-{hashlib.sha256(str(STORE).encode()).hexdigest()[:12]}"
    folder = home / ".state/cresoedit/pilot" / name
    folder.mkdir(parents=True)
    now = int(time.time())
    providers = [{"provider": "claude", "priority": 0}, {"provider": "codex", "priority": 1}]
    (folder / "settings.json").write_text(json.dumps({"providers": providers, "full_auto_confirmed": True, "notifications": False}))
    (folder / "results.json").write_text(json.dumps([
        {"issue": number, "title": title, "kind": "pr_open", "url": f"https://github.com/example/storefront/pull/{pr}",
         "detail": f"PR #{pr}", "provider": provider, "finished_at": now - ago}
        for number, title, pr, provider, ago in ((15, "Keep the order of equal matches", 20, "codex", 4200),
                                                 (17, "Show when a product is sold out", 27, "claude", 1500))]))
    (folder / "manual-tests.md").write_text("## [ ] #17 Show when a product is sold out\n\n"
                                            "- Open a sold-out product on a phone and check that the badge fits.\n")


# --- the sandbox -----------------------------------------------------------------------------

BASHRC = r"""PS1='\[\e[1;36m\]\W\[\e[0m\] \[\e[35m\]$(git branch --show-current 2>/dev/null)\[\e[0m\] ❯ '
unset PROMPT_COMMAND
export PYTHONDONTWRITEBYTECODE=1
"""


def make_stage(args):
    tool = load(args.tools, "reference-screenshots")
    tool.desk.WIDTH, tool.desk.HEIGHT = WIDTH, HEIGHT
    tool.desk.SWAY_CONFIG = tool.desk.SWAY_CONFIG.replace("1920x1080", f"{WIDTH}x{HEIGHT}")

    class Stage(tool.Stage):
        def open_scene(self, scene, theme):
            self.views, self.project = tool.views, args.project
            base = self.root / "app"
            home = base / "demo"
            for name in (".config/cresoedit/languages", ".data/cresoedit/addons", ".state/cresoedit", ".cache", "tmp", ".bin", ".origin"):
                (home / name).mkdir(parents=True)
            (home / "rt").mkdir(mode=0o700)
            for pack in (args.packs / "languages").glob("*.zip"):
                shutil.copy(pack, home / ".config/cresoedit/languages")
            shutil.copy(args.packs / "creso.tables.zip", home / ".data/cresoedit/addons")
            own = {line.split(" = ")[0] for line in scene.config.splitlines()}
            lines = CONFIG.format(theme=theme, scale=scene.scale).splitlines()
            (home / ".config/cresoedit/config.toml").write_text(
                "\n".join(line for line in lines if line.split(" = ")[0] not in own) + "\n" + scene.config)
            shutil.copy(HERE / "capture-desktop-stub.py", home / ".bin/stub.py")
            for name in (*PROVIDERS, "gh"):
                words = "gh" if name == "gh" else f"agent {name}"
                (home / ".bin" / name).write_text(f'#!/usr/bin/sh\nexec /usr/bin/python3 -I {HOME}/.bin/stub.py {words} "$@"\n')
                (home / ".bin" / name).chmod(0o755)
            (home / ".gh.json").write_text(json.dumps(GITHUB))
            (home / ".config/cresoedit/agents.json").write_text(json.dumps({
                "schema_version": 1, "custom_binaries": {name: f"{HOME}/.bin/{name}" for name in PROVIDERS},
                "profiles": [{"id": f"{name}-default", "provider": name, "label": "Default", "account_hint": None,
                              "config_dir": None, "is_default": True} for name in PROVIDERS],
                "active_profiles": {name: f"{name}-default" for name in PROVIDERS}}))
            for name in (".bashrc", ".bash_profile"):
                (home / name).write_text(BASHRC)
            (home / ".gitconfig").write_text(f'[user]\n\tname = Demo\n\temail = demo@example.com\n[core]\n\tpager = cat\n[safe]\n\tdirectory = *\n'
                                             f'[url "{HOME}/.origin/"]\n\tinsteadOf = https://github.com/example/\n')
            scene.prepare(self, home)
            ids = f"{os.getuid()}:{os.getgid()}"
            (base / "passwd").write_text(f"root:x:0:0::/root:/usr/bin/sh\ndemo:x:{ids}:Demo:{HOME}:/usr/bin/bash\n")
            (base / "group").write_text(f"root:x:0:\ndemo:x:{os.getgid()}:\n")
            self.home = home
            while self.events.message(time.monotonic() + 0.01):
                pass
            started = time.monotonic()
            process, marker = self.spawn(self.sandbox(scene, base, home), self.env, "app/app.log", base)
            return tool.desk.App(process, marker, base, started)

        def sandbox(self, scene, base, home):
            command = ["bwrap", "--dev-bind", "/", "/", "--tmpfs", "/tmp", "--tmpfs", "/home", "--tmpfs", "/run/user", "--tmpfs", "/usr/bin"]
            for name in TOOLS:
                found = shutil.which(name, path="/usr/bin")
                if found:
                    command += ["--ro-bind", os.path.realpath(found), f"/usr/bin/{name}"]
            command += ["--bind", str(home), str(HOME), "--ro-bind", str(args.app), "/tmp/app",
                        "--ro-bind", str(self.root / "rt" / self.env["WAYLAND_DISPLAY"]), "/tmp/wayland",
                        "--ro-bind", str(base / "passwd"), "/etc/passwd", "--ro-bind", str(base / "group"), "/etc/group",
                        "--tmpfs", "/etc/ssh", "--unshare-uts", "--hostname", "devbox", "--unshare-pid", "--proc", "/proc", "--die-with-parent",
                        "--chdir", str(HOME), "--clearenv"]
            if not scene.network:
                command.append("--unshare-net")
            for name, value in {
                "HOME": HOME, "USER": "demo", "LOGNAME": "demo", "LANG": "C.UTF-8", "SHELL": "/usr/bin/bash", "TERM": "xterm-256color",
                "PATH": f"{HOME}/.bin:/usr/bin", "GH_BIN": f"{HOME}/.bin/gh", "TMPDIR": f"{HOME}/tmp", "APPDIR": "/tmp/app",
                "XDG_RUNTIME_DIR": f"{HOME}/rt", "WAYLAND_DISPLAY": "/tmp/wayland", "XDG_CONFIG_HOME": f"{HOME}/.config",
                "XDG_DATA_HOME": f"{HOME}/.data", "XDG_STATE_HOME": f"{HOME}/.state", "XDG_CACHE_HOME": f"{HOME}/.cache",
                self.proc.MARKER: self.env.get(self.proc.MARKER, "inside"),
            }.items():
                command += ["--setenv", name, str(value)]
            return [*command, "/tmp/app/AppRun", *map(str, scene.open)]

        def set_theme(self, theme):
            path = self.home / ".config/cresoedit/config.toml"
            lines = [f'theme_id = "creso-{theme}"' if line.startswith("theme_id") else line for line in path.read_text().splitlines()]
            new = path.with_suffix(".new")
            new.write_text("\n".join(lines) + "\n")
            new.replace(path)

    return Stage(), tool


# --- scenes ----------------------------------------------------------------------------------

class Scene:
    def __init__(self, name, steps, open=(STORE, STORE / "src/search.ts"), prepare=write_storefront, config="", scale=1.15, network=False):
        self.name, self.steps, self.open, self.prepare = name, steps, open, prepare
        self.config, self.scale, self.network = config, scale, network


def scenes(v):
    P, K, W, C = v.pause, v.press, v.write, v.click
    SIDE, DOCK = "sidebar_visible = true\n", "agent_dock_visible = true\n"
    def run(name):
        return [K("ctrl+p"), P(400), W(f">{name}"), P(300), K("Return"), P(400)]
    def chat(x, y, text, wait=3500, composer=(860, 700)):
        """Starts a chat with the + button at x, y and sends it a message."""
        return [C(x, y), P(1500), C(*composer), P(300), W(text), K("Return"), P(wait)]
    rank = "How are the search results ranked?"
    test = "Add a test that clears the query and expects an empty list. Only edit the test file."
    fix = "Clear the results when the search field is empty. Edit only the search implementation."
    chats = [*chat(361, 19, rank), *chat(212, 19, test), *chat(312, 19, fix, 4500)]
    dock = (195, 700)
    return {scene.name: scene for scene in (
        Scene("workspace", chat(183, 57, "Clear the results when the search field is empty.", 4500, dock), config=SIDE + DOCK + "font_size = 13.0\n"),
        Scene("agents", [K("ctrl+i"), P(800), *chats, C(860, 617), P(500), C(860, 232), P(500)]),
        Scene("creso-pilot", [K("ctrl+alt+p"), P(2000), C(1014, 68), P(12000)], prepare=write_pilot),
        Scene("pull-requests", [K("ctrl+i"), P(800), *chats, C(83, 112), P(2000)]),
        Scene("git-branch-switcher", [K("ctrl+shift+b")], config=SIDE),
        Scene("language-extensions", [C(1411, 22), P(2500), C(1300, 100), P(300), W("Rust"), P(800)], open=(HARBOR, HARBOR / "src/main.rs"), prepare=write_harbor, config=SIDE, network=True),
        Scene("tables", [K("ctrl+backslash"), P(800), C(820, 176), P(300)], open=(STORE, STORE / "data/products.csv", STORE / "src/search.ts")),
        Scene("remote-desktop", [K("ctrl+comma"), P(500), v.Mouse(290, 600), v.Wheel(10), P(400), C(290, 640), P(600), C(1222, 188), P(3000)]),
        Scene("ssh", [*run("Remote: Connect"), W("devbox:/home/demo/ingest"), K("Return"), P(4000),
                      K("ctrl+p"), P(1000), W("rollup.py"), P(800), K("Return"), P(1500), K("ctrl+j"), P(2500),
                      W("git status --short"), K("Return"), P(800), W("python3 -m unittest"), K("Return"), P(1500)], open=(), prepare=write_ingest, config=SIDE),
        Scene("linux/editor", [K("ctrl+j"), P(1500), W("git log --oneline"), K("Return"), P(500), W("git diff --stat HEAD~2"), K("Return"), P(500)], open=(HARBOR, HARBOR / "src/main.rs"), prepare=write_harbor, config=SIDE),
        Scene("linux/agent-chat", chat(87, 57, "Why does a long ship never get a berth?", 4000, dock), open=(HARBOR, HARBOR / "src/main.rs"), prepare=write_harbor, config=DOCK + SIDE),
        Scene("linux/git", [K("ctrl+shift+g"), P(800), C(1255, 282), P(800)], open=(HARBOR, HARBOR / "src/main.rs"), prepare=write_harbor_changes, config="sidebar_width = 276.0\n"),
        Scene("linux/themes", [K("ctrl+comma"), P(500), C(290, 190), P(600)]),
    )}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    for name in ("app", "tools", "packs", "out", "project"):
        parser.add_argument(f"--{name}", type=lambda text: Path(text).expanduser().resolve(), required=True)
    parser.add_argument("--scene", action="append")
    parser.add_argument("--theme", action="append", choices=THEMES)
    args = parser.parse_args()
    stage, tool = make_stage(args)
    known = scenes(tool.views)
    themes = args.theme or THEMES
    failed = []
    for name in args.scene or known:
        scene = known[name]
        with stage:
            app = None
            try:
                app = stage.open_scene(scene, themes[0])
                stage.wait_for_window(app)
                stage.calm_picture(app, 1.0)
                stage.act([*scene.steps, tool.views.Mouse(WIDTH - 1, HEIGHT - 1)])
                before = None
                for theme in themes:
                    stage.set_theme(theme)
                    if before is not None:
                        time.sleep(0.8)
                    picture = stage.calm_picture(app, 1.2)
                    if picture == before:
                        raise RuntimeError(f"{theme} looks like the theme before it")
                    before = picture
                    path = args.out / theme / f"{name}.png"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    subprocess.run(["magick", "ppm:-", str(path)], input=picture, check=True)
                    (args.out / theme / "done").touch()
                print(name, flush=True)
            except Exception as error:
                failed.append(name)
                print(f"! {name}: {error}", flush=True)
                print(app.log_tail() if app else "", flush=True)
            finally:
                if app:
                    stage.stop_app(app)
    return int(bool(failed))


sys.exit(main())
