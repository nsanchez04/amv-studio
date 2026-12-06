# Gritty text rendering for AMV #3 v3: distressed ink (rough edges, worn blotches, speckle), bone-white ink,
# "boil" (texture re-rolled every couple of frames so the wear crawls like hand-printed film titles).
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

BONE = (222, 213, 196)

def text_mask(txt, font, stroke=0):
    x0, y0, x1, y1 = font.getbbox(txt, stroke_width=stroke); pad = 30
    im = Image.new('L', (x1 - x0 + 2*pad, y1 - y0 + 2*pad), 0)
    ImageDraw.Draw(im).text((pad - x0, pad - y0), txt, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    return np.array(im).astype(np.float32) / 255

def vertical_mask(txt, font, step):
    w = int(font.size * 1.3); h = int(step * len(txt) + font.size * 0.6); pad = 20
    im = Image.new('L', (w + 2*pad, h + 2*pad), 0); d = ImageDraw.Draw(im)
    for j, ch in enumerate(txt):
        d.text((pad + w / 2, pad + j * step), ch, font=font, fill=255, anchor='mt')
    return np.array(im).astype(np.float32) / 255

def noise(shape, scale, rng):
    h, w = shape
    n = rng.random((max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)

def distress(m, seed, wear=0.55):
    """rough edges + worn blotches + speckle on a 0..1 mask"""
    rng = np.random.default_rng(seed); h, w = m.shape
    # rough edge: blur then re-threshold against fine noise
    b = cv2.GaussianBlur(m, (0, 0), 1.6)
    edge = (b + (noise((h, w), 3, rng) - 0.5) * 0.55 > 0.5).astype(np.float32)
    # worn blotches (mid scale) and speckle (fine)
    blot = noise((h, w), 22, rng); spk = rng.random((h, w)).astype(np.float32)
    keep = np.clip((blot - (0.18 * wear)) / 0.08, 0, 1) * (spk > 0.06 * wear)
    # scratches: a few thin diagonal streaks
    sc = np.ones((h, w), np.float32)
    for _ in range(int(3 * wear)):
        x = int(rng.integers(0, w)); ang = rng.uniform(-0.35, 0.35)
        cv2.line(sc, (x, 0), (int(x + ang * h), h), 0.0, int(rng.integers(1, 3)))
    a = np.minimum(m, edge) * keep * sc
    return cv2.GaussianBlur(a, (0, 0), 0.6)

def ink(a, color=BONE, seed=0, tone=0.12):
    """RGBA image from alpha with uneven ink tone"""
    rng = np.random.default_rng(seed + 991); h, w = a.shape
    t = 1 - tone + tone * noise((h, w), 14, rng)
    rgb = np.stack([np.clip(c * t, 0, 255) for c in color], -1).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, (np.clip(a, 0, 1) * 255).astype(np.uint8)]), 'RGBA')

def shadow(a, strength=0.55, blur=9):
    s = cv2.GaussianBlur(a, (0, 0), blur) * strength
    z = np.zeros(a.shape + (3,), np.uint8)
    return Image.fromarray(np.dstack([z, (np.clip(s, 0, 1) * 255).astype(np.uint8)]), 'RGBA')
