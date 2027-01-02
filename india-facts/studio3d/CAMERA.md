# Camera list for every film
Asked for by the owner on 1 January 2027: panoramic, 360 degrees, wide, close-up and every other real film angle; always smooth, never jerky. Names in `code` are moves in `camera.py`; the others are built inside the scene.

## 1. How near (shot size)
| Shot | Shows | Use for |
|---|---|---|
| Extreme wide `extreme_wide` | a tiny person in a huge place | scale, loneliness, where we are |
| Wide `high_drift`, `pull_reveal` | the whole person and the place | start of a scene |
| Full | head to feet | walking, clothes, work |
| Medium | waist up | talking, showing an object |
| Close-up `close_up` | the face | fear, joy, a decision |
| Extreme close-up `extreme_close` | an eye, a hand, a knot, a blade | the key detail |
| Insert | only the object | proof: tool, letter, crack |
| Two-shot, group | two people, or many | friendship, village, pressure |

## 2. How high (angle)
| Shot | Feeling | Move |
|---|---|---|
| Bird's eye, straight down | a map, a pattern, fate | `birds_eye` |
| Aerial, drone | freedom, size | `spiral_down`, `high_drift` |
| High angle | small, weak | `crane_up` (end) |
| Eye level | we are with them | `push_in`, `truck_l`, `truck_r` |
| Low angle, hero | strong | `hero_low` |
| Worm's eye | huge, towering | `worm_rise` |
| Ground level | water, feet, danger coming | in the scene |
| Tilted, Dutch | something is wrong | `dutch` |

## 3. How it turns (the camera stays, its head moves)
| Shot | Use for | Move |
|---|---|---|
| Panorama left, right | show a whole valley, village, line of people | `panorama_l`, `panorama_r` |
| Tilt up, tilt down | how tall it is; from sky to person | `tilt_up`, `tilt_down` |
| Pan to reveal | something is waiting just outside the frame | `pan_reveal` |

## 4. How it travels
| Shot | Use for | Move |
|---|---|---|
| Full 360 | one great moment, all round | `full_360` (the set must be built all round) |
| Half circle | the turn of a story | `orbit_l`, `orbit_r` |
| Arc close | thinking, deciding | `arc_close` |
| Dolly in, out | nearer to a secret; the truth opens up | `push_in`, `pull_reveal` |
| Dolly zoom | shock: he stays, the world stretches | `vertigo` |
| Tracking left, right | walking with someone, past the foreground | `truck_l`, `truck_r` |
| Following from behind, leading in front | a journey | `behind_follow`, `lead_front` |
| Pedestal | from feet or tool up to the face | `pedestal` |
| Crane up, crane down | from one person to everybody, and back | `crane_up`, `crane_down` |
| Spiral | arriving or leaving like a bird | `spiral_down`, `spiral_up` |
| Fly through | a window, a crack, rings, a tunnel | in the scene |
| Long fall, long rise | a shaft, a cliff, a tower | in the scene |
| One long take | years pass in a single move | in the scene |

## 5. Whose eyes
Over the shoulder `over_shoulder` · point of view (we are him) · object's view (the spade, the rope, the bucket) · profile `profile` · reflection in water or an eye · frame inside a frame (door, arch, leaves).

## 6. Focus, lens and time
Blurred foreground to sharp person (rack focus) · wide lens close to the face · long lens that flattens hills behind him · slow motion · frozen moment with the camera moving round it · time-lapse of sun and shadows · match cut (the round well becomes the round sun) · split view, before and after.

## Plan for an 80-second film (about 30 to 38 shots)
- At least **14 different entries** from this list, and no entry more than three times.
- Must be there: one extreme wide, one panorama, one 360 or half circle round the great moment, one bird's eye, one worm's eye, three close-ups of faces, three extreme close-ups of objects, one point of view, one long take.
- Two shots in a row differ in **size and height and direction**. Wide, then close. High, then low. Left, then right.
- The size follows the feeling: wide for the place, medium for the work, close for the decision.
- Every move begins slowly, glides and lands softly.
- `camera-<film>.json` holds the plan. Before filming, write next to each shot its size, height and direction and read down the column.

## Tested on finished scenes (1 January 2027)
- Work at once: full 360, panorama left and right, tilt down, pan reveal, close-up, arc close.
- `extreme_wide` shows the edge of the built ground: build 3 to 4 times more ground for that shot.
- `extreme_close` needs its own aim on the object, or it ends on nothing: build it inside the scene.
- A panorama must begin and end on something worth seeing, not on empty ground.
- A 360 needs a face, a view or an action on every side: plan four things, one for each quarter.
