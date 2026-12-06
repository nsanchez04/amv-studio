# AMV #4: Neon Genesis Evangelion (EVA-01 berserk vs Zeruel) × "Silk"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Silk" |
| Anime | Neon Genesis Evangelion, episode 19: EVA-01 awakens, goes berserk and devours Zeruel (64 s YouTube clip, 1440×1080 4:3, 23.976 fps, no dialogue, no logo/subs) |
| Length | 42.0 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **24 fps** |
| Text | Lyrics only, in **Evangelion title-card typography** (no dialogue in the clip) |
| Drive name | `Neon Genesis Evangelion x Silk.mp4` |
| Final | v7 (v1 → v7 were all about the first 7 seconds; everything from the grab onward was approved from v1) |

## Song section
- Plays from **0:26.96 to 1:09.00** of the WAV: the second half of the verse into the **first chorus**.
- The outro (2:24–3:42) was considered but is **fully instrumental**: the "vocals" demucs finds at 3:12–3:35 are a lead guitar leaking into the vocal stem. Lyrics of the last sung chorus end at 2:21.
- **Drop = 0:42.96** (chorus drums slam in, just before "moths" 0:44.32).
- Ending: the held "lie" (1:06.67 → 1:08.98) on an end title card, audio fades 1:07.70 → 1:09.00 (verse 2 starts under it at ~1:07.5).
- Lyric words: torchaudio MMS_FA on the vocal stem, chorus re-aligned in short windows (scores 0.2–0.4), cross-checked with Whisper.

## Structure
1. **Intro (final, v7):** quick 0.3 s audio fade-in on **black**. "THE PASSERBY / OPENS THEIR" builds word by word (title-card block, middle-left). On **"eyes" (0:31.17)** those lines fade out over 0.25 s and **EYES** appears **centred, larger** (240 px, ~⅓ of the width), over Unit-01's face, which appears **with no fade, eyes still closed** (src 0.36). The eyes open **in real time** (src 0.892 → song 0:31.70). On the **drum fill** right after "eyes" (0:32.33) the whole screen goes **black**; on **beat 1 (0:33.46)**, when bass and guitars come back with "yeah", it cuts to the hand grabbing Zeruel's blade-ribbon (src 1.72, the hand swinging into frame).
2. **Build (verse, night grade):** "full of light, full of light" on the grab and sparks → Zeruel's mask, the rip → EVA leaps → Kaji in the watermelon field with the giants behind the trees (calm human beat before the drop; 0.833× by frame repeats).
3. **Chorus (berserk grade, all in story order):** the grab/tear on the drop (white flash, RGB, shake) → MOTHS TO A FLAME (tearing, impact frames) → LIKE PAWNS TO THE KING (the jaw scream, red flash) → THE WEIGHT OF THE EARTH (dragging the Angel, red concentric shot) → FALLING THROUGH THE SILK WEB LIE (in the mist, crouched over the prey) → AND HERE'S TO THE HEART (devouring) → the eyes flare → MARROW AND BONE (green eye, eating) → IT'S ALL THAT REMAINS (the Angel's bloody remains) → FALLING THROUGH THE SILK… (rising in the mist) → **end title card** "FALLING THROUGH / THE SILK / WEB LIE".

## Text: Evangelion title cards (the user LOVED this: "very 90s", the font, the approach)
- Font: **Shippori Mincho B1 ExtraBold**, **squeezed horizontally to 62 %**, warm white (#F6F2EA), soft dark shadow. Closest open font to Eva's Matisse EB.
- Lyrics build **word by word as blocks in the corners** (rotating tl / tr / bl / br), mixed sizes (key word L, small words S), left- or right-aligned to the corner; one-frame flicker in, hard cut out. Nothing centred except the intro EYES.
- **Full-black title-card frames** (4 frames) cut in on KING, MARROW, AND BONE, REMAINS; an **end title card** holds the last line.
- Sizes: XL 240, L 172, ML 142, M 112, S 84 (picture area 1440×874 inside the 1920×1080 master).
- **No kanji in the final** (removed at the user's request; v1 had 光 炎 心 王 骨 糸). Japanese lettering is liked but must not become a trademark of every video.

## Picture / effects
- 4:3 source scaled to 1920×1440; the 2.2:1 picture is cropped per shot (`sy`, default row 283; last shot 470 to keep EVA in frame).
- From #1/#3: flashes, RGB split, punch zoom, shake, glow, impact frames (red/black posterise), negative flashes.
- New: **Eva duotone** frames (purple #24083A / acid green #96FF46), `night` and `berserk` grades, black frames (`black=1`), freeze-frame support (`freeze=1`, not used in the final).
- **No motion interpolation.** Slight slowdowns only by frame repeats (Kaji 0.833×).

## Audio
- Song only, 0.3 s fade-in, the verse/build 2 dB down coming back over the last bar before the drop.
- Under it: the clip's **drums stem** (impacts, crunching) and **vocals stem** (EVA's roars) per shot in real time, −24 / −21 dB. The clip's "other" stem is tonal (score) → never used.
- Master −14 LUFS, −1 dBTP (final measured −14.1 LUFS, −2.3 dBTP).

## Lessons (new on #4)
- **Era/show-specific typography is a winner**: borrow the show's own design language (Eva's title cards). Keep experimenting with font shapes, styles and especially placement (corners, edges, stacked, off-centre) every edit.
- **Don't hold a still frame with a slow push**: the push on a frozen frame steps by pixels and reads as "weird clipping". Use real footage; if a moment must be longer, use the anime's own static frames without a push, or rework the timing.
- **Intro pattern that worked:** the opening line on black, the subject appears exactly on the key word, the action happens in real time, **black on the drum fill**, back in on **beat 1** of the next bar. Find the fill and beat 1 from the separated stems (drums rest, bass+guitar re-attack), not from the beat tracker alone.
- The user can ask for very precise word-level staging (which words fade, where the key word sits, its size). Build text code so each block/word can be staged independently.
- **Demucs writes stems at 44.1 kHz** while the songs are 48 kHz: always index a stem with its own sample rate.
- Check what an "outro" really is before planning on lyrics: lead guitars leak into the vocal stem.
- Kanji/Japanese lettering: occasional, not every video.

## Files
- `build_amv04.py`: the final build (v7). Needs `amvlib.py` (the updated engine below) next to it and the fonts. Run `python3 build_amv04.py video text audio mux`.
- `amvlib.py` (updated): adds `set_fps()`, per-shot crop row `sy` / `SRC_Y` for taller sources, `freeze=1`, `black=1`, `duo_c` duotone colours. Backwards compatible with the AMV #3 build.
- Sources: clip Drive id `1btxLgO0Kdjk-6frAD2UCTiK9FVqCKDFA` (AMV Clips), song `1Xan7t3Mdw_hxBsNVwEK0B8V_Ks6cx6_2` (Midnight Coup Songs). Prep: scale the clip to 1920×1440 H.264 (`-g 12 -crf 14`), demucs htdemucs on the clip audio and on Silk.wav.
