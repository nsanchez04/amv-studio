# AMV #4: Neon Genesis Evangelion (ep. 19, EVA-01 berserk vs Zeruel) x "Silk" (Midnight Coup)
# Song: verse 2nd half -> first chorus (26.96 -> 69.0). "The passerby opens their eyes" lands on EVA-01's eyes igniting,
# "marrow and bone / it's all that remains" on EVA devouring the Angel.
# Lyrics: Evangelion title-card typography (Shippori Mincho B1 ExtraBold squeezed to ~62% width, warm white),
# left/right-aligned blocks in the corners that build word by word, full-black title-card frames as punctuation,
# an end title card. Mincho kanji accents.
# usage: python3 build_amv04.py [video] [text] [audio] [mux]
import sys, os, json, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amvlib as L
L.set_fps(24)                     # source is 23.976 fps
L.SRC_Y = 283                     # source is 4:3, scaled to 1920x1440; centre crop row for the 2.2:1 picture
from amvlib import q, ff

ROOT = '/home/user/amv04'
SRC = f'{ROOT}/work/src/eva.mkv'
SONG = f'{ROOT}/dl/song/Silk.wav'
CSTEM = f'{ROOT}/work/sep/htdemucs/eva_audio'   # vocals = roars, drums = impacts/foley (other = score -> unused)
OUT = f'{ROOT}/work/v1'
FIN = f'{ROOT}/out'
FONTS = '/home/user/amv03/fonts'
os.makedirs(OUT, exist_ok=True); os.makedirs(FIN, exist_ok=True)
SR = 48000
FPS = L.FPS

SONG0 = 26.96          # phrase start before "The passerby" (27.27)
DROP = 42.96           # chorus drums slam in
SONG_END = 69.00       # the held "lie" ends (68.98); verse 2 starts underneath at ~67.5
FADE_ST = 67.70
def S(t): return t - SONG0
TOTAL = q(S(SONG_END))
END_CARD = 66.67       # "lie": cut to the end title card

L.GRADES['night'] = ["eq=contrast=1.10:saturation=0.90:gamma=1.18:brightness=0.015"]
L.GRADES['berserk'] = ["eq=contrast=1.20:saturation=1.25:gamma=1.12", "colorbalance=rs=0.04:rm=0.02:gs=-0.02"]
EVA_DUO = ((36, 8, 58), (150, 255, 70))     # Eva purple / acid green

# (song start, song end, src start, speed, fx)
song = [
    # BUILD (v2): black with the title-card line, cut to the eyes at the end of the line, straight into the action
    (SONG0, 31.17, 0.40, 1, dict(grade='night', black=1)),                                           # black: THE PASSERBY OPENS THEIR
    (31.17, 32.33, 0.36, 1, dict(grade='night', glow=1)),                                            # on EYES: eyes closed, they open in real time (src 0.892 -> 31.70)
    (32.33, 33.46, 0.36, 1, dict(grade='night', black=1)),                                           # drum fill: black
    (33.46, 36.90, 1.72, 1, dict(grade='night', push=0.02, glow=1, aud=1)),                          # "yeah, full of light": the grab, sparks
    (36.90, 38.57, 5.17, 1, dict(grade='night', push=0.02, glow=1, aud=1)),                          # Zeruel's mask, the rip
    (38.57, 39.44, 6.84, 1, dict(grade='night', punch=0.04, aud=1)),                                 # EVA leaps
    (39.44, DROP, 7.71, 0.833, dict(grade='night', push=0.015, nointerp=1, aud=1)),                  # Kaji watches the giants
    # DROP: the chorus riff. Berserk.
    (DROP, 44.40, 10.64, 1, dict(grade='berserk', flash='white', flash_d=0.2, rgb=14, punch=0.20, shake=14, glow=1, aud=1, voc=1)),
    (44.40, 45.86, 12.10, 1, dict(grade='berserk', punch=0.08, glow=1, aud=1, voc=1, impact=2)),           # MOTHS TO A FLAME
    (45.86, 46.58, 14.77, 1, dict(grade='berserk', punch=0.10, shake=8, aud=1, duo=[(0.0, 2)], duo_c=EVA_DUO)),
    (46.58, 47.30, 16.56, 1, dict(grade='berserk', punch=0.08, glow=1, aud=1)),
    (47.30, 48.04, 17.90, 1, dict(grade='berserk', punch=0.08, glow=1, aud=1, rgb=1)),                       # LIKE PAWNS TO THE
    (48.04, 49.48, 19.98, 1, dict(grade='berserk', flash='red', rgb=16, punch=0.18, shake=16, glow=1, aud=1, voc=1)),  # KING: the jaw scream
    (49.48, 50.22, 22.70, 1, dict(grade='berserk', punch=0.08, glow=1, aud=1, neg=[(0.0, 2)])),
    (50.22, 51.66, 26.00, 1, dict(grade='berserk', push=0.03, shake=5, glow=1, aud=1, voc=1)),              # THE WEIGHT OF THE EARTH
    (51.66, 53.13, 28.50, 1, dict(grade='berserk', push=0.03, glow=1, aud=1, voc=1)),                       # in the mist
    (53.13, 54.57, 33.00, 1, dict(grade='berserk', punch=0.06, glow=1, aud=1, voc=1)),                      # FALLING THROUGH THE SILK
    (54.57, 55.31, 36.80, 1, dict(grade='berserk', punch=0.08, aud=1, duo=[(0.0, 2)], duo_c=EVA_DUO)),
    (55.31, 56.77, 38.80, 1, dict(grade='berserk', push=0.03, glow=1, aud=1)),                              # AND HERE'S TO THE
    (56.77, 58.21, 40.67, 1, dict(grade='berserk', push=0.04, glow=1, aud=1, voc=1)),                       # HEART: devouring
    (58.21, 58.93, 44.59, 1, dict(grade='berserk', flash='white', flash_d=0.12, punch=0.12, glow=1, aud=1)),  # the eyes flare
    (58.93, 60.40, 49.51, 1, dict(grade='berserk', punch=0.10, shake=8, glow=1, aud=1, voc=1, impact=2)),    # MARROW AND BONE
    (60.40, 61.86, 51.50, 1, dict(grade='berserk', push=0.04, glow=1, aud=1, voc=1)),
    (61.86, 64.02, 53.10, 1, dict(grade='berserk', push=0.03, glow=1, aud=1, voc=1)),                       # IT'S ALL THAT REMAINS
    (64.02, SONG_END, 56.10, 1, dict(grade='night', sy=470, push=0.03, aud=1, voc=1)),                             # FALLING THROUGH... (end card from 66.67)
]
SHOTS = [(S(a), S(b), s, sp, fx) for a, b, s, sp, fx in song]

# ------------------------------------------------------------------ lyrics: Eva title-card blocks
MINCHO = f'{FONTS}/ShipporiMinchoB1-ExtraBold.ttf'
INK = (246, 242, 234)
SQ = 0.62                       # horizontal squeeze
SIZES = {'XL': 240, 'L': 172, 'ML': 142, 'M': 112, 'S': 84}
W, H = 1920, 1080
PX0, PY0, PW, PH = 240, 103, 1440, 874     # the picture area that survives the zoomed 9:16 crop
MARGIN = 70
# each block: (corner, rows) ; row = list of (word, song_time, size)
BLOCKS = [
    ('ml', [[('THE', 27.27, 'M'), ('PASSERBY', 27.57, 'M')], [('OPENS', 29.57, 'M'), ('THEIR', 30.53, 'M')]], 31.45, 31.14, 'all'),  # fades out as EYES comes in
    ('cc', [[('EYES', 31.17, 'XL')]], 32.33),                                                         # EYES centred, larger; gone on the drum fill
    ('tr', [[('YEAH', 33.45, 'S'), ("THEY'RE", 34.53, 'S')], [('FULL', 34.92, 'M'), ('OF', 35.47, 'S'), ('LIGHT', 35.96, 'L')],
            [('FULL', 36.33, 'M'), ('OF', 36.93, 'S'), ('LIGHT', 37.41, 'L')]], 38.7),
    ('tl', [[('AN', 38.97, 'S'), ('ASSEMBLY', 39.39, 'M')], [('LINE', 41.06, 'L')], [('BY', 41.79, 'S'), ('DESIGN', 42.19, 'M')]], 43.9),
    ('tr', [[('MOTHS', 44.32, 'L')], [('TO', 44.67, 'S'), ('A', 44.75, 'S')], [('FLAME', 44.81, 'L')]], 46.9),
    ('tl', [[('LIKE', 47.03, 'S'), ('PAWNS', 47.18, 'M')], [('TO', 47.49, 'S'), ('THE', 47.72, 'S')], [('KING', 48.04, 'L')]], 49.7),
    ('bl', [[('THE', 49.99, 'S'), ('WEIGHT', 50.16, 'M')], [('OF', 50.38, 'S'), ('THE', 50.57, 'S')], [('EARTH', 50.76, 'L')]], 52.8),
    ('tr', [[('FALLING', 53.03, 'M'), ('THROUGH', 53.48, 'S')], [('THE', 53.97, 'S'), ('SILK', 54.51, 'L')], [('WEB', 54.71, 'M'), ('LIE', 55.07, 'M')]], 55.75),
    ('tl', [[('AND', 55.83, 'S'), ("HERE'S", 55.98, 'S')], [('TO', 56.34, 'S'), ('THE', 56.50, 'S')], [('HEART', 56.92, 'L')]], 58.6),
    ('bl', [[('MARROW', 58.88, 'L')], [('AND', 59.29, 'S'), ('BONE', 59.47, 'L')]], 61.4),
    ('br', [[("IT'S", 61.60, 'S'), ('ALL', 61.80, 'M')], [('THAT', 61.99, 'S')], [('REMAINS', 62.20, 'L')]], 64.4),
    ('tl', [[('FALLING', 64.59, 'M'), ('THROUGH', 65.23, 'S')], [('THE', 65.58, 'S'), ('SILK', 66.14, 'L')], [('WEB', 66.31, 'M')]], END_CARD),
]
KANJI = []          # v3: no kanji (the user doesn't want it as a trademark)
CARDS = [   # full-black title cards: (song time, frames, rows, kanji)
    (48.04, 4, [[('KING', 'L')]], None),
    (58.88, 4, [[('MARROW', 'L')]], None),
    (59.47, 4, [[('AND', 'S'), ('BONE', 'L')]], None),
    (62.20, 4, [[('REMAINS', 'L')]], None),
    (END_CARD, None, [[('FALLING THROUGH', 'M')], [('THE SILK', 'M')], [('WEB LIE', 'L')]], None),
]

_wc = {}
def word_img(t, size, sq=SQ, color=INK):
    k = (t, size, sq, color)
    if k in _wc: return _wc[k]
    f = ImageFont.truetype(MINCHO, size); x0, y0, x1, y1 = f.getbbox(t)
    im = Image.new('RGBA', (x1 - x0 + 16, y1 - y0 + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8 - x0, 8 - y0), t, font=f, fill=color)
    im = im.resize((max(1, int(im.width * sq)), im.height), Image.LANCZOS)
    _wc[k] = im
    return im

def shadow_of(im, blur=10, a=0.75):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    return sh.filter(ImageFilter.GaussianBlur(blur))

def layout_rows(rows, corner, shown_upto=None):
    """returns [(img, x, y)] in canvas coords; rows of words with sizes; left/right aligned by corner"""
    gap = 18
    rim = []
    for row in rows:
        imgs = [word_img(w, SIZES[sz]) for (w, wt, sz) in row]
        rim.append(imgs)
    heights = [max(i.height for i in r) for r in rim]
    total_h = sum(heights) + 6 * (len(rim) - 1)
    top = PY0 + MARGIN if corner[0] == 't' else PY0 + PH - MARGIN - total_h
    if corner[0] in 'cm': top = PY0 + (PH - total_h) // 2
    out = []; y = top
    for r, hgt in zip(rim, heights):
        width = sum(i.width for i in r) + gap * (len(r) - 1)
        x = PX0 + (MARGIN + 50 if corner[0] == 'm' else MARGIN) if corner[1] == 'l' else PX0 + PW - MARGIN - width
        if corner == 'cc': x = PX0 + (PW - width) // 2
        for i in r:
            out.append((i, x, y + hgt - i.height)); x += i.width + gap
        y += hgt + 6
    return out

def draw_block(canvas, tt):
    for blk in BLOCKS:
        corner, rows, end = blk[:3]; fade_prev = blk[3] if len(blk) > 3 else None
        start = S(rows[0][0][1]) - 0.03
        if not (start <= tt < S(end)): continue
        placed = layout_rows(rows, corner)
        words = [w for row in rows for w in row]
        for (im, x, y), (w, wt, sz) in zip(placed, words):
            if tt < S(wt) - 0.03: continue
            age = tt - (S(wt) - 0.03)
            if age < 1 / FPS:               # one-frame flicker in (Eva cards cut hard)
                im = fade(im, 0.55)
            if fade_prev is not None and (len(blk) > 4 or (w, wt, sz) != words[-1]) and tt >= S(fade_prev):
                a = 1 - (tt - S(fade_prev)) / 0.25
                if a <= 0: continue
                im = fade(im, a)
            canvas.alpha_composite(shadow_of(im), (x + 4, y + 6))
            canvas.alpha_composite(im, (x, y))

def fade(im, a):
    r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

def draw_kanji(canvas, tt):
    for k, a, b, corner in KANJI:
        if not (S(a) - 0.03 <= tt < S(b)): continue
        im = word_img(k, 300, sq=1.0, color=(210, 24, 38))
        x = PX0 + MARGIN if corner[1] == 'l' else PX0 + PW - MARGIN - im.width
        y = PY0 + PH - MARGIN - im.height if corner[0] == 'b' else PY0 + MARGIN
        canvas.alpha_composite(shadow_of(im, 8, 0.6), (x + 4, y + 6)); canvas.alpha_composite(im, (x, y))

def card_at(tt):
    for st, n, rows, kj in CARDS:
        a = S(st) - 0.02
        b = TOTAL + 1 if n is None else a + n / FPS
        if a <= tt < b: return rows, kj
    return None

def draw_card(frame, rows, kj):
    img = Image.fromarray(frame).convert('RGBA')
    pic = Image.new('RGBA', (W, PH), (0, 0, 0, 255)); img.alpha_composite(pic, (0, PY0))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sizes = {'L': 230, 'M': 120, 'S': 90}
    rim = [[word_img(w, sizes[sz]) for w, sz in row] for row in rows]
    hs = [max(i.height for i in r) for r in rim]; tot = sum(hs) + 10 * (len(rim) - 1)
    y = PY0 + (PH - tot) // 2
    for r, h in zip(rim, hs):
        x = PX0 + 90
        for i in r:
            layer.alpha_composite(i, (x, y + h - i.height)); x += i.width + 24
        y += h + 10
    if kj:
        k = word_img(kj, 430, sq=1.0)
        layer.alpha_composite(k, (PX0 + PW - 70 - k.width, PY0 + (PH - k.height) // 2))
    img.alpha_composite(layer)
    return np.array(img.convert('RGB'))

def add_text():
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f"{OUT}/base_video.mp4", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', *L.ENC, f"{OUT}/video_text.mp4"], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        tt = n / FPS; n += 1
        frame = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        c = card_at(tt)
        if c:
            frame = draw_card(frame, *c)
        else:
            canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            draw_kanji(canvas, tt); draw_block(canvas, tt)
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
    y, _ = sf.read(tmp, dtype='float32'); n = int(round(dur * SR))
    return np.vstack([y, np.zeros((max(0, n - len(y)), 2), np.float32)])[:n]

def rms_db(x):
    x = x[np.abs(x).max(1) > 1e-4] if len(x) else x
    return 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9) if len(x) else -120

def audio():
    n = int(round(TOTAL * SR)); t = np.arange(n) / SR
    song = load(SONG, SONG0, TOTAL)
    sfx = np.zeros_like(song); roar = np.zeros_like(song)
    for a, b, s, sp, fx in SHOTS:
        a, b = q(a), q(b); i0 = int(round(a * SR)); dur = b - a
        if fx.get('freeze'): continue
        for key, buf, stem in [('aud', sfx, 'drums'), ('voc', roar, 'vocals')]:
            if not fx.get(key): continue
            x = load(f"{CSTEM}/{stem}.wav", s, dur, tempo=sp)
            k = int(0.006 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
            buf[i0:i0+len(x)] += x[:n-i0]
    sfx *= 10 ** ((-24 - rms_db(sfx)) / 20)
    roar *= 10 ** ((-21 - rms_db(roar)) / 20)
    # build sits 2 dB down and comes back over the last bar before the drop
    cres = np.clip((t - (S(DROP) - 1.5)) / 1.5, 0, 1)
    g = np.where(t < S(DROP), 10 ** ((-2.0 * (1 - cres ** 2)) / 20), 1.0).astype(np.float32)[:, None]
    fi = np.clip(t / 0.30, 0, 1) ** 1.5
    end_f = np.clip(1 - (t - S(FADE_ST)) / (TOTAL - S(FADE_ST)), 0, 1) ** 1.4
    mix = (song * g + sfx + roar) * (fi * end_f)[:, None]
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
    wide = f"{OUT}/amv04_v7_16x9.mp4"
    ff('-i', f"{OUT}/video_text.mp4", '-i', f"{OUT}/mix.wav", '-map', '0:v', '-map', '1:a',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
       '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-shortest', wide)
    L.vertical_zoomed(wide, f"{FIN}/amv04_v7_silk_9x16_zoomed.mp4", bg_src=f"{OUT}/base_video.mp4")

if __name__ == '__main__':
    steps = sys.argv[1:] or ['video', 'text', 'audio', 'mux']
    for a, b, s, sp, fx in SHOTS: assert b > a, (a, b, s)
    if 'video' in steps: L.render_video(SRC, SHOTS, OUT)
    if 'text' in steps: add_text()
    if 'audio' in steps: audio()
    if 'mux' in steps: mux()
