# Downloading YouTube clips (yt-dlp)

Run this on your own computer, not in a Claude cloud chat: YouTube blocks cloud servers ("Sign in to confirm you're not a bot").

## The command
```
yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "%(title)s.%(ext)s" "YOUTUBE_URL"
```
Replace YOUTUBE_URL with the video link (keep the quotes). Best video + best audio, merged into one MP4 named after the video title.

## Variants
- Only part of a video (e.g. 2:10 to 3:15):
  ```
  yt-dlp -f "bv*+ba/b" --merge-output-format mp4 --download-sections "*2:10-3:15" -o "%(title)s.%(ext)s" "YOUTUBE_URL"
  ```
- List the available qualities first:
  ```
  yt-dlp -F "YOUTUBE_URL"
  ```

## If it fails
- Update yt-dlp: `yt-dlp -U` (or `pip install -U yt-dlp` if installed with pip).
- ffmpeg must be installed (yt-dlp uses it to merge video + audio).
- Newer yt-dlp needs Deno installed for YouTube, otherwise some formats are missing.
- Bot check on your own computer too: add `--cookies-from-browser chrome` (or firefox, edge...). Only on your own machine.

## After downloading
Put the MP4 in the AMV Clips Drive folder, then tell Claude which song it's for.
Reminder (README lessons): prefer the HD episode over YouTube clips when possible (no burned-in subs/watermarks, more footage).
