# AMV #6: AnoHana (Menma's goodbye) × "Waterfall"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Waterfall" |
| Anime | AnoHana: The Flower We Saw That Day, the hide-and-seek finale (English dub): "Menma! We found you!" |
| Length | 47.1 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **30 fps** (source is 30 fps) |
| Text | Dialogue captions + lyrics in **"Menma's letter"** handwriting (Klee One), one kana line at the end |
| Final | v2 → `AnoHana x Waterfall.mp4` (v1: first cut; v2: music at one level, no first "oh", lyric onsets re-read, pen lands on the onset) |

## Sources
- Clip `Menma's Goodbye (English Dub).mp4` (AMV Clips, Drive id `1ePnx6qyYNV8bKydexWIqX8f2XkhRt1X2`): 1920×1080 **AV1**, 30 fps, 58.8 s, no burned-in subs. Transcode to H.264 (`-g 15 -crf 14`) before seeking. The anime's **sung insert song** plays under almost every line from 20 s on.
- **Stray frame:** source 33.10 is ONE frame of a wide shot between Tsuruko's shot and Menma at the tree. The tree shot starts at 33.117.
- `amv scan` merged the quick cuts at 2.9–5.8 (Tsuruko, Anaru, Yukiatsu) into one "scene" (reported as bursts). The plan stills caught it.
- Song `Waterfall.wav` (id in `amv/drive.py`).

## Song section
- Plays **3:39.93 → 4:27.00**: the end of the bridge, the 3rd chorus and the held "Oh / I can see for miles" under the dialogue, then the **final chorus from 4:10.30** ("And the waterfall"), "What I **found**" (4:20.45, held to 4:23.6), and the **guitar outro** (drums and bass stop at 4:23.85).
- No drop in the usual sense: the band is full the whole way. The structure is the dialogue, the chorus and the quiet outro.
- Ending: the video ends at 4:27.00 inside the guitar outro (the guitar keeps going), with a 1.1 s fade.

## Structure
1. **Goodbyes (0–30 s), real time, soft 0.35 s dissolves:** Yukiatsu yells "We love you more than we can ever say!" → Menma's eyes → Jintan "Thank you for granting my mom's wish." → Menma by the tree, "I love you, Menma." → Menma turns to the tree ("I don't wanna go, but I gotta… I gotta go to heaven after this.") → Jintan's back → Poppo and Anaru ("I wanna play with you again.") → Tsuruko and Yukiatsu ("That's why I gotta reincarnate.") → Menma sobbing at the tree ("I'm so glad…").
2. **Final chorus (4:10.30):** white flash onto her glowing hand → Jintan "All together!" (the full held yell, to source 43.2) → the five of them → their backs in the light, "Menma! We found you!", running straight into the sung "what I found".
3. **Ending:** cut to Menma on the sung **"found"**. The band stops, and in the guitar outro she says "You really found me." and dissolves into the scene's own white light. No title card.

## Text: "Menma's letter"
- Lyrics in **Klee One SemiBold** (a pen-on-paper hand), **lowercase**, warm paper-white `#FFF8EC` ink with a soft sky-blue `#8EC5F2` glow and a faint dark edge. Each word is **written in left to right**. Blocks dissolve upward with a little blur. FOUND and the kana stay and fade with the white.
- **The pen stroke ENDS on the sung onset** (2 frames before it, ≤0.2 s stroke). v1 started the stroke on the onset and finished up to 0.34 s late: the user read it as out of sync. `not_before` (song time) stops a stroke starting before its picture cut.
- Placement per shot: top right (Tsuruko/Yukiatsu, the wide), bottom left (the glowing hand), beside Jintan's head on the left, top left (the backs), left sky beside Menma. Small tilts (−3…+2°).
- **Kana once:** めんま、みーつけた ("Menma, found you") handwritten slowly under FOUND at the end (user approved; Japanese only occasionally).
- Captions: Klee One 44 px, lower centre, word by word. Menma's sobbed line at 33 s has no caption (unclear even to Whisper medium).
- No first "oh" (user: removed).

## Lyric timing (sung, from the vocal stem's pitch + energy)
i 243.30, can 243.54, see 243.80, for 244.36, miles 244.72 · and 250.39, the 250.87, waterfall 251.21 · takes 252.77, me 253.20, back 253.44 · see 254.36, your 254.69, face 254.97 · in 255.70, the 255.92, light 256.29 · all 256.80, my 257.22, days 257.76, **celebrating** 258.03 · what 259.38, **I** 259.61, found 260.45.
- MMS alignment in Whisper-found windows put "takes" on the "fall" of waterfall (0.95 s early) and the "celebrating / what I" line a syllable late. Counting syllables on a pitch (pyin) + RMS plot fixed it. The sung text differs from the file: "celebrat**ing**", "what **I** found".

## Picture
- 30 fps, 2.2:1 crop, grades `memory` (slightly cool, −10% sat) before the chorus and `summer` (+8% sat, warm highlights) after, soft glow on the hand, backs and ending.
- Real-time block before the chorus anchored on it: `M_IN = CHORUS − (36.817 − 16.083)`; every shot in it is `M_IN + from − 16.083`, so lines stay lip-synced.

## Audio
- **v2 (approved): the band at ONE level the whole way** (they talk through the entire clip). No −10 dB opening, no dip under lines, a light speech-band carve (−4 dB @ 2.3 kHz, −2 dB @ 1.1 kHz), and a **+1.5 dB push at 3:58.95** where the vocals return. v1's −10 dB opening + 2.5 dB dips read as "the music drops every time they talk".
- Dialogue +4 dB over the carved band (+7 dB on "That's why I gotta reincarnate", which sits under the sung "I can see for miles"), +5 dB in the outro.
- Dialogue chain: htdemucs_ft → DeepFilterNet3 for the clean lines. **BS-RoFormer** windows [20.40, 37.10], [40.25, 43.30], [44.90, 47.70] for everything over the insert song, plus a **room tail** (`roformer_tail_s: 0.25`, gain 0.45): RoFormer left 80 ms digital-silence holes inside a word.
- Master −14 LUFS, −1 dBTP.

## Lessons (new on #6)
- **Dialogue all the way through → keep the band at one level.** No quiet opening and no ducking; carve the speech band lightly, lift a single masked line instead of dipping the music.
- **Lyric write-in animations must END on the onset**, not start there.
- **Check lyric times against syllable count on a pitch/energy plot**, not only MMS: Whisper-chosen windows can shift a whole line by a syllable.
- `amv scan` can merge quick cuts (bursts) into one scene, and a source can hold a single stray frame at a cut: read the plan stills and QA cut sheets frame by frame.
- A held yell can outlast Whisper's line end: extend the piece while the mouth is open.
- Build one thing at a time (`amv build` now locks its version folder). Batch fixes, then one clean build.
- Cloud setup: download.pytorch.org is blocked; `setup_env.sh` falls back to PyPI `torchaudio==2.11.1 --no-deps`.

## Files
- `specs/amv06_waterfall.yaml` (the edit), `amv/styles/letter.py` (Menma's letter), `amv/dialogue.py` (RoFormer room tail + cache).
- Build: `VER=v2 python -m amv build specs/amv06_waterfall.yaml` then `python -m amv qa specs/amv06_waterfall.yaml --ver v2`.
