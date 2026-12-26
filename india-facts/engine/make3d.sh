#!/bin/bash
# engine/make3d.sh <episode> [from-to ...]: 3D films (engine/deep.js). Software 3D uses one core per browser, so four browsers share the frames.
cd "$(dirname "$0")/.."; e=$1; O=out/$e; rm -f $O/boxes.[0-9].*json; [ -z "$2" ] && rm -rf $O/frames
for i in 0 1 2 3; do (for r in "${@:2}" ""; do [ -z "$r" ] && [ $# -gt 1 ] && continue; PART=$i/4 PAGES=1 node engine/render.js $e full ${r/-/ } 2>&1 | grep -v "GPU stall"; mv $O/boxes.$i.json $O/boxes.$i.${r:-all}.json; done) & done; wait
python3 - $O <<'P'
import json,sys,os
o=sys.argv[1]+'/';b=json.load(open(o+'boxes.json')) if os.path.exists(o+'boxes.json') else {}
import glob
for f in glob.glob(o+'boxes.[0-3].*.json'):b.update(json.load(open(f)))
json.dump(b,open(o+'boxes.json','w'))
P
engine/finish.sh $e >$O.log 2>&1; python3 engine/check.py $e >>$O.log 2>&1; grep -E "FAIL|RESULT|Error" $O.log
