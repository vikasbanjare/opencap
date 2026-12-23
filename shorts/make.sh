#!/usr/bin/env bash
# ./make.sh episodes/001-not-angry.json hi   ->  out/001-not-angry-hi/video.mp4 + sheet.jpg
set -euo pipefail; cd "$(dirname "$0")"
ep=$1; lang=${2:-hi}; id=$(basename "$ep" .json); o=out/$id-$lang; mkdir -p "$o"
.venv/bin/python engine/audio.py "$ep" "$lang" "$o"
export CAST=${CAST:-$(node -p "JSON.parse(require('fs').readFileSync('$ep')).cast||''")}
node engine/render.js "$o/timeline.json" "$o/mix.wav" "$o/video.mp4"
ffmpeg -y -loglevel error -i "$o/video.mp4" -vf "fps=1.5,scale=216:-1,tile=8x6" -frames:v 1 "$o/sheet.jpg"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact "$o/video.mp4"
