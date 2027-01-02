# Making a 3D film (what Kailasa taught us)
Files: `lib.py` (materials, daylight, terrain, trees, camera, render), `people.py` (rigged people and crowds), `kailasa_film.py` (the model to copy: one function per shot, `T` = start times in raw narration seconds, `F` = frames after tempo).
One film = `studio3d/<name>_film.py` + its models in `studio3d/<name>.py`. Same command line: `-- still <shots>` and `-- film <shots>`.

## Rules for every shot
1. The picture shows the exact words being spoken. Cut on the first word of the line, from `episodes/<ep>/words.txt`.
2. Something changes in every shot: people work, a thing is built, water moves. No shot is only a camera move, except a first wide view.
3. No shot longer than 4.4 s of final time. Something new at least every 3 s.
4. People face the camera or stand in three-quarter view, close enough that the face reads on a phone. Never only backs. Nobody cut off at the edge. Keep the main subject between 15% and 62% of the height and inside the middle 80% of the width: captions sit low, titles sit near 330 px from the top.
5. Sizes are real metres. A comparison with a wrong size is a lie: check every "as big as" object.
6. Light: `day()` with elev 40-66, strength about 5, fill .5-.75, exposure .42 in `setup`. Put the sun on the side we look at. A subject in full shadow goes back.
7. Ground near the camera needs detail (tufts, stones, ripples); plain noise looks cheap. Grass stays below the knee.
8. The camera never enters rock, water or a tree. Clamp its height to the ground.
9. No empty desert or grey void as a background. Put comparisons in the real place of the story.
10. Own colours for every film. Look at the last two films first and do not repeat their main colour.
11. No text, letters, numbers or logos inside the 3D scene. Titles are added later.
12. No real person's likeness. Tragedy is shown through objects, never bodies.
13. Render cost: under 4 s a frame on the Mac. Instance repeated things (`B.scatter`, `H.crowd`).

## Order of work
Models, then stills of every shot at 15% and 90%, look at every still at full size, fix, then full frames. Never start full frames with a known fault.

## Added after the Kailasa review
14. Every close-up shows the exact action being spoken, with real contact between hand, tool and material. Look at the strike frame and the frames beside it.
15. No tool or hand passes through a body. Check three frames inside every action.
16. A man standing still for more than 2 s is a dead shot. Give him the work the line talks about.
17. Do not repeat the same high wide view more than three times in a film.
18. The last picture stays at least 1.5 s after the last word and shows the change the story was about.
19. Estimates, legends and guesses carry a small label on screen (अनुमान, लोककथा).
20. Captions lie at about 74% of the height: keep faces, hands and tools above 66%.
21. A shot already rendered is skipped by `film`. Move its folder away before rendering it again.

## Thumbnails (owner's rules, 28 December 2026)
Use the thumbnail-improver skill. Its own scene, not a film frame: one hero object, a person doing the thing, plain dark area for words, the object is the brightest thing. Poppins ExtraBold, white plus one key colour, no outline, no gradient (`cover3d.py`).
Words: plain spoken Hindi that a stranger understands in one second WITHOUT the title or the film ("पहाड़ से निकला मंदिर"). Test: read only the thumbnail to someone; if they ask "meaning what?", it fails ("पहले शिखर" failed). Show it to the owner before posting when there is time.

## Speed and length (28 December 2026)
Film frames use 12 samples (half the time of 24, no visible loss). Every film is under 89 s so Meta accepts it as a Reel: about 230-245 words, `cutdown.py` for longer takes. Render only the shots that stay. One Blender lane when Unreal or other big programs are open.
- Time passing (days, seasons, storms) is one smooth sweep, never several day-night turns in a shot: three films failed the flash limit that way. `render/flash.py <film.mp4>` on the Mac shows the exact second.
- The first shot shows the promised thing large and at once (city, water and salt in one look), not a horizon line.

## Before the full render (learned on 28 December 2026)
Two films were nearly published with a wrong picture. Check these on stills, because a re-render costs an hour:
1. **The shape of a real building** is compared with the exact words of the best source: plan (square, round, star), number of storeys, what stands on top. Ramappa's square tower had been built round.
2. **The picture shows the same object the words name.** Thanjavur asked about the heavy flat stone and showed the whole dome.
3. **Every factual sentence of the script has its own row in `research.md`.** A sentence without a source is cut before the voice is made, not after.
4. The title, caption and thumbnail claim no more than the film: "the tower's bricks float", not "a temple of floating bricks".
5. Frames that already exist are skipped by the renderer. To redo a shot, move its folder away first.

## Movement and colour (from 1 January 2027, asked for by the owner)
Measured on our films: Howrah and the ice stupas hold people with shots of about 3 seconds in which **one thing keeps building**. Pamban moved more and cut faster (1.8 s), and people left. So: something new happens every 2 seconds, and it belongs to the story.
1. **Every shot has a start, a change and a result.** Something appears, breaks, fills, flips, grows or falls. A person who only stands and points is not a shot.
2. **At least six signature shots per film**, one of them in the first 5 seconds and never more than 12 seconds apart. Ideas:
   - impossible camera: fly through the brick, ride the falling stone, dive from the sky into the channel, pass through a wall and out of the other side;
   - frozen moment: the blow lands, chips hang in the air, the camera swings round, time goes on;
   - the world changes while the camera moves: dry field turns green like a turning page, years run past as the sun races overhead;
   - scale jump: from a hand to the whole valley in one move;
   - the object is the camera: the spade's view, the bucket's view, the cable's view;
   - building in the air: parts fly in and lock with a clear order.
3. Physics stays believable and the facts stay true. A signature shot shows what the words say.
4. Strong foreground, middle and far planes in every shot, and something moving in each.
5. **Colour:** every film has one cool and one warm colour that fight each other, and one accent only for the key object. Blue must be really blue. No beige sky, no grey-brown middle. Skin stays natural.
6. **Camera like in cinema, never jerky** (owner, 1 January 2027: no shakes, no sudden zooms). Every shot has one smooth move with weight, and two shots in a row never share an angle or a direction: top, bottom, left, right, behind, close, far. **The full list and the plan per film are in `studio3d/CAMERA.md`: at least 14 different shots per film.** The moves are in `studio3d/camera.py` (crane, orbit, bird's eye, worm's eye, hero low, tracking left and right, pedestal, Dutch tilt, dolly zoom, spiral, over the shoulder, behind, profile, tilt, push in, pull out), the plan per film in `camera-<film>.json`. Look at start, middle and end of every shot: the subject must stay in frame.
7. The finishing layer does the rest: `fx:{...}` in film.js (`engine/fx3d.js`): titles that land word by word, specks near the lens, glow. Check with `preview3d.py` and `motion.py`.

### Learned while re-filming Laungi and Chenab (1 January 2027)
- Re-film order: `camera.py ... still` for all shots, look at start, middle and end, fix, then `film`. 20 to 60 seconds a shot.
- Moves that failed: `over_shoulder` and `spiral_up` turn away from the subject; `hero_low`, `tilt_up` and `pedestal` can start headless; `crane_down` goes through the ceiling indoors; wide `truck` and `orbit` slide a second subject out of frame (use `amt` .3 to .5).
- `flash.py <mp4>` names the second of every flicker. Causes so far: striped tunnel walls at speed, a row of train windows, clouds or lattice close to a falling lens.
- Pure render blue turns violet on phones. `fx3d.js` corrects it; keep brightness in film.js between .85 and .92.
- The hook must read with the sound off: show the object whole first, then the act (the spade, then the branch over it).
- After a fix, check that the edit is really in the file before filming again.
