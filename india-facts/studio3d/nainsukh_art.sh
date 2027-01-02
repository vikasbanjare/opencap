#!/bin/bash
# The moving shadow pictures of the film "nainsukh":  PY=<python with playwright> studio3d/nainsukh_art.sh [shot ...]   -> studio3d/chhaya_art_nainsukh/<shot>/0001.png ...
# Uses engine/chhaya/shoot.py (python playwright + Chrome), two shots at a time. With JS=1 it uses node and engine/chhaya/shoot.js instead. Frame counts come from T in nainsukh_film.py; pictures that exist are overwritten.
# Shots are moving plays; the names in STILLS of nainsukh.py are one picture each (small paintings, register pages).
# The folder is git-ignored: run this on every machine BEFORE rendering, and again after a change in nainsukh.html or puppets.js.
H="$(cd "$(dirname "$0")" && pwd)"; export A="${ARTN:-$H/chhaya_art_nainsukh}" PY="${PY:-python3}" JS="${JS:-}"; cd "$H/../engine/chhaya" || exit 1; mkdir -p "$A"
LIST=$("$PY" - "$H" "$@" <<'PYEND'
import re,sys
h=sys.argv[1];s=open(h+'/nainsukh_film.py',encoding='utf8').read();ns={};exec(re.search(r'^T=\[.*?\]\s*$',s,re.M|re.S)[0],ns);T=ns['T'];z=float(re.search(r'^TEMPO=([\d.]+)',s,re.M)[1]);m=open(h+'/nainsukh.py',encoding='utf8').read();p=set(re.findall(r'(s\d\d)=\(',re.search(r'^PLAY=.*$',m,re.M)[0]));st=re.findall(r'(\w+)=\(',re.search(r'^STILLS=.*$',m,re.M)[0])
for (a,t),(_,e) in zip(T,T[1:]):
    if a in p and (len(sys.argv)<3 or a in sys.argv[2:]):print(a,round(e/z*24)-round(t/z*24))
for a in st:
    if len(sys.argv)<3 or a in sys.argv[2:]:print(a,1)
PYEND
) || exit 1
printf '%s\n' "$LIST" | xargs -P 2 -L 1 bash -c 'if { if [ -n "$JS" ]; then node shoot.js "nainsukh.html?play=$0" "$A/$0" "$1" 24; else "$PY" shoot.py nainsukh.html "$A/$0" "$1" 24 0 "play=$0"; fi; } >/dev/null && [ "$(ls "$A/$0" | wc -l)" -ge "$1" ]; then echo "$0 $1 pictures"; else echo "FAILED $0"; exit 255; fi'
