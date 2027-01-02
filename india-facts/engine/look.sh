#!/bin/bash
# engine/look.sh <episode> "<raw seconds...>" : contact sheet at narration times
cd "$(dirname "$0")/.."; node engine/render.js $1 sheet $(python3 -c "import json;z=json.load(open('episodes/$1/episode.json')).get('tempo',1);print(*[round(float(x)/z,2) for x in '$2'.split()])") && python3 engine/sheet.py out/$1/sheet out/$1.jpg
