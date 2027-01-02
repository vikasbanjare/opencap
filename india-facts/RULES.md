# India Facts: hard rules

One state, one fact, one story per video. A video ships only when every gate passes.
**[AUTO]** rules are enforced by `engine/check.py`. **[EYE]** rules are checked by looking at the contact sheet.
Numbers marked † are our own working limits, not platform rules. Change them when channel data says so.

## 0. Tools
- Animation: code written in Claude Code only. No AI image or video generators, no stock clips.
- ElevenLabs: voiceover only. Music and effects are synthesised in code.
- Allowed assets: open fonts, and the CC BY 4.0 India map (`@svg-maps/india`). Never put the map credit in captions or descriptions (the owner finds it confusing); it belongs once in the channel About page.

## 0b. Story choice gate (before any script)
1. Search YouTube for the story in Hindi and English first. If several Shorts already tell it the same way, drop it. Famous is not a reason to pick it.
2. If the event is known, tell it from the person history ignored (the bride, the patient, the contractor), not the famous one.
2b. Search inside YouTube itself (`ytlook.py` on the Mac, right after any upload) BEFORE the voice is made. A web search missed nine Shorts about Jind Kaur.
3. Write down what the search showed. A few top results are a check, not proof that nobody has made it.

## 1. Script gate (before any animation)
1. [AUTO] Running time 25-60 s. Never above 60 without a retention reason.
2. [AUTO] First sentence is the impossible claim: 12 words or fewer, spoken by 4.5 s (13 words are allowed when it is done by 4.2 s, from 29 December 2026: the time matters, not the count). No greeting, logo or "did you know".
3. [AUTO] A turn ("लेकिन", "पर") lands between 35% and 60% of the video.
4. [AUTO] At least 2 sources in `episode.json`, and every claim marked `documented`, `estimate`, `theory` or `legend`.
5. Legend is spoken as legend ("कहते हैं"). Theory is never spoken as proof. Numbers that are estimates say "करीब".
6. Beats connect with BUT or THEREFORE, never "and then".
7. The last line answers the first line and loops into it. No "like and subscribe".
8. On-screen text never claims more than the narration, and never shows a number no source gives (counters included).
9. Words are plain spoken Hindi. No insult to any community, caste, faith or state.

## 1b. Story gate (season 3 onward)
1. One person, one want, one choice. If the script is a list of facts, rewrite it.
2. At least one line someone says out loud, or one moment nobody speaks.
3. One object carries the story (a cradle, a paper boat, a pestle, a mirror) and returns changed in the last shot.
4. The last line reframes the first; it is not a new fact.
5. [EYE] The state or city is inside the hook sentence, and its corner tag is on screen from the first frame. Never open with the name alone, and never stop the film for a full-screen map. The name also goes in the title, cover and hashtags.
6. Every new film tries one thing the last one did not. Write it in `CRAFT.md`.

## 1d. Explain it fully (from 28 December 2026, asked for by the channel owner; replaces short poetic films)
The owner's reference: a 110-second Kailasa reel with 559K likes. Ours on the same temple said "they climbed up and started digging". Never again.
1. Research first: at least 3 good sources read, with the numbers, the names, the tools and the steps written down before the script.
2. The film answers HOW, step by step ("पहला क़दम", "दूसरा क़दम"). Every step is something you can see.
3. Every big number gets a comparison from daily life (100 feet = a ten-storey building).
4. A proper ending: what they achieved, what happened next, what is proven and what nobody knows. A pretty line alone is not an ending.
5. Legend, calculation and proof are told apart in the narration. Popular claims without evidence are left out or called claims.
6. Length 65 to 89 s, as the story needs (from 29 December 2026; it was 75) (Instagram refuses Reels of 90 s and more; the first Kailasa film on YouTube is the one exception). Rules 1.1 and 1.3 (60 s, turn at 35-60%) do not apply to these films.
7. Look: bright 3D daylight made in Blender with Python (`studio3d/`), natural colours, real sun and shadow. A new colour world for every film; never the same dominant colour as the last two.
8. Each film is compared with the one before it by a reviewer who has not seen the plan. If story or picture is not better, it goes back.

## 1c. Story engine (season 6 onward, checked by `engine/script.py` before any voiceover)
Built from our own YouTube numbers and checked research. Reasons and sources: `STORY.md`.
1. [AUTO] The first line is one person doing something impossible, or a contradiction you can picture. It names the state, is 12 words or fewer, and keeps back the WHY or the HOW.
2. [AUTO] The second line goes deeper into the first. No date, population, distance or place description in the second line. The place is already in the hook and the corner tag.
3. [AUTO] One question runs the film. Write it in `story.question`. It opens in the first line and is answered at 75% or later. If the honest answer is "nobody knows", the film still ends on something new.
4. [AUTO] Every beat is joined to the last by BUT or THEREFORE (`story.beats`). "And then" beats are cut.
5. [EYE] Read it aloud with eyes closed. Any line you cannot see gets rewritten or cut. Never two numbers in one line.
6. [AUTO] `story.retell`: the whole film in one sentence of 16 words or fewer, the way a viewer would tell a friend.
7. [AUTO] `story.send_to`: which friend gets it, and why the sender looks good for sending it. The last feeling is awe, surprise, pride, laughter or anger at an injustice. Sadness may be in the middle, never the last note.
8. [AUTO] `story.shape` must differ from the last two films, so the channel does not feel repeated.
9. [AUTO] `story.test`: the one thing this film changes on purpose. One change at a time, read at 72 hours.

## 2. Style lock: "Shadow Theatre" (छाया)
Backlit silhouettes on 5 or more depth planes, one light source, haze between planes.
1. [EYE] One hero light per shot (moon, sun, lamp or lit parchment). Everything else is silhouette.
2. [EYE] Atmospheric perspective: far planes lighter and hazier, near planes darkest.
3. [EYE] Silhouette test: every figure must read as a solid black shape.
4. [EYE] Gold hairline rim on edges facing the light. No outlines, no stickers, no white borders.
5. Figures are jointed and act: they walk, kneel, reach, flinch. No sliding cut-outs (`engine/stage.js`).
6. Each state changes the architecture, costume, plants and pattern. The lighting system never changes.
   Each region may use one muted tint from `engine/scenes.js` (desert violet, forest teal, snow blue, coast blue).
7. India's outline always follows the official boundary.

## 3. Colour gate
Season 1-2 films use the night table below. From season 3 each film gets its own palette of one light, one mid and one dark, daylight included (salt white, jade mist, dust ochre). The gates still apply.

| Role | Share | Colours |
|---|---|---|
| Night base | about 60% | `#0A0714` `#1B1531` `#30264A` |
| Atmosphere | about 30% | `#5B4A72` `#7A4D6A` `#D39A6C` |
| Light accent | about 10% | gold `#D9B061` `#ECC67C`, ivory `#FBF3E0` |

1. [AUTO] Neon check: pixels with saturation and brightness both above 85% stay under 2% of any frame†.
2. [AUTO] No crushed or blown frames: average brightness 4-75%† (planned blackouts excepted).
3. One mood colour per scene. Oxblood only for threat. No pure red, green, blue, black or white.

## 4. Motion gate
1. Nothing moves linearly except slow drifts. Entrances ease out, camera moves ease in and out.
2. Every key action has anticipation (at least 4 frames), action, then settle.
3. Overlap: grouped elements start 1-6 frames apart, never together.
4. [AUTO] No shot longer than 4.5 s†. Something meaningful changes at least every 3 s.
5. [AUTO] No dead frames: never more than 0.5 s without movement.
6. Camera always drifts (push, pull or pan) with parallax of 3 or more planes.
7. [AUTO] No more than 3 flashes in any second (WCAG 2.3.1).
8. Movement lands on the word it illustrates, within 3 frames.

## 5. Text gate
1. [AUTO] Text stays inside x 110-970, y 200-1540† so the Shorts buttons and description do not cover it.
2. [AUTO] Caption contrast at least 4.5:1 against what is behind it.
3. Captions: 4 words or fewer, 84 px or larger, spoken word in gold.
4. One title idea on screen at a time. Titles never sit on the moon or sun. Titles are gold foil, Rozha One. Captions are Baloo 2.

## 6. Sound gate
1. [AUTO] Mix -14 LUFS (plus or minus 1), true peak -1 dBTP or lower.
2. [AUTO] Voice sits at least 12 dB† above music and effects, which duck under it.
3. Every big visual hit has a matching sound. One moment of near-silence before the reveal.

## 7. Delivery gate
1. [AUTO] 1080x1920, 24 fps, H.264, AAC.
2. [EYE] Contact sheet reviewed: hook frame works with sound off, no cropped heads, no overlapping text, no wrong-coloured shapes. Review frames taken from the finished MP4, not only the preview.
3. Review at phone size. If any frame looks cheap, fix it before rendering again.

## Production order
Research and sources, script, `engine/script.py`, voiceover, word timings, animation, contact sheet, fixes, full render, `check.py`, frames from the MP4, publish.

For each episode: `episode.json` (facts, shots, sound cues), `words.txt` (word timings), `film.js` (animation, built on `engine/stage.js`), then
`engine/words.py <ep>`, `engine/look.sh <ep> "<seconds>"` for a contact sheet, and `engine/make.sh <ep>` to render and gate it.
Tragedies are shown through objects (a lamp, a pot, a lantern), never through bodies.

## Why these rules
- Length and opening: Google recommends Shorts ads under 60 s, vertical, with sound ([Google Ads Help](https://support.google.com/google-ads/answer/16041697)). Creator-side data puts many strong Shorts near 25-35 s and the stay-or-swipe decision in the first 1-2 s. YouTube publishes no official benchmark ([1of10](https://1of10.com/blog/youtube-shorts-analytics/), [Toptal](https://www.toptal.com/creator/post/youtube-shorts-length)).
- Easing, anticipation, overlap, timing: [12 principles of animation](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation).
- Depth planes: [multiplane camera](https://en.wikipedia.org/wiki/Multiplane_camera), first built by Lotte Reiniger for silhouette films.
- Flash limit: [WCAG 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html).

## 8. Caption gate
Captions and descriptions hold only the story line, the source (YouTube only) and hashtags. No licence text, file names, tool names or anything a viewer would not understand.
