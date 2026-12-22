#!/usr/bin/env bash
# Import an isolated CresoEdit recording session, one directory per editor theme.
set -euo pipefail
source_dir=${1:?Pass the directory containing the theme sessions}
im=$(command -v magick || command -v convert)
for session in "$source_dir"/*; do
  [[ -f "$session/done" ]] || continue
  name=$(basename "$session")
  [[ $name != carbon-hc ]] || name=carbon-high-contrast
  out=static/captures/$name
  mkdir -p "$out/linux"
  for scene in workspace agents creso-pilot pull-requests language-extensions tables git-branch-switcher remote-desktop ssh linux/{editor,agent-chat,git,themes}; do
    [[ -f "$session/$scene.png" ]] || continue
    "$im" "$session/$scene.png" -quality 91 "$out/$scene.webp"
  done
  [[ -f "$session/take.mp4" ]] || continue
  ffmpeg -y -loglevel error -i "$session/take.mp4" -an -c:v copy -movflags +faststart "$out/tour.mp4"
  ffmpeg -y -loglevel error -i "$out/tour.mp4" -frames:v 1 -quality 91 "$out/poster.webp"
  ffmpeg -y -loglevel error -i "$out/tour.mp4" -an -c:v libaom-av1 -cpu-used 8 -threads 4 -row-mt 1 -crf 28 -b:v 0 "$out/tour.webm"
  echo "$name"
done
