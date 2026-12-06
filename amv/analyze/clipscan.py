"""Clip scan.

python -m amv scan CLIP.mp4 OUTDIR [--no-audio] [--every 1.0]
-> OUTDIR/scan.json with
   fps, duration, size
   cuts           scene cuts (ffmpeg scdet, threshold 5) in clip seconds, kind: cut | weak (score < 10, e.g. a
                  dark scene change) | burst (3+ within 0.5 s: flicker, flames, flash-cuts; check by eye). A shot must not cross one. Seeking lands on the first
                  frame AT OR AFTER -ss: a shot that starts right after a cut should start half a frame early.
   scenes         [start, end] between cuts
   subs           burned-in subtitle events: {start, end, pos: top|bottom, y0, y1} in source pixels. Both top AND
                  bottom (#5 had subs on top on two shots). Pick each shot's source window ('win') to leave them out.
   transcript     Whisper small.en on the demucs vocal stem, segments with word times
   sung           transcript lines DeepFilterNet would wipe (an insert song or loud score under the line):
                  use BS-RoFormer + capped DeepFilterNet there (dialogue.chain.roformer_windows)
   OUTDIR/sheet_NN.jpg   contact sheets (one thumb per --every s, time-stamped)
   OUTDIR/scenes.jpg     first frame of every scene with its time range
   OUTDIR/stems/...      htdemucs stems of the clip audio (drums = impacts/foley, vocals = dialogue+yells,
                         other = score: never put the anime's score under the band)
"""
import os, sys, re, json, subprocess, argparse
import numpy as np

FONT = next((p for p in ['/opt/amv/fonts/SpaceMono-Bold.ttf', os.path.expanduser('~/amv/fonts/SpaceMono-Bold.ttf')]
             if os.path.exists(p)), None)


def probe(clip):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate,codec_name:format=duration', '-of', 'json', clip],
                       capture_output=True, text=True)
    j = json.loads(r.stdout); s = j['streams'][0]
    n, d = map(int, s['r_frame_rate'].split('/'))
    has_audio = bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index',
                                     '-of', 'csv=p=0', clip], capture_output=True, text=True).stdout.strip())
    return dict(width=s['width'], height=s['height'], fps=round(n / d, 3), codec=s['codec_name'],
                duration=float(j['format']['duration']), audio=has_audio)


def scene_cuts(clip, threshold=5.0):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', clip, '-an', '-vf', f'scale=480:-2,scdet=threshold={threshold}',
                        '-f', 'null', '-'], capture_output=True, text=True)
    cuts = []
    for m in re.finditer(r'lavfi\.scd\.score:\s*([\d.]+),\s*lavfi\.scd\.time:\s*([\d.]+)', r.stderr):
        cuts.append(dict(time=round(float(m.group(2)), 4), score=round(float(m.group(1)), 1)))
    return classify_cuts(cuts)


def frames(clip, every, width=960):
    """yield (t, rgb uint8 HxWx3) every `every` seconds at `width` px"""
    info = probe(clip); h = int(round(info['height'] * width / info['width'] / 2) * 2)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', clip, '-vf', f'fps=1/{every},scale={width}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    k = 0
    while True:
        b = p.stdout.read(width * h * 3)
        if len(b) < width * h * 3: break
        yield (k * every + every / 2), np.frombuffer(b, np.uint8).reshape(h, width, 3)
        k += 1
    p.wait()


def text_mask(img, yellow_subs=False):
    """subtitle-like pixels: bright white strokes touching a dark outline/shadow"""
    import cv2
    r, g, b = [img[..., i].astype(np.int16) for i in range(3)]
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    white = (mn > 195) & (mx - mn < 40)
    yellow = (r > 200) & (g > 185) & (b < 110)
    bright = (white | (yellow if yellow_subs else False)).astype(np.uint8)   # yellow lights on dark read as text
    near_dark = cv2.dilate((mx < 70).astype(np.uint8), np.ones((5, 5), np.uint8))
    return (bright & near_dark).astype(bool), white


def find_bands(tp, a, b, k):
    """subtitle bands in rows a..b: rows with many short bright runs, grouped; each band must be 6+ rows, <=160 px
    (at source scale), and horizontally CENTRED (subtitles are; line art is not)"""
    h, w = tp.shape
    core = tp[:, int(w * 0.10):int(w * 0.90)]
    trans = np.abs(np.diff(core.astype(np.int8), axis=1)).sum(1)
    rows = (trans >= 10) & (core.sum(1) >= 8)
    rr = np.where(rows[a:b])[0] + a
    if len(rr) < 6: return []
    groups, cur = [], [rr[0], rr[0]]
    for y in rr[1:]:
        if y - cur[1] <= 6: cur[1] = y
        else: groups.append(cur); cur = [y, y]
    groups.append(cur)
    out = []
    for y0, y1 in groups:
        if y1 - y0 < 6 or (y1 - y0) * k > 160: continue
        cols = np.where(tp[y0:y1 + 1].any(0))[0]
        if not len(cols): continue
        cx = (cols.min() + cols.max()) / 2 / w; span = (cols.max() - cols.min()) / w
        if abs(cx - 0.5) <= 0.12 and 0.08 <= span <= 0.92: out.append((y0, y1))
    return out


def sub_events(clip, every=0.5):
    info = probe(clip)
    hits, prev = [], {}
    for t, img in frames(clip, every):
        h = img.shape[0]; k = info['height'] / h
        tp, white = text_mask(img)
        for pos, (a, b) in (('top', (0, int(h * 0.30))), ('bottom', (int(h * 0.70), h))):
            if white[a:b].mean() > 0.12: prev.pop(pos, None); continue     # bright/high-contrast art: subtitles are a few % of the zone
            bands = find_bands(tp, a, b, k)
            if not bands: prev.pop(pos, None); continue
            y0 = min(x[0] for x in bands); y1 = max(x[1] for x in bands)
            if (y1 - y0) * k > 260: continue                      # at most two lines of text
            m = tp[y0:y1 + 1]
            # stability: the same text in the previous sample (subtitles hold; animation moves)
            p = prev.get(pos); stable = False
            if p is not None and p[0] == (y0, y1) or (p is not None and abs(p[0][0] - y0) <= 3 and abs(p[0][1] - y1) <= 3):
                pm = p[1]; hh = min(len(pm), len(m))
                inter = (pm[:hh] & m[:hh]).sum(); uni = (pm[:hh] | m[:hh]).sum()
                stable = uni > 0 and inter / uni > 0.35
            prev[pos] = ((y0, y1), m)
            hits.append(dict(t=t, pos=pos, y0=int(y0 * k), y1=int((y1 + 1) * k), stable=stable))
    ev = []
    for hpos in ('top', 'bottom'):
        for x in [x for x in hits if x['pos'] == hpos]:
            if ev and ev[-1]['pos'] == hpos and x['t'] - ev[-1]['end'] <= every * 1.6:
                e = ev[-1]; e['end'] = x['t'] + every / 2; e['y0'] = min(e['y0'], x['y0']); e['y1'] = max(e['y1'], x['y1'])
                e['n'] += 1; e['stable'] += int(bool(x['stable']))
            else:
                ev.append(dict(start=x['t'] - every / 2, end=x['t'] + every / 2, pos=hpos, y0=x['y0'], y1=x['y1'], n=1,
                               stable=int(bool(x['stable']))))
    ev = [dict(e, start=round(max(0, e['start']), 2), end=round(e['end'], 2)) for e in ev if e['n'] >= 2 and e['stable'] >= 1]
    return sorted(ev, key=lambda e: e['start'])


def snap_subs_to_scenes(subs, cuts, every=0.5):
    """sampling is coarse (0.5 s): an event that ends/starts within one sample of a cut ends/starts AT the cut"""
    ct = [c['time'] for c in cuts]
    for e in subs:
        for c in ct:
            if e['start'] - every <= c <= e['start'] + every / 2 + 0.01: e['start'] = round(c, 3)
            if e['end'] - every / 2 - 0.01 <= c <= e['end'] + every / 2: e['end'] = round(c, 3)
    return subs


def classify_cuts(cuts, burst_win=0.5, burst_n=3):
    """mark cuts that come in bursts (flicker, flames, flashes, the uploader's flash-cuts) and weak cuts"""
    t = [c['time'] for c in cuts]
    for i, c in enumerate(cuts):
        n = sum(1 for x in t if abs(x - c['time']) <= burst_win)
        c['kind'] = 'burst' if n >= burst_n else ('weak' if c['score'] < 10 else 'cut')
    return cuts


def sheets(clip, outdir, every=1.0, cols=6, rows=8):
    os.makedirs(outdir, exist_ok=True)
    dt = f"drawtext=fontfile={FONT}:text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6," if FONT else ''
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', clip, '-vf',
                    f"fps=1/{every},scale=320:-2,setpts=N*{every}/TB,{dt}tile={cols}x{rows}:padding=4:color=black",
                    '-q:v', '4', os.path.join(outdir, 'sheet_%02d.jpg')], check=True)


def scenes_sheet(clip, scenes, outdir, cols=6):
    from PIL import Image, ImageDraw, ImageFont
    thumbs = []
    for a, b in scenes:
        t = min(b - 0.05, a + 0.15)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', clip, '-frames:v', '1', '-vf', 'scale=320:-2',
                            '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        if not r.stdout: continue
        import io
        im = Image.open(io.BytesIO(r.stdout)).convert('RGB')
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT, 18) if FONT else None
        d.rectangle([0, 0, 320, 26], fill=(0, 0, 0)); d.text((5, 3), f'{a:.2f}-{b:.2f}', fill=(255, 230, 0), font=f)
        thumbs.append(im)
    if not thumbs: return
    w, h = thumbs[0].size; n = len(thumbs); rws = (n + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 4), rws * (h + 4)), (0, 0, 0))
    for i, im in enumerate(thumbs): sheet.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    sheet.save(os.path.join(outdir, 'scenes.jpg'), quality=85)


def transcript(vocals, model='small.en'):
    import whisper, soundfile as sf, librosa
    y, sr = sf.read(vocals, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000).astype(np.float32)
    m = whisper.load_model(model)
    r = m.transcribe(y16, word_timestamps=True, language='en', fp16=False, condition_on_previous_text=False)
    return [dict(start=round(s['start'], 2), end=round(s['end'], 2), text=s['text'].strip(),
                 words=[dict(w=w['word'].strip(), s=round(w['start'], 2), e=round(w['end'], 2)) for w in s.get('words', [])])
            for s in r['segments']]


def risky_lines(vocals, transcript, lead=1.0):
    """lines where DeepFilterNet would WIPE the speech (>15 dB off >= 30% of the loud part): a sung insert song or
    loud score under the line. Those lines need BS-RoFormer + DF capped at 15 dB (dialogue.chain.roformer_windows).
    (A pitch-stability 'singing' detector flagged the whole clip on #5 - score leaks into the vocal stem.)"""
    import soundfile as sf
    from ..dialogue import deepfilter, wiped
    v, sr = sf.read(vocals, dtype='float32'); v = v.mean(1) if v.ndim > 1 else v
    out = []
    for seg in transcript:
        a, b = seg['start'], seg['end']
        if b - a < 0.3: continue
        s0 = max(0, a - lead); raw = v[int(s0 * sr):int((b + 0.3) * sr)]
        e = deepfilter(raw, sr)
        w, frac = wiped(raw[int((a - s0) * sr):int((b - s0) * sr)], sr, e[int((a - s0) * 48000):int((b - s0) * 48000)], 48000)
        if frac >= 0.3: out.append(dict(start=a, end=b, text=seg['text'], wiped_fraction=round(frac, 2)))
    return out


def main(argv):
    p = argparse.ArgumentParser(prog='amv scan')
    p.add_argument('clip'); p.add_argument('outdir')
    p.add_argument('--every', type=float, default=1.0, help='contact sheet spacing (s)')
    p.add_argument('--no-audio', action='store_true'); p.add_argument('--no-sung', action='store_true')
    a = p.parse_args(argv)
    os.makedirs(a.outdir, exist_ok=True)
    info = probe(a.clip); print('clip', info, flush=True)
    res = dict(clip=os.path.abspath(a.clip), **info)
    res['cuts'] = scene_cuts(a.clip); print(len(res['cuts']), 'cuts', flush=True)
    edges = [0.0] + [c['time'] for c in res['cuts'] if c['kind'] == 'cut'] + [info['duration']]
    res['scenes'] = [[round(x, 3), round(y, 3)] for x, y in zip(edges, edges[1:]) if y - x > 0.02]
    res['subs'] = snap_subs_to_scenes(sub_events(a.clip), res['cuts']); print(len(res['subs']), 'subtitle events', flush=True)
    sheets(a.clip, a.outdir, a.every); scenes_sheet(a.clip, res['scenes'], a.outdir)
    if info['audio'] and not a.no_audio:
        from ..dialogue import extract_audio, demucs
        aud = os.path.join(a.outdir, 'clip_audio.wav')
        if not os.path.exists(aud): extract_audio(a.clip, aud)
        st = demucs(aud, os.path.join(a.outdir, 'stems'), 'htdemucs')
        res['stems'] = st
        res['transcript'] = transcript(os.path.join(st, 'vocals.wav')); print(len(res['transcript']), 'transcript segments', flush=True)
        if not a.no_sung: res['sung'] = risky_lines(os.path.join(st, 'vocals.wav'), res['transcript'])
    json.dump(res, open(os.path.join(a.outdir, 'scan.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    # short human summary
    with open(os.path.join(a.outdir, 'scan.txt'), 'w') as f:
        f.write(f"{a.clip}\n{info}\n\nSCENES ({len(res['scenes'])}):\n")
        f.write('  '.join(f"{x:.2f}-{y:.2f}" for x, y in res['scenes']) + '\n\nBURNED-IN SUBS:\n')
        for e in res['subs']: f.write(f"  {e['start']:7.2f}-{e['end']:7.2f} {e['pos']:6s} y {e['y0']}-{e['y1']}\n")
        if res.get('transcript'):
            f.write('\nTRANSCRIPT (vocal stem, Whisper small.en):\n')
            for s in res['transcript']: f.write(f"  {s['start']:7.2f}-{s['end']:7.2f}  {s['text']}\n")
        if res.get('sung'):
            f.write('\nLINES DEEPFILTERNET WOULD WIPE (sung insert / loud score under them: use RoFormer windows there):\n')
            for s in res['sung']: f.write(f"  {s['start']:7.2f}-{s['end']:7.2f}  {s['wiped_fraction']:.0%} wiped  {s['text']}\n")
    print(open(os.path.join(a.outdir, 'scan.txt')).read())


if __name__ == '__main__':
    main(sys.argv[1:])
