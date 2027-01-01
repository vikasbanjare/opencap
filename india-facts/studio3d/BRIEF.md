# Brief for the builder of a new 3D film (camera-first, from 1 January 2027)
Read, in this order: `RULES.md`, `studio3d/MAKING.md`, `studio3d/CAMERA.md`, the episode's `script.json` and `research.md` (they hold exact measurements: use them), then the newest film as a model: `studio3d/laungi_film.py`, `studio3d/laungi.py`, and for `fx`, titles and plan: `episodes/bihar-02-laungi/`.

**Deliver** `studio3d/<film>.py` (things), `studio3d/<film>_film.py` (shots, `T` in raw voice seconds, `TEMPO`), `episodes/<ep>/plan.json`, `film.js` (with `fx` and a grade like Laungi's), and run `engine/ep3d.py <ep> <film>`. Reuse the libraries (people, land, water, trees, sky); new objects only for this story.

**Picture**
1. 28 to 36 shots; most 2 to 3.3 seconds. In each, one thing builds or changes from start to end. Nobody only stands and points.
2. Camera plan first: write a table at the top of `<film>_film.py`: shot, seconds, size, height, direction, move, what changes. At least 14 different entries of CAMERA.md, none more than three times; neighbours differ in size, height and direction. Must be there: extreme wide, panorama, 360 or half circle round the great moment, bird's eye, worm's eye, three face close-ups, three extreme close-ups of objects, one point of view, one long take, one rack focus.
3. Every move begins slowly, glides and lands softly. No shakes, no sudden zooms.
4. Sets are built all round where the camera looks, with 3 to 4 times more ground for the extreme wide shot. A panorama starts and ends on something worth seeing.
5. The hook reads with the sound off: the object whole first, then the act.
6. Foreground, middle and far planes in every shot, something moving in each.
7. Real blue sky or strong weather; one warm and one cool colour against each other, one accent. No beige sky, no grey-brown middle.
8. Hands hold things properly, feet stand on the ground, tools are never half in a body; heads stay inside the frame from the first frame.
9. Nothing flickers: no striped surfaces or rows of windows at speed, no clouds right at a fast lens.
10. Titles few and short, never on a face, never under the caption (caption sits at 70 to 76% of the height; faces stay above 64%).

**Working**
- Check every shot with stills at the start, middle and end (one process per shot, small memory, 30%). No full render here: the Mac does that.
- Write only your film's files and your episode folder. Do not commit, push, use the Mac or make voice. Use your own file names in the scratchpad.
- Be economical: no exploring beyond the files above.
- Report under 200 words: shots and length, the camera table in short, what is weak, what to look at in motion.
