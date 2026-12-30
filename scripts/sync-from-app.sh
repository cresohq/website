#!/usr/bin/env bash
set -euo pipefail
app=${1:-../cresoedit}
test -f scripts/sync.py && test -f config.toml || exit 1
im=$(command -v magick || command -v convert)
mkdir -p .cache data static/media/linux
for item in repo latest history; do
  case $item in
    repo) path="" ;;
    latest) path=/releases/latest ;;
    history) path='/releases?per_page=100' ;;
  esac
  if gh api "repos/cresohq/cresoedit$path" >".cache/$item.tmp"; then
    mv ".cache/$item.tmp" ".cache/$item.json"
  else
    test -s ".cache/$item.json"
    echo "Using cached $item" >&2
  fi
done
cp "$app"/docs/media/*.webp static/media/
for png in "$app"/docs/media/linux/*.png; do
  "$im" "$png" -resize '1800x>' -quality 88 "static/media/linux/$(basename "$png" .png).webp"
done
"$im" assets/impasto.png -resize 96 static/media/impasto.png
"$im" assets/impasto.png -resize 180 static/media/impasto-apple.png
cp assets/app-store-qr.svg static/media/app-store-qr.svg
python3 scripts/sync.py "$app"
