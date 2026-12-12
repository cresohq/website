#!/usr/bin/env bash
set -euo pipefail
python3 -m http.server 8432 --bind 127.0.0.1 --directory public >/dev/null 2>&1 &
pid=$!
trap 'kill "$pid"' EXIT
sleep 1
for path in / /download/ /themes/; do
  report=".cache/lighthouse-${path//\//}.json"
  npx --yes lighthouse@13.8.0 "http://127.0.0.1:8432$path" --quiet --chrome-flags="--headless --no-sandbox --disable-gpu" --output=json --output-path="$report"
  python3 - "$report" <<'PY'
import json, sys
categories = json.load(open(sys.argv[1]))["categories"]
scores = {k: categories[k]["score"] for k in ("performance", "accessibility", "best-practices", "seo")}
print(sys.argv[1], scores)
assert min(scores.values()) == 1
PY
done
