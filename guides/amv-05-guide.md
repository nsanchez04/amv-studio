# AMV #5: Cyberpunk: Edgerunners 2 (D & Roman, the ending) × "Shine"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Shine" |
| Anime | Cyberpunk: Edgerunners 2: the ending (D and Roman, the stars, the VHS reel) + a "D (David) scene pack" for a close-up collage |
| Length | 36.6 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **30 fps** (source is 30 fps) |
| Text | Dialogue captions + chorus lyrics in **Cyberpunk HUD typography** |
| Final | v4 (v1: first cut; v2: score bleed, new collage; v3: speech-only dialogue, new ending; v4: "Look up there" fix, switch after "too late", longer grin) |

## Sources
- Main clip `D cyberpunk edgerunner 2 ending.mp4` (AMV Clips, Drive id `1bdAyNE4PgJ09MNoBCAx4783ovJnNYEB-`): 1920×1080 VP9, 111.5 s. **Burned-in English subtitles**: bottom (y≈867–970) on most shots, **top** (y≈116–224) on the wide landscape and the starry wide. The anime's **insert song (with a singer)** plays under parts of it, including under "Look up there!".
- Scene pack `D (David) scene pack Cyberpunk Edgerunners Season 2 scenes.mp4` (id `1l_FM1NDABQONU3M5FIVeT3CEOKUzVS7K`): 1280×656 AV1, 4.5 min, no subs. Transcode to H.264 (`-g 15 -crf 14`) before seeking. Some shots are pillarboxed; use full-frame ones.
- Song `Shine.wav` (id `1mmouk1TzRJOGdiGyUfEs71v78DTXb98u`).

## Song section
- Plays **2:26.66 → 3:03.30**: the drumless breakdown (bass + voice, verse 1 sung again; drums return 2:35.10) into the **last chorus**.
- **Drop = 2:44.11**, where bass, guitars and kick land, AFTER "spinning on 'cause I'm too late". The drum hit at 2:43.84 is a fill, not the drop (v1–v3 switched there and it read as too early).
- Chorus 8th-note grid: anchored on the hit at 2:50.68, period 0.27865 s (107.7 bpm). The drum onsets sit on it; the librosa beat tracker drifts.
- Ending: band stops ≈3:01.9, the held "face" rings out to ≈3:03.3.

## Structure
1. **Breakdown (0–17.5 s), dialogue, Shine low behind it.** D: "I've been thinkin'." → soft 0.25 s dissolve → wide landscape: "There was a guy with the same name as me." / "And he chose to die for 'em in the end." / "Not sure I could do that." (lines re-spaced; no mouths visible, so audio can be tightened) → close-up on the drums' return: "What do you think was goin' through his mind?" (real time) → **slow 0.8 s dissolve** → starry wide "Look up there! Think we can make it?" → the point at the star.
2. **Drop:** white flash + RGB + punch into the VHS reel (4:3 inside grey bars): "Sure we can." → D lowers his head into the grin → "I'll see you around, Roman!" → the grin holds.
3. **D collage (scene pack):** 13 close-ups, hard cuts on the 8th grid (quarter / eighth): embers, red/white stylised D ×2, yellow eye ECU, wide eyes, shadowed face, glowing eyes, eye in white light, light burst, visor reflection, teeth through hair, eye through hair, face in flames.
4. **Ending: the green eye in the dark** (pack 2:44–2:54). It widens on the 2:57.65 hit, and the shot's own flames rise as the band stops. The video ends on the eye in the flames while "face" rings out. **No black card** (the user found the black end card corny).

## Text: Cyberpunk HUD
- Lyrics (chorus only): **Rajdhani Bold caps, Cyberpunk yellow #FCEE0A with a cyan #00E5FF offset shadow**, yellow bar + cyan tick beside each block, glitch-in (slice displacement + red/cyan split) for 2 frames. Blocks build word by word in rotating corners (tl / tr / mr / tl…), last line beside the eye.
- **Glitch starts 2 frames BEFORE the sung onset** so the clean word lands on the syllable.
- Word timing: MMS forced alignment **per line in tight windows**, snapped to vocal onsets (≤150 ms), then checked by eye on a zoomed spectrogram + loudness plot. Whole-section alignment collapsed; Whisper word times were up to 0.4 s off.
- Lyric correction: the line is **"and the feeling IN my face"** (the lyrics file says "on").
- Dialogue captions: Rajdhani SemiBold, white, typed out at 34 chars/s, cyan bar, yellow block cursor, bottom-left.
- No kanji on this one.

## Picture
- **Per-shot source window** (`fx['win'] = (x, y, w, h)` in amvlib) cropped and scaled to the 2.2:1 picture, to leave burned-in subs out: default (15,0,1890,860); wide landscape (31,232,1857,845); starry wide (15,180,1890,860); VHS (60,40,1800,819); pack (0,37,1280,583).
- **Per-shot source file** (`fx['src']`) for the scene-pack shots.
- **Seeking picks the first frame at or after `-ss`**: start a shot half a frame early (e.g. 89.455) when it begins right after a source cut, or the shot's last frame spills into the next scene.
- **Check every shot against the detected scene cuts** (scdet) before rendering. On v3 the star shot overran its cut and showed 0.6 s of VHS before the drop.
- Longer grin without freezing: frame repeats only (0.55× before the line, 0.88× during it with the voice `atempo`-stretched to keep lip sync, 0.44× after). Longest still run 0.2 s. User asked for "at least 1–2 s longer"; +1 s was approved.

## Audio
- **The dialogue chain that finally worked:** demucs **htdemucs_ft** vocals → **DeepFilterNet3** speech enhancement (removes music *during* words, not only between them) → **no gate** (the gate caused an audible hole). Between-line residual 39 dB below speech (v2's FFT-denoise + gate: 19 dB, and the score stayed under the words).
- **When the anime has a sung insert song under a line**, DeepFilterNet can wipe the speech (it suppressed "Look up there!" by 27 dB). For that window: **BS-RoFormer** (`audio-separator`, `model_bs_roformer_ep_317_sdr_12.9755.ckpt`, ~1 min per 6 s on CPU) → DeepFilterNet with **`atten_lim_db=15`**, and level-match each half of the line separately. Don't extend a piece across a pause: the residual singing gets boosted.
- Verify dialogue by transcribing the **final mix** with Whisper, not just the stem.
- Shine under the breakdown at −10 dB (dialogue ~+6 dB over the carved music); swells on a curve from the star dissolve into the drop. Chorus dialogue ≈ −1 dB vs the band with the speech band carved out of the song.
- Master −14 LUFS, −1 dBTP (final −14.1 LUFS, −3.1 dBTP).

## Lessons (new on #5)
- **Find the drop from the stems**: where bass + guitars + kick land together, after the sung line. Not the first loud drum hit.
- **Burned-in subs can sit at the top too**: check each shot.
- **Speech enhancement (DeepFilterNet) beats gating/FFT denoise** for score bleed. Watch for shouted lines over sung music; cap the attenuation there.
- **Seek off-by-one at cuts**; automate a "no shot crosses a cut" check.
- When asked to hold a shot longer than the footage allows: frame-repeat slowdowns (with time-stretched dialogue if a line is in it), never a still with a push.
- Endings: the user prefers ending on a strong image with the shot's own motion (eye + flames) over a black title card.
- Collages: hard cuts on the 8th-note grid, quarter/eighth mix, ~0.28–0.56 s per shot, no talking mouths.

## Tools / files
- `build_amv05.py`: the final build (v4). Run `VER=v4 python3 build_amv05.py video text audio mux`. Expects `src/edgerunners.mp4`, `src/dpack_h264.mp4`, `src/Shine.wav`, `sep/dialogue_v4.wav`, `sep/htdemucs/...`, `fonts/Rajdhani-*.ttf` under its ROOT.
- `amvlib.py` (updated): adds `fx['win']` (source window → 2.2:1) and `fx['src']` (per-shot source file). Backwards compatible.
- `df_run.py`: DeepFilterNet3 driver (`in.wav out.wav [atten_lim_db]`). Install: `pip install --no-deps deepfilternet deepfilterlib` + `loguru appdirs`; patch `df/io.py`'s `torchaudio.backend` import (try/except); the model zip downloads from raw.githubusercontent.com (github.com returned 403).
- Fonts: Rajdhani (Bold, SemiBold) from github.com/google/fonts (raw).
