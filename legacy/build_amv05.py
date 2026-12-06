# AMV #5: Cyberpunk: Edgerunners 2 (ending: D & Roman, the stars, the VHS reel) x "Shine" (Midnight Coup)
# Song 2:26.66 -> 3:03.30: the drumless breakdown (bass + voice, drums back at 2:35.10) into the last full-band chorus (2:43.85).
# Breakdown: the conversation from 0:10 ("I've been thinkin'") to 0:48 ("Here they come"), compressed, story order,
#            then "Look up there! Think we can make it?" + the point at the star.
# Chorus:    the VHS reel from 1:35 to the end of the clip, then an end title card on the held "face".
# Text: Cyberpunk HUD typography (Rajdhani, CP yellow with cyan offset shadow, glitch-in), dialogue captions typed out
#       bottom-left, lyric blocks in the corners during the chorus only.
# The source has burned-in English subs (bottom y~867-970, top y~116-224 on some shots): every shot uses a source
# window ('win') that leaves them out.
# usage: python3 build_amv05.py [video] [text] [audio] [mux]
import sys, os, json, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amvlib as L
L.set_fps(30)                      # source is 30 fps
from amvlib import q, ff

ROOT = '/tmp/claude-0/s/047643618392/scratchpad'
VER = os.environ.get('VER', 'v1')
SRC = f'{ROOT}/src/edgerunners.mp4'
SONG = f'{ROOT}/src/Shine.wav'
CSTEM = f'{ROOT}/sep/htdemucs/clip_audio'     # vocals = dialogue (+ the anime's insert song: never used), drums = foley/impacts
OUT = f'{ROOT}/work/{VER}'
FIN = f'{ROOT}/out'
FONTS = f'{ROOT}/fonts'
os.makedirs(OUT, exist_ok=True); os.makedirs(FIN, exist_ok=True)
SR = 48000
FPS = L.FPS

SONG0 = 146.66         # breakdown: drums gone, bass re-attacks on the beat, "Can I" pickup at 147.1
DRUMS_BACK = 155.10
HIT = 164.11           # v4: full band lands AFTER "I'm too late" (bass+guitars+kick 164.11; 163.84 was the fill hit)
GRIN_PRE = HIT + 98.30 - 95.17          # v4: grin, before the line (0.55x by frame repeats)
GRIN_LINE = GRIN_PRE + 0.95 / 0.55      # the line at 0.88x, voice time-stretched to match (lip sync kept)
GRIN_TAIL = GRIN_LINE + 2.10 / 0.88     # after "Roman!": 101.35 -> 101.667 stretched to the collage
GRIN_END = 172.073                       # collage starts on the 8th grid (~1.3 s more grin than v3)
EYE_IN = 177.089       # v3: collage -> the eye (8th-note grid anchored on the 170.68 hit, 0.27865 s)
EYE_WIDEN = 177.646    # the eye widens on this hit (pack 168.567); its flames rise 4.07 s later, as the band stops
T_STAR = 158.44        # close-up dissolves into the starry wide here (v4: +0.14 so the star shots fit before the drop)
STAR_PT = T_STAR + 93.43 - 89.47   # starry wide runs from its first frame (89.47); the point at the star after it (max 1.73 s, ends < 95.167)
PACK = f'{ROOT}/src/dpack_h264.mp4'   # 'D (David) scene pack', 1280x656
WIN_PACK = (0, 37, 1280, 583)
SONG_END = 183.30      # the held "face" rings out (band stops ~181.9)
FADE_ST = 182.55
def S(t): return t - SONG0
TOTAL = q(S(SONG_END))

L.GRADES['dusk'] = ["eq=contrast=1.05:saturation=0.96"]
L.GRADES['night'] = ["eq=contrast=1.06:saturation=1.06:gamma=1.10:brightness=0.01"]
L.GRADES['vhs'] = ["eq=contrast=1.06:saturation=1.08"]
L.GRADES['blast'] = ["eq=contrast=1.08:saturation=1.12"]

WIN = (15, 0, 1890, 860)           # default: drop the bottom subs (y>=867)
WIN_WIDE = (31, 232, 1857, 845)    # wide landscape: subs on top (y 116-224)
WIN_STAR = (15, 180, 1890, 860)    # starry wide: sub on top (y 116-160)
WIN_VHS = (60, 40, 1800, 819)      # 4:3 VHS inside grey bars (x 280-1656), subs at y>=920

# (song start, song end, src start, speed, fx)
P = lambda **k: dict(src=PACK, win=WIN_PACK, grade='vhs', **k)
song = [
    (SONG0, 148.04, 9.60, 1, dict(grade='dusk', win=WIN, fadein=0.12)),                          # D: "I've been thinkin'."
    (148.04, DRUMS_BACK, 12.75, 1, dict(grade='dusk', win=WIN_WIDE, trans=('fade', 0.25))),       # wide: the guy with the same name / chose to die / not sure I could
    (DRUMS_BACK, T_STAR, 31.05, 1, dict(grade='dusk', win=WIN)),                                  # close-up: "What do you think was goin' through his mind?"
    (T_STAR, STAR_PT, 89.455, 1, dict(grade='night', win=WIN_STAR, trans=('fade', 0.80))),   # slow dissolve -> "Look up there! Think we can make it?"
    (STAR_PT, HIT, 93.42, 1, dict(grade='night', win=WIN)),                                 # the point at the star
    # FULL BAND: the VHS reel
    (HIT, GRIN_PRE, 95.17, 1, dict(grade='vhs', win=WIN_VHS, flash='white', flash_d=0.15, rgb=14, punch=0.06)),   # on the drop: "Sure we can.", head comes down
    (GRIN_PRE, GRIN_LINE, 98.30, 0.55, dict(grade='vhs', win=WIN_VHS, nointerp=1)),               # the grin (held longer, frame repeats only)
    (GRIN_LINE, GRIN_TAIL, 99.25, 0.88, dict(grade='vhs', win=WIN_VHS, nointerp=1)),              # "I'll see you around, Roman!"
    (GRIN_TAIL, GRIN_END, 101.35, 0.317 / (GRIN_END - GRIN_TAIL), dict(grade='vhs', win=WIN_VHS, nointerp=1)),  # grin holds after the line
    # D collage (scene pack): hard cuts on the 8th-note grid (quarter / eighth)
    (GRIN_END, 172.631, 19.20, 1, P(punch=0.05, rgb=10)),  # embers, green eyes
    (172.631, 172.909, 98.00, 1, P(rgb=10)),               # red/white spiky D
    (172.909, 173.188, 4.10, 1, P(rgb=10)),                # red/white silhouette D
    (173.188, 173.745, 36.00, 1, P(punch=0.03)),           # yellow eye ECU
    (173.745, 174.024, 133.48, 1, P(rgb=10)),              # wide eyes, sweat
    (174.024, 174.303, 154.50, 1, P()),                    # shadowed face
    (174.303, 174.860, 79.95, 1, P(punch=0.05)),           # glowing eyes in the dark
    (174.860, 175.139, 137.40, 1, P(rgb=10)),              # eye, white light
    (175.139, 175.417, 2.20, 1, P(rgb=10)),                # light burst, cyan eye
    (175.417, 175.975, 160.30, 1, P(punch=0.03)),          # eyes in the visor
    (175.975, 176.253, 158.20, 1, P(rgb=12)),              # teeth through the hair
    (176.253, 176.532, 144.50, 1, P(rgb=10)),              # eye through the hair
    (176.532, EYE_IN, 264.00, 1, P(punch=0.05)),           # face in the flames
    # ENDING: one green eye in the dark; it widens on the hit, flames rise as the band stops; ends on it
    (EYE_IN, SONG_END, 168.567 - (EYE_WIDEN - EYE_IN), 1, P()),
]
SHOTS = [(S(a), S(b), s, sp, fx) for a, b, s, sp, fx in song]

# dialogue pieces from the (fine-tuned, gated) vocals stem: (src start, src end, song time it lands at)
DIALOGUE = [
    (10.25, 11.20, SONG0 + 10.25 - 9.60),          # I've been thinkin'.                            (real time)
    (14.50, 16.60, 148.42),                         # There was a guy with the same name as me.
    (20.45, 22.40, 150.77),                         # And he chose to die for 'em in the end.
    (27.60, 29.45, 152.97),                         # Not sure I could do that.
    (31.10, 34.05, DRUMS_BACK + 0.05),              # What do you think was goin' through his mind?  (real time)
    (90.38, 91.10, T_STAR + 90.38 - 89.47),                  # Look up there!          (v4: RoFormer + capped DF on this window; level-matched alone)
    (91.85, 93.00, T_STAR + 91.85 - 89.47),                  # Think we can make it?   (real time)
    (96.40, 97.50, HIT + 96.40 - 95.17),            # Sure we can.
    (99.30, 101.50, GRIN_LINE + 0.05 / 0.88, 0.88), # I'll see you around, Roman!   (stretched with the picture)
]
# captions (song time on, song time off, text)
CAPS = [
    (147.35, 148.30, "I've been thinkin'."),
    (148.52, 150.70, "There was a guy with the same name as me."),
    (150.87, 152.85, "And he chose to die for 'em in the end."),
    (153.10, 155.05, "Not sure I could do that."),
    (155.22, 158.25, "What do you think was goin' through his mind?"),
    (T_STAR + 1.03, T_STAR + 2.30, "Look up there!"),
    (T_STAR + 2.40, T_STAR + 3.90, "Think we can make it?"),
    (HIT + 1.33, HIT + 2.55, "Sure we can."),
    (GRIN_LINE + 0.28, GRIN_END - 0.05, "I'll see you around, Roman!"),
]
# lyric blocks (corner, rows, end); row = [(word, song time, size)]
BLOCKS = [   # v3: word onsets re-aligned (MMS per line + vocal-onset snap, checked on the spectrogram)
    ('tl', [[('CAN', 164.577, 'S'), ('I', 164.780, 'S')], [('BE', 165.030, 'M'), ('SO', 165.346, 'M')], [('CANDID', 165.680, 'L')]], 166.62),
    ('tr', [[('I', 166.699, 'S'), ('WASTED', 166.812, 'M')], [('HOURS', 167.227, 'L')], [('OF', 168.040, 'S'), ('MY', 168.129, 'S'), ('TIME', 168.446, 'M')]], 168.93),
    ('tl', [[('TRACING', 169.006, 'M'), ('BACK', 169.398, 'M')], [('MY', 169.717, 'S'), ('GREAT', 170.036, 'M')], [('ESCAPE', 170.449, 'L')]], 171.14),
    ('mr', [[('AND', 171.212, 'S'), ('THE', 171.441, 'S')], [('FEELING', 171.624, 'L')], [('IN', 172.286, 'S'), ('MY', 172.419, 'S'), ('FACE', 172.776, 'M')]], 173.21),
    ('tr', [[('CAN', 173.284, 'S'), ('I', 173.508, 'S'), ('BE', 173.755, 'S')], [('SO', 173.969, 'M')], [('CANDID', 174.387, 'L')]], 175.37),
    ('tl', [[('I', 175.441, 'S'), ('WASTED', 175.519, 'M')], [('HOURS', 175.940, 'L')], [('OF', 176.648, 'S'), ('MY', 176.814, 'S'), ('TIME', 177.148, 'M')]], 177.60),
    ('tr', [[('TRACING', 177.676, 'M'), ('BACK', 178.137, 'M')], [('MY', 178.422, 'S'), ('GREAT', 178.816, 'M')], [('ESCAPE', 179.069, 'L')]], 179.64),
    ('tl', [[('AND', 179.708, 'S'), ('THE', 179.928, 'S')], [('FEELING', 180.271, 'L')], [('IN', 181.048, 'S'), ('MY', 181.176, 'S')], [('FACE', 181.609, 'XL')]], SONG_END + 1),
]

# ------------------------------------------------------------------ text (Cyberpunk HUD)
BOLD = f'{FONTS}/Rajdhani-Bold.ttf'
SEMI = f'{FONTS}/Rajdhani-SemiBold.ttf'
YEL = (252, 238, 10)          # Cyberpunk yellow
CYAN = (0, 229, 255)
RED = (255, 0, 60)
WHITE = (242, 242, 242)
SIZES = {'XL': 230, 'L': 168, 'M': 112, 'S': 80}
W, H = 1920, 1080
PX0, PY0, PW, PH = 240, 103, 1440, 874     # picture area that survives the zoomed 9:16 crop
MARGIN = 64
LEAD = 2 / 30          # v3: glitch-in starts 2 frames early so the clean word lands on the sung onset

_wc = {}
def glyphs(t, size, font=BOLD, color=YEL):
    k = (t, size, font, color)
    if k in _wc: return _wc[k]
    f = ImageFont.truetype(font, size); x0, y0, x1, y1 = f.getbbox(t)
    im = Image.new('RGBA', (x1 - x0 + 24, y1 - y0 + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - x0, 12 - y0), t, font=f, fill=color)
    _wc[k] = im
    return im

def tint(im, col, a=1.0):
    r = Image.new('RGBA', im.size, col + (0,)); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

def fade(im, a):
    r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

def shadow_of(im, blur=8, a=0.7):
    return tint(im, (0, 0, 0), a).filter(ImageFilter.GaussianBlur(blur))

def slice_shift(im, seed, amt):
    """horizontal band displacement (glitch)"""
    rng = np.random.default_rng(seed)
    out = Image.new('RGBA', (im.width + 2 * amt, im.height), (0, 0, 0, 0))
    ys = sorted(rng.integers(0, im.height, 3).tolist()) + [im.height]
    y0 = 0
    for y1 in ys:
        if y1 <= y0: continue
        dx = int(rng.integers(-amt, amt + 1))
        out.alpha_composite(im.crop((0, y0, im.width, y1)), (amt + dx, y0)); y0 = y1
    return out, amt

def paste_word(canvas, im, x, y, age_f, seed, out_f=None):
    """yellow word, cyan offset shadow; glitch-in for the first 2 frames, glitch-out on the last frame"""
    sc = max(2, im.height // 26)
    glitch = age_f < 2 or (out_f is not None and out_f < 1)
    if glitch:
        g, off = slice_shift(im, seed + int(age_f), 14)
        canvas.alpha_composite(tint(g, CYAN, 0.9), (x - off + 9, y))
        canvas.alpha_composite(tint(g, RED, 0.9), (x - off - 9, y + 2))
        canvas.alpha_composite(fade(g, 0.85), (x - off, y))
        return
    canvas.alpha_composite(shadow_of(im), (x + 3, y + 7))
    canvas.alpha_composite(tint(im, CYAN, 0.95), (x + sc, y + sc))
    canvas.alpha_composite(im, (x, y))

def layout_rows(rows, corner):
    gap = 22
    rim = [[glyphs(w, SIZES[sz]) for (w, wt, sz) in row] for row in rows]
    heights = [max(i.height for i in r) for r in rim]
    lead = -10
    total_h = sum(heights) + lead * (len(rim) - 1)
    if corner[0] == 't': top = PY0 + MARGIN
    elif corner[0] == 'b': top = PY0 + PH - MARGIN - total_h
    else: top = PY0 + (PH - total_h) // 2 - 30
    out = []; y = top
    for r, hgt in zip(rim, heights):
        width = sum(i.width for i in r) + gap * (len(r) - 1)
        x = PX0 + MARGIN + 18 if corner[1] == 'l' else PX0 + PW - MARGIN - 18 - width
        for i in r:
            out.append((i, x, y + hgt - i.height)); x += i.width + gap
        y += hgt + lead
    return out, top, total_h

def draw_blocks(canvas, tt, fr):
    for bi, (corner, rows, end) in enumerate(BLOCKS):
        start = S(rows[0][0][1]) - LEAD
        if not (start <= tt < S(end)): continue
        placed, top, th = layout_rows(rows, corner)
        # the HUD bar beside the block (grows with the words)
        words = [w for row in rows for w in row]
        shown = [p for p, w in zip(placed, words) if tt >= S(w[1]) - 0.03]
        if shown:
            bot = max(y + im.height for im, x, y in shown) - 10
            bx = PX0 + MARGIN if corner[1] == 'l' else PX0 + PW - MARGIN - 8
            d = ImageDraw.Draw(canvas)
            d.rectangle([bx, top + 10, bx + 7, bot], fill=YEL + (255,))
            d.rectangle([bx + (10 if corner[1] == 'l' else -6), top + 10, bx + (13 if corner[1] == 'l' else -3), top + 46], fill=CYAN + (255,))
        out_f = (S(end) - tt) * FPS
        for (im, x, y), (w, wt, sz) in zip(placed, words):
            if tt < S(wt) - LEAD: continue
            age_f = (tt - (S(wt) - LEAD)) * FPS
            paste_word(canvas, im, x, y, age_f, bi * 97 + hash(w) % 50, out_f if end < SONG_END else None)

def draw_caption(canvas, tt):
    for a, b, text in CAPS:
        if not (S(a) <= tt < S(b)): continue
        n = min(len(text), int((tt - S(a)) * 34) + 1)          # typed out, 34 chars/s
        size = 50
        f = ImageFont.truetype(SEMI, size)
        full = glyphs(text, size, SEMI, WHITE)
        part = glyphs(text[:n], size, SEMI, WHITE)
        x = PX0 + MARGIN + 22; y = PY0 + PH - MARGIN - full.height + 10
        d = ImageDraw.Draw(canvas)
        d.rectangle([PX0 + MARGIN, y + 14, PX0 + MARGIN + 6, y + full.height - 12], fill=CYAN + (255,))
        canvas.alpha_composite(shadow_of(part, 6, 0.85), (x + 2, y + 4))
        canvas.alpha_composite(part, (x, y))
        if n < len(text) or int(tt * 4) % 2 == 0:                # block cursor while typing / blinking after
            cx = x + part.width - 10
            d.rectangle([cx, y + 18, cx + 16, y + full.height - 14], fill=YEL + (230,))

def add_text():
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f"{OUT}/base_video.mp4", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', *L.ENC, f"{OUT}/video_text.mp4"], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        tt = n / FPS
        frame = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        draw_blocks(canvas, tt, n); draw_caption(canvas, tt)
        a = np.array(canvas)
        if a[..., 3].any():
            al = a[..., 3:4].astype(np.float32) / 255
            # the end card fades with the music
            frame = (frame * (1 - al) + a[..., :3] * al).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(frame).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print('text frames', n)

# ------------------------------------------------------------------ audio
def load(path, ss, dur, tempo=1.0):
    """dur = output seconds; tempo < 1 slows (pitch kept, atempo)"""
    tmp = f"{OUT}/tmp_load.wav"
    af = f"atempo={tempo}" if tempo != 1 else "anull"
    ff('-ss', f"{max(0, ss):.4f}", '-t', f"{dur * tempo + 0.05:.4f}", '-i', path, '-vn', '-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', tmp)
    y, _ = sf.read(tmp, dtype='float32'); n = int(round(dur * SR))
    return np.vstack([y, np.zeros((max(0, n - len(y)), 2), np.float32)])[:n]

def rms_db(x):
    x = x[np.abs(x).max(1) > 1e-4] if len(x) else x
    return 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9) if len(x) else -120

DLG_OVER_BREAKDOWN = 7.0      # dB, dialogue RMS vs the (carved) music under it (v2: Shine further back)
BREAKDOWN_DB = -10.0
# v2: the vocal stem carried the anime's score. Dialogue now comes from htdemucs_ft (vocals) + FFT denoise + gate.
DLG_SRC = f'{ROOT}/sep/dialogue_v4.wav'   # v4: htdemucs_ft vocals -> DeepFilterNet3 (no gate); 'Look up there' window: BS-RoFormer -> DF capped at 15 dB
DLG_OVER_BAND = -1.0

def ramp(n, k):
    e = np.ones(n, np.float32); k = min(k, n // 2)
    e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k); return e[:, None]

def audio():
    n = int(round(TOTAL * SR)); t = np.arange(n) / SR
    song = load(SONG, SONG0, TOTAL)
    # speech-band carved copy of the song (crossfaded in under each line, AMV #2 trick)
    ff('-ss', f"{SONG0:.4f}", '-t', f"{TOTAL + 0.05:.4f}", '-i', SONG, '-af',
       'equalizer=f=2300:t=q:w=0.9:g=-7,equalizer=f=1100:t=q:w=1.0:g=-3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', f"{OUT}/song_carved.wav")
    carved, _ = sf.read(f"{OUT}/song_carved.wav", dtype='float32'); carved = np.vstack([carved, np.zeros((max(0, n - len(carved)), 2), np.float32)])[:n]
    dlg = np.zeros_like(song); speech = np.zeros(n, np.float32)
    for a, b, at, *tp in DIALOGUE:
        tempo = tp[0] if tp else 1.0; dur = (b - a) / tempo
        x = load(DLG_SRC, a, dur, tempo) * ramp(int(round(dur * SR)), int(0.05 * SR))
        x *= 10 ** ((-20 - rms_db(x)) / 20)                    # every line at the same level
        i0 = int(round(S(at) * SR)); m = min(len(x), n - i0)
        dlg[i0:i0 + m] += x[:m]; speech[i0:i0 + m] = 1
    # smooth speech mask (80 ms) -> carve + small dip
    k = int(0.08 * SR); sm = np.convolve(speech, np.ones(k) / k, mode='same')[:, None]
    # song level (v2): Shine sits back under the breakdown dialogue (-10 dB), rises on a curve from the star dissolve into the hit
    rise = np.clip((t - S(T_STAR)) / (S(HIT) - S(T_STAR)), 0, 1) ** 2
    base_db = np.where(t < S(HIT), BREAKDOWN_DB * (1 - rise), 0.0)
    g = (10 ** ((base_db - 2.5 * sm[:, 0]) / 20)).astype(np.float32)[:, None]
    mus = (song * (1 - sm) + carved * sm) * g
    mc = rms_db(mus[int(S(HIT) * SR):int(S(EYE_IN) * SR)])
    # dialogue: light compression + presence, then each line set against the music actually under it
    sf.write(f"{OUT}/dlg_raw.wav", dlg, SR, subtype='FLOAT')
    ff('-i', f"{OUT}/dlg_raw.wav", '-af', 'acompressor=threshold=0.08:ratio=3:attack=5:release=120:makeup=1,equalizer=f=3000:t=q:w=1:g=2',
       '-c:a', 'pcm_f32le', f"{OUT}/dlg.wav")
    dlg, _ = sf.read(f"{OUT}/dlg.wav", dtype='float32'); dlg = np.vstack([dlg, np.zeros((max(0, n - len(dlg)), 2), np.float32)])[:n]
    for a, b, at, *tp in DIALOGUE:
        i0 = int(round(S(at) * SR)); i1 = min(n, i0 + int(round((b - a) / (tp[0] if tp else 1.0) * SR)))
        target = DLG_OVER_BREAKDOWN if at < HIT else DLG_OVER_BAND
        dlg[i0:i1] *= 10 ** ((rms_db(mus[i0:i1]) + target - rms_db(dlg[i0:i1])) / 20)
    sf.write(f"{OUT}/dlg_final.wav", dlg, SR, subtype="FLOAT")
    # the explosion's own impacts under the band
    sfx = np.zeros_like(song)
    for a, b, s, sp, fx in SHOTS:
        if not fx.get('aud'): continue
        a, b = q(a), q(b); i0 = int(round(a * SR))
        x = load(f"{CSTEM}/drums.wav", s, b - a) * ramp(int(round((b - a) * SR)), int(0.01 * SR))
        sfx[i0:i0 + len(x)] += x[:n - i0]
    if np.abs(sfx).max() > 0: sfx *= 10 ** ((mc - 11 - rms_db(sfx)) / 20)
    fi = np.clip(t / 0.12, 0, 1)
    end_f = np.clip(1 - (t - S(FADE_ST)) / (TOTAL - S(FADE_ST)), 0, 1) ** 1.4
    mix = (mus + dlg + sfx) * (fi * end_f)[:, None]
    master(mix, 'mix')

def master(mix, name):
    raw = f"{OUT}/{name}_raw.wav"; sf.write(raw, mix, SR, subtype='FLOAT')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}')+1])
    ff('-i', raw, '-af', f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
       f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
       '-c:a', 'pcm_s24le', f"{OUT}/{name}.wav")
    print(name, 'input', j['input_i'], 'LUFS ->', -14)

def mux():
    wide = f"{OUT}/amv05_{VER}_16x9.mp4"
    ff('-i', f"{OUT}/video_text.mp4", '-i', f"{OUT}/mix.wav", '-map', '0:v', '-map', '1:a',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
       '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-shortest', wide)
    L.vertical_zoomed(wide, f"{FIN}/amv05_{VER}_shine_9x16_zoomed.mp4", bg_src=f"{OUT}/base_video.mp4")

if __name__ == '__main__':
    steps = sys.argv[1:] or ['video', 'text', 'audio', 'mux']
    for a, b, s, sp, fx in SHOTS: assert b > a, (a, b, s)
    if 'video' in steps: L.render_video(SRC, SHOTS, OUT)
    if 'text' in steps: add_text()
    if 'audio' in steps: audio()
    if 'mux' in steps: mux()
