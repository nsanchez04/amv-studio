"""Dialogue stem that works under the band (AMV #5):
  clip audio -> demucs htdemucs_ft (vocals) -> DeepFilterNet3 speech enhancement PER LINE (best lead-in), NO gate.
  Windows where the anime has a SUNG insert song under a line: BS-RoFormer (audio-separator,
  model_bs_roformer_ep_317_sdr_12.9755.ckpt) for that window -> DeepFilterNet capped at atten_lim_db=15,
  spliced in with short crossfades. Every line is level-matched separately in the build (one piece per line;
  don't extend a piece across a pause, the residual singing gets boosted).

usage: python -m amv dialogue SPEC            (uses spec.dialogue.chain; writes spec.dialogue.file)
       python -m amv.dialogue CLIP.mp4 OUT.wav [--roformer a-b ...] [--lim 15]
"""
import os, sys, subprocess, shutil, glob
import numpy as np, soundfile as sf

MODEL_DIR = os.environ.get('AMV_MODELS', '/opt/amv/models')
ROFORMER = 'model_bs_roformer_ep_317_sdr_12.9755.ckpt'
SR = 48000


def sh(*a):
    subprocess.run(list(a), check=True)


def extract_audio(clip, out, sr=44100):
    sh('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', clip, '-vn', '-ac', '2', '-ar', str(sr), '-c:a', 'pcm_s16le', out)


def demucs(wav, outdir, model='htdemucs_ft', two_stems=None):
    """-> folder with the stems (44.1 kHz!)"""
    name = os.path.splitext(os.path.basename(wav))[0]
    dst = os.path.join(outdir, model, name)
    if os.path.exists(os.path.join(dst, 'vocals.wav')): return dst
    args = [sys.executable, '-m', 'demucs', '-n', model, '-o', outdir, '-j', str(os.cpu_count() or 2)]
    if two_stems: args += ['--two-stems', two_stems]
    sh(*args, wav)
    return dst


_df = None
def deepfilter(x, sr, atten_lim_db=None):
    """mono float32 -> enhanced mono at 48 kHz"""
    global _df
    import torch, librosa
    from df.enhance import enhance, init_df
    if _df is None: _df = init_df()
    model, state, _ = _df
    x = x.mean(1) if x.ndim > 1 else x
    if sr != state.sr(): x = librosa.resample(x.astype(np.float32), orig_sr=sr, target_sr=state.sr())
    y = enhance(model, state, torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None], atten_lim_db=atten_lim_db)
    return y.squeeze(0).numpy()


def roformer_vocals(wav, outdir):
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.basename(wav).rsplit('.', 1)[0]
    done = [f for f in glob.glob(os.path.join(outdir, '*')) if 'Vocals' in os.path.basename(f) and stem in os.path.basename(f)]
    if done and os.path.getmtime(done[0]) > os.path.getmtime(wav): return max(done, key=os.path.getmtime)
    sh('audio-separator', wav, '-m', ROFORMER, '--model_file_dir', MODEL_DIR, '--output_dir', outdir,
       '--single_stem', 'Vocals', '--output_format', 'WAV')
    hits = [f for f in glob.glob(os.path.join(outdir, '*')) if 'Vocals' in os.path.basename(f)
            and os.path.basename(wav).rsplit('.', 1)[0] in os.path.basename(f)]
    return max(hits, key=os.path.getmtime)


def merge_windows(wins, pad, total):
    w = sorted((max(0, a - pad), min(total, b + pad)) for a, b in wins)
    out = []
    for a, b in w:
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out


def _env_db(x, sr, hop_s=0.05):
    h = int(sr * hop_s); n = len(x) // h
    return 20 * np.log10(np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, 1)) + 1e-9)


def wiped(raw, rsr, enh, esr, thresh=15.0):
    """seconds (relative) where DeepFilterNet removed >thresh dB of LOUD raw vocal (speech wiped, e.g. by a sung
    insert song or by DF's adaptation): candidates for RoFormer + atten_lim"""
    r, e = _env_db(raw, rsr), _env_db(enh, esr); n = min(len(r), len(e)); r, e = r[:n], e[:n]
    loud = r > r.max() - 12
    hit = loud & (r - e > thresh)
    return [round(float(i) * 0.05, 2) for i in np.where(hit)[0]], float(hit.sum() / max(1, loud.sum()))


def build(clip, out, roformer_windows=(), lim=15, workdir=None, pad=1.0, only=None, only_pad=3.0, line_lims=None,
          tail=None, tail_gain=0.25):
    """only = [(a, b), ...] clip-second windows actually used (the dialogue pieces): demucs runs on those padded by
    only_pad s (context) instead of the whole clip, and DeepFilterNet runs PER PIECE with the lead-in (0.3/1/3 s/window)
    that keeps the most speech. (DF adapts to what it heard before: 3 s of score before "I've been thinkin'" wiped
    the first words by 25 dB; 1 s before "What do you think" wiped "What".) Outside the pieces the stem is silent. A report lists lines where DF removed loud speech."""
    workdir = workdir or os.path.join(os.path.dirname(os.path.abspath(out)), 'dlg_work')
    os.makedirs(workdir, exist_ok=True)
    aud = os.path.join(workdir, 'clip_audio.wav')
    if not os.path.exists(aud): extract_audio(clip, aud)
    full, fsr = sf.read(aud, dtype='float32')
    total = len(full) / fsr
    wins = merge_windows(only, only_pad, total) if only else [[0.0, total]]
    pieces = list(only) if only else [(0.0, total)]
    y = np.zeros(int(round(total * SR)) + SR, np.float32)
    report = []
    for a, b in wins:
        tag = f'win_{a:07.2f}_{b:07.2f}' if only else 'clip_audio'
        seg = os.path.join(workdir, tag + '.wav')
        if only and not os.path.exists(seg): sf.write(seg, full[int(a * fsr):int(b * fsr)], fsr)
        stems = demucs(seg if only else aud, workdir, 'htdemucs_ft', two_stems='vocals')
        v, vsr = sf.read(os.path.join(stems, 'vocals.wav'), dtype='float32'); v = v.mean(1) if v.ndim > 1 else v
        for pa, pb in pieces:
            if not (a <= pa and pb <= b + 1e-6): continue
            # DF's first words depend on how much audio it heard before the line (1 s lead wiped "What" on #5,
            # 3 s wiped "I've been"): try several lead-ins, keep the one that preserves the most loud speech
            best = None
            for ld in sorted({min(x, pa - a) for x in (0.3, 1.0, 3.0, pa - a)}):
                s0 = pa - ld; s1 = min(b, pb + 0.3)
                raw = v[int((s0 - a) * vsr):int((s1 - a) * vsr)]
                e = deepfilter(raw, vsr, atten_lim_db=(line_lims or {}).get((pa, pb)))
                w, frac = wiped(raw[int((pa - s0) * vsr):int((pb - s0) * vsr)], vsr, e[int((pa - s0) * SR):int((pb - s0) * SR)], SR)
                if best is None or frac < best[0] - 0.02: best = (frac, ld, s0, e, w)
            frac, ld, s0, e, w = best
            print(f'DeepFilterNet3 (no gate) on line {pa:.2f}-{pb:.2f}: lead-in {ld:.1f} s, {frac:.0%} of loud speech wiped', flush=True)
            k0 = int(round((pa - 0.05 - s0) * SR)); k1 = int(round((pb + 0.05 - s0) * SR))
            i0 = int(round((pa - 0.05) * SR)); part = e[max(0, k0):k1]
            y[i0:i0 + len(part)] = part[:len(y) - i0]
            w = [round(pa + t, 2) for t in w]
            covered = any(ra <= pa and pb <= rb for ra, rb in roformer_windows)
            report.append(dict(line=[pa, pb], lead_in=ld, wiped_fraction=round(frac, 2), wiped_at=w, roformer=covered))
            if frac >= 0.3:
                print(f'  !! DF removed >15 dB of {frac:.0%} of the loud speech in this line' +
                      (' (RoFormer window covers it)' if covered else ': sung insert song? add it to roformer_windows'), flush=True)
    for a, b in roformer_windows:
        a0, b0 = max(0, a - pad), b + pad
        seg = os.path.join(workdir, f'ins_{a:.2f}_{b:.2f}.wav')
        if not os.path.exists(seg): sf.write(seg, full[int(a0 * fsr):int(b0 * fsr)], fsr)
        print(f'BS-RoFormer on {a0:.2f}-{b0:.2f} (sung insert song under a line) ...', flush=True)
        rv, rsr = sf.read(roformer_vocals(seg, os.path.join(workdir, 'roformer')), dtype='float32')
        ry = deepfilter(rv, rsr, atten_lim_db=lim)
        if tail:
            # RoFormer leaves DIGITAL silence in short word gaps (AMV #6: 80 ms holes inside a line): a short, low room
            # tail (decaying noise IR) lets each syllable decay into the gap like a real recording; no gate, no score back
            rng = np.random.default_rng(6); n = int(tail * SR)
            ir = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (n / 5)).astype(np.float32)
            ir *= tail_gain / np.sqrt(np.sum(ir ** 2))
            ry = ry + np.convolve(ry, ir)[:len(ry)].astype(np.float32)
        i0, i1 = int(round(a * SR)), int(round(b * SR)); j0 = i0 - int(round(a0 * SR))
        piece = ry[j0:j0 + (i1 - i0)]
        piece = np.concatenate([piece, np.zeros(max(0, (i1 - i0) - len(piece)), np.float32)])
        xf = int(0.02 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)
        w = np.ones(i1 - i0, np.float32); w[:xf] = ramp; w[-xf:] = ramp[::-1]
        y[i0:i1] = y[i0:i1] * (1 - w) + piece * w
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sf.write(out, np.stack([y, y], 1), SR, subtype='FLOAT')
    import json
    json.dump(report, open(os.path.splitext(out)[0] + '_report.json', 'w'), indent=1)
    print('dialogue stem ->', out)
    return out


def from_spec(spec):
    from . import spec as S
    d = spec['dialogue']; ch = d.get('chain', {})
    clip = S.path(spec, spec['sources'][ch.get('source', 'main')])
    only = None if ch.get('whole_clip') else [(p['from'], p['to']) for p in d.get('pieces', [])]
    # per-line cap on DeepFilterNet's attenuation (piece key df_lim, dB): for a line QA can't hear under the band.
    # Score residue left by a cap is masked by the band; a cap is not a gate.
    lims = {(p['from'], p['to']): p['df_lim'] for p in d.get('pieces', []) if p.get('df_lim')}
    return build(clip, S.path(spec, d['file']), [tuple(w) for w in ch.get('roformer_windows', [])],
                 ch.get('roformer_atten_lim_db', 15), workdir=os.path.join(spec['workdir'], 'sep'), only=only, line_lims=lims,
                 tail=ch.get('roformer_tail_s'), tail_gain=ch.get('roformer_tail_gain', 0.25))


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('clip'); p.add_argument('out')
    p.add_argument('--roformer', nargs='*', default=[], help='windows a-b in clip seconds')
    p.add_argument('--lim', type=float, default=15)
    a = p.parse_args()
    build(a.clip, a.out, [tuple(map(float, w.split('-'))) for w in a.roformer], a.lim)
