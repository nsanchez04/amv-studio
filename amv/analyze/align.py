"""Per-line lyric alignment (what worked on #5).

python -m amv align SONG.wav LYRICS.md OUTDIR --from 164 --to 183.3 [--vocals vocals.wav] [--lines lines.txt]
-> OUTDIR/lyrics_align.json, OUTDIR/lyrics_spec_*.png (zoomed spectrogram + loudness with every word marked)

1. Locate lines: Whisper small.en (word times) on the demucs vocal stem; each sung line is matched to the lyric
   file's lines (the file lists repeated choruses once). Differences between the file and what is sung are
   reported (#5: the file says "on my face", the singer sings "IN my face") - check them by ear/eye.
   Or give the lines yourself: --lines file with "start end text" per line (song seconds).
2. MMS_FA forced alignment PER LINE in a tight window (line +-0.35 s). Whole-section alignment collapsed on #5.
3. Snap each word start to the nearest vocal onset within 150 ms.
4. Check the PNG: word starts must sit on the syllable onsets. Then start the word's animation ~2 frames early.
"""
import os, sys, re, json, argparse, difflib
import numpy as np, soundfile as sf, librosa

SR16 = 16000


def norm(w): return re.sub(r"[^a-z']", '', w.lower())


def lyric_lines(md):
    out = []
    for ln in open(md, encoding='utf-8'):
        ln = ln.strip()
        if not ln or ln.startswith('#'): continue
        ws = [norm(w) for w in ln.split()]
        ws = [w for w in ws if w]
        if ws and ln not in [o['text'] for o in out]: out.append(dict(text=ln, words=ws))
    return out


def load(p, t0, t1):
    info = sf.info(p)
    y, sr = sf.read(p, start=int(t0 * info.samplerate), stop=int(t1 * info.samplerate), dtype='float32')
    return (y.mean(1) if y.ndim > 1 else y), sr


def whisper_words(vocals, t0, t1, model='small.en'):
    import whisper
    y, sr = load(vocals, t0, t1)
    y16 = librosa.resample(y, orig_sr=sr, target_sr=SR16).astype(np.float32)
    m = whisper.load_model(model)
    r = m.transcribe(y16, word_timestamps=True, language='en', condition_on_previous_text=False, fp16=False)
    ws = []
    for seg in r['segments']:
        for w in seg.get('words', []):
            n = norm(w['word'])
            if n: ws.append(dict(word=n, start=t0 + w['start'], end=t0 + w['end']))
    return ws


def locate_lines(ws, lines):
    """greedy, in time order: at each position take the lyric line whose words best match the next few heard words"""
    found, p = [], 0
    while p < len(ws):
        best = None
        for L in lines:
            n = len(L['words'])
            for k in (n - 1, n, n + 1):
                if k < 1 or p + k > len(ws): continue
                heard = [w['word'] for w in ws[p:p + k]]
                r = difflib.SequenceMatcher(None, ' '.join(L['words']), ' '.join(heard)).ratio()
                if best is None or r > best[0]: best = (r, L, k, heard)
        if best and best[0] >= 0.6:
            r, L, k, heard = best
            diff = [d for d in difflib.ndiff(L['words'], heard) if d[0] in '+-']
            found.append(dict(text=L['text'], words=L['words'], heard=heard, match=round(r, 2),
                              start=ws[p]['start'], end=ws[p + k - 1]['end'], diff=diff))
            p += k
        else:
            p += 1
    return found


_mms = None
W2V = 'facebook/wav2vec2-large-960h-lv60-self'
_w2v = None
def w2v_align(vocals, t0, t1, words):
    """Fallback when torchaudio (MMS_FA) is missing: English wav2vec2 CTC (transformers) + a numpy Viterbi
    forced alignment over the word letters (word boundary '|' between words, blanks allowed anywhere)."""
    global _w2v
    from huggingface_hub import try_to_load_from_cache
    if try_to_load_from_cache(W2V, 'config.json'): os.environ.setdefault('HF_HUB_OFFLINE', '1')   # cached: no Hub calls (rate limits)
    import torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    if _w2v is None: _w2v = (Wav2Vec2ForCTC.from_pretrained(W2V).eval(), Wav2Vec2Processor.from_pretrained(W2V))
    m, pr = _w2v
    y, sr = load(vocals, t0, t1)
    x = librosa.resample(y, orig_sr=sr, target_sr=SR16)
    with torch.inference_mode():
        lp = torch.log_softmax(m(torch.from_numpy(pr(x, sampling_rate=SR16).input_values[0])[None]).logits[0], -1).numpy()
    voc = pr.tokenizer.get_vocab(); blank = voc['<pad>']
    toks, owner = [], []
    for wi, w in enumerate(words):
        for ch in w.upper():
            if ch in voc: toks.append(voc[ch]); owner.append(wi)
    # CTC trellis over the extended label sequence (blank, t1, blank, t2, ..., blank)
    L = [blank]
    for t in toks: L += [t, blank]
    T, S = lp.shape[0], len(L)
    D = np.full((T, S), -np.inf); bp = np.zeros((T, S), np.int8)
    D[0, 0] = lp[0, L[0]]; D[0, 1] = lp[0, L[1]]
    for t in range(1, T):
        for s in range(S):
            c = [D[t - 1, s], D[t - 1, s - 1] if s > 0 else -np.inf,
                 D[t - 1, s - 2] if s > 1 and L[s] != blank and L[s] != L[s - 2] else -np.inf]
            k = int(np.argmax(c)); D[t, s] = c[k] + lp[t, L[s]]; bp[t, s] = k
    s = S - 1 if D[-1, S - 1] >= D[-1, S - 2] else S - 2
    path = [0] * T
    for t in range(T - 1, -1, -1):
        path[t] = s; s -= bp[t, s]
    ratio = len(x) / T / SR16
    spans = {}
    for t, s in enumerate(path):
        if s % 2 == 1:
            wi = owner[s // 2]; a = spans.setdefault(wi, [t, t, []]); a[1] = t; a[2].append(float(np.exp(lp[t, L[s]])))
    out = []
    for wi in range(len(words)):
        a, b, sc = spans.get(wi, [0, 0, [0.0]])
        out.append((t0 + a * ratio, t0 + (b + 1) * ratio, float(np.mean(sc))))
    return out, y, sr


def mms_align(vocals, t0, t1, words):
    global _mms
    import torch
    try:
        import torchaudio
    except ImportError:
        return w2v_align(vocals, t0, t1, words)
    bundle = torchaudio.pipelines.MMS_FA
    if _mms is None: _mms = bundle.get_model(with_star=False).eval()
    y, sr = load(vocals, t0, t1)
    wav = torch.from_numpy(librosa.resample(y, orig_sr=sr, target_sr=SR16))[None]
    with torch.inference_mode():
        em, _ = _mms(wav)
    tok, al = bundle.get_tokenizer(), bundle.get_aligner()
    spans = al(em[0], tok(words))
    ratio = wav.shape[1] / em.shape[1] / SR16
    return [(t0 + sp[0].start * ratio, t0 + sp[-1].end * ratio, float(np.mean([s.score for s in sp]))) for sp in spans], y, sr


def vocal_onsets(y, sr, t0):
    on = librosa.onset.onset_detect(y=y, sr=sr, units='time', backtrack=True, hop_length=256)
    return on + t0


def spec_png(vocals, t0, t1, rows, out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    y, sr = load(vocals, t0, t1)
    S = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=2048, hop_length=256)), ref=np.max)
    rms = 20 * np.log10(librosa.feature.rms(y=y, hop_length=256)[0] + 1e-7)
    tt = t0 + np.arange(S.shape[1]) * 256 / sr
    fig, ax = plt.subplots(2, 1, figsize=(max(12, (t1 - t0) * 1.6), 6), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
    f = librosa.fft_frequencies(sr=sr, n_fft=2048); m = f <= 4000
    ax[0].pcolormesh(tt, f[m], S[m], shading='auto', cmap='magma', vmin=-70, vmax=0)
    ax[1].plot(tt[:len(rms)], rms[:len(tt)], color='k', lw=0.8); ax[1].set_ylim(-60, 0); ax[1].set_ylabel('dB')
    for w in rows:
        if t0 <= w['start'] <= t1:
            for a in ax: a.axvline(w['start'], color='cyan', lw=1)
            ax[0].text(w['start'], 3700, w['word'].upper(), color='cyan', fontsize=9, rotation=90, va='top')
    ax[1].set_xlabel('song time (s)'); ax[0].set_ylabel('Hz')
    ax[1].set_xticks(np.arange(np.ceil(t0 * 2) / 2, t1, 0.5))
    fig.tight_layout(); fig.savefig(out, dpi=90); plt.close(fig)


def main(argv):
    p = argparse.ArgumentParser(prog='amv align')
    p.add_argument('song'); p.add_argument('lyrics'); p.add_argument('outdir')
    p.add_argument('--from', dest='t0', type=float, required=True); p.add_argument('--to', dest='t1', type=float, required=True)
    p.add_argument('--vocals', help='demucs vocal stem (default: stems next to the song, made if missing)')
    p.add_argument('--lines', help='file of "start end text" lines (skips Whisper line finding)')
    p.add_argument('--snap', type=float, default=0.15)
    a = p.parse_args(argv)
    os.makedirs(a.outdir, exist_ok=True)
    if not a.vocals:
        from .songmap import stems_for
        a.vocals = os.path.join(stems_for(a.song), 'vocals.wav')
    if a.lines:
        found = []
        for ln in open(a.lines):
            if ln.strip():
                s, e, txt = ln.split(None, 2)
                found.append(dict(text=txt.strip(), words=[w for w in map(norm, txt.split()) if w], start=float(s), end=float(e), diff=[]))
    else:
        found = locate_lines(whisper_words(a.vocals, a.t0, a.t1), lyric_lines(a.lyrics))
    allw = []
    for L in found:
        w0, w1 = max(a.t0, L['start'] - 0.35), min(a.t1, L['end'] + 0.35)
        words = L['heard'] if L.get('diff') and L.get('heard') and len(L['heard']) == len(L['words']) else L['words']
        spans, y, sr = mms_align(a.vocals, w0, w1, words)
        on = vocal_onsets(y, sr, w0)
        L['aligned'] = []
        for wd, (s, e, sc) in zip(words, spans):
            near = on[np.argmin(np.abs(on - s))] if len(on) else s
            st = near if abs(near - s) <= a.snap else s
            r = dict(word=wd, start=round(float(st), 3), raw=round(float(s), 3), end=round(float(e), 3), score=round(sc, 2))
            L['aligned'].append(r); allw.append(r)
        L['used_words'] = words
    json.dump(dict(window=[a.t0, a.t1], vocals=a.vocals, lines=found), open(os.path.join(a.outdir, 'lyrics_align.json'), 'w'), indent=1)
    step = 10.0; k = 0; t = a.t0
    while t < a.t1:
        spec_png(a.vocals, t, min(a.t1, t + step), allw, os.path.join(a.outdir, f'lyrics_spec_{k:02d}.png')); t += step; k += 1
    for L in found:
        flag = f"   <-- file says {L['words']}, sung {L['heard']}" if L.get('diff') else ''
        print(f"{L['start']:8.2f}  {L['text']}{flag}")
        print('          ' + '  '.join(f"{w['word']}@{w['start']:.3f}" for w in L['aligned']))
    print('->', a.outdir)


if __name__ == '__main__':
    main(sys.argv[1:])
