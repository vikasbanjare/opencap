#!/bin/bash
# The moving shadow pictures of the film "kaudi":  PY=<python with playwright> studio3d/kaudi_art.sh [shot ...]   -> studio3d/chhaya_art/<shot>/0001.png ...
# Uses engine/chhaya/shoot.py (python playwright + Chrome), two shots at a time. Frame counts come from T in kaudi_film.py; pictures that exist are overwritten.
# The folder is git-ignored: run this on every machine BEFORE rendering, and again after a change in kaudi.html or puppets.js.
H="$(cd "$(dirname "$0")" && pwd)"; export A="$H/chhaya_art" PY="${PY:-python3}"; cd "$H/../engine/chhaya" || exit 1; mkdir -p "$A"
LIST=$("$PY" - "$H" "$@" <<'PYEND'
import re,sys
h=sys.argv[1];s=open(h+'/kaudi_film.py',encoding='utf8').read();ns={};exec(re.search(r'^T=\[.*?\]\s*$',s,re.M|re.S)[0],ns);T=ns['T'];z=float(re.search(r'^TEMPO=([\d.]+)',s,re.M)[1]);p=set(re.findall(r'(s\d\d)=\(',open(h+'/kaudi.py',encoding='utf8').read()))
for (a,t),(_,e) in zip(T,T[1:]):
    if a in p and (len(sys.argv)<3 or a in sys.argv[2:]):print(a,round(e/z*24)-round(t/z*24))
PYEND
) || exit 1
printf '%s\n' "$LIST" | xargs -P 2 -L 1 bash -c 'if "$PY" shoot.py kaudi.html "$A/$0" "$1" 24 0 "play=$0" >/dev/null && [ "$(ls "$A/$0" | wc -l)" -ge "$1" ]; then echo "$0 $1 pictures"; else echo "FAILED $0"; exit 255; fi'
