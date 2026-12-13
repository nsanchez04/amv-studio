# AMV #10: Destiny (No Land Beyond PvP montage) × "Cassette"

## The basics
| | |
|---|---|
| Song | Midnight Coup, "Cassette" |
| Footage | Destiny 1 Crucible, a fan montage of No Land Beyond (Exotic sniper) kills plus one Golden Gun run (a game, not an anime: one source only) |
| Length | 38.2 seconds |
| Format | Vertical 1080×1920 MP4 (the zoomed 9:16 version), **30 fps** (source 29.97) |
| Text | Chorus lyrics only, simple: small white tracked Rajdhani caps in the style of Destiny's UI, a thin pale rule, fade/slide in (`amv/styles/destiny.py`) |
| Final | `Destiny No Land Beyond x Cassette.mp4` = cassette **v5** |
| Versions | v1/v2: three cuts (Cassette, Hanging by a Thread, Silk) from the same montage; the user picked **Cassette**. v3: a lineup before every kill, a build-up that builds (SUPER CHARGED → Golden Gun flash → lineup on the drop), light film grain. v4: kill frames on the snare backbeat, more grain. **v5: kills on the user's own 16 marks** (hit marker page) |

## Source
- `The No Land Beyondtage.mp4` (Drive 1gDc6YY94ZY7kvC257vBCRxG0YgWq1JZR, AMV Clips): H.264 1920×1080, 29.97 fps,
  245.1 s. Its own music (Bag Raiders, "Shooting Star") runs under everything, so **the edit is the band's song
  only** (no clip audio). Uploader text (song credit, name cards) sits below the 2.2:1 crop; end card 238.6+.
- Story read (match order, verified kill times, clean aiming moments): `clips/destiny-nlb-montage.md`.
- The game HUD (ammo, kill feed) sits inside the crop at y 874–946: `amv qa` reports it as burned-in subs. False
  alarm for a game; the HUD is part of the look.

## Song section
- Song **67.86 → 106.10** (v5; v1–v3 ran to 107.55) (song map `songs/Cassette-map.md`): the pre-chorus riff (no singing) is the build,
  **drop 81.52**, chorus ×2, end after the A♭7 hit, the last hits and the bend (107.55), fade 105.2 → 107.55.
- No lyrics before the drop (the riff is wordless). Chorus blocks in the top corners, the last one mid-right.

## Structure
1. **Build (0–13.7 s), no kills:** clean aiming moments in clip order (no shots fired, no lingering score pop-ups),
   desaturated "calm" grade, cuts tightening toward the drop (1.24 / 0.83 / 1.655 / 1.655 / 0.83 / 0.83 / 1.655 /
   1.25 / 0.85 s), light punch-ins from 73.2. Then **SUPER CHARGED** (78.65), the **Golden Gun activation's white
   flash on the fill's big hit (79.66)**, and from 80.28 the scope **lining up** the first kill.
2. **Drop (81.52):** that lined-up shot fires exactly on the drop.
3. **Chorus (v5, `work/amv10/kills/plan_cassette_v5.py`):** 16 kills, each **kill frame** (the first damage number,
   not the muzzle flash: the montage's slow-mo puts them 0.2–0.6 s apart) on a mark the user placed with the hit
   marker page: one per bar on the snare in chorus 1 (5 lined-up kills, ≥ 0.8 s of lineup), an instant kill right
   after the chorus-1 vocals, a 4-kill **Golden Gun burst on the fill hits** (91.03–92.91), 3 lined-up kills, two
   instant ones, then the final blow on the snare 103.03. Each kill shot is split at the kill frame for a small punch.
4. **Ending:** the final blow (src 199.75 damage number), the game's own **YOU WON!** banner slides in, end on the
   last big hit 106.10 with the fade from 104.3.

## Picture
- Grades: `calm` (desaturated, slightly dark) → `build` → `hot` (contrast/saturation up) from the drop, all with a
  tiny temporal luma grain (`noise=c0s=7:c0f=t+u`) for the old-game nostalgia.
- Window `default` (centre 2.2:1); cuts half a frame early after a source cut.

## How the kills were found
- Score pop-up ("Kill +100 … +110") onsets near the reticle → candidates; muzzle flash (centre luma jump),
  recoil (frame difference) and yellow damage numbers each disagreed on some, so **every kill used was checked by
  eye on 2-frame film strips**; the impact = the muzzle flash, else the first damage number.
- The montage cuts tightly around most kills (often a new angle right on the shot): only kills with ≥ 0.8 s of
  footage before the shot and ≥ 0.35 s after it are usable. A dynamic program picks kills in clip order for the
  drum-hit landings (cut 2–4 beats before each hit).

## The hit marker page (v5)
- https://claude.ai/artifact/XReQw2YyRiFQwwz375cGZd (source `work/amv10/hits_tool/`): the edit plays over the drum
  waveform with snares/kicks/beats/drop/current kills marked; the user presses M where each kill should land (snaps to
  the snare), marks save to its db (`marks` collection, edit time; song = +67.86), notes in `notes/main`. Read them with
  ArtifactData. Round 1 (32 marks, every snare) was too many for the footage: ~8 kills have both a lineup and room
  after the shot for one-per-bar slots; the user re-marked 16 and allowed instant kills in the fill.

## Lessons (in CLAUDE.md)
- Game/kill montages: show **the lineup** (≥ ~2 beats) before every kill; never cut in on the kill.
- No kills in the build-up includes no lingering score pop-ups and no muzzle flashes; plain aiming alone is boring:
  tighten the cuts and end the build on a power-up moment into the lineup that fires on the drop.
- A tiny film grain suits an older game.
- When the user asks for several songs on one clip: render all, let them pick, then refine only the pick.
- Rhythm: put the **kill frame** (damage number) on the **snare**, not the muzzle flash on the loudest hit. Find
  snares by spectrum (1.5–6 kHz vs < 110 Hz on the demucs drums stem), not onset strength.
- When the timing still feels off, let the user mark the hits themselves (the hit marker page) and cut to the marks.

## Files
- Spec `specs/amv10_cassette.yaml` (generated by `scripts/amv10_gen_specs.py`; Hanging/Silk specs kept for reference),
  style `amv/styles/destiny.py`, song map `songs/Silk-map.md` (new), story read `clips/destiny-nlb-montage.md`.
- Build: `VER=cassette_v3 python -m amv build specs/amv10_cassette.yaml` → `work/amv10/out/amv10_cassette_cassette_v3_9x16_zoomed.mp4`.
