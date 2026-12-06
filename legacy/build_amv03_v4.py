# AMV #3 v4 (from v3): the riff fades in from the fight -- curved swell + low-pass sweep over two bars, fight audio
# carries the gap, no white flash on that cut. Everything else as v3.
# AMV #3 v3 (from v2): Demon Slayer (Tengen Uzui vs Gyutaro) x "Cassette" (Midnight Coup)
# Changes from v1 (feedback): the song comes in on the pre-chorus riff (song 67.86) and nothing of the song plays
# before it; the opening is the anime scene in real time with ALL of its original audio (three lines of dialogue);
# every shot plays in story order and at real speed (no motion interpolation); new type system rendered with PIL:
# vertical kanji + mono typewriter subs (lyric styling replaced in v3, see below).
# v3: song enters exactly on the cut after Tengen's leap (src 15.10); the fight's own yells and impacts play under
# the pre-chorus riff; lyrics re-done much smaller and gritty (distressed bone ink, typewriter small words, kanji kept);
# the video ends when the guitar's A-flat vibrato after the last A-flat-7 hit settles (song 107.55).
# usage: python3 build_amv03_v4.py [video] [text] [audio] [mux]      (no args = all)
# needs: amvlib.py + grit.py next to it; fonts Anton, Special Elite, Dela Gothic One, Space Mono Bold in FONTS;
# demucs stems of the clip audio in CSTEM. Final = v4.
import sys, os, json, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amvlib as L
from amvlib import q, ff

ROOT = '/home/user/amv03'
SRC = f'{ROOT}/work/src/clip.mkv'
SONG = f'{ROOT}/dl/song/Cassette.wav'
CSTEM = f'{ROOT}/work/sep/htdemucs/clip_audio'    # clip stems: vocals = dialogue/cries, drums = impacts/foley
OUT = f'{ROOT}/work/v3'
FIN = f'{ROOT}/out'
FONTS = f'{ROOT}/fonts'
os.makedirs(OUT, exist_ok=True); os.makedirs(FIN, exist_ok=True)
SR = 48000
FPS = L.FPS

OPEN_SRC = 5.90                 # opening: source 5.90 -> 15.10 in real time with its own audio
RIFF_OUT = q(15.10 - OPEN_SRC)   # 9.20: the cut after Tengen's leap = song comes in
RIFF_FULL = 72.33                # riff reaches full level/brightness two bars later, on the manga-panel clash
RIFF = 67.86                    # pre-chorus riff entry (song time)
SONG0 = RIFF - RIFF_OUT         # song time at output 0
DROP = 81.52                    # drum fill ends on the hit -> "Fields of us"
SONG_END = 107.55               # the A-flat vibrato after the last A-flat-7 hit settles; verse 2 starts at 107.59
FADE_ST = 106.80                # fade over the vibrato
def S(t): return t - SONG0
TOTAL = q(S(SONG_END))

# ------------------------------------------------------------------ shots (all real time unless noted)
cold = [  # OUTPUT time
    (0.000, RIFF_OUT, OPEN_SRC, 1, dict(grade='cold', push=0.012, fadein=0.12, lift=1.18)),
]
song = [  # SONG time
    # riff: the fight starts. Colour comes back as it builds; source order throughout.
    (RIFF, 69.36, 15.10, 1, dict(grade='ignite', ig=(0.38, 0.48), push=0.03, lift=1.35, aud=1, voc=1)),  # riff: Gyutaro's blood sickles
    (69.36, 70.16, 16.62, 1, dict(grade='ignite', ig=(0.48, 0.52), push=0.03, aud=1, voc=1)),   # Tengen, bloodied, unbothered
    (70.16, 70.38, 18.25, 1, dict(grade='steel', aud=1)),                                         # the score opens up
    (70.38, 71.01, 18.87, 1, dict(grade='steel', push=0.02, aud=1, voc=1)),                             # he reads the score
    (71.01, 71.51, 21.47, 1, dict(grade='ignite', ig=(0.55, 0.58), punch=0.06, aud=1, voc=1)),         # charges in
    (71.51, 71.80, 22.03, 1, dict(grade='ignite', ig=(0.58, 0.60), punch=0.06, aud=1, voc=1)),
    (71.80, 72.33, 22.77, 1, dict(grade='ignite', ig=(0.60, 0.62), push=0.03, aud=1, voc=1)),          # Gyutaro grins
    (72.33, 74.26, 23.47, 1, dict(grade='ignite', ig=(0.62, 0.68), aud=1, voc=1)),                      # manga-panel clash
    (74.26, 74.84, 25.90, 1, dict(grade='ignite', ig=(0.68, 0.70), punch=0.05, aud=1, voc=1)),
    (74.84, 75.40, 28.97, 1, dict(grade='ignite', ig=(0.70, 0.73), punch=0.08, aud=1, voc=1, duo=[(0.0, 2)])),   # explosion
    (75.40, 77.83, 29.87, 1, dict(grade='ignite', ig=(0.73, 0.80), push=0.025, aud=1, voc=1)),         # the blast throws Gyutaro
    (77.83, 79.09, 33.30, 1, dict(grade='ignite', ig=(0.80, 0.86), zoom=0.25, cx=0.80, cy=0.25, push=0.03, lift=1.35, aud=1, voc=1)),  # onto the wall
    (79.09, 79.69, 36.95, 1, dict(grade='ignite', ig=(0.86, 0.90), punch=0.06, aud=1, voc=1)),         # he comes back down
    (79.69, 80.32, 37.62, 1, dict(grade='ignite', ig=(0.90, 0.93), punch=0.08, aud=1, voc=1)),
    # drum fill
    (80.32, 80.92, 38.30, 1, dict(grade='ignite', ig=(0.93, 0.97), punch=0.10, shake=6, aud=1, voc=1, neg=[(0.0, 2), (0.3, 2)])),  # Tengen swings
    (80.92, DROP, 38.80, 1, dict(grade='ignite', ig=(0.97, 1.0), punch=0.06, aud=1, voc=1, strobe=(0.0, 0.6))),
    # DROP: the blue clash. Chorus A: Tengen vs Gyutaro all-out
    (DROP, 82.15, 39.42, 1, dict(flash='white', flash_d=0.2, rgb=14, punch=0.22, shake=16, glow=1, grade='steel', aud=1)),
    (82.15, 82.78, 40.45, 1, dict(punch=0.10, glow=1, aud=1, voc=1)),
    (82.78, 83.10, 42.07, 1, dict(punch=0.10, shake=8, glow=1, aud=1)),
    (83.10, 83.41, 42.40, 1, dict(flash='orange', punch=0.10, glow=1, aud=1)),
    (83.41, 84.03, 43.07, 1, dict(punch=0.08, glow=1, impact=2, aud=1)),
    (84.03, 84.66, 44.27, 1, dict(punch=0.08, rgb=1, glow=1, aud=1)),
    (84.66, 85.26, 45.40, 1, dict(punch=0.08, glow=1, aud=1, duo=[(0.0, 2)])),
    (85.26, 85.89, 47.87, 1, dict(punch=0.12, shake=10, glow=1, aud=1, voc=1)),                  # Gyutaro snarls
    (85.89, 86.52, 48.87, 1, dict(punch=0.10, glow=1, impact=2, aud=1, voc=1)),
    (86.52, 86.72, 49.87, 1, dict(flash='cyan', rgb=14, glow=1, aud=1)),                         # clash
    (86.72, 87.28, 50.21, 1, dict(punch=0.14, shake=10, glow=1, aud=1, voc=1)),                  # Tengen roars
    (87.28, 88.00, 52.37, 1, dict(punch=0.06, glow=1, aud=1)),
    (88.00, 88.79, 54.27, 1, dict(grade='steel', flash='cyan', punch=0.10, glow=1, aud=1, strobe=(0.35, 0.75))),
    (88.79, 89.33, 55.40, 1, dict(punch=0.10, shake=8, glow=1, aud=1)),
    (89.33, 90.33, 57.00, 1, dict(push=0.04, glow=1, aud=1, impact=2)),                          # "DAY": Gyutaro's eye
    (90.33, 90.66, 59.17, 1, dict(punch=0.10, glow=1, aud=1, neg=[(0.0, 2)])),
    (90.66, 91.05, 59.67, 1, dict(punch=0.08, glow=1, aud=1)),
    # instrumental gap: Tanjiro joins
    (91.05, 91.67, 61.37, 1, dict(punch=0.08, glow=1, aud=1, trans=('smoothleft', 0.13))),
    (91.67, 92.30, 63.57, 1, dict(push=0.04, glow=1, aud=1)),
    (92.30, 92.93, 65.97, 1, dict(punch=0.06, glow=1, aud=1)),
    (92.93, 93.55, 66.97, 1, dict(punch=0.10, shake=8, glow=1, aud=1, rgb=1)),
    (93.55, 94.27, 72.90, 1, dict(punch=0.06, glow=1, aud=1)),
    (94.27, 94.97, 74.97, 1, dict(punch=0.10, shake=6, glow=1, aud=1, voc=1)),                   # Tanjiro screams mid-leap
    (94.97, 95.18, 76.17, 1, dict(neg=[(0.0, 3)], aud=1)),
    # chorus B: Tanjiro on the neck, then all three at once
    (95.18, 95.62, 79.60, 1, dict(flash='red', rgb=14, punch=0.20, shake=14, glow=1, aud=1)),
    (95.62, 95.94, 81.17, 1, dict(punch=0.08, glow=1, aud=1)),
    (95.94, 96.25, 83.07, 1, dict(punch=0.10, flash='cyan', glow=1, aud=1)),
    (96.25, 96.87, 86.10, 1, dict(push=0.05, glow=1, aud=1, duo=[(0.0, 2)])),                    # Hinokami
    (96.87, 97.20, 91.37, 1, dict(punch=0.14, shake=12, glow=1, voc=1, aud=1)),                  # Tanjiro roars
    (97.20, 97.54, 92.07, 1, dict(punch=0.08, glow=1, aud=1, neg=[(0.0, 2)])),
    (97.54, 98.71, 93.30, 1, dict(push=0.04, shake=4, glow=1, aud=1, trail=1)),                  # "AIR": the blade bites the neck
    (98.71, 99.36, 95.00, 1, dict(grade='steel', punch=0.08, glow=1, aud=1)),                    # Zenitsu
    (99.36, 99.96, 98.67, 1, dict(grade='steel', punch=0.10, shake=8, rgb=1, glow=1, aud=1)),
    (99.96, 100.47, 103.40, 1, dict(grade='steel', push=0.03, glow=1, aud=1)),                   # Inosuke
    (100.47, 101.19, 117.17, 1, dict(flash='white', flash_d=0.25, rgb=16, punch=0.18, shake=16, glow=1, aud=1)),  # double decapitation
    (101.19, 101.84, 117.90, 1, dict(punch=0.08, glow=1, aud=1)),
    (101.84, 102.47, 120.97, 1, dict(punch=0.06, glow=1, aud=1, trans=('fadewhite', 0.10))),    # the heads fly
    (102.47, 104.28, 123.60, 1, dict(push=0.03, glow=1, aud=1, trans=('fade', 0.2))),            # "DAY": head against the sun
    (104.28, 106.13, 128.70, 1, dict(grade='after', push=0.02, flash='orange', flash_d=0.15, punch=0.05, aud=1)),  # A-flat-7 hit: the heads lie side by side
    (106.13, SONG_END, 130.55, 1, dict(grade='after', zoom=0.30, cx=0.78, cy=0.55, push=0.03, punch=0.06, shake=5,
                                        fadeout=SONG_END - FADE_ST, aud=1)),                     # last hit: punch in on Gyutaro's head, fade on the vibrato
]
SHOTS = [(a, b, s, sp, fx) for a, b, s, sp, fx in cold] + [(S(a), S(b), s, sp, fx) for a, b, s, sp, fx in song]

# ------------------------------------------------------------------ dialogue (output time = src - OPEN_SRC)
def O(src): return src - OPEN_SRC
LINES = [   # (japanese, english, start, end, speaker colour)
    ('筋肉で無理やり心臓を止めてやがったな', "YOU STOPPED YOUR OWN HEART WITH MUSCLE?!", O(7.58), O(10.26), (60, 150, 70)),   # Gyutaro
    ('譜面が完成した!', 'THE SCORE IS COMPLETE!', O(10.46), O(11.72), (190, 0, 30)),                                       # Tengen
    ('勝ちに行くぞ!', "WE'RE GOING TO WIN!", O(12.40), O(14.10), (190, 0, 30)),
]
# ------------------------------------------------------------------ lyrics (song time), MMS_FA + onset check
# style: S = big word (distressed Anton, bone ink), O = small word (worn typewriter, lowercase)
LYR = [
    ('FIELDS', 81.89, None, 'S'), ('OF', 82.85, None, 'O'), ('US', 83.00, None, 'S'), ('ARMS', 83.60, None, 'S'),
    ('IN', 83.87, None, 'O'), ('THE', 83.97, None, 'O'), ('AIR', 84.23, 85.45, 'S'), ('TO', 87.28, None, 'O'),
    ('DAWN', 87.45, 88.75, 'S'), ('A', 88.79, None, 'O'), ('NEW', 89.00, None, 'S'), ('DAY', 89.33, 90.80, 'S'),
    ('FIELDS', 95.18, None, 'S'), ('OF', 96.07, None, 'O'), ('US', 96.37, None, 'S'), ('ARMS', 96.85, None, 'S'),
    ('IN', 97.07, None, 'O'), ('THE', 97.16, None, 'O'), ('AIR', 97.54, 98.90, 'S'), ('TO', 100.47, None, 'O'),
    ('DAWN', 100.70, 101.95, 'S'), ('A', 101.99, None, 'O'), ('NEW', 102.24, None, 'S'), ('DAY', 102.56, 104.28, 'S'),
]
SHAKE = {81.89, 89.33, 95.18, 102.56}
KANJI = {'DAWN': '夜明け', 'AIR': '空', 'DAY': '新しい日'}
ANTON = f'{FONTS}/Anton-Regular.ttf'
DELA = f'{FONTS}/DelaGothicOne-Regular.ttf'
MONO = f'{FONTS}/SpaceMono-Bold.ttf'
TYPE = f'{FONTS}/SpecialElite-Regular.ttf'
import grit as G
W, H = 1920, 1080
CX, CY = 960, 530          # text centre (inside the 2.2:1 picture and the zoomed 9:16 window x 240..1680)

_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def word_size(t):
    """big words: under half the v2 size (about 520 px wide max inside the 1440 px vertical window)"""
    f = font(ANTON, 100); x0, y0, x1, y1 = f.getbbox(t)
    return min(250, 100 * 520 / (x1 - x0))

_mc = {}
def mask_of(t, path, size):
    k = (t, path, int(size))
    if k not in _mc: _mc[k] = G.text_mask(t, font(path, size))
    return _mc[k]

def keyline(t, size):
    k = ('kl', t, int(size))
    if k not in _mc:
        f = font(ANTON, size); m = G.text_mask(t, f, stroke=4)
        _mc[k] = m
    return _mc[k]

def kanji_mask(txt, size):
    k = ('kanji', txt, int(size))
    if k not in _mc: _mc[k] = G.vertical_mask(txt, font(DELA, size), size + 6)
    return _mc[k]

def paste_c(canvas, im, cx, cy):
    canvas.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))

def fade_a(im, a):
    if a >= 0.999: return im
    r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

def lyric_events():
    ev = []
    for i, (t, a, b, sty) in enumerate(LYR):
        nxt = LYR[i+1][1] if i+1 < len(LYR) else (b or a + 1)
        end = min(b, nxt) if b else nxt
        if i + 1 < len(LYR): end = min(end, a + 1.4)
        ev.append((t, S(a) - 0.04, S(end) - 0.035, sty, a, i))
    return ev

def draw_lyrics(canvas, tt, card):
    for t, a, e, sty, sa, idx in lyric_events():
        if not (a <= tt < e): continue
        u = tt - a; fr = int(round(u * FPS))
        boil = idx * 1000 + fr // 3                       # wear texture re-rolls every 3 frames
        rng = np.random.default_rng(int(tt * FPS) + 17)
        jx, jy = rng.integers(-2, 3), rng.integers(-1, 2)  # print jitter
        ox = oy = 0.0
        if sa in SHAKE:
            ox += 12 * math.sin(u * 70) * math.exp(-5 * u); oy += 8 * math.cos(u * 61) * math.exp(-5 * u)
        if sty == 'O':                                     # small words: worn typewriter, lowercase, off-centre
            m = mask_of(t.lower(), TYPE, 124)
            al = G.distress(m, boil, wear=0.25)
            cx = CX + (-80 if idx % 2 else 80) + ox + jx; cy = CY + (-30 if idx % 2 else 30) + oy + jy
            paste_c(canvas, G.shadow(m, 0.75, 7), cx + 4, cy + 6)
            paste_c(canvas, G.ink(al, G.BONE, boil), cx, cy)
            continue
        size = word_size(t); m = mask_of(t, ANTON, size)
        al = G.distress(m, boil, wear=0.42)
        cx, cy = CX + ox + jx, CY + oy + jy
        kj = KANJI.get(t)
        if kj:                                             # word steps left, red kanji column hangs to its right
            n = len(kj); ks = 96 if n > 1 else 132
            km = kanji_mask(kj, ks)
            cx -= (km.shape[1] / 2 + 14)
            kx = cx + m.shape[1] / 2 + km.shape[1] / 2 + 4
            shown = sum(1 for j in range(n) if u >= 0.05 + j * 0.07)
            if shown:
                kmm = km.copy(); cut = int(20 + shown * (ks + 6)); kmm[cut:] = 0
                ka = G.distress(kmm, boil + 5, wear=0.10)
                paste_c(canvas, G.shadow(kmm, 0.8, 6), kx + 4, cy + 6)
                paste_c(canvas, G.ink(ka, (226, 26, 44), boil + 5, 0.12), kx, cy)
        paste_c(canvas, G.shadow(m, 0.75, 8), cx + 5, cy + 8)
        kl = keyline(t, size)                              # dark worn keyline keeps the bone ink readable on bright frames
        paste_c(canvas, G.ink(G.distress(kl, boil + 3, wear=0.2), (14, 10, 10), boil + 3, 0.0), cx, cy)
        if fr < 2:                                         # misregistered red print on the way in
            paste_c(canvas, G.ink(al, (170, 18, 28), boil + 9), cx + 8, cy + 5)
            paste_c(canvas, fade_a(G.ink(al, G.BONE, boil), 0.85), cx, cy)
        else:
            paste_c(canvas, G.ink(al, G.BONE, boil), cx, cy)

def draw_dialogue(canvas, tt):
    for li, (jp, en, a, b, col) in enumerate(LINES):
        hold = (LINES[li+1][2] - 0.08) if li + 1 < len(LINES) else RIFF_OUT - 0.05
        if not (a - 0.02 <= tt < hold): continue
        dur = b - a
        p = min(1.0, (tt - a) / max(0.2, dur * 0.9))
        fade = min(1.0, (hold - tt) / 0.12)
        # japanese, vertical, right side, revealed as spoken; long lines wrap into columns right-to-left
        n = len(jp); per = 9 if n > 9 else n
        size = 70 if n > 9 else 92; step = size + 8
        cols = [jp[i:i+per] for i in range(0, n, per)]
        shown = int(math.ceil(p * n)); k = 0
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fj = font(DELA, size)
        for c, txt in enumerate(cols):
            x = 1585 - c * (size + 22); y0 = 150
            for j, ch in enumerate(txt):
                if k >= shown: break
                age = (tt - a) - (k / n) * dur * 0.9
                pop = 1.0 + 0.25 * max(0.0, 1 - age / 0.08)
                f2 = font(DELA, size * pop) if pop > 1.01 else fj
                d.text((x + 6, y0 + j * step + 6), ch, font=f2, fill=col + (int(255 * fade),), anchor='mt')
                d.text((x, y0 + j * step), ch, font=f2, fill=(255, 255, 255, int(255 * fade)), anchor='mt')
                k += 1
        # english: mono typewriter, lower third, with a blinking block cursor while typing
        fe = font(MONO, 44); nch = int(round(min(1.0, (tt - a) / max(0.2, dur * 0.85)) * len(en)))
        s = en[:nch]; full_w = d.textlength(en, font=fe); x0 = 960 - full_w / 2
        d.text((x0 + 3, 902 + 3), s, font=fe, fill=(0, 0, 0, int(200 * fade)), anchor='ls')
        d.text((x0, 902), s, font=fe, fill=(255, 255, 255, int(255 * fade)), anchor='ls')
        if nch < len(en) or int(tt * 4) % 2 == 0:
            cxp = x0 + d.textlength(s, font=fe) + 4
            d.rectangle([cxp, 868, cxp + 22, 906], fill=col + (int(230 * fade),))
        canvas.alpha_composite(lay)

def add_text():
    """decode base video, composite the text layers per frame with PIL/numpy, re-encode"""
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f"{OUT}/base_video.mp4", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', *L.ENC, f"{OUT}/video_text.mp4"], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        tt = n / FPS; n += 1
        frame = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0)); card = []
        draw_lyrics(canvas, tt, card)
        draw_dialogue(canvas, tt)
        a = np.array(canvas)
        if a[..., 3].any():
            al = a[..., 3:4].astype(np.float32) / 255
            frame = (frame * (1 - al) + a[..., :3] * al).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(frame).tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    print('text frames', n)

# ------------------------------------------------------------------ audio
def load(path, ss, dur, tempo=1.0):
    tmp = f"{OUT}/tmp_load.wav"
    af = f"atempo={tempo}" if tempo != 1 else "anull"
    ff('-ss', f"{ss:.4f}", '-t', f"{dur*tempo + 0.05:.4f}", '-i', path, '-vn', '-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', tmp)
    y, _ = sf.read(tmp, dtype='float32')
    n = int(round(dur * SR))
    return np.vstack([y, np.zeros((max(0, n - len(y)), 2), np.float32)])[:n]

def rms_db(x):
    x = x[np.abs(x).max(1) > 1e-4] if len(x) else x
    return 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9) if len(x) else -120

def audio():
    n = int(round(TOTAL * SR)); t = np.arange(n) / SR
    r0 = int(round(RIFF_OUT * SR))
    # 1) opening: the anime's own audio (dialogue + score + effects), untouched, real time, until the riff
    orig = load(SRC, OPEN_SRC, RIFF_OUT)
    orig_gain = 10 ** ((-16.0 - rms_db(orig)) / 20)
    orig *= orig_gain
    k = int(0.06 * SR); orig[-k:] *= np.linspace(1, 0, k)[:, None]
    # 2) the song from the riff on (40 ms ramp, then the swell below)
    song = np.zeros((n, 2), np.float32)
    sg = load(SONG, RIFF, TOTAL - RIFF_OUT); m = int(0.04 * SR); sg[:m] *= np.linspace(0, 1, m)[:, None]
    # the riff rises out of the fight: starts 12 dB down and muffled, swells (slow first, then fast) and opens up
    # to full level and brightness two bars later (RIFF_FULL)
    from scipy.signal import butter, lfilter, lfilter_zi
    L_ = int(round((RIFF_FULL - RIFF) * SR)); blk = 256
    p = np.clip(np.arange(L_) / L_, 0, 1)
    gain = 10 ** ((-12 + 12 * p ** 1.9) / 20)
    fc = 450 * (19000 / 450) ** (p ** 1.4)
    wet = np.zeros((L_, 2), np.float32); zi = None
    for i in range(0, L_, blk):
        b_, a_ = butter(2, min(0.99, fc[i] / (SR / 2)), 'low')
        if zi is None: zi = np.stack([lfilter_zi(b_, a_) * sg[0, c] for c in range(2)])
        seg = sg[i:min(i + blk, L_)]
        out = np.empty_like(seg)
        for c in range(2):
            out[:, c], zi[c] = lfilter(b_, a_, seg[:, c], zi=zi[c])
        wet[i:i+blk] = out
    xf = int(0.25 * SR)                               # hand over to the dry song at the end of the sweep
    w = np.ones(L_, np.float32); w[-xf:] = np.linspace(1, 0, xf)
    sg[:L_] = (wet * w[:, None] + sg[:L_] * (1 - w[:, None])) * gain[:, None]
    song[r0:r0+len(sg)] = sg[:n-r0]
    swell_p = np.zeros(n, np.float32); swell_p[r0:r0+L_] = 1 - p; swell_p = swell_p[:n]   # 1 at the cut -> 0 at full
    # 3) under the song: the clip's drum stem (impacts/foley) and vocal stem (yells/cries) per shot, real time.
    #    Under the riff they sit up front (the fight carries the build), after the drop they sit under the band.
    sfx = np.zeros_like(song); cries = np.zeros_like(song)
    for a, b, s, sp, fx in SHOTS:
        a, b = q(a), q(b)
        if a < RIFF_OUT - 0.01: continue
        i0 = int(round(a * SR)); dur = b - a
        for key, buf, stem in [('aud', sfx, 'drums'), ('voc', cries, 'vocals')]:
            if not fx.get(key): continue
            x = load(f"{CSTEM}/{stem}.wav", s, dur, tempo=sp)
            kk = int(0.006 * SR); x[:kk] *= np.linspace(0, 1, kk)[:, None]; x[-kk:] *= np.linspace(1, 0, kk)[:, None]
            buf[i0:i0+len(x)] += x[:n-i0]
    drop = S(DROP)
    riff = (t >= RIFF_OUT) & (t < drop - 0.03)
    sfx *= 10 ** ((-23 - rms_db(sfx[r0:])) / 20)
    cries *= 10 ** ((-22 - rms_db(cries[r0:][np.abs(cries[r0:]).max(1) > 1e-4])) / 20)
    # riff: fight forward (+5 dB effects, +4 dB yells), song 3 dB down; ramps back to the chorus balance at the drop
    ramp = np.clip((t - (drop - 1.2)) / 1.2, 0, 1)            # last bar of the fill: hand back to the band
    fx_boost = np.where(riff, 10 ** ((5 * (1 - ramp) + 6 * swell_p) / 20), 1.0).astype(np.float32)[:, None]
    cr_boost = np.where(riff, 10 ** ((4 * (1 - ramp) + 5 * swell_p) / 20), 1.0).astype(np.float32)[:, None]
    g_song = np.where(riff, 10 ** ((-3 * (1 - ramp ** 2)) / 20), 1.0).astype(np.float32)[:, None]
    # seam at the riff: the stems above continue from the exact source frame of the cut (src 15.10); only the
    # anime score/bass stop, with a 60 ms fade, so there is no hole and no score under the band
    end_f = (np.clip(1 - (t - S(FADE_ST)) / (TOTAL - S(FADE_ST)), 0, 1) ** 1.3)[:, None]
    mix = (song * g_song + sfx * fx_boost + cries * cr_boost) * end_f
    mix[:r0] += orig[:r0]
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
    wide = f"{OUT}/amv03_v4_16x9.mp4"
    ff('-i', f"{OUT}/video_text.mp4", '-i', f"{OUT}/mix.wav", '-map', '0:v', '-map', '1:a',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
       '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-shortest', wide)
    L.vertical_zoomed(wide, f"{FIN}/amv03_v4_cassette_9x16_zoomed.mp4", bg_src=f"{OUT}/base_video.mp4")

if __name__ == '__main__':
    steps = sys.argv[1:] or ['video', 'text', 'audio', 'mux']
    for a, b, s, sp, fx in SHOTS: assert b > a, (a, b, s)
    if 'video' in steps: L.render_video(SRC, SHOTS, OUT)
    if 'text' in steps: add_text()
    if 'audio' in steps: audio()
    if 'mux' in steps: mux()
