---
name: amv
description: Make the next Midnight Coup TikTok AMV end to end - fetch sources from Drive, analyze song and clip, present ONE plan page for approval, render v1, run QA, send the zoomed 9:16 MP4. Use when the user starts a new AMV (e.g. "/amv 6 Shine <clip>") or asks to make an AMV.
argument-hint: "[number] [song] [clip name / Drive id / YouTube link] [anime]"
---

# /amv: make one AMV (one chat per AMV)

Read `CLAUDE.md` first: it holds the user's standing preferences and every lesson. Follow it over anything here.
Arguments: `$ARGUMENTS` (any of: AMV number, song, clip, anime name). One anime and one song per AMV: never
mix footage from different anime. Ask ONLY for what is missing and only the
user can decide (song? clip? which scene/moment they want?). Don't ask about things you can analyze.

Work dir: `work/amvNN/` (git-ignored). Spec: `specs/amvNN_<song>.yaml`. Branch: `amv/NN-<song>` (so 2–4 AMVs can
run in parallel sessions without colliding; merge to main after approval).

## 0. Ready check (≈10 s)
`python -m amv doctor` → every line OK. If something is missing (a fresh container without the environment setup
script), run `bash scripts/setup_env.sh` in the background and continue with Drive work meanwhile.

## 0b. Name the chat
As soon as the anime and song are known: rename this session to `AMV #N - <Anime> x <Song>` (e.g.
`AMV #8 - Kizumonogatari x Silk`) with `set_session_title` (claude-code-remote; omit nothing). Rename again if the
clip or song changes.

## 1. Fetch sources
- Clip: find it with the Drive connector (`search_files`, `parentId = '1Nc9zVbWFgfbEBG0nVcenZnKCcK_JfIrM'` = AMV
  Clips), then `python -m amv fetch <id> work/amvNN/src/<short>.mp4`. If the user gives a **YouTube link**: YouTube
  blocks the cloud, so use the user's computer (Remote Control, see CLAUDE.md → Delivery): run
  `yt-dlp -f "bv*+ba/b" --merge-output-format mp4 ...` there and copy the file into AMV Clips / the session. If no
  computer is connected, give the user the command from `guides/youtube-download.md` and wait.
- Song + lyrics: `python -m amv fetch song <Song> work/amvNN/src` and `python -m amv fetch lyrics <Song> work/amvNN/src`.
- If curl gets an HTML page instead of the file, AMV CONTENT isn't link-shared: ask the user to set it to "Anyone
  with the link can view", or download with the Drive connector.
- AV1/VP9 → transcode to H.264 (`-c:v libx264 -g 15 -crf 14`); 4:3 → note it (scale to 1920×1440, per-shot `sy`).

## 2. Analyze (start all in the background, in parallel)
- `python -m amv songmap work/amvNN/src/<Song>.wav work/amvNN/songmap` (then again with `--from/--to` around the
  section you pick, for the zoomed PNG). Look at the PNG yourself.
- `python -m amv scan work/amvNN/src/<clip>.mp4 work/amvNN/scan/main`: cuts, burned-in subs (top AND bottom),
  transcript, contact sheets, sung-insert windows. Look at `scenes.jpg` and the sheets yourself (Read the images)
  to know the footage: what happens, where the faces/eyes/impacts are, where mouths move.
- Read `songs/MEANINGS.md` (what each song means). Pick the song section from its meaning, the moods table, the clip's story and length (~25–50 s; past edits 24.6–48.9 s).
  Find the drop (landing after the sung line, not the fill), fills, beat 1s and the 8th grid in `songmap.json`.
- Lyrics in the section: `python -m amv align <song.wav> <lyrics.md> work/amvNN/align --from A --to B`; check
  `lyrics_spec_*.png` (word lines on the syllable onsets) and the reported file-vs-sung differences.

## 2b. Story read (before choosing any shot): CLAUDE.md "Story first"
- If `clips/<clip-slug>.md` exists, read it. Otherwise write it: identify the anime, arc/episode and characters
  (from the transcript, the scene contact sheets and what you know of the show; say when you're unsure), where the
  scene sits in the storyline, and a beat map in clip time (setup, dialogue lines with speaker and time, rising
  tension, turning point, climax, aftermath; intensity of each; scene cuts). Upload it to Drive Clip notes
  (`create_file`, parentId 1tA0BZ10RSr_2tQCETLs7yBd8dWv4-as6) and commit it.
- Song: pick by the scene's pacing and story (high-intensity fights: Hanging by a Thread or Cassette). Read or write
  `songs/<Song>-map.md` (build, climax/drop, fills, release, usable windows) and line the song's build/drop/release
  up with the story's rising tension/turning point/aftermath. Keep every cut in episode order.

## 3. Design → spec
Copy `specs/amv05_shine.yaml` as the template (keys documented in `specs/README.md`). Decide, following CLAUDE.md:
story order, calm build → drop on a strong cut, dialogue lines with audio for every visible mouth, collage on the
8th grid, ending on the music's real end with a strong moving image. Per shot pick a `win` that leaves burned-in
subs out. Text: a NEW show-specific look (borrow the show's design language; vary placement; kanji only
occasionally); if it needs new code, write `amv/styles/<name>.py` (same interface as `hud.py`). Fill the `plan:`
block (summary, text_style, ending, questions). If there is dialogue: `python -m amv dialogue SPEC` (RoFormer windows
from the scan's `sung` list that overlap your lines).

## 4. ONE plan page → wait for approval
`python -m amv plan SPEC --songmap work/amvNN/songmap --scan work/amvNN/scan/main` → `work/amvNN/plan/plan.html`.
Check the stills yourself first (Read a few of `work/amvNN/plan/stills/*.jpg`). Publish the page with the Artifact
tool (first call `Artifact` with `action: quickstart, intent: other` once, then publish the generated file with
icon `film`). Tell the user in 3–5 lines what the plan is and what you need from them. **Stop and wait** for
their go or changes. Don't render v1 before the go.

## 5. Render v1 → QA → send
- `VER=v1 python -m amv build SPEC` (background; ~5–15 min).
- `python -m amv qa SPEC --ver v1` → fix every FAIL and re-run. Then look yourself: Read every
  `work/amvNN/v1/qa/cuts_*.jpg`, and frames around the drop, the first/last shot, every lyric entrance
  (`ffmpeg -ss T -i .../video_text.mp4 -frames:v 1 x.jpg`). Fix what looks wrong before sending.
- Send `work/amvNN/out/<slug>_v1_9x16_zoomed.mp4` with SendUserFile (display: render) plus a short note: what's in
  it, what QA checked, what you'd like them to look at.

## 6. Revisions
Each round: edit the spec (or style module), `VER=vN` build only the steps needed (e.g. `text audio mux`), QA,
frame-check the changed parts, send. Keep a 1-line changelog per version in the spec header.

## 7. When the user approves
1. Confirm the exact anime name → `<Anime> x <Song>.mp4`. Copy the final under that name.
2. Deliver to FINISHED AMV: ≤10 MB → Drive connector `create_file` (parentId `1KODkAUKqz4wEinkocy6sNmYCOUCHy2hK`,
   base64 file reference, `disableConversionToGoogleType: true`); bigger → the user's computer via Remote Control
   (their Google Drive folder → AMV CONTENT/FINISHED AMV); else send the file and ask them to drop it in.
3. Write `guides/amv-NN-guide.md` (same layout as amv-05-guide.md: basics, sources, song section, structure,
   text, picture, audio, lessons, files) and add the new lessons to CLAUDE.md.
4. Commit on `amv/NN-<song>` (spec, style, guide, CLAUDE.md, code fixes; never media or secrets), push, open a
   PR to main only if the user wants one; otherwise merge to main yourself if they said so.
