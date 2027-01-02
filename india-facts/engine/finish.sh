#!/bin/bash
# engine/finish.sh <episode>: mix audio, normalise to -14 LUFS, mux with rendered frames
set -e; cd "$(dirname "$0")/.."; O=out/$1; if [ -f episodes/$1/audio.py ]; then python3 episodes/$1/audio.py; else python3 engine/score.py $1; fi
F="alimiter=limit=0.6:level=disabled,loudnorm=I=-14:TP=-1.5:LRA=11"
M=$(ffmpeg -hide_banner -i $O/mix.wav -af $F:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -framerate 24 -i $O/frames/%05d.jpg -i $O/mix.wav -af "$F:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf ${CRF:-21} -preset ${PRE:-veryfast} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $O/$1.mp4
