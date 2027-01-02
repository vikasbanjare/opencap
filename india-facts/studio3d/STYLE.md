# Our own style: the living shadow (जीती-जागती छाया)
Asked for by the owner on 2 January 2027: our films looked like every other 3D facts channel.

**One sentence:** a real 3D person stands in daylight, and their shadow comes alive as a coloured leather-puppet play that shows what they plan, remember, fear or hide.

## Why this one
- It is our name: India Shadow Tales. Our two old styles (3D and shadow films) become one.
- It carries meaning, so it is not decoration: **solid = what really happened, shadow = what is in the mind, the past or the legend.** The viewer always knows what is proven and what is not.
- Checked on 2 January 2027 (one search, not proof): Shuddh Vedas and Indian History animate whole films as leather puppets; Kurzgesagt-like flat drawing and tiny-world dioramas are everywhere. We found nobody who joins a solid 3D person with a living coloured shadow. Pure puppet films are therefore NOT our style.
- From big animation films (Puss in Boots: The Last Wish): people remember a picture made by hand with rules, not a perfect computer picture.

## Rules
1. First the normal grey shadow. Then something touches the wall (cane, hand, tool, lamp) and the shadow wakes up. Never start with the play already running, except in the hook.
2. The puppet wears the same clothes and colours as the person, so everyone sees: this is them.
3. The shadow falls on something real in the scene: cliff, temple wall, sail, cloth, dust, water, snow. It bends over the surface.
4. Puppets: side face, big open eye, thick dark edge, punched light holes, visible joints with a gold pin. Flat strong colours: red, turmeric, leaf, blue, sea green, plum. Never glow, never neon.
5. The world round it stays quiet: pale wall, plain ground, daylight. The colour belongs to the shadow.
6. Four to seven shadow moments in a film, one in the first 3 seconds and one in the last shot. The HOW is always shown in solid 3D.
7. The shadow does something the person does not: walks away, waves back, shows a danger behind them, refuses. Best moments of the film.
8. Patterns change with the state (waves, trees, borders, dress). The method never changes.
9. Camera rules stay (`CAMERA.md`): smooth, many angles. With a wall the camera moves in an arc, in and out, along; it never turns behind the wall.
10. Same checks as always: facts, flash limit, captions clear of hands and faces.

## Tools
`engine/chhaya/puppets.js` (people, water, fish, sun, flowers), `engine/chhaya/bridge.html` (example: `draw(t)`), `engine/chhaya/shoot.js` (makes the pictures), `studio3d/chhaya_test.py` (example scene: the play is multiplied into the wall's own colour).

## Test
The first film in this style is compared with the 3D films before it at 24 and 72 hours: share watched, shares, follows. One film proves nothing; decide after four.

## Learned from the first film (Puducherry, 2 January 2027)
- It works: an independent viewer saw within about one second that the shadow is alive and belongs to him, with the sound off.
- The Mac renders such a film in about 20 minutes (flat walls are cheap). Order: `kaudi_art.sh` first, then the scenes.
- Faults found in review: a palm that hovers while things slide away, shells that fly in by themselves, unexplained coloured discs, two people merging when seen from above, a giant blurred hand, a state tag over his face. Check these on stills before rendering.
- The shadow may show a belief only if the source says the person held it. The snake comes out of the painted word, not out of the man.
- One side's account gets a tag on screen ("ल जाँती के मुताबिक़").
- White walls are bright: keep the finishing brightness near .85 and look for walls that are not white in the next films.
- Cover: the painted shadow large, the person small beside it, words on deep blue sky.

## Learned from the second film (Jind Kaur, 2 January 2027)
- Check every hand and weapon against bodies AS SEEN FROM THE CAMERA: a musket a metre in front of the queen looked as if it touched her; a hand on a cheek covered his mouth. Look at close-ups before the full render.
- Shadow in 26 of 30 shots on the same stone wall feels the same after a while. Keep to 4 to 7 big moments and change the place.
- The dark shade behind a tag must fade, not vanish (fixed in `engine/film3d.js`).
- Cover: words below 240 px from the top, or the profile grid cuts them.

## Learned from the third film (Nainsukh, 2 January 2027)
- When a name is spoken for the first time, only its owner is on screen. A scholar under the word "नैनसुख" was taken for the painter.
- A date tag belongs to the event in the picture: check it against `research.md` shot by shot.
- Give every room its own wall colour from the start (turmeric, sea green, clay pink, sky, leaf). Pale grey-green rooms failed the colour check and cost a second render.
- `pinch()` bends the whole body when a hand cannot reach: the body then jumps. Put the person closer or lean them on purpose, slowly.
- Open palms held out by a priest can look like begging. Use a small head-shake and one raised hand.
- The key picture is finished ON the word, and then stays still and unblinking for about a second.
