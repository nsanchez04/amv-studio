# AMV #3: Demon Slayer (Tengen Uzui vs Gyutaro) × "Cassette"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Cassette" |
| Anime | Demon Slayer, Entertainment District arc: Tengen Uzui vs Gyutaro (YouTube compilation "The Flashiest Battle", 1080p30) |
| Length | 48.9 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **30 fps** (the source is 30 fps; 24 fps made fast motion judder) |
| Text | Japanese + English dialogue subs, gritty one-word lyrics with Japanese kanji accents |
| Title | "The Score Is Complete." |
| Final | v4 (v1: song too early, AI-looking slow-mo, giant poppy lyrics; v2: song on the riff, new type; v3: smaller gritty lyrics, real ending; v4: riff swells out of the fight) |

## Source notes
- The clip is a fan compilation: a **"Marín Kitagawa" watermark** at y=38–84 (the 2.2:1 crop removes it), a **CapCut end card** at ~144 s (never use the last second), and the uploader's own flash-cuts (386 scene changes). No burned-in subtitles.
- AV1 WebM: transcode once to an all-keyframe-ish H.264 intermediate (`-g 15 -crf 14`) before seeking.
- Its audio is the anime's own (Japanese dialogue + score + effects). Demucs: vocals = dialogue/yells, drums = impacts/foley (checked: no steady beat, so it's not the uploader's music), other = anime score (dropped).

## Sync and song section
- Song plays from **1:07.86** (the pre-chorus riff) to **1:47.55**.
- **0–9.2 s: no song at all.** The scene plays in real time (source 5.9 → 15.1) with all of its original audio: Gyutaro's 「筋肉で無理やり心臓を止めてやがったな」, then Tengen's 「譜面が完成した!」 and 「勝ちに行くぞ!」.
- **The riff enters on the cut after Tengen's leap** (source 15.10, out 9.20), not on the streak frames before it (that read as "song before the cut").
- **The riff swells out of the fight** (v4): it starts 12 dB down and low-passed (450 Hz), swells on a curve (slow, then fast) while the filter opens to 19 kHz, reaching full at song 1:12.33 (the manga-panel clash, two bars later). No flash on that cut.
- **Drop = 1:21.52**, the hit after the drum fill, on the blue Tengen/Gyutaro clash. "Fields of us" ×2 follows.
- **Ending:** "DAY" holds over Gyutaro's head against the sun until the **A♭7 hit (1:44.28)**; cut to the two heads side by side; punch in on Gyutaro on the last big hit (1:46.13); everything fades over the guitar's A♭ bend/vibrato and ends as it settles (1:47.55), just before verse 2 (bass moves to C♯ at 1:47.59).

## Structure (all in story order, all real speed)
1. **Opening (0–9.2):** Tengen dashes in → the wide standoff (Gyutaro's line) → Tengen's bloody grin, "The score is complete!" → "We're going to win!". Cold grade.
2. **Pre-chorus riff (9.2–22.9):** Gyutaro's blood sickles → snap-zoom into Tengen's eye → his "score" vision (cyan) → the charge → manga-panel clash → explosion → Gyutaro blasted onto the wall → he dives back → Tengen swings → white flash. Colour "ignites" across the section; medium pace, faster on the drum fill (inverted frames, strobe).
3. **Chorus A (22.9–36.5):** the blue clash on the drop, Tengen vs Gyutaro all-out (roars, snarls, clashes, explosions), Gyutaro's eye on "DAY".
4. **Instrumental gap:** Tanjiro joins: charge, gritted face, slash, mid-leap scream.
5. **Chorus B:** Tanjiro's eye → grip → Hinokami → roar → blade into the neck on "AIR" → Zenitsu's lightning → Inosuke → the double decapitation on "TO DAWN" → the heads fly → Gyutaro's head against the sun on "A NEW DAY".
6. **Ending:** see above.

## Effects
- From #1: flashes (white/orange/red/cyan), RGB split, punch zooms, decaying shake, glow, fire grade, xfade transitions.
- New: **impact frames** (red/black posterise, Maki ref), **duotone frames** (navy/orange, Cyber/Toji ref), **negative flashes**, **strobe**, a motion trail on the neck shot, `lift` (gamma) for dark held shots, `ignite` grade with explicit start/end levels so colour climbs across many shots.
- **No motion-interpolated slow motion.** minterpolate looked "AI-ish"; real speed only (0.9× frame-repeat at most).

## Text
- **Dialogue subs:** the original Japanese as a **vertical column** on the right (Dela Gothic One), each character popping in as spoken, with a speaker-coloured offset shadow (green Gyutaro, red Tengen); long lines wrap into columns right-to-left. English **types out** below in Space Mono Bold caps with a blinking cursor in the speaker's colour.
- **Lyrics (gritty, v3+):** one word at a time, Anton, **max ~520 px wide** in the 1440 px vertical window (≈37% of v1/v2; v2's near-full-frame words were "way too big"). **Distressed bone ink** (#DED5C4): rough edges, worn blotches, speckle, scratches, uneven tone, a dark worn keyline + shadow so it reads on bright frames. Texture re-rolls every 3 frames ("boil") with ±2 px print jitter; words enter with a 2-frame red misregistration. Small words (of/in/the/a/to) in a worn lowercase typewriter face (Special Elite). Shake on FIELDS/DAY.
- **Kanji accents (the user loved these):** red vertical kanji stamped in one character at a time beside DAWN 夜明け, AIR 空, DAY 新しい日; the word steps left to make room.
- Rejected: white Unbounded with difference blend (fine on #2, too clean here), RGB ghosts + glitch-in + scale pops (too poppy/cartoonish), the 3D echo outlines on AIR ("AI-ish"), a white impact card, kanji hidden behind full-width words.
- Rendered with PIL per frame onto the decoded picture (`build_amv03_v4.py add_text`, `grit.py`), not drawtext.

## Audio mix
- 0–9.2 s: the anime's full audio, normalised to −16 dB RMS, 60 ms tail fade at the cut.
- Under the riff: each shot's **own** drums stem (impacts) and vocals stem (yells) in real time, pushed up (+5/+4 dB, plus up to +6/+5 dB more while the riff is still quiet) so the fight carries the swell; song −3 dB; everything hands back to the chorus balance over the last bar of the fill.
- After the drop: drums stem −23 dB, yells −22 dB under the band, yells only on shots with an open mouth (checked: every such shot has voice energy there). Anime score never under the band.
- Master −14 LUFS, −1 dBTP (two-pass loudnorm).

## Lessons (new on #3)
- **Bring the song in on a musical event the viewer can feel (the riff), on a real picture cut, and let it rise out of the scene's own audio** rather than slamming in. Keep the original audio until then.
- **Anchor the song entry to the actual cut, not to frames that still belong to the previous movement.** Check it frame by frame.
- **Keep the fight's own yells and impacts under the build**; it makes the transition feel motivated.
- **No interpolated slow motion** (reads as AI). Real speed, story order.
- **Linear story, especially before the drop.** Every shot should follow the previous one in the scene; no clips out of order.
- **Lyrics should match the footage's mood:** small (well under half the frame), gritty, not white/poppy, no 3D effects. Japanese kanji accents are a keeper.
- **End on the music's real ending point** (here the A♭ vibrato), with the fade inside it, not on an arbitrary fade.
- Fan compilations work but need a watermark check, the end card avoided, and the uploader's flash-cuts taken into account.

## Tools / files
- `build_amv03_v4.py`: the final build (shot list, original-audio opening, riff swell, fight-audio mix, PIL text). Run `python3 build_amv03_v4.py video text audio mux`.
- `amvlib.py`: render engine (shots, grades, effects incl. impact/duotone/negative/strobe/lift/trail, transitions, zoomed 9:16 with a text-free blurred background).
- `grit.py`: distressed text rendering (rough edges, wear, boil, ink, keyline).
- `align.py`: MMS_FA forced alignment on the vocal stem + onset snap.
- Fonts: Anton, Special Elite, Dela Gothic One, Space Mono Bold (Google Fonts TTFs from raw.githubusercontent.com/google/fonts; fontsource woff for Latin-only).
