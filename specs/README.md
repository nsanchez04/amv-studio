# Edit spec reference

One YAML file per AMV (`specs/amvNN_<song>.yaml`). `amv05_shine.yaml` is the worked example (it reproduces the
approved AMV #5 v4). All times are **song seconds** (position in the WAV) unless a key says source/`from`.
Any number may be an **expression** of names in `vars` (`"HIT + 98.30 - 95.17"`; arithmetic, min/max/round only).

| Key | What |
|---|---|
| `name`, `number`, `anime` | Title, AMV number, anime name (confirm the exact name with the user for the final file) |
| `fps` | 24 or 30, follows the source |
| `workdir` | Where sources/stems/renders live (git-ignored), e.g. `work/amv06` |
| `sources` | `name: path` (relative to workdir). `main` is the default source of a shot |
| `song` | `file`, `start`, `end` (song seconds) |
| `vars` | Named times, evaluated top to bottom (`HIT` is shown as the drop on the plan page) |
| `grades` | Extra grades: name → list of ffmpeg filters. Built-ins: `cold`, `ignite` (+ `ig: [from, to]`), `fire`, `steel`, `after` |
| `windows` | Named source windows `[x, y, w, h]` → the 2.2:1 picture (keep burned-in subs out) |
| `presets` | Named fx bundles; a shot's `use: name` merges one in first |
| `shots` | List, contiguous: each runs from `at` to the next shot's `at` (last one to `song.end`). Keys below |
| `dialogue` | `file` (the dialogue stem), `chain` (how `amv dialogue` builds it), `pieces` (lines placed in the song) |
| `captions` | `[on, off, text]` dialogue captions |
| `lyrics` | Blocks: `corner` (tl tr ml mr bl br), `end`, `rows` of `[WORD, sung onset, size]` |
| `text` | `style` (module in `amv/styles/`), `fonts`, `colors`, `sizes`, `margin`, `lead_frames`, `caption` |
| `audio` | Mix settings, below |
| `plan` | `summary`, `text_style`, `ending`, `questions` for the plan page |
| `output.final_name` | `<Anime> x <Song>.mp4` |

## Shot keys
`at` (song time), `from` (source start, s), `speed` (<1 = frame repeats; never interpolated), `src` (source name),
`win` (window name or `[x,y,w,h]`), `sy` (crop row for 4:3/taller sources without `win`), `grade`, `note`, and any
engine fx:

| fx | Effect |
|---|---|
| `trans: [kind, dur]` | xfade INTO this shot (`fade`, `fadeblack`, `wipeleft`, `slideup`, `zoomin`, ...) |
| `flash: white/orange/red/cyan`, `flash_d` | Flash at the shot start |
| `rgb: px` | RGB split on the first 0.14 s |
| `punch`, `push`, `zoom`, `cx`, `cy` | Punch-in (decays), slow push (never on a frozen frame!), static zoom, framing centre |
| `shake`, `shake_decay` | Decaying shake |
| `impact: n` | Red/black posterised impact frames for the first n frames |
| `duo: [[at, n], ...]`, `duo_c: [[r,g,b],[r,g,b]]` | Duotone frames |
| `neg: [[at, n], ...]` | Negative frames |
| `strobe: [a, b]` | Strobe between a and b (s into the shot) |
| `glow`, `trail`, `lift: gamma` | Soft glow, motion echo, lift dark shots |
| `black: 1`, `freeze: 1` | Black frame (title-card background) / hold one real frame (no push!) |
| `fadein`, `fadeout`, `fadeout_col` | Fades |
| `aud: true` or `{stem: path, gain_db}` | Put this shot's own clip audio stem (default drums = impacts/foley) under the band, real time |

## Dialogue pieces
`{from, to, at, tempo?, text, over_music_db?}`: source window → song time it lands at. `tempo` < 1 stretches the
line (pitch kept) to follow a slowed shot. `text` is what Whisper must hear in the final mix (QA). One piece per
line; don't extend a piece across a pause.

`chain: {source, roformer_windows: [[a, b], ...], roformer_atten_lim_db: 15, roformer_tail_s: null, roformer_tail_gain: 0.25, whole_clip: false}`.
`roformer_tail_s` (e.g. 0.15) adds a short low room tail to the RoFormer windows so word gaps decay instead of dropping to
digital silence (QA `dropouts`, #6).

## Audio
| Key | Default | What |
|---|---|---|
| `fadein` | 0.12 | Fade-in at the start (s) |
| `fade_out: [start, end]`, `fade_power` | end, 1.4 | Final fade (inside the music's real ending) |
| `music_db` | 0 dB | Song level envelope `[time, dB, shape]`, shape of the ramp into the point: `lin`, `pow2` (slow then fast), `sqrt` |
| `carve` | 2.3 kHz −7 dB, 1.1 kHz −3 dB | Speech band carved out of the song under lines |
| `dip_db` | 2.5 | Small dip under lines |
| `dialogue_rms_db` | −20 | Every line normalised first |
| `dialogue_fx` | light comp + presence | ffmpeg filter for the dialogue bus |
| `dialogue_over_music` | | `[until song time (or null), dB]`: each line vs the music under it |
| `sfx_ref`, `sfx_db`, `sfx_stem` | | Shot sfx level vs music RMS in the ref window |
| `lufs`, `true_peak` | −14, −1 | Master |
