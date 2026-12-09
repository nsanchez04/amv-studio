# AMV #9: Bleach: Thousand-Year Blood War (Ichigo's Bankai → the Getsugatensho, vs Yhwach) × "Cassette"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Cassette" |
| Anime | Bleach: Thousand-Year Blood War, Part 4 "The Calamity": two VIZ clips of the same fight, in episode order: "Blood Chains Ichigo" (the build) and "Ichigo Unleashes His Getsugatensho" (after the drop) |
| Length | 58.5 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **24 fps** (sources 23.976) |
| Text | Dialogue captions with the speaker + chorus lyrics in a **TYBW title-card** style (`amv/styles/tybw.py`) |
| Final | v4 (v1: original clip only; v2: Getsugatensho fight after the drop, song up under voices; v3: end on the TENSHO scream; v4: long fade to the verse entry, no pre-drop lyrics, Rukia's lines, captions on real onsets, new dialogue chain) |

## Sources
- `Blood Chains Ichigo (ENGLISH DUB) ｜ BLEACH： Thousand-Year Blood War - The Calamity ｜ VIZ.mp4` (Drive
  14SvwLlyIxkMh6LdNteKx-5SjwwcPYNQ4): VP9 1920×1080, 76.4 s; story 0–63.19, VIZ end card after. Subs + © below the
  2.2:1 crop. Story read: `clips/bleach-tybw-calamity-blood-chains-ichigo.md` (Drive Clip notes).
- `Ichigo Unleashes His Getsugatensho ｜ ... ｜ VIZ.mp4` (Drive 1cw1A5mc7xr5fRq_izZhEUv0f7M9Y3AQ_): VP9, 97.7 s; story
  0–84.6, end card after. **Its subs sit INSIDE the crop (y 854–1012)**: every shot uses window `gtop` [25, 0, 1870, 850].
  Constant flash animation (dozens of 1–4 frame "burst" cuts): pick moments, not shots.
- Both transcoded to H.264 (`-c:v libx264 -g 15 -crf 14`). A third clip (Ichigo vs Yhwach) was in Drive but the user
  asked for only these two.

## Song section
- Song 49.05 → **107.55** (song map: `songs/Cassette-map.md`).
- 49.05–55.05: end of verse 1a under Yhwach's opening lines (song at −10 dB). **55.05** beat 1 after the fill: the
  Bankai silhouette, song full. Verse 1b (no on-screen lyrics). 64.4–67.9: the gap ("Ichigo!", "I see.").
- **67.86–81.52: the pre-chorus riff has no sung words** (the vocal stem shows a wordless line/lead guitar): Rukia,
  Yhwach's threat, the Almighty, "To protect everyone from you" ending exactly on the drop.
- **Drop 81.52** (after the drum fill): grin → hard white flash → the Getsugatensho clip.
- Chorus ×2 (FIELDS 81.80 … DAY 89.33; FIELDS 95.18 … DAY 102.57). End at **107.55**: after the A♭7 hit (104.28), the
  last hits and the guitar's A♭ bend, as verse 2 enters (107.59).

## Structure
1. **Opening (0–6 s):** Yhwach in red, the crescent: "So it appears at last. You're finally revealing your Bankai."
2. **Verse 1b (6–15 s):** the Bankai silhouette appears on the beat, flaming feet, chains, blades, the masked face,
   Ichigo standing. No text.
3. **Gap + riff (15–32.5 s):** Orihime "Ichigo!", Rukia "I see. So this is what your Zangetsu is like.", Yhwach
   "Whatever power you may possess, I will force it to yield before me.", the Almighty's impact, the chains, Ichigo's
   face burning: "To protect everyone from you." (ends on the drop).
4. **Chorus 1 (32.5–42.5 s):** Getsugatensho clip cut on the beat (0.414 s/0.828 s): white burst, red beams, Ichigo's
   eyes, slashes, explosions, the red pillar.
5. **Break (42.5–46 s):** the blue Almighty clash → the blue explosion breaking apart.
6. **Chorus 2 (46–58.5 s):** Ichigo among the Quincy shadows, red slash, the dash; "Getsuga…" after "arms in the air";
   "…TENSHO!" from "to dawn a new DAY"; the screaming close-up held by frame repeats (0.45×) to the end.

## Text: TYBW title cards
- Lyrics: off-white **Shippori Mincho B1 ExtraBold** caps, wide tracking, a thin blood-red rule beside the block;
  each word **slashes in** (cut along a diagonal, halves slide together with a red edge over 4 frames). Small, on the
  edges, a different corner per line. Only after the drop.
- Captions: Shippori Mincho B1 Bold, bottom-left, word by word, the speaker in small red Rajdhani caps
  (YHWACH / ORIHIME / RUKIA / ICHIGO). Captions carry an optional 4th field = speaker.

## Picture
- Grades `blood` (contrast 1.06) and `ash` (Yhwach's close-ups, desaturated). Windows: `default` (centre 2.2:1),
  `high` (Ichigo's burning face), `gtop` (Getsugatensho clip, keeps its subs out).
- Drop: flash white + punch + shake + RGB split on the first Getsugatensho frame.
- The ending close-up: real time to the scream, then frame repeats (0.09 s holds), 1.6 s picture fade.

## Audio
- **Dialogue chain v4:** htdemucs_ft vocals → DeepFilterNet3 **capped at 14 dB** (`chain.df_atten_lim_db`) → each line
  keeps a 0.55 s natural tail with a cosine fade (`chain.tail`, `audio.dialogue_tail`); "Ichigo!" through BS-RoFormer.
  **No compressor** on the dialogue bus (EQ +1.5 dB at 3 kHz only).
- Song under voices: no ducking envelope; speech band carved + a 2 dB dip smoothed over 0.3 s (`dip_smooth`). Voices
  sit 2–5 dB over the carved band. Opening song at −10 dB.
- Fight audio: the Getsugatensho clip's drums stem (impacts) under the chorus, its vocals stem (+9 dB) for
  "Getsuga…" and the TENSHO scream. Never its score.
- Fade: song + scream together from 102.70 to 107.55 (power 0.9: slow at first, the last hits still heard).
- Master −14 LUFS, −1.4 dBTP (two-pass loudnorm + a limiter).

## Lessons (new on #9)
- **The user wants a bang on the drop:** a calm "talking" scene can't carry a chorus; bring in the same fight's next
  clip for after the drop (same anime, episode order), keep the original clip for the build.
- **Don't duck the song under dialogue** (v1's −6 dB dips and a −60 dB opening made it "disappear"). Carve + 2 dB.
- **DeepFilterNet at full strength is a noise gate** (digital silence between words, hard stop after the last word)
  and a compressor made every word equally loud. Cap DF (~14 dB), give each line a tail, no compressor.
- **Whisper word times can be 0.4–0.7 s early on dub lines** ("Whatever" 35.12 vs the voice at 35.86): place lines and
  captions on the voice stem's envelope.
- **A line set relative to the music under it vanishes when the music is near silent**: build now keeps the line's
  normal level when the music under it is below −40 dB.
- **Endings:** the user wants the music's real end (after the final hits and the bend, as the next section enters)
  with a long fade of song + the last yell together, staying on the last strong clip. Not a quick fade.
- **No lyrics before the drop** when the build is dialogue-led; fill the build with the scene's real dialogue only if it
  belongs there in the story.
- VIZ uploads: end card after the story; burned-in subs can sit inside the crop on some uploads (check each clip).
- Loudnorm two-pass can overshoot the true-peak target: the master now ends with a limiter.

## Tools / files
- Spec `specs/amv09_cassette.yaml` (the Hanging by a Thread plan: `specs/amv09_hanging.yaml`), style `amv/styles/tybw.py`.
- `VER=v4 python -m amv build specs/amv09_cassette.yaml` → `work/amv09/out/amv09_cassette_v4_9x16_zoomed.mp4`.
