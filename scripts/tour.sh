#!/usr/bin/env bash
set -euo pipefail
cd static/media
files=(workspace agents creso-pilot pull-requests)
if [[ -s tour.mp4 && -s tour.webm ]] && sha256sum --status -c ../../.cache/tour.sha256; then exit 0; fi
# Use actual workspace views, with enough time to read the code in each.
for scene in "${files[@]}"; do
  printf "file '%s.webp'\nduration 6\n" "$scene"
done > scenes.txt
printf "file 'workspace.webp'\n" >> scenes.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i scenes.txt -vf fps=2 -pix_fmt yuv420p -c:v libx264 -crf 20 -movflags +faststart tour.mp4
ffmpeg -loglevel error -y -f concat -safe 0 -i scenes.txt -vf fps=2 -pix_fmt yuv420p -c:v libaom-av1 -cpu-used 8 -threads 4 -row-mt 1 -crf 29 -b:v 0 tour.webm
rm scenes.txt
sha256sum "${files[@]/%/.webp}" > ../../.cache/tour.sha256
