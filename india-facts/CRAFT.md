# Craft journal

What each film tried that the earlier ones did not. Read the last entries before starting a new one.

## What seasons 1-2 were missing
- Films listed facts and saved one clever line for the end. Few had a person who wanted something.
- A full-screen map stopped the story at 3 seconds, when viewers are deciding whether to stay.
- Figures slid like cut-outs, and most films shared one purple and orange look.
- Every shot changed with a hard cut, and the music never returned to an idea.

## Season 3: people who chose
| Film | The choice | Object that returns | New in the craft |
|---|---|---|---|
| Panna Dhai | gives her own son for the prince | cradle | jointed acting, a shadow that arrives before its owner |
| Balachadi | a king says "I am your father" | paper boat | colour itself tells the story: grey war to blue sea; a flashback cut in the last line |
| Jadav Payeng | plants shade for dead snakes | the snake | time-lapse growth, daylight palette |
| Chewang Norphel | slows the water instead of fighting it | drop of water | ice building layer by layer, near-white palette |
| Harbhajan Singh | keeps his duty after death | boots | a figure made of snow, second footprints |
| Obavva | stands silent instead of screaming | pestle | the whole film lit by one crack; hits kept off-body |
| Orchha | the god picks a room over a temple | lit window | scale: a camera dive from the tower to one window |
| Saragarhi | keeps signalling instead of picking up a gun | mirror | light as language; turbans going out one by one |
| Barog and Bhalku | the shamed engineer, the man with a stick | one-rupee coin | a cut-away mountain that shows the mistake before it is told |
| Longwa | the chief refuses to choose a country | red thread | the border is a character: it intrudes, becomes a skipping rope, then sits by the fire |

## Season 4: the person history ignored
Feedback that started it: the season 3 stories were well drawn but already told by thousands of channels. These were chosen by checking YouTube first.

| Film | Whose side | Object that returns | New in the craft |
|---|---|---|---|
| Lipa (Andaman) | the bride, not the escaped convict | canoe for two | still water that mirrors every scene; half the reflection goes missing |
| Husein Khan (Telangana) | the patient, not the Nobel winner | one-anna coin | extreme close-ups: a mosquito as large as the frame, microscope circles |
| Saiban Bibi (Assam) | the woman on the platform, not the campaign | station bench | danger shown as red light running down a net of railway lines |
| Konai (West Bengal) | the contractor, not the inventor | hand print | ink on lit paper; fingerprint ridges open out into land |

Music: each film has a four-note motif. It is heard in the hook, broken in the middle, and whole again at the end.

## Try next
- A film with almost no narration for its last ten seconds.
- One unbroken camera move instead of cuts.
- Weather or a crowd as the antagonist.
- Check these guesses against real retention once there are a few hundred views per film.

## Season 5: the deep look (3D, `engine/deep.js`)
Why: the user found the paper-collage sample flat. Watched the reference reel frame by frame (Instagram DhXxC38INW1) and compared.

What it had and we did not:
| Reference | Our old films | Now |
|---|---|---|
| One detailed hero object per scene | Black silhouettes, no material | Modelled objects in brass, stone, rope, cloth |
| Shallow focus, soft corners | Everything equally sharp | Lens blur from a real focus distance |
| Blur on every fast move | Drawn frame by frame, so it strobes | Shutter blur: each frame averages 10-15 moments |
| Near-black ground, one burning colour | Many mid tones | Charcoal world, one accent (red, or brass) |
| Real light and cast shadows | Painted gradients | Lights with shadows and reflections |
| Shot sizes jump (map, macro, top view) | Mostly mid-wide | Wide, close, macro, top-down, map in one film |
| Bold two-line heading | Small gold titles | White heavy line, red strap |

Rules for a deep film
- Make one real object the star; show it whole, broken and whole again.
- Never two shots in a row with the same size or background; use one pale shot in the middle to reset the eye.
- A place pin is taken from the state's own box, not the global formula (that put Thanjavur in the sea).
- `lean` in stage poses is radians. Render with `engine/make3d.sh` (four browsers; one browser uses only one core).
- Sources: easing, overlap, motion blur and sound on the impact frame ([Khua](https://www.madebykhua.com/blog/why-your-motion-graphics-look-amateur)); muted base plus one strong colour, objects on the map, motivated camera ([MotionVid](https://motionvid.ai/blog/johnny-harris-style-map-animation)); texture on everything ([Easy-Peasy](https://easy-peasy.ai/blog/how-to-make-vox-style-videos-with-ai)).

### Second batch of deep films (Dhar, Burzahom, Sohgaura)
- `engine/deepfilm.js` holds the shared parts: `mapShot`, `relief` (a drawing becomes a real carving), `shadowScreen`, `skyRing`, lettering, `deepFilm`.
- Dropped before writing because Hindi or English Shorts already tell them: Shergotty meteorite, Kolar neutrino, Bombay Time, Muziris papyrus.
- Glows need a soft falloff, or they turn into flat discs. Shots that look sideways need `skyRing`, or the sky ends in a hard edge.
- A pot or bowl modelled from few points looks faceted: run the profile through a spline and draw both sides.
- Theory stays theory on screen too: "वैज्ञानिकों का अंदाज़ा", "एक विद्वान का पाठ".

## Season 6: new story rules, shadow look
What each film tried for the first time
- Nek Chand: colour lives only in broken bangle glass; the glass builds a face, a doll, then a crowd that looks back.
- Kinthup: one river drawn three ways (real, on a map, as a line of light from memory).
- Faria: comedy. The heads change, the bodies do not, and the last shot points the joke at the viewer.
- Mautam: a swarm as the antagonist, and one flower carried from the first frame to the map.

Kept
- Shot times are read from `film.js` when writing `episode.json`, so the two cannot drift.
- `engine/finish.sh` now limits peaks before loudness, because a sharp thud pushed the file over the peak limit.
- Props must be held by a hand. Floating handcuffs read as an infinity sign.
