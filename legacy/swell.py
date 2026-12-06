# Swell that rises out of silence into the song's first guitar chord.
# Mostly a filtered-noise riser (an airy whoosh), with a little reversed reverb of the chord underneath
# so it still belongs to the song. It keeps going a little past the guitar's first note and fades out
# underneath it, so the two overlap and there is no gap.
# usage: swell.py song.wav out.wav length_seconds peak_gain
import numpy as np, soundfile as sf, sys
song, out, L = sys.argv[1], sys.argv[2], float(sys.argv[3])
gain = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
OVER = 0.18                                     # seconds of overlap past the guitar's entrance
y, sr = sf.read(song, frames=48000)
n, m = int(L*sr), int(OVER*sr)
rng = np.random.default_rng(1)

# 1) reversed reverb of the first chord (tonal part, kept quiet)
seg = y[:int(0.8*sr)]
ir = rng.standard_normal((n, 2)) * np.exp(-np.linspace(0, 5, n))[:, None]
wet = np.stack([np.convolve(seg[::-1, c], ir[:, c]) for c in range(2)], 1)
tail = wet[len(seg):len(seg)+n]
tail = np.vstack([tail, np.zeros((n-len(tail), 2))])[::-1]
tail /= np.abs(tail).max() + 1e-9

# 2) noise riser: white noise through a low-pass whose cutoff sweeps 200 Hz -> 9 kHz
noise = rng.standard_normal((n+m, 2))
fc = 200 * (9000/200) ** np.linspace(0, 1, n+m)
a = np.exp(-2*np.pi*fc/sr)
riser = np.zeros_like(noise); state = np.zeros(2)
for i in range(n+m):
    state = (1-a[i])*noise[i] + a[i]*state
    riser[i] = state
riser /= np.abs(riser).max() + 1e-9

tonal = np.vstack([tail, np.zeros((m, 2))])
sw = 0.75*riser + 0.3*tonal

# envelope: slow start, steep rise into the chord (a swell, not a sustain), then fade out under the guitar
t = np.linspace(0, 1, n)
env = np.concatenate([t**3, np.linspace(1, 0, m)**2])
sw = sw * env[:, None]
sw /= np.abs(sw).max() + 1e-9
sf.write(out, sw*gain, sr, subtype='PCM_24')
