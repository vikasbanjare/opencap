# India Shadow Tales: the whole project in one place

This repository is public: no names of other projects, no private links, no account details in any file.

Read this first in any new session. It says what the project is, what the owner wants, where everything is and how each job is done.

## What it is
Vertical Hindi films about Indian states for Instagram and YouTube (`@indiashadowtales`). Animation is code written here. ElevenLabs is used for the voice only.
Two styles run side by side for comparison: **3D explainers** (one a day, 6:00 pm) and the older **shadow films** (up to 6 January 2027).

## What the owner has asked for (always applies)
- Proper research, every step explained, a proper ending. Each film better than the last, with different colours and new topics.
- 3D films are **89 seconds or less**: Instagram refuses Reels of 90 seconds and more.
- Thumbnails: one big subject, Poppins ExtraBold, white plus one key colour, words a stranger understands in one second. Rules: `studio3d/MAKING.md`.
- Captions hold only the story line, the source (YouTube) and hashtags. No licence text, no map credit.
- No paid tools, no AI pictures or video, no vidIQ for posting. Posts are scheduled, never "Share now".
- Published posts are never deleted or replaced. The owner's other projects, files and accounts are never touched.
- **Own style (2 January 2027):** 3D person plus living coloured shadow. Read `studio3d/STYLE.md` before planning any new film.

## Where things are
| What | Where |
|---|---|
| Rules | `RULES.md`, `STORY.md`, `studio3d/MAKING.md`, `CRAFT.md` |
| Films: script, voice, titles, facts | `episodes/<name>/` |
| 3D scenes | `studio3d/<film>.py`, `studio3d/<film>_film.py` |
| Titles, captions and order of every film | `publish.json` |
| Thumbnails | `covers/`; made by `engine/cover2.js` (shadow) and `studio3d/cover3d.py` (3D) |
| Rendering, posting and records | on the Mac: `Downloads/zinda-naksha-uploader/` (`render/`, `videos/`, `done/`) |
| Backup of finished videos | private Google Drive folder |

## How a 3D film is made
1. `research.md`: at least three good sources. `script.json`: about 230 to 245 words.
2. Voice, once: ElevenLabs, then word times. `engine/grab3d.py` saves both.
3. Scenes in `studio3d/`. Cut first (`engine/cutdown.py`), then render only the shots that stay. About 45 minutes on the Mac at 12 samples.
4. `plan.json` and `film.js` (titles), `engine/ep3d.py`, then `render/finish3d.py` on the Mac. All automatic checks must pass.
5. A reviewer who has not seen the plan looks at the film. Fix real faults.
6. Thumbnail, `render/queue3d.py`, then schedule on both platforms.

## How posting works
- YouTube: `upload.command` on the Mac. It has a daily limit that resets about 1:30 pm. `ytcover.py` changes thumbnails.
- Instagram: `reels.py` schedules through Meta Business Suite in a separate browser on the Mac. `igswap.py` changes the cover of a scheduled Reel (the old copy goes to Drafts and may show "Failed to publish"; that is normal).
- That browser runs **without a window**, so it never appears in front of the owner's work. If it is not running: `open -gj -na "/Applications/Google Chrome.app" --args --headless=new --user-data-dir=<uploader folder>/chrome-profile --remote-debugging-port=9333 --remote-debugging-address=127.0.0.1 --no-first-run --no-default-browser-check --lang=en-US --window-size=1200,842 --force-device-scale-factor=2`. Never open a visible window without asking first. YouTube Studio does not work in it; uploads use `upload.command`, which needs no browser.

## Backup and cleaning (asked for by the owner; after every scheduled film)
1. Scheduled on both platforms and confirmed. 2. `drive_up.py videos/<film>.mp4` puts it in the private Drive folder; add its id to `drive-ids.txt`. 3. `verify_one.py <film>.mp4` downloads the copy and compares fingerprints: only MATCH counts. 4. Then delete the local video, its `render/out/kf-*` pictures and its `render/build/india-facts/out/` folder.
Only this project's files. The external SSD holds nothing of this project (checked 1 January 2027): never clean there. `drive_get.py` brings a film back.
On 1 January 2027 all 54 films were in the backup; 19 GB were cleared.

## Now (2 January 2027)
| Film | State |
|---|---|
| Kailasa | posted 28 December, 6 pm, both |
| Howrah, ice stupas, Pamban | posted 29 to 31 December, both |
| Dholavira | posted 1 January, 6 pm, both |
| Thanjavur, Ramappa, Imambara, Nain Singh | scheduled 2 to 5 January, 6 pm, both |
| Laungi Bhuiyan, Chenab Bridge | new camera work; scheduled 6 and 7 January, 6 pm, both |
| Arunachal cane bridge, Kolar mine, Kuttanad (orders 54 to 56) | new camera work; scheduled 8, 9 and 10 January, 6 pm, both; backed up |
| **Puducherry, cowries and the eclipse** (order 57, film `kaudi`) | first film in our own style (`studio3d/STYLE.md`); scheduled 11 January, 6 pm, both; backed up; frames kept on the Mac until the owner has seen it |
| **Jind Kaur's escape from Chunar** (order 58, film `jindan`) | second film in our own style; scheduled 12 January, 6 pm, both; backed up. Found after upload: several small Shorts tell the same escape (two in Hindi, under 100 views each); the owner was told and may replace it before the 12th. Kept on the Mac until then |
| **Himachal, the search for the painter Nainsukh** (order 59, `himachal-02-nainsukh`, film `nainsukh`) | third film in our own style; Instagram scheduled 13 January, 6 pm; YouTube upload waits for the daily limit (3 January, after 1:30 pm); backed up. YouTube searched: nobody tells it |
| **Kashmir, Suyya throws coins in the Jhelum** (`jammukashmir-03-suyya`) | fourth film in our own style; script ready; search YouTube (`ytlook.py`) BEFORE the voice; planned for 14 January. Reserve: Cotton's dam on sand, Andhra |
| **Andhra, the hunter who did not kill the lost bird** (`andhra-03-aitanna`) | fifth film; script ready; search YouTube BEFORE the voice; planned for 15 January. Reserve: Odisha's gharial father |
| Chand Baori | on hold: needs better sources |

Thumbnails: all 42 shadow films done on YouTube, and all scheduled Reels on Instagram. Reels already posted keep their old covers.
Compare 3D with shadow films at 24 and 72 hours after posting.

## Learning from the numbers
Every morning at 9:30 a small job on the Mac saves the numbers of all published videos (`~/Library/Application Support/IndiaShadowTales`, opens no window); then they are reviewed. The routine (`REVIEW.md`), the lessons (`LESSONS.md`) and the saved numbers (`stats/`) are in the private repository. Read the lessons before writing a script: one person with a problem first, best picture within 10 seconds, 60 to 75 seconds long.
