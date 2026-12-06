"""Song map from demucs stems.

python -m amv songmap SONG.wav OUTDIR [--from 140 --to 185] [--stems DIR]
-> OUTDIR/songmap.json + songmap.png (+ songmap_zoom.png for --from/--to)

What it finds (all in song seconds):
  stems      per-stem level (dB) every 50 ms, and on/off activity
  sections   spans with the same set of active stems (e.g. "bass+vocals" = drumless breakdown, "full band")
  drops      LANDINGS: bass, guitars (other) and kick all attack together, each >= 3 dB up on the 2 s before
             (drum_returns: kick re-entries where bass/guitars didn't jump).
             The real drop is where they land together AFTER the sung line, not the first loud drum hit:
             a loud drum onset shortly before a landing is reported as a fill (#5: fill 163.84, drop 164.11).
  fills      bursts of dense drum onsets ending into a landing / bar line
  grids      8th-note grid per section, fitted to the DRUM onsets (period + phase), not the beat tracker
             (librosa's tracker drifted on #5). Anchor = the strongest drum onset on the grid. grids_local: the same
             in 8 s windows (a live band drifts; use the local grid for a collage).
  vocals     sung phrases (vocal stem on), for lyric line windows
Demucs stems are 44.1 kHz while the songs are 48 kHz: everything here is in seconds, never sample indices.
"""
import os, sys, json, argparse
import numpy as np, soundfile as sf, librosa

HOP = 512
SR = 44100


def stems_for(song, stemdir=None):
    from ..dialogue import demucs
    if stemdir and os.path.exists(os.path.join(stemdir, 'drums.wav')): return stemdir
    out = os.path.join(os.path.dirname(os.path.abspath(song)), 'stems')
    return demucs(song, out, 'htdemucs')


def load_mono(p):
    y, sr = sf.read(p, dtype='float32')
    y = y.mean(1) if y.ndim > 1 else y
    if sr != SR: y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    return y


def env_db(y, hop=HOP):
    r = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    return 20 * np.log10(r + 1e-7)


def smooth(x, n):
    return np.convolve(x, np.ones(n) / n, mode='same') if n > 1 else x


def onsets(y, fmax=None, fmin=None, delta=0.12, backtrack=False):
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    if fmax: S = S[f <= fmax]
    if fmin: S = S[(f if not fmax else f[f <= fmax]) >= fmin]
    st = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S, ref=np.max), sr=SR, hop_length=HOP)
    st = st / (st.max() + 1e-9)
    fr = librosa.onset.onset_detect(onset_envelope=st, sr=SR, hop_length=HOP, delta=delta, backtrack=backtrack)
    return librosa.frames_to_time(fr, sr=SR, hop_length=HOP), st[fr], st


def fit_grid(on_t, on_s, t0, t1, period0):
    """best 8th-note period/phase for onsets in [t0, t1]: maximise strength of onsets within 30 ms of the grid"""
    m = (on_t >= t0) & (on_t < t1)
    ot, os_ = on_t[m], on_s[m]
    if len(ot) < 6: return None
    best = None
    for p in np.linspace(period0 * 0.97, period0 * 1.03, 241):
        for ph in np.linspace(0, p, 60, endpoint=False):
            d = np.abs(((ot - t0 - ph + p / 2) % p) - p / 2)
            sc = np.sum(os_ * np.exp(-(d / 0.018) ** 2))
            if best is None or sc > best[0]: best = (sc, p, ph)
    sc, p, ph = best
    # refine phase on the anchor: strongest onset that sits on the grid
    d = np.abs(((ot - t0 - ph + p / 2) % p) - p / 2)
    on = d < 0.03
    if not on.any(): return None
    k = np.argmax(np.where(on, os_, -1)); anchor = float(ot[k])
    # least-squares refine period using all on-grid onsets around the anchor
    idx = np.round((ot[on] - anchor) / p)
    if len(np.unique(idx)) > 3:
        A = np.vstack([idx, np.ones_like(idx)]).T
        p2, a2 = np.linalg.lstsq(A, ot[on], rcond=None)[0]
        if abs(p2 - p) < 0.01 * p: p, anchor = float(p2), float(anchor + (a2 - anchor) * 0)  # keep the real onset as anchor
    return dict(start=round(t0, 3), end=round(t1, 3), period=round(float(p), 5), bpm=round(60 / (2 * p), 2),
                anchor=round(anchor, 3), fit=round(float(on.mean()), 2), onsets=int(len(ot)))


def analyse(song, stemdir=None, t_from=None, t_to=None):
    sd = stems_for(song, stemdir)
    Y = {k: load_mono(os.path.join(sd, f'{k}.wav')) for k in ('drums', 'bass', 'other', 'vocals')}
    dur = len(Y['drums']) / SR
    E = {k: smooth(env_db(v), 4) for k, v in Y.items()}
    t = librosa.frames_to_time(np.arange(len(E['drums'])), sr=SR, hop_length=HOP)
    # activity: within 20 dB of the stem's loud level (95th pct), held >= 0.4 s
    act = {}
    for k, e in E.items():
        on = smooth((e > np.percentile(e, 95) - 20).astype(float), int(0.4 * SR / HOP)) > 0.5
        act[k] = on
    # sections by active-stem set (min 1.5 s)
    names = {'drums': 'drums', 'bass': 'bass', 'other': 'guitars', 'vocals': 'vocals'}
    # sections: split on DRUMS on/off first (breakdowns, returns, drops), then on bass/guitars changes that hold
    # >= 3 s; label each part by its majority stems. Vocals come and go between phrases: reported per section.
    def runs(mask, min_len):
        r, cur = [], None
        for i, v in enumerate(mask):
            if cur is None or v != cur[0]:
                if cur: r.append(cur)
                cur = [v, i, i]
            else: cur[2] = i
        r.append(cur)
        out = []
        for v, i0, i1 in r:      # absorb short runs into the previous run
            if out and (t[i1] - t[i0] < min_len or out[-1][0] == v): out[-1][2] = i1
            else: out.append([v, i0, i1])
        return out
    merged = []
    for dv, i0, i1 in runs(act['drums'], 1.0):
        key = [(bool(act['bass'][i]), bool(act['other'][i])) for i in range(i0, i1 + 1)]
        ids = {k: n for n, k in enumerate(sorted(set(key)))}; inv = {n: k for k, n in ids.items()}
        sub = runs([ids[k] for k in key], 3.0)
        for v, j0, j1 in sub:
            bb, oo = inv[v]
            st_ = tuple(k for k, on in (('drums', dv), ('bass', bb), ('other', oo)) if on)
            merged.append({'set': st_, 'start': float(t[i0 + j0]), 'end': float(t[i0 + j1])})
    def label(st):
        if set(st) >= {'drums', 'bass', 'other'}: return 'full band' + (' + vocals' if 'vocals' in st else '')
        if not st: return 'silence / near silence'
        if 'drums' not in st and st: return 'drumless: ' + '+'.join(names[k] for k in st)
        return '+'.join(names[k] for k in st)
    sections = []
    for s_ in merged:
        m_ = (t >= s_['start']) & (t <= s_['end'])
        voc = float(act['vocals'][m_].mean()) if m_.any() else 0.0
        st_ = s_['set'] + (('vocals',) if voc > 0.3 else ())
        sections.append(dict(start=round(s_['start'], 2), end=round(s_['end'], 2), stems=[names[k] for k in st_],
                             label=label(st_), vocals=round(voc, 2)))
    # onsets
    d_on, d_str, _ = onsets(Y['drums'])
    k_on, k_str, _ = onsets(Y['drums'], fmax=150, backtrack=True)    # attack start, not the strength peak
    b_on, b_str, _ = onsets(Y['bass'], fmax=400, delta=0.15)
    g_on, g_str, _ = onsets(Y['other'], delta=0.15)
    lvl = lambda k, tt, w=0.12: float(np.max(E[k][(t >= tt) & (t < tt + w)])) if np.any((t >= tt) & (t < tt + w)) else -140
    pre = lambda k, tt: float(np.median(E[k][(t >= tt - 2.0) & (t < tt - 0.15)])) if np.any((t >= tt - 2.0) & (t < tt - 0.15)) else -140
    # landings: kick onset with bass + guitar onsets within 60 ms, after a quieter stretch in at least one of them
    drops = []
    for kt, ks in zip(k_on, k_str):
        nb = b_on[np.abs(b_on - kt) < 0.08]; ng = g_on[np.abs(g_on - kt) < 0.08]
        if not len(nb) or not len(ng): continue
        jumps = {k: lvl(k, kt) - pre(k, kt) for k in ('drums', 'bass', 'other')}
        loud = {k: lvl(k, kt) > np.percentile(E[k], 90) - 8 for k in ('drums', 'bass', 'other')}
        if not all(loud.values()): continue
        score = sum(max(0, j) for j in jumps.values())
        if score < 6: continue
        drops.append(dict(time=round(float(kt), 3), score=round(score, 1), jumps_db={names[k]: round(v, 1) for k, v in jumps.items()},
                          strong=bool(min(jumps.values()) >= 3)))
    # merge landings within 1 s (keep the strongest)
    dd = []
    for d in sorted(drops, key=lambda d: d['time']):
        if dd and d['time'] - dd[-1]['time'] < 1.0:
            if d['score'] > dd[-1]['score']: dd[-1] = d
            continue
        dd.append(d)
    # loud drum hits shortly before a landing = fills (not the drop)
    for d in dd:
        before = [(float(x), float(s)) for x, s in zip(d_on, d_str) if d['time'] - 0.6 < x < d['time'] - 0.04 and s > 0.35]
        if before:
            d['fill_hits_before'] = [round(x, 3) for x, s in before]
            d['note'] = 'drum hit(s) just before are a FILL: the drop is the landing time, not the first loud hit'
        vb = [s for s in sections if s['start'] <= d['time'] - 0.3 <= s['end']]
        d['after_vocal_line'] = bool(np.any(act['vocals'][(t > d['time'] - 2) & (t < d['time'] - 0.1)]))
    # fills: >= 4 drum onsets in 0.6 s ending within 0.15 s of a landing or a grid bar
    fills = []
    for i in range(len(d_on)):
        w = d_on[(d_on > d_on[i]) & (d_on <= d_on[i] + 0.6)]
        if len(w) >= 3:
            fills.append(round(float(d_on[i]), 3))
    fl = []
    for f in fills:
        if not fl or f - fl[-1][1] > 0.5: fl.append([f, f + 0.6])
        else: fl[-1][1] = f + 0.6
    fills = [dict(start=round(a, 3), end=round(b, 3)) for a, b in fl]
    # grid per drummed section
    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=Y['drums'], sr=SR, hop_length=HOP)[0])[0]) or 120.0
    p0 = 60 / tempo / 2
    while p0 < 0.2: p0 *= 2
    while p0 > 0.45: p0 /= 2
    grids = []
    for s in sections:
        if 'drums' in s['stems'] and s['end'] - s['start'] > 4:
            g = fit_grid(d_on, d_str, s['start'], s['end'], p0)
            if g: g['section'] = s['label']; grids.append(g)
    # local grids: the band plays without a click, the tempo drifts -> fit 8 s windows (hop 4 s)
    local = []
    for s_ in sections:
        if 'drums' not in s_['stems']: continue
        a_ = s_['start']
        while a_ + 4 <= s_['end']:
            g = fit_grid(d_on, d_str, a_, min(s_['end'], a_ + 8), p0)
            if g: local.append(g)
            a_ += 4
    # vocal phrases
    vp, cur = [], None
    for i, a in enumerate(act['vocals']):
        if a and cur is None: cur = t[i]
        if not a and cur is not None:
            if t[i] - cur > 0.3: vp.append([round(float(cur), 2), round(float(t[i]), 2)])
            cur = None
    res = dict(song=os.path.basename(song), duration=round(dur, 2), stems_dir=sd, tracker_bpm=round(tempo, 2),
               sections=sections, drops=[d for d in dd if d['strong']], drum_returns=[d for d in dd if not d['strong']],
               fills=fills, grids=grids, grids_local=local, vocal_phrases=vp,
               drum_onsets=[round(float(x), 3) for x in d_on], kick_onsets=[round(float(x), 3) for x in k_on])
    return res, (t, E, d_on, k_on, b_on, g_on)


def plot(res, data, out, t_from=None, t_to=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    t, E, d_on, k_on, b_on, g_on = data
    a, b = (t_from or 0), (t_to or res['duration'])
    m = (t >= a) & (t <= b)
    fig, ax = plt.subplots(5, 1, figsize=(18 if (b - a) > 60 else 14, 9), sharex=True,
                           gridspec_kw=dict(height_ratios=[1, 1, 1, 1, 0.5]))
    cols = dict(drums='#d64', bass='#46c', other='#4a4', vocals='#a4a')
    for i, k in enumerate(('drums', 'bass', 'other', 'vocals')):
        ax[i].plot(t[m], E[k][m], color=cols[k], lw=0.8)
        ax[i].set_ylabel({'other': 'guitars'}.get(k, k)); ax[i].set_ylim(-70, 0)
        ons = {'drums': d_on, 'bass': b_on, 'other': g_on, 'vocals': []}[k]
        for x in ons:
            if a <= x <= b: ax[i].axvline(x, color=cols[k], alpha=0.25, lw=0.6)
    for x in k_on:
        if a <= x <= b: ax[0].axvline(x, color='k', alpha=0.4, lw=0.8, ymax=0.15)
    for d in res['drops']:
        if a <= d['time'] <= b:
            for axx in ax[:4]: axx.axvline(d['time'], color='red', lw=1.6)
            ax[0].text(d['time'], -5, f" LAND {d['time']:.2f}", color='red', fontsize=8, va='top')
            for f in d.get('fill_hits_before', []):
                ax[0].axvline(f, color='orange', lw=1.2, ls='--')
    for f in res['fills']:
        if f['end'] >= a and f['start'] <= b: ax[0].axvspan(f['start'], f['end'], color='orange', alpha=0.15)
    for g in res['grids']:
        xs = np.arange(g['anchor'], g['start'] - g['period'], -g['period'])[::-1].tolist() + \
             np.arange(g['anchor'] + g['period'], g['end'], g['period']).tolist()
        for j, x in enumerate(xs):
            if a <= x <= b: ax[4].axvline(x, color='k', lw=0.4 if round((x - g['anchor']) / g['period']) % 2 else 0.9)
    for s in res['sections']:
        if s['end'] >= a and s['start'] <= b:
            ax[4].axvspan(max(a, s['start']), min(b, s['end']), alpha=0.15,
                          color='#c33' if s['label'].startswith('full') else '#39c' if 'drumless' in s['label'] else '#999')
            ax[4].text(max(a, s['start']) + 0.1, 0.5, s['label'], fontsize=7, va='center')
    ax[4].set_yticks([]); ax[4].set_ylabel('sections\n8th grid')
    ax[-1].set_xlim(a, b); ax[-1].set_xlabel('song time (s)')
    step = 1 if (b - a) <= 45 else 5 if (b - a) <= 120 else 10
    ax[-1].set_xticks(np.arange(np.floor(a / step) * step, b + 0.01, step))
    fig.suptitle(f"{res['song']}: stems (dB), onsets, landings (red), fill hits (orange dashed), sections, 8th grid", fontsize=10)
    fig.tight_layout(); fig.savefig(out, dpi=110); plt.close(fig)


def main(argv):
    p = argparse.ArgumentParser(prog='amv songmap')
    p.add_argument('song'); p.add_argument('outdir')
    p.add_argument('--from', dest='t_from', type=float); p.add_argument('--to', dest='t_to', type=float)
    p.add_argument('--stems')
    a = p.parse_args(argv)
    os.makedirs(a.outdir, exist_ok=True)
    res, data = analyse(a.song, a.stems)
    json.dump(res, open(os.path.join(a.outdir, 'songmap.json'), 'w'), indent=1)
    plot(res, data, os.path.join(a.outdir, 'songmap.png'))
    if a.t_from is not None:
        plot(res, data, os.path.join(a.outdir, 'songmap_zoom.png'), a.t_from, a.t_to)
    print('sections:'); [print(f"  {s['start']:7.2f}-{s['end']:7.2f}  {s['label']}") for s in res['sections']]
    print('landings (drop candidates):'); [print('  ', d) for d in res['drops']]
    print('grids:'); [print('  ', g) for g in res['grids']]
    print('->', a.outdir)


if __name__ == '__main__':
    main(sys.argv[1:])
