# Daily run (instructions for the scheduled session)
Goal: 3 new, genuinely different Lolo & Tuk Shorts a day, checked and scheduled.

1. `cd shorts && bash setup.sh`. Read the last 9 files in `episodes/`, plus `ideas.md`.
2. Write 3 new episodes, `episodes/NNN-slug.json`, continuing the numbering. Copy the format of existing files; `engine/check.js` lists every legal value.
   Story rules:
   - One small, true, everyday conflict. Open **on** it: someone speaks in the first second.
   - Setup, escalation, a reversal around 60-70%, then a last-second button. Prefer an ending that flows back into the opening.
   - 12-22 seconds. Lines of 8 words or fewer, spoken Hindi (`say` in Devanagari, English loanwords spelled phonetically), Hinglish `cap`, natural `en`.
   - Let reactions carry jokes: 2+ silent beats, `mute` the music on the punchline, cut to a close-up for the reaction.
   - They like each other. Nobody is humiliated, hit or controlled; either one can be the silly one. No brands, songs, real people or other creators' characters.
   - Vary set, music, camera order, who wins and tone. About one in three is tender rather than funny. YouTube demonetises channels that feel templated.
3. For each: `node engine/check.js FILE` until it passes, then `./make.sh FILE hi`.
4. **Look** at every `out/*/sheet.jpg`. Fix faces hidden by props, characters out of frame, and captions covering a face. Render again.
5. Publish only if `channel.json` exists. If it is missing, stop here and report that no channel is set.
   Give each video a public URL using `media_host`, then create one Metricool post per network for its slot, using the brand id and `slots` in `channel.json`.
   YouTube: `type: short`, `category: FILM_ANIMATION`, `madeForKids: false` (relationship comedy for adults). Instagram: `type: REEL`, `isAiGenerated: true`.
   Use only the brand in `channel.json`. Never post to any other brand on the account.
6. Read the scheduled posts back and confirm all are there. If a post reports an error (for example "account limit"), say so plainly; do not retry blindly.
7. Tick the ideas used, commit `episodes/` and `ideas.md`, and push.
Once a week: read the analytics, note in `ideas.md` which premises held viewers best, and lean that way.
