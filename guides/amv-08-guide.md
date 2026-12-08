# AMV #8: Kizumonogatari (the sunrise: Araragi burns) × "Silk" (the outro)

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Silk": the **instrumental outro** (the build + the big instrumental ending) |
| Anime | Kizumonogatari I: Tekketsu, the sunrise scene (Araragi among the crows, the sun breaks through, he bursts into flames, runs, leaps and falls burning across the rooftops; the crows fly off into the light) |
| Length | 54.2 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **24 fps** (source is 24 fps) |
| Text | **None**: the outro has no sung words and the clip has no dialogue |
| Final | v1, approved as is (`Kizumonogatari x Silk.mp4`) |

## Sources
- Clip `This vampire story will end badly ｜ Kizumonogatari Movie I： Tekketsu [DEv4lljVIEI].mkv` (AMV Clips, Drive id
  `1xHt3cGTPHahghMwTxAmtABWrFV2wlN4P`): 1920×1080 H.264 24 fps, 122.7 s. The movie's own picture is **2.2:1 at y=102**
  (exactly our master: `sy: 102`, nothing lost). No subtitles. Avoid: the Wakanim logo (4–12 s), the French title
  cards (81–90.5 s) and the 傷物語 end card (114.7 s on).
- Same clip as #1 (which used a 24.6 s cut around the ignition). This one tells the whole arc: dawn, eye, ignition,
  the rooftop fall and the aftermath.
- Song `Silk.wav` (`python -m amv fetch song Silk`).
- **Why this clip** (chosen from AMV Clips for "a climactic resolution that fits a long guitar build into a big
  instrumental finale"): its scene IS a long build into fire, almost wordless. Runner-up: Demon Slayer (Tengen/Tanjiro
  vs Gyutaro): the most literal resolution (the beheading), but #3 already cut that exact fight and it has no calm
  stretch for a build. Also considered: the Cyberpunk Edgerunners 2 ending (#5, subtitled dialogue), Eva vs Zeruel
  (#4 is already Silk).

## Song section
- Plays **2:48.716 → 3:42.90**. The vocals end at 2:23.2 ("silk web lie"); 2:24.0–2:48.7 is a drum-led stretch.
- **2:48.716**: the riff hit after a 1.8 s kick pause (drum roll, no kicks) = the song entry, on the first picture.
- **Bar = 2.9096 s** (82.5 bpm; the songmap "period" 0.3636 is an 8th). Bar 1s from 2:48.716 match the kicks:
  3:00.36 (drum return after a fill), 3:06.18, 3:09.08, **3:12.00**, 3:32.38, **3:35.27**.
- **The build = bars 0–8**: the lead guitar swells in the vocal stem from −70 dB to −20 dB (Whisper hears no words:
  it's lead guitar leaking into the vocal stem).
- **The landing = 3:11.993** (bar 8): the lead at full level, the big instrumental ending. The fill 3:11.1–3:11.7 is
  before it.
- **The final crash = 3:35.27**, exactly 8 bars later (last kicks 3:35.27/3:35.33), then bass + guitars ring out; fade
  3:39.6 → 3:42.9 inside the ring (guitars −31 dB at 3:42.3).

## Structure (all real speed, story order)
1. **Build 1 (4 bars, cold grade):** storm clouds → crows in the tree's shadow (`lift`) → Araragi among the crows →
   the flag → a crow on the horizon → crows lined up (on the fill). One shot per bar, then three in the last bar.
2. **Build 2 (4 bars, `ignite` 0 → 1 as the lead swells):** the sun behind the clouds (drums back) → Araragi's horror
   → the sun breaks through → he shields his eyes (his yell from the clip's vocal stem) → the scene's own white flash
   → ~1 s of black → **the eye opens** (bar 6) → Araragi in the light, his **hand catches fire on the drum fill** (bar 7).
3. **The landing (3:12.0):** white flash, he bursts into flames. Then 8 bars of the fire in story order, cut on the
   quarter grid (0.3–2.2 s): crows' wings, the far burning figure, the wide with the tower, the screaming close-up,
   running through the crows, the crow close-up, the fire trail, the burning figure, crows in silhouette, burning
   close-up, overhead leap, the fireball by the building, the glass, the sky, the scaffolding, the crash (7 frames,
   orange flash), flying, **falling across the rooftops** (3.6 s, through the fill).
4. **Final crash (3:35.27):** his burning arm slams onto the roof (white flash + shake).
5. **Aftermath over the ring-out (6.4 s):** the city, crows lifting off into the sunbeams, the light swelling. Ends
   on the bright sky with the birds still moving; no black card.

## Picture
- Grades: `cold` (build 1) → `ignite` with per-shot `ig` ranges (build 2, colour climbs back) → `fire` → `light`
  (aftermath: `eq=contrast=1.04:saturation=0.92:gamma=1.03`, `colorbalance=rh=0.03:bh=-0.02`, plus glow).
- Kizu's fire scenes **flicker**: `amv scan` lists hundreds of "burst" cuts there. They are not cuts; find the real
  shot changes on a dense (4–8 fps) contact sheet.
- The 7-frame crash shot (95.715–96.007) and the sliver shots are sized in frames, not beats.
- QA caught one stray frame at the end of the final-hit shot (the next scene began at 104.174): source start moved
  102.88 → 102.86 so the shot ends on 104.125.

## Audio
- Song at full level from the first frame (fade-in 0.02 s: it starts on the riff hit).
- Under the fire: the clip's **vocal stem** (Araragi's screams + the fire roar) per shot in real time, −14 dB vs the
  music in the landing → final-hit window. The clip's score ("other" stem) never.
- Master −14 LUFS, −1 dBTP (final −14.1 LUFS, −4.8 dBTP).

## Lessons (new on #8)
- **Instrumental sections:** the vocal stem can hold the lead guitar (−20 dB in Silk's outro). Run Whisper on it: no
  words → instrumental → no on-screen text.
- **Bar-grid the whole section from the stems** and check bar 1s against kick onsets: Silk's landing and final crash
  sat exactly 8 bars apart, which set the whole edit (ignition on one, the impact on the other).
- **A 4:3/letterboxed check first:** `cropdetect` showed the movie is already 2.2:1, so no reframing was needed.
- Effects-heavy animation (fire, particles) floods `amv scan` with burst cuts: dense contact sheets decide.
- Reusing a clip from an earlier AMV is fine when the new cut tells a different/longer part of the scene.

## Files
- Spec `specs/amv08_silk.yaml` (the whole edit). Build: `VER=v1 python -m amv build specs/amv08_silk.yaml`.
- Work dir `work/amv08/` (git-ignored): `src/kizu.mkv`, `src/Silk.wav`, `songmap/`, `scan/main/` (stems), `v1/`, `out/`.
