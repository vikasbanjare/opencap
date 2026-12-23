# Lolo & Tuk
Original animated couple Shorts, generated from a JSON script: Lolo, an axolotl whose gills flare when she is cross, and Tuk, a turtle who hides in his shell.
No paid services: the characters, sets, music and sound effects are code, and the voices come from an offline model (Kokoro-82M, Apache 2.0).

    bash setup.sh                                   # once
    node engine/check.js episodes/001-not-angry.json # quality gate
    ./make.sh episodes/001-not-angry.json hi         # or en -> out/<id>-<lang>/video.mp4

`engine/audio.py` voices, music, SFX, timing · `engine/rig.js` characters, poses, faces, props · `engine/sets.js` locations · `engine/render.js` camera, effects, captions, encoding · `DAILY.md` the daily run · `ideas.md` story bank

Publishing needs a `channel.json`:

    { "metricool_brand_id": "...", "timezone": "Asia/Kolkata", "language": "hi", "slots": ["10:00", "14:00", "19:00"], "media_host": "..." }

Second cast (sample): episodes with `"cast": "plush"`, such as 007, or any episode run with `CAST=plush`, draw Pihu, a duckling, and Golu, a seal, in a softer plush style. In that cast the `shell` state makes Golu flop flat; stories that say "shell" in dialogue or captions (001, 005, and the 004 caption) still need rewriting for him.
