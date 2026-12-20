"""Automatic QA of a built version. Run it before anything is sent to the user.

python -m amv qa SPEC [--ver v1] [--skip-whisper]
-> work/<amv>/<ver>/qa/report.md (+ report.json, cuts_NN.jpg); exit code 1 if anything FAILs.

Checks
  frames      final 9:16 + 16:9 frame count and duration == the spec (song.end - song.start at fps)
  cuts        no shot crosses a source scene cut (scdet). Uses the real seek rule: ffmpeg starts on the first
              frame AT OR AFTER -ss, so a shot starting right after a cut starts half a frame early, and the last
              used frame must still be before the next cut. Transition overlaps count.
  subs        the shot's source window does not contain a burned-in subtitle (top or bottom) during the shot
  text        no text outside the zoomed 9:16 window (from the text step)
  dialogue    Whisper (small.en) transcription of the FINAL mix contains every dialogue line (>= 60% of its words)
  dropouts    no holes in the dialogue passages of the final mix (sudden >15 dB dips that recover within 150 ms)
  loudness    integrated -14 LUFS (+-0.7), true peak <= -1 dBTP (+0.1 tolerance after AAC)
  sheets      contact sheets of every cut (2 frames before, 2 after) for the frame-by-frame look
"""
import os, sys, re, json, subprocess, argparse, difflib
import numpy as np, soundfile as sf
from . import spec as SP, engine as L
from .build import Build

PASS, WARN, FAIL = 'PASS', 'WARN', 'FAIL'


def nframes(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                        'stream=nb_read_packets,r_frame_rate:format=duration', '-of', 'json', path], capture_output=True, text=True)
    j = json.loads(r.stdout)
    return int(j['streams'][0]['nb_read_packets']), float(j['format']['duration'])


def scan_for(b, name, path):
    """cuts + subs of a source, cached in work/<amv>/scan/<name>/scan.json (full scan if it exists)"""
    from .analyze import clipscan as C
    d = os.path.join(b.wd, 'scan', name); f = os.path.join(d, 'scan.json')
    if os.path.exists(f): return json.load(open(f))
    os.makedirs(d, exist_ok=True)
    res = dict(clip=path, **C.probe(path)); res['cuts'] = C.scene_cuts(path); res['subs'] = C.sub_events(path)
    json.dump(res, open(f, 'w'), indent=1)
    return res


def src_window(fx, info):
    """source pixel rows/cols the shot shows"""
    if fx.get('win'):
        x, y, w, h = fx['win']; return x, y, x + w, y + h
    sy = fx.get('sy', L.SRC_Y); return 0, sy, info['width'], sy + 874


def check_cuts_subs(b, R):
    fps = b.fps; shots = b.shots
    used = []
    for i, (a, e, s, sp, fx) in enumerate(shots):
        name = fx['_srcname']; info = scan_for(b, name, fx['src'])
        a, e = L.q(a), L.q(e)
        ext = L.q(shots[i + 1][4]['trans'][1]) if i + 1 < len(shots) and shots[i + 1][4].get('trans') else 0
        n = round((e - a + ext) * fps)
        sfps = info.get('fps') or fps
        first = np.ceil(s * sfps - 1e-6) / sfps                      # first source frame at/after -ss
        last = first if fx.get('freeze') else first + (n - 1) * sp / fps
        tag = f"shot {i:02d} ({fx.get('_note', '')[:40]})"
        if not fx.get('freeze'):
            for j, (n2, f2, l2) in enumerate(used):
                if n2 == name and min(last, l2) - max(first, f2) > 0.2:
                    R.append((FAIL, 'reuse', f"{tag}: source {first:.2f}-{last:.2f} repeats footage of shot {j:02d} "
                                             f"({f2:.2f}-{l2:.2f}): never show the same footage twice in one edit"))
        used.append((name, first, last))
        inside = [c for c in info['cuts'] if first + 1e-3 < c['time'] <= last + 0.5 / sfps]
        hard = [c['time'] for c in inside if c.get('kind', 'cut') == 'cut']
        soft = [f"{c['time']} ({c.get('kind')})" for c in inside if c.get('kind', 'cut') != 'cut']
        if hard:
            R.append((FAIL, 'cuts', f"{tag}: source {first:.3f}-{last:.3f} crosses scene cut(s) {hard}"))
        if soft:
            R.append((WARN, 'cuts', f"{tag}: source {first:.3f}-{last:.3f} has weak/burst cut(s) {soft}: look at the frames "
                                    f"(flicker/flash, or a real dark cut?)"))
        near = [c['time'] for c in info['cuts'] if c.get('kind', 'cut') == 'cut' and abs(c['time'] - first) < 0.6 / sfps and c['time'] > first + 1e-3]
        if near:
            R.append((WARN, 'cuts', f"{tag}: starts within a frame of cut {near}"))
        x0, y0, x1, y1 = src_window(fx, info)
        for ev in info.get('subs', []):
            if ev['end'] < first or ev['start'] > last: continue
            if ev['y1'] + 6 > y0 and ev['y0'] - 6 < y1:
                R.append((FAIL, 'subs', f"{tag}: burned-in {ev['pos']} sub y {ev['y0']}-{ev['y1']} at src {ev['start']}-{ev['end']} "
                                        f"is inside the window rows {y0}-{y1}"))
    if not any(r[1] in ('cuts', 'subs') and r[0] == FAIL for r in R):
        R.append((PASS, 'cuts', f"{len(shots)} shots: none crosses a source cut, no burned-in subs in any window"))


def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower().replace('in\'', 'ing'))


def check_dialogue(b, R, final):
    """every line must be heard by Whisper (small.en): in the whole final mix, or in the line's own window of it
    (PASS); only in the dialogue track = masked by the band (WARN: listen); not even there (FAIL).
    Whisper is borderline on a line sung over by the band's lyrics: the approved #5 passes or fails "Sure we can"
    depending on context, so a single miss in the mix is a WARN, not a FAIL."""
    pieces = (b.spec.get('dialogue') or {}).get('pieces') or []
    if not pieces:
        R.append((PASS, 'dialogue', 'no dialogue in this edit')); return
    import whisper, librosa
    m = whisper.load_model('small.en')
    def load16(path):
        y, sr = sf.read(path, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
        return librosa.resample(y, orig_sr=sr, target_sr=16000).astype(np.float32)
    mix, dlg = load16(f"{b.out}/mix.wav"), load16(f"{b.out}/dlg_final.wav")
    r = m.transcribe(mix, word_timestamps=True, language='en', fp16=False, condition_on_previous_text=False)
    words = [(norm(w['word']), w['start'], w['end']) for s in r['segments'] for w in s.get('words', [])]
    json.dump(r['segments'], open(f"{b.out}/qa/whisper_final.json", 'w'), indent=1, default=str)
    def score(want, got):
        sm = difflib.SequenceMatcher(None, want, got)
        return sum(bl.size for bl in sm.get_matching_blocks()) / len(want)
    def window(y, at, dur):
        seg = y[int(max(0, at - 0.4) * 16000):int((at + dur + 0.4) * 16000)]
        return [norm(w) for w in m.transcribe(seg, language='en', fp16=False, condition_on_previous_text=False,
                                              temperature=0)['text'].split() if norm(w)]
    for p in pieces:
        at = b.S(p['at']); dur = (p['to'] - p['from']) / p.get('tempo', 1.0)
        want = [norm(w) for w in p.get('text', '').split() if norm(w)]
        if not want: continue
        got = [w for w, s, e in words if s < at + dur + 0.6 and e > at - 0.4]
        h1 = score(want, got)
        if h1 >= 0.6:
            R.append((PASS, 'dialogue', f"{p.get('text')!r} @ {at:.2f}s: {h1:.0%} heard in the mix -> {' '.join(got)}")); continue
        got2 = window(mix, at, dur); h2 = score(want, got2)
        if h2 >= 0.6:
            R.append((PASS, 'dialogue', f"{p.get('text')!r} @ {at:.2f}s: {h2:.0%} heard in its window of the mix -> {' '.join(got2)}")); continue
        got3 = window(dlg, at, dur); h3 = score(want, got3)
        if h3 >= 0.6:
            R.append((WARN, 'dialogue', f"{p.get('text')!r} @ {at:.2f}s: clear in the dialogue track ({' '.join(got3)}) but Whisper "
                                        f"misses it in the mix ({' '.join(got) or '-'} / {' '.join(got2) or '-'}): masked by the band? LISTEN"))
        else:
            R.append((FAIL, 'dialogue', f"{p.get('text')!r} @ {at:.2f}s: not heard even in the dialogue track -> {' '.join(got3) or '(nothing)'}"))


def _env(path, hop_s=0.01):
    y, sr = sf.read(path, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
    hop = int(hop_s * sr)
    return 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, mode='same')[::hop]) + 1e-9)


def check_dropouts(b, R):
    """holes inside dialogue lines of the dialogue track: gate-like (>= 30 dB drop within 20 ms that comes back within
    150 ms) or digital silence (< -90 dBFS for 30 ms+ between speech). Natural pauses decay and are not flagged.
    (#5 v2: a noise gate on the dialogue made an audible hole.)"""
    pieces = (b.spec.get('dialogue') or {}).get('pieces') or []
    if not pieces: return
    d = _env(f"{b.out}/dlg_final.wav")
    holes = []
    for p in pieces:
        i0 = int(b.S(p['at']) * 100) + 6; i1 = int((b.S(p['at']) + (p['to'] - p['from']) / p.get('tempo', 1.0)) * 100) - 6
        seg = d[max(0, i0):i1]; run = 0
        for k in range(3, len(seg) - 16):
            if seg[k - 2] - seg[k] >= 30 and seg[k - 2] > -50 and max(seg[k + 1:k + 16]) - seg[k] >= 30:
                holes.append(('gate-like drop', (i0 + k) / 100, p.get('text', '')[:30]))
            run = run + 1 if seg[k] < -90 else 0
            if run == 3 and k >= 5 and seg[max(0, k - 12):k - 2].max() > -50 and seg[k + 1:k + 12].max() > -50:
                holes.append(('digital silence', (i0 + k) / 100, p.get('text', '')[:30]))
    if holes:
        for h in holes[:12]: R.append((FAIL, 'dropouts', f"{h[0]} in the dialogue at {h[1]:.2f}s ({h[2]})"))
    else:
        R.append((PASS, 'dropouts', f"no gate-like holes in {len(pieces)} dialogue lines"))


def check_loudness(b, R, final):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', final, '-filter_complex', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    A = b.spec.get('audio') or {}
    tI, tTP = A.get('lufs', -14), A.get('true_peak', -1)
    R.append((PASS if abs(I - tI) <= 0.7 else FAIL, 'loudness', f"integrated {I:.1f} LUFS (target {tI})"))
    R.append((PASS if TP <= tTP + 0.1 else FAIL, 'loudness', f"true peak {TP:.1f} dBTP (max {tTP})"))


def cut_sheets(b, video, outdir):
    from PIL import Image, ImageDraw, ImageFont
    fps = b.fps
    bounds = [round(L.q(a) * fps) for a, *_ in b.shots[1:]]
    want = sorted({k for f in bounds for k in (f - 2, f - 1, f, f + 1) if k >= 0})
    W, H = 480, 270
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    got, n, ws = {}, 0, set(want)
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if n in ws: got[n] = Image.frombuffer('RGB', (W, H), buf)
        n += 1
    p.wait()
    font = ImageFont.load_default()
    per = 8; files = []
    for k in range(0, len(bounds), per):
        grp = bounds[k:k + per]
        sheet = Image.new('RGB', (4 * (W + 4), len(grp) * (H + 22)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
        for r, f in enumerate(grp):
            d.text((4, r * (H + 22) + 4), f"cut {k + r + 1}: frame {f}  ({f / fps:.3f}s)  shot {k + r} -> {k + r + 1}", fill=(255, 220, 0), font=font)
            for c, fr in enumerate((f - 2, f - 1, f, f + 1)):
                if fr in got: sheet.paste(got[fr], (c * (W + 4), r * (H + 22) + 20))
        fn = os.path.join(outdir, f'cuts_{k // per:02d}.jpg'); sheet.save(fn, quality=82); files.append(fn)
    return files


def run(spec_path, ver=None, skip_whisper=False):
    b = Build(spec_path, ver)
    qd = f"{b.out}/qa"; os.makedirs(qd, exist_ok=True)
    R = []
    final = b.final
    want = b.frames
    for label, path in (('9:16 final', final), ('16:9 master', b.wide)):
        if not os.path.exists(path): R.append((FAIL, 'frames', f"{label} missing: {path}")); continue
        n, dur = nframes(path)
        R.append((PASS if n == want else FAIL, 'frames', f"{label}: {n} frames, {dur:.3f} s (spec {want} frames = {want / b.fps:.3f} s @ {b.fps} fps)"))
    check_cuts_subs(b, R)
    tr = f"{b.out}/text_report.json"
    if os.path.exists(tr):
        o = json.load(open(tr))['text_outside_916_window']
        R.append((PASS if not o else WARN, 'text', 'all text inside the zoomed 9:16 window' if not o else
                  f"text outside the 9:16 window on {len(o)} frames (first {o[0]})"))
    if os.path.exists(final):
        check_loudness(b, R, final)
        check_dropouts(b, R)
        if not skip_whisper: check_dialogue(b, R, final)
        sheets = cut_sheets(b, f"{b.out}/video_text.mp4", qd)
        R.append((PASS, 'sheets', f"{len(sheets)} cut-boundary contact sheets: look at every one: {', '.join(os.path.basename(s) for s in sheets)}"))
    fails = [r for r in R if r[0] == FAIL]
    md = [f"# QA {b.slug} {b.ver}: {'FAIL' if fails else 'PASS'}", '']
    md += [f"- **{s}** [{k}] {m}" for s, k, m in R]
    open(f"{qd}/report.md", 'w').write('\n'.join(md) + '\n')
    json.dump(R, open(f"{qd}/report.json", 'w'), indent=1)
    print('\n'.join(md))
    return not fails


def main(argv):
    p = argparse.ArgumentParser(prog='amv qa')
    p.add_argument('spec'); p.add_argument('--ver'); p.add_argument('--skip-whisper', action='store_true')
    a = p.parse_args(argv)
    sys.exit(0 if run(a.spec, a.ver, a.skip_whisper) else 1)


if __name__ == '__main__':
    main(sys.argv[1:])
