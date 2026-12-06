"""Edit the band's vocal inside the song (AMV #7): out = song - (1 - g(t)) * vocal_stem.
g = 10^(dB/20) inside each dip window, 0 after `cut_after` (vocal removed: the band rings on alone), 1 elsewhere,
with short ramps. Works on the full mix, so outside the windows the song is untouched (bit-exact).

usage: python scripts/song_vocal_edit.py SPEC [--src src/Shine.wav] [--stem src/stems/htdemucs/Shine/vocals.wav]
reads audio.vocal_edit {dips: [[a, b, dB], ...], cut_after: t, ramp: 0.08} and writes song.file.
Demucs stems are 44.1 kHz; the songs are 48 kHz: the stem is resampled to the song's rate first.
"""
import argparse, os, sys
import numpy as np, soundfile as sf, librosa

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from amv import spec as SP  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec'); ap.add_argument('--src', default='src/Shine.wav')
    ap.add_argument('--stem', default=None)
    a = ap.parse_args()
    sp = SP.load(a.spec)
    wd = sp['workdir']
    src = os.path.join(wd, a.src)
    name = os.path.splitext(os.path.basename(src))[0]
    stem = os.path.join(wd, a.stem or f'src/stems/htdemucs/{name}/vocals.wav')
    ve = (sp.get('audio') or {}).get('vocal_edit') or {}
    y, sr = sf.read(src, always_2d=True, dtype='float64')
    v, vsr = sf.read(stem, always_2d=True, dtype='float64')
    if vsr != sr:
        v = librosa.resample(v.T, orig_sr=vsr, target_sr=sr, res_type='soxr_vhq').T
    if v.shape[1] != y.shape[1]: v = np.repeat(v[:, :1], y.shape[1], axis=1)
    n = len(y); v = np.pad(v, ((0, max(0, n - len(v))), (0, 0)))[:n]
    t = np.arange(n) / sr
    ramp = float(ve.get('ramp', 0.08))
    g = np.ones(n)

    def win(a0, b0):  # 0..1 window with linear ramps of `ramp` s outside [a0, b0]
        return np.clip(np.minimum((t - (a0 - ramp)) / ramp, ((b0 + ramp) - t) / ramp), 0, 1)

    for a0, b0, db in ve.get('dips', []):
        a0, b0 = float(a0), float(b0)
        g = np.minimum(g, 1 - win(a0, b0) * (1 - 10 ** (db / 20)))
    if ve.get('cut_after') is not None:
        c = float(ve['cut_after'])
        g = np.minimum(g, np.clip((c + ramp - t) / ramp, 0, 1))
    out = y - (1 - g)[:, None] * v
    dst = os.path.join(wd, sp['song']['file'])
    sf.write(dst, out.astype(np.float32), sr, subtype='FLOAT')
    print(f'-> {dst}  ({len(ve.get("dips", []))} dips, cut after {ve.get("cut_after")})')


if __name__ == '__main__':
    main()
