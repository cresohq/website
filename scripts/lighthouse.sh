#!/usr/bin/env bash
set -euo pipefail
python3 -m http.server 8432 --bind 127.0.0.1 --directory public >/dev/null 2>&1 &
pid=$!
trap 'kill "$pid"' EXIT
sleep 1
# Performance scores on shared CI runners vary from run to run, so a page gets
# up to three attempts and needs at least 99, so a one-point dip does not fail
# the build. Accessibility, best practices and SEO must score 100 on the attempt
# that counts.
for path in / /download/ /themes/ /docs/; do
  report=".cache/lighthouse-${path//\//}.json"
  for attempt in 1 2 3; do
    npx --yes lighthouse@13.8.0 "http://127.0.0.1:8432$path" --quiet --chrome-flags="--headless --no-sandbox --disable-gpu" --output=json --output-path="$report"
    if python3 - "$report" "$attempt" <<'PY'
import json, sys
categories = json.load(open(sys.argv[1]))["categories"]
scores = {k: categories[k]["score"] for k in ("performance", "accessibility", "best-practices", "seo")}
print(sys.argv[1], f"attempt {sys.argv[2]}", scores)
sys.exit(0 if scores.pop("performance") >= 0.99 and min(scores.values()) == 1 else 1)
PY
    then
      continue 2
    fi
  done
  echo "Lighthouse budget failed for $path after 3 attempts" >&2
  exit 1
done
