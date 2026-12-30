#!/bin/bash
# Takes the pictures of cresocli in a sway of its own, without a visible window and with a throwaway profile.
# Needs sway, foot, wtype, grim, bwrap and JetBrainsMono Nerd Font. Before you run it, copy this file and
# capture-cli-agent.py (as agent.py) to ~/creso-cli-shots and unpack a released cresocli into dl/ there.
# The PNGs land in out/; scale them to 1760 pixels and save them as WebP in assets/cli/.
R=~/creso-cli-shots; cd $R
rm -rf home run work agents out; mkdir -p home/.config/cresoedit run work/coffee-shop/src/upload agents out; chmod 700 run
cd work/coffee-shop
printf 'export async function upload() {}\n' > src/upload/upload.ts; printf 'test("upload", async () => {});\n' > src/upload/upload.test.ts; printf '# coffee-shop\n' > README.md
git init -q -b main .; git add -A; git -c user.name=Demo -c user.email=demo@example.com commit -qm "Add upload"
cd $R
printf 'auto_update_agent_clis = false\nauto_check_updates = false\nonboarding_completed = true\n' > home/.config/cresoedit/config.toml
python3 -I - $R <<'P'
import json, os, sys
R = sys.argv[1]; ps = "claude codex cursor opencode copilot".split()
for p in ps:
    f = f"{R}/agents/{p}"; open(f, "w").write(f'#!/bin/sh\nexec /usr/bin/python3 -I {R}/agent.py {p} "$@"\n'); os.chmod(f, 0o755)
json.dump({"schema_version": 1, "custom_binaries": {p: f"{R}/agents/{p}" for p in ps},
 "profiles": [{"id": p + "-default", "provider": p, "label": "Default", "account_hint": None, "config_dir": None, "is_default": True} for p in ps],
 "active_profiles": {p: p + "-default" for p in ps}}, open(R + "/home/.config/cresoedit/agents.json", "w"))
P
cat > sway.conf <<'C'
output HEADLESS-1 resolution 2200x1500 scale 2 bg #171311 solid_color
default_border none
default_floating_border none
seat seat0 hide_cursor 1
C
cat > foot.ini <<'C'
font=JetBrainsMono Nerd Font:size=11
pad=18x14
[cursor]
blink=no
[colors-dark]
background=171311
foreground=ece2d6
C
unset DISPLAY WAYLAND_DISPLAY HYPRLAND_INSTANCE_SIGNATURE SWAYSOCK
export XDG_RUNTIME_DIR=$R/run
WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 sway -c sway.conf >sway.log 2>&1 & SWAY=$!
for _ in $(seq 40); do D=$(ls run | grep -E '^wayland-[0-9]+$'); [ -n "$D" ] && break; sleep .1; done
export WAYLAND_DISPLAY=$D
CLI="$R/dl/cresocli/cresocli"
foot -c foot.ini bwrap --dev-bind / / --tmpfs /home --bind $R $R --bind $R/work /home/demo --chdir /home/demo/coffee-shop env -i HOME=$R/home USER=demo LANG=en_US.UTF-8 PATH=/usr/bin:/bin SHELL=/bin/bash TERM=foot COLORTERM=truecolor XDG_RUNTIME_DIR=$R/run $CLI --provider claude >foot.log 2>&1 & FOOT=$!
key() { wtype -s 80 -k "$1"; sleep .3; }
sleep 3; grim out/start.png
wtype -s 200 -d 8 "The upload test fails every few runs on CI. Can you find out why?"; key Return
sleep 3; grim out/approve.png
wtype -s 200 -d 20 "1"; sleep .6; key Return; sleep 2; grim out/done.png
wtype -s 200 -d 20 "/provider"; sleep .5; grim out/typed.png; key Return; sleep .8; grim out/provider.png
key Escape; sleep .3; wtype -s 200 -d 20 "/"; sleep .8; grim out/commands.png
kill $FOOT; sleep .5
# Only programs with the throwaway home belong to this run.
for p in $(pgrep -u $USER); do grep -qz "^HOME=$R/home$" /proc/$p/environ 2>/dev/null && kill $p; done
kill $SWAY; wait 2>/dev/null; ls -la out; tail -3 foot.log
