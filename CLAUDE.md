# amv-studio: Midnight Coup TikTok AMVs

Toolkit for the user's AMV series: anime footage cut to Midnight Coup songs (the band's own WAVs), posted on
TikTok as a **zoomed 9:16 MP4**. Five AMVs are done and approved (guides in `guides/`). Start a new AMV with
**`/amv`** (`.claude/skills/amv/SKILL.md`).

## Standing rules (from the user, every AMV)
- **One chat per AMV.** Every new AMV gets its own new chat/session. Don't start a second AMV in this one.
- **Name the chat `AMV #N - <Anime> x <Song>`** (e.g. `AMV #8 - Kizumonogatari x Silk`) as soon as the anime and song
  are known (`set_session_title` on this session); rename it if either changes.
- **Keep chat replies short (terse).** Lead with the result or the question; a few short bullets at most; no
  recaps of what you did step by step, no restating the plan. Only what the user needs to decide or look at.
  (The plan page and the QA report stay complete; this is about chat messages.)
- **One anime and one song per AMV. Never mix footage from different anime** (the user may explore that later,
  not now). A second clip of the same anime (e.g. #5's scene pack) is fine.
- **Ask the user only for what only they can decide or do**: the anime/clip and song choice, the exact anime name
  for the final file, approval of the plan page, approval of versions, YouTube downloads, connecting things.
  Everything else (analysis, timing, shot choice, QA) you do yourself.
- **One plan page for approval before rendering v1** (`python -m amv plan`, published as an Artifact): song map,
  shot list with stills, text style, ending idea, open questions. Then render, QA, and send the zoomed 9:16 MP4.
- **Verify every change frame by frame before sending** (QA report + cut contact sheets + look at the frames
  around every change). Never send a version you haven't checked.
- **Finished file name: `<Anime> x <Song>.mp4`** (e.g. `Demon Slayer x Cassette.mp4`) for the Drive folder
  FINISHED AMV. **Confirm the exact anime name with the user** before naming it.
- **Show-specific typography.** Borrow the show's own design language (Eva title cards, Cyberpunk HUD). Keep
  experimenting with font shapes and especially **placement** (corners, edges, stacked, offset, following the
  action), not always centred. Stay inside the zoomed 9:16 window (x 240–1680 of the 1920 master).
- **Kanji / Japanese lettering only occasionally**, never as a trademark of every video.
- **Never hold a still frame with a slow push** (it steps by pixels and looks broken).
- **No motion-interpolated slow motion** (looks AI-made). Real speed; slowdowns only by frame repeats.
- No on-screen text unless it's lyrics or dialogue captions. No branding in the video.
- Keep the repo private; never commit secrets, tokens or the user's media (`work/` is git-ignored).

## Story first: know the clip's story before cutting it (from the user, after #8)
Every clip gets a **story read** before any shot is chosen, saved as `clips/<clip-slug>.md` (and uploaded to Drive
AMV CONTENT/Clip notes, folder id 1tA0BZ10RSr_2tQCETLs7yBd8dWv4-as6). Reuse it if it already exists.
- **Who and where:** the anime, arc/season/episode, the characters on screen (names, sides, what they want), and
  where this scene sits in the storyline: what happened just before, what's at stake, how it ends.
- **Beat map in clip time, in order:** setup / dialogue lines (who says what, with times) / rising tension /
  turning point / climax / aftermath. Mark each beat's intensity (calm, building, peak) and its source scene cuts.
- **Chronological order is a rule:** cuts follow the order things happen in the episode. Never pull a fight shot
  from minutes earlier into a later moment; the story has to make sense to someone who knows the show.
- **The opening framing shots** (the dialogue and setup before the song takes over) come from the story read:
  pick the line that sets up the stakes, from the right point in the scene.
- **Long clips:** pick the stretch whose pacing fits; don't flatten the whole clip into a montage.
- **Song ↔ scene:** choose the song by the scene's pacing and story (high-intensity fights → Hanging by a Thread
  or Cassette), then line the song's own shape up with the story: its build under the rising tension, its
  climactic moment (the drop) on the story's turning point or biggest hit, its release on the aftermath. Each
  song has its own build and climax points: keep them in `songs/<Song>-map.md` (from `amv songmap`: sections,
  landings, fills, where it builds, where it peaks, usable 25-50 s windows) and reuse them.
- On the plan page, show the story read (who, where in the story, the beat map) next to the song map so the user
  can check that the moments line up.

## What the songs mean: read `songs/MEANINGS.md` before planning any edit
Confirmed with the user (Shine = regret over drug use: looking back at the wasted time, then doing it again).
Pick footage whose story matches what the song says, put key lyric words on the shots that embody them. The
same file is in AMV CONTENT/Lyrics/Song meanings.md (Drive) and in the shorts-studio repo; keep all three in sync.

## Song moods (Midnight Coup)
| Song | Feel | Good for |
|---|---|---|
| Cassette | Edgy, high energy, longer build-up into the chorus | Long tension, then a big release |
| Hanging by a Thread | Heavy, dark, high energy, short build-up, climactic chorus | Dark climaxes and fights |
| Shine | Jangly, poppy, indie (Third Eye Blind-like) over a confession of regret (drug use, wasted time, relapse) | Bittersweet looking back, "too late", escape and its cost (#5, #7) |
| Silk | Dramatic, emotional edgy riff in the chorus, big instrumental ending | Dramatic/emotional peaks, finales |
| Waterfall | Slow, atmospheric, moody, emotional chorus | Sad, quiet, reflective |

Used so far: #1 Kizumonogatari × Hanging by a Thread · #2 DARLING in the FRANXX × Waterfall · #3 Demon Slayer ×
Cassette · #4 Neon Genesis Evangelion × Silk · #5 Cyberpunk: Edgerunners 2 × Shine · #9 Bleach TYBW × Cassette · #10 Destiny No Land Beyond (game montage) × Cassette.
Lyrics files (Drive "Lyrics") list repeated choruses once and can be slightly wrong ("on my face" is sung
"IN my face" in Shine): trust what is sung, `amv align` reports the differences.

## Editing lessons (all five AMVs)
**Structure**
- Calm before the drop, hard after it. **Hold shots before the drop** instead of cutting; let the drop do the work. (#1)
- **Linear story**, especially before the drop: every shot follows the previous one in the scene. (#1, #3)
- **The drop** = where bass + guitars + kick land together, **after** the sung line. The first loud drum hit can be
  a fill (#5 switched a beat early on v1–v3). Find it from the stems (`amv songmap`), not the beat tracker.
- Intro pattern that worked (#4): the opening line on black, the subject appears exactly on the key lyric word, the
  action in real time, **black on the drum fill**, picture back on **beat 1** of the next bar.
- Song entry (#3): bring the song in on a musical event (e.g. the pre-chorus riff) **exactly on a real picture cut**
  (not on frames that still belong to the previous movement), swelling out of the scene's own audio (curved fade +
  low-pass sweep over ~2 bars). Keep the original audio fully until then.
- Dialogue-led sections (#5): the band's song clearly behind the voices, swelling into the drop. **Don't duck it**
  (#9: −6 dB dips and a near-silent opening made the song "disappear"): carve the speech band + a 2 dB dip only.
- **The drop needs a bang (#9):** if the scene is mostly talk, bring in the same fight's next clip (same anime,
  episode order) for after the drop and keep the original clip for the build. No lyrics before the drop when the
  build is dialogue-led.
  Transitions inside a dialogue section: soft dissolves, not jump cuts.
- Collages of close-ups (#5): hard cuts on the song's **8th-note grid** (quarter/eighth mix, ~0.28–0.56 s per
  shot), no talking mouths.
- **Endings:** (#9) run to the music's real end (after the final hits and the guitar bend, as the next section
  enters) with a long fade (~5 s) of the song and the last yell together, staying on the last strong clip.
  End on the music's real ending point (a final hit or a note ringing out), the fade inside it (#3).
  End on a strong image with its own motion (an eye with flames rising) rather than a black title card, which read
  as corny (#5). Don't leave empty dark shots at the end (#2).
- Holding a shot longer than the footage: frame-repeat slowdowns, with the line time-stretched (atempo, pitch kept)
  if it's in the shot so lips stay in sync. Longest still run ~0.2 s. Never a still with a push. (#4, #5)

- **Game/kill montages (#10, from the user):** every kill shot must show **the lineup** (the scope finding the
  target) for at least ~2 beats (≥ 0.8 s) before the shot. Never cut in on the kill itself; that's what makes each
  kill impressive. Kills land on drum hits after the drop; no kills (no shots fired, no lingering score pop-ups)
  in the build-up. A build-up of plain aiming is boring on its own: tighten the cuts toward the drop and end on a
  power-up moment (#10: SUPER CHARGED → Golden Gun flash on the fill's big hit → the lineup that fires on the drop).
  A tiny film grain suits an older game (nostalgia). Several songs on one clip: render all, the user picks one,
  then refine only that one (#10). **Rhythm (#10):** the kill frame (damage number / enemy reaction, not the muzzle
  flash) lands on the **snare backbeat**; find snares by spectrum on the drums stem. If the user wants exact control,
  publish a **hit marker page** (edit over the drum waveform, they press M where each kill lands; marks saved in its db,
  read with ArtifactData) and cut to their marks. Instant kills (little lineup) are fine in fills and right after a
  chorus's vocals; a Golden Gun burst on fill hits worked.

**Footage**
- Prefer the **HD episode** over YouTube clips (no burned-in subs/watermarks, more footage). Remux episode MP4s
  before seeking. A fan compilation can work if its watermark sits outside the 2.2:1 crop and you avoid its end card
  and the uploader's flash-cuts. (#2, #3)
- VIZ uploads (#9): a Subscribe end card after the story; burned-in subs sit below the crop on some uploads and
  INSIDE it on others (check each clip; `amv scan` reports y).
- Burned-in subtitles can be at the **top as well as the bottom**: crop every shot with its own source window
  (`win`). `amv scan` finds them; `amv qa` checks every window. (#5)
- **Seek rule:** ffmpeg lands on the first frame at or after `-ss`. Start a shot **half a frame early** after a
  source cut, and never let a shot run past its next cut (`amv qa` checks both). (#5)
- AV1/VP9 sources: transcode once to H.264 (`-c:v libx264 -g 15 -crf 14`) before seeking. 4:3 sources: scale to
  1920×1440 and pick the 2.2:1 crop row per shot (`sy`). (#3, #4)
- Frame rate follows the source (24 fps for 23.976 sources, 30 fps for 30 fps sources; 24 made fast motion judder).

**Audio**
- **Never mix the anime's music (score) with the band's song.** Use a riser, or strip the score with demucs. (#1–#3)
- **Every visible line of dialogue needs its audio**; keep shots around dialogue in real time so lips stay in sync.
  Same for yells and screams in fights. If a mouth moves on screen, include the line or cut before it. (#2, #3)
- Mix dialogue by **carving the speech band out of the song plus a small dip (2.5 dB)**, not a big duck. (#2)
- Keep the fight's own yells and impacts (demucs drums/vocals stems) under the build; it motivates the
  transition. Score ("other" stem) never under the band. (#3, #4)
- **Dialogue chain that works (#5):** demucs **htdemucs_ft** vocals → **DeepFilterNet3**, **no gate** (a gate
  made an audible hole). Where a **sung insert song** sits under a line: **BS-RoFormer** for that window →
  DeepFilterNet with `atten_lim_db=15`; level-match each line separately; don't extend a piece across a pause.
  `amv dialogue` does this. Verify by transcribing the **final mix** with Whisper (`amv qa`).
- **No gate, no squash (#9):** DeepFilterNet at full strength works like a noise gate (digital silence between
  words, hard stop after the last word). Cap it (`chain.df_atten_lim_db: 14`), give each line a natural tail
  (`chain.tail` + `audio.dialogue_tail` ≈ 0.55 s), and no compressor on the dialogue bus (`dialogue_fx` = light EQ).
- **Place lines on the voice envelope, not Whisper's word times** (#9: up to 0.7 s early on a dub line).
- Master **−14 LUFS, −1 dBTP** (two-pass loudnorm).
- Demucs stems are **44.1 kHz** while the songs are **48 kHz**: index stems with their own sample rate. Lead
  guitars leak into the vocal stem (an "instrumental" outro may look sung). (#4)

**Text**
- Lyrics: style matches the footage. Dark fights: small (well under half the frame), gritty and worn, not
  white/poppy, no 3D/echo effects (#3). Eva title cards: squeezed heavy Mincho, corner blocks, black title-card
  frames, a big hit (#4). Cyberpunk HUD: Rajdhani caps, yellow + cyan offset shadow, glitch-in (#5).
  Unbounded + difference blend worked once on a calm edit (#2).
- **Lyric sync:** align per line in tight windows (MMS_FA), snap to vocal onsets (≤150 ms), check on a
  spectrogram; start the word's animation **2 frames before** the sung onset so the clean word lands on it.
  Whisper word times alone were 0.4–1 s off. (#2, #5)
- Words behind a character only where the cutout is stable and the word stays readable (#2; `legacy/segment.py`).
- Dialogue captions: typed out / word by word, lower area, cleared before the next line. Bilingual vertical
  Japanese columns worked on #3.
- The user may stage words very precisely (which word, where, size, fade): keep every block/word independently
  stageable (the spec's `lyrics` blocks).

## How an edit is built (technical)
- Master 1920×1080 with a **2.2:1 picture (1920×874 at y=103)** and bars → the **zoomed 9:16** (picture scaled to
  1440 wide, cropped to 1080, blurred text-free background). Only the zoomed 9:16 is sent and posted.
- Everything is in **song time**, snapped to frames; shots rendered separately, transitions as their own clips,
  joined frame-exact (`amv/engine.py`). Text composited per frame with PIL (`amv/styles/*`).
- Fonts (Google Fonts, `/opt/amv/fonts`): Anton, Special Elite, Dela Gothic One, Space Mono, Shippori Mincho B1,
  Unbounded, Instrument Serif, Rajdhani.

## Repo map
- `amv/engine.py` render engine (amvlib): shots, grades, fx (flash, rgb, punch, shake, impact, duotone, negative,
  strobe, glow, trail, lift, black, freeze, `win`, `src`, `sy`), transitions, `vertical_zoomed`.
- `amv/spec.py` + `specs/*.yaml` the **edit spec** (one per AMV; `specs/amv05_shine.yaml` is the reference and
  `specs/README.md` documents every key). `amv/build.py` the generic build.
- `amv/analyze/` `songmap.py` (sections, landings/drop, fills, 8th grid), `align.py` (lyrics), `clipscan.py`
  (cuts, burned-in subs, transcript, contact sheets, sung insert detection).
- `amv/dialogue.py` dialogue chain · `amv/qa.py` automatic QA · `amv/plan.py` plan page · `amv/drive.py` Drive ids.
- `amv/styles/` text styles (`hud` = #5, `tybw` = #9 Bleach title cards, `destiny` = #10 simple game-UI caps). Older looks are in `legacy/build_amv0*.py` (port when reused).
- `guides/` the per-AMV guides (#1–#5, #9, #10) and `youtube-download.md`. `legacy/` the original build scripts.
- `scripts/setup_env.sh` installs everything (the cloud environment runs the same steps).

## Commands
```
python -m amv fetch song Shine work/amv06/src            # songs/lyrics by name; any Drive file by id
python -m amv songmap work/amv06/src/Shine.wav work/amv06/songmap --from 140 --to 185
python -m amv align work/amv06/src/Shine.wav work/amv06/src/Shine.md work/amv06/align --from 164 --to 183.3
python -m amv scan work/amv06/src/clip.mp4 work/amv06/scan/main
python -m amv dialogue specs/amv06_x.yaml
python -m amv plan specs/amv06_x.yaml --songmap work/amv06/songmap --scan work/amv06/scan/main
VER=v1 python -m amv build specs/amv06_x.yaml            # video text audio mux
python -m amv qa specs/amv06_x.yaml --ver v1
```
Long steps (demucs, RoFormer, renders): run them in the background and keep working. CPU only: htdemucs_ft ≈
2 s per audio second per model on 4 cores when nothing else runs (it's a bag of 4); RoFormer ≈ 1 min per 6 s.

## Delivery
- Send the zoomed 9:16 MP4 in the chat (SendUserFile) after QA passes.
- FINISHED AMV upload: the Drive connector can upload only up to ~10 MB from the cloud (the #5 final is 13.8 MB).
  If the user's computer is connected (Remote Control), copy `<Anime> x <Song>.mp4` into their Google Drive sync
  folder's `AMV CONTENT/FINISHED AMV` there. Otherwise give them the file to drop in themselves.
- YouTube blocks cloud servers: run yt-dlp on the user's computer via Remote Control (guides/youtube-download.md),
  then upload/copy the clip to AMV CONTENT/AMV Clips (or straight into the session).
- After approval: write `guides/amv-NN-guide.md` (same layout as the others), add new lessons to this file, commit,
  push, and mirror the guide + README to Drive "Project files" when possible.
