#!/bin/bash
# engine/make.sh <episode...> : render, mix, encode and gate each episode; summary in out/<ep>.log
cd "$(dirname "$0")/.."
for e in "$@"; do node engine/render.js $e full >/dev/null 2>out/$e.err; (engine/finish.sh $e >out/$e.log 2>&1; python3 engine/check.py $e >>out/$e.log 2>&1) & done; wait
for e in "$@"; do echo "== $e"; grep -E "FAIL|RESULT|Error" out/$e.log; cat out/$e.err; done
