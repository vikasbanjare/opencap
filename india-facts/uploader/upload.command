#!/bin/bash
# Zinda Naksha uploader. Double-click on the Mac, or: bash upload.command [--plan]
# Uses youtubeuploader and the Google app already set up for Whole Story, with a separate sign-in for this channel.
# Safe to run again: finished videos are skipped.
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
CHANNEL="UCQcOnf5ST1_wtnZo4xWtI6Q"
SECRETS="${ZN_SECRETS:-$HOME/.config/wholestory-youtube/client_secrets.json}"
DIR="${ZN_DIR:-$HOME/.config/zindanaksha-youtube}"; TOKEN="$DIR/request.token"
stop(){ echo; echo "STOPPED: $*"; exit 1; }
command -v python3 >/dev/null || stop "python3 is missing. Run: xcode-select --install"
mkdir -p done meta videos
python3 plan.py || stop "could not make the schedule"
[ "$1" = "--plan" ] && exit 0
command -v youtubeuploader >/dev/null || stop "youtubeuploader is missing. Run: brew install youtubeuploader"
[ -f "$SECRETS" ] || stop "Google app file not found at $SECRETS"
mkdir -p "$DIR"; chmod 700 "$DIR"
[ -f "$TOKEN" ] || { echo; echo ">>> A Google sign-in page will open. Choose ज़िंदा नक्शा (Zinda Naksha), NOT Whole Story. <<<"; echo; }
while IFS=$'\t' read -r n ep when url; do
  [ -f "done/$ep.json" ] && { echo "$n. $ep: already uploaded, skipping"; continue; }
  v="videos/$ep.mp4"
  if [ ! -s "$v" ]; then echo "$n. $ep: downloading video"; curl -fsSL --retry 3 -o "$v.part" "$url" </dev/null && mv "$v.part" "$v" || stop "could not download $ep. Put the file at $v and run again"; fi
  echo "$n. $ep: uploading, goes public $when"
  rm -f "meta/$ep.out.json"
  youtubeuploader -secrets "$SECRETS" -cache "$TOKEN" -filename "$v" -sendFilename=false -thumbnail "covers/$ep.jpg" -metaJSON "meta/$ep.json" -metaJSONout "meta/$ep.out.json" </dev/null; rc=$?
  [ -f "$TOKEN" ] && chmod 600 "$TOKEN"
  if [ ! -s "meta/$ep.out.json" ]; then stop "$ep did not upload (code $rc). Check YouTube Studio for a copy before running again. If it says quota, run again after 1:30 pm IST tomorrow. If it says invalid_grant, delete $TOKEN and run again."; fi
  got=$(python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));print(d.get("snippet",{}).get("channelId") or d.get("channelId") or "unknown")' "meta/$ep.out.json")
  if [ "$got" != "$CHANNEL" ]; then
    [ "$got" = unknown ] || mv "$TOKEN" "$TOKEN.wrong-channel"
    mv "meta/$ep.out.json" "meta/$ep.wrong.json"
    stop "that went to channel $got, not Zinda Naksha. It is still private and scheduled for $when: delete it in YouTube Studio, then run this again and choose Zinda Naksha."; fi
  mv "meta/$ep.out.json" "done/$ep.json"
  [ $rc = 0 ] || echo "   uploaded, but something after it failed (usually the cover). Check it in YouTube Studio."
done < meta/plan.tsv
echo; echo "ALL DONE. Check the schedule in YouTube Studio > Content."
