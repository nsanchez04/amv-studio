# AMV #2: DARLING in the FRANXX × "Waterfall"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Waterfall" |
| Anime | DARLING in the FRANXX, episode 5 (English dub, 1080p BD): the slap scene |
| Length | 45.4 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), made for TikTok |
| Text | Dialogue captions and lyrics, two fonts (see below) |
| Final | v3.3 English. The Japanese version (A) and the 34 s short cut were tried and dropped |

## Sync and song section
- Song plays from **2:11.53** to **2:56.90** of the WAV.
- The **chorus drop (2:22.25)** lands on the cut to Zero Two's face right after the slap (episode section time 28.82 s). Everything else is timed from that point.
- The ending is the stripped-down acoustic bridge (2:51–2:57). The last chord (B major, 2:55.07) rings out and the video ends just before the full band crashes back in at 2:56.99.

## Structure
1. **Lead-in (0–10.7 s):** the scene plays in real time with the English dialogue at full volume ("My darling belongs to me." / "He could die out there, you know!" / "If he does, then he didn't amount to much."). The song starts at −22 dB and rises slowly, reaching full volume exactly on the slap. Cool, desaturated grade, no extra cuts.
2. **Drop on the slap:** white flash and a punch zoom on Zero Two's face. From here: moody grade (teal shadows, soft pink highlights), soft glow, slow push-ins, dissolves on the longer shots.
3. **Chorus (10.7–34.9 s):** the scene continues in real time through "You're heartless." → "What they said is true." → "You aren't human!" → "Human?", then the flashback ("What is 'human' to you people? Tell me that!") on "and the waterfall takes me back", Ichigo alone on "see your face in the light", the glowing greenhouse on "and all my days celebrate".
4. **Ending:** the misty landscape under "FOUND", slowed (motion-interpolated), fading slowly to black with the word through the whole acoustic bridge.

## Text: two fonts
- **Lyrics: Maki-reference style.** Unbounded Black (huge, extended, uppercase), one word at a time, centred, colour #DCD4EC with a **difference blend**, so letters invert whatever is underneath them. "OH" was dropped (it sat on screen too long). Sized at 85% of "fill the frame". WATERFALL, LIGHT, CELEBRATE and FOUND get a 3-frame scale pop; FOUND also gets a small decaying shake.
- **Words behind the character** only on the "Ichigo alone" shot (FACE, LIGHT tuck behind her hair). It needed a *stabilised* silhouette (7-frame median → solid shape → soft edge); the raw per-frame cutout flickered through her hair. On the two-shot it hid "MILES" completely, so it was removed there.
- **Dialogue: Instrument Serif Italic,** lower third, words appear as they're spoken, line clears before the next line starts. After the drop only the big lines get audio and captions.

## Audio mix
- Lead-in: full dub mix at −19 dB mean under the rising song.
- After the slap: the dub was split with demucs. **Dialogue stem** for the big lines only (lightly compressed, small presence boost), each placed on its own shot so it stays lip-synced. **Background:** drums stem (slap hit, footsteps, foley) plus the forest ambience early on. The anime's **score is removed** (it swells under "Human?" and clashed with the band).
- Under each line the song dips only **2.5 dB** and crossfades to a copy with the **speech band carved out** (−6 dB around 2.2 kHz). The voice cuts through without an audible volume drop. (An 8 dB duck was too obvious.)
- Master: **−14 LUFS, −1 dBTP.**

## Lessons (new on #2)
- Use the **HD episode**, not a YouTube clip: no burned-in subtitles or channel watermarks, sharper, and the scene keeps going past where the clip ends. Remux the section first: the episode MP4's timestamps break seeking.
- The **2.2:1 crop** (as on #1) also removes corner logos like the animepahe one.
- **Don't let characters talk without audio.** If a mouth moves on screen, either include the line or cut before it. Keep shots around dialogue in real time.
- **Time lyrics with forced alignment** (torchaudio MMS_FA on the separated vocal) cross-checked against note onsets. Whisper alone was up to 1 s off.
- Don't leave **empty dark shots** at the end. Keep a lyric or a character on screen, or make the fade itself the ending.
- Last lyric word: make it hold to its sung end (a bug once cut it to 1 s).

## Tools installed in the cloud session
librosa, soundfile, demucs (htdemucs), openai-whisper (medium.en), torchaudio MMS_FA, onnxruntime + skytnt anime-seg ISNet (`isnetis.onnx`, from Hugging Face), opencv. Fonts from the npm registry: @fontsource/unbounded (900), @fontsource/instrument-serif (italic). The scripts expect these paths: `~/amv/src/...`, `~/amv/fonts/...`, `~/amv/models/...`.

## Files
- `build_amv02.py`: picture edit (shot list, grades, transitions, interpolation) and the base text/audio helpers.
- `build_amv02_v2.py`: English version: lyric timings, dialogue lines, two-font captions, the carved-speech mix.
- `build_amv02_v3.py`: final pass: shot fixes, words behind the character, word pops, background without score, the FOUND fade ending, −14 LUFS master. Run: `python3 build_amv02_v3.py video text audio mux`.
- `segment.py`, `stabilize_mask.py`: character cutout masks and their de-flicker step.
