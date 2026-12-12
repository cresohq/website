#!/usr/bin/env bash
set -euo pipefail
cd static
if [[ -s media/tour.webm ]] && sha256sum --status -c ../.cache/tour.sha256; then exit 0; fi
ffmpeg -loglevel error -y -i demo.mp4 -an -c:v libaom-av1 -cpu-used 8 -threads 4 -row-mt 1 -crf 28 -b:v 0 media/tour.webm
sha256sum demo.mp4 > ../.cache/tour.sha256
