# amv-studio

Private toolkit for the **Midnight Coup** TikTok AMV series. One edit spec per AMV, a generic render engine,
song/clip/lyric analysis, the dialogue chain, automatic QA and a `/amv` command that runs the whole flow.
Preferences and every lesson so far: [`CLAUDE.md`](CLAUDE.md). Per-AMV write-ups: [`guides/`](guides).

## Start AMV #6 (or any new one)
1. In Claude Code on the web / app, start a **new session** with the repo **amv-studio** and the cloud environment
   **amv-studio** (the environment installs every tool and model at start, ~5 min).
2. Type, for example:
   `/amv 6 Silk "Chainsaw Man ep 8.mp4" Chainsaw Man`
   Any part can be left out: Claude asks only for what's missing (song, clip, anime name, the moment you want).
   A YouTube link works too if your computer is connected (below); otherwise download it with
   [`guides/youtube-download.md`](guides/youtube-download.md) and put it in *AMV CONTENT/AMV Clips* first.
3. Claude fetches the files, analyzes the song and the clip, and shows **one plan page** (song map, shot list with
   stills, text style, ending idea, questions). Reply "go" or with changes.
4. It renders v1, runs QA (frame count, cuts, burned-in subs, dialogue audible in the final mix, no dropouts,
   −14 LUFS / −1 dBTP, cut contact sheets), checks frames itself, and sends you the **zoomed 9:16 MP4**.
5. Give notes → v2, v3 … When you approve, confirm the anime name; the final is named `<Anime> x <Song>.mp4`
   and goes to *FINISHED AMV*, and a guide + new lessons are committed.

**Rule: one chat per AMV.**

## Several AMVs at once (2–4)
Open one session per AMV (each its own chat, same repo + environment) and start each with `/amv N ...`. They
don't collide: each works in `work/amvNN/`, writes `specs/amvNN_<song>.yaml`, and commits on its own branch
`amv/NN-<song>`. Each container has 4 CPUs, so they run truly in parallel; within a session the slow steps
(demucs, RoFormer, rendering) run in the background. When AMVs finish, merge their branches one at a time (lessons in
CLAUDE.md may need a quick merge; ask Claude to do it).

## Connect your computer (Remote Control): for YouTube downloads and big uploads
Cloud sessions can't download from YouTube (it blocks cloud servers) and can upload only ~10 MB into Drive.
Your computer can do both:
1. On your computer install **yt-dlp** and **ffmpeg** (and Deno: newer yt-dlp needs it for YouTube).
2. Install **Google Drive for desktop** so *AMV CONTENT* syncs to a folder on disk. On a Mac use **Mirror files**
   (folder `~/My Drive`): the default streaming folder lives under `~/Library`, which Remote Control can't share.
   On Windows the `G:\My Drive` drive works as is.
3. In the **Claude desktop app**: Settings → Claude Code → **Remote Control**: turn it on and add the folder
   `My Drive/AMV CONTENT`. Keep the app running while a session needs it.
4. In an AMV session, Claude asks to use that folder (you approve once per session). It can then run yt-dlp into
   *AMV Clips* and copy the final into *FINISHED AMV*, and Drive syncs both.

## Layout
```
amv/            engine.py (render) · spec.py · build.py · dialogue.py · qa.py · plan.py · drive.py · doctor.py
amv/analyze/    songmap.py · align.py · clipscan.py
amv/styles/     text styles (hud = AMV #5 Cyberpunk HUD)
specs/          one YAML per AMV (amv05_shine.yaml = reference) + README.md (every key)
guides/         amv-01..05 guides, youtube-download.md
legacy/         original per-AMV build scripts and helpers (#1–#5)
scripts/        setup_env.sh
.claude/skills/amv/SKILL.md   the /amv command
```

## Commands
`python -m amv` lists them: `doctor`, `fetch`, `songmap`, `align`, `scan`, `dialogue`, `build`, `qa`, `plan`, `stills`.
