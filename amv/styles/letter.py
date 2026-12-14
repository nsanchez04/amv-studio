"""Menma's letter (AMV #6, AnoHana): lyrics handwritten in Klee One, warm paper-white ink with a soft
summer-sky glow, each word *written in* left to right like a pen stroke, blocks dissolving upward into the light.
Dialogue captions: small Klee One, lower area, word by word, cleared before the next line.

Lyric block keys (spec `lyrics`): corner (tl tr ml mr bl br tc bc) or pos [x, y] (top-left, master pixels),
end, rows of [WORD, sung onset, size], optional tilt (degrees, small: handwriting is never quite level),
align (l/c/r inside the block), write_s / write_max (pen speed for this block), hold (true: the last block stays until the end and fades with the picture).
Words may be Japanese (Klee One has kana/kanji); use that only occasionally.

Interface: Style(spec, fps, fonts_dir).draw(canvas_rgba_1920x1080, t_out). Stays inside x 240..1680, y 103..977.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .common import hexrgb, PX0, PY0, PW, PH, font_path


class Style:
    def __init__(self, spec, fps, fonts_dir):
        t = spec.get('text') or {}
        self.fps = fps
        self.s0 = spec['song']['start']
        self.song_end = spec['song']['end']
        f = t.get('fonts', {})
        self.font = font_path(fonts_dir, f.get('main', 'KleeOne-SemiBold.ttf'))
        self.capfont = font_path(fonts_dir, f.get('caption', f.get('main', 'KleeOne-SemiBold.ttf')))
        c = t.get('colors', {})
        self.INK = hexrgb(c.get('main', '#FFF8EC'))
        self.GLOW = hexrgb(c.get('accent', '#8EC5F2'))
        self.CAP = hexrgb(c.get('caption', '#FFFFFF'))
        self.SIZES = t.get('sizes', {'XL': 200, 'L': 150, 'M': 104, 'S': 74})
        self.MARGIN = t.get('margin', 70)
        self.LEAD = t.get('lead_frames', 2) / fps
        self.WRITE = t.get('write_s', 0.035)         # seconds per character of the pen reveal
        self.WRITE_MAX = t.get('write_max', 0.20)
        # #6 v2: the pen stroke ENDS on the sung onset (lead_frames before it), so the clean word lands on the syllable;
        # v1 started there and finished up to 0.34 s late, which read as out of sync
        self.OUT = t.get('out_s', 0.40)               # dissolve-up time at the block end
        cap = t.get('caption', {})
        self.cap_size = cap.get('size', 46)
        self.blocks = spec.get('lyrics', [])
        self.caps = [tuple(c) for c in spec.get('captions', [])]
        self._g = {}
        self._lay = {}

    def S(self, t): return t - self.s0

    # ------------------------------------------------------------------ glyphs
    def glyph(self, text, size, font=None, color=None):
        font = font or self.font; color = color or self.INK
        k = (text, size, font, color)
        if k in self._g: return self._g[k]
        fnt = ImageFont.truetype(font, size)
        x0, y0, x1, y1 = fnt.getbbox(text)
        pad = max(24, size // 5)
        ink = Image.new('RGBA', (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(ink).text((pad - x0, pad - y0), text, font=fnt, fill=color)
        a = ink.getchannel('A')
        # glow: sky-blue halo + a tight dark edge so the ink reads on bright sky and white light
        glow = Image.new('RGBA', ink.size, self.GLOW + (0,))
        glow.putalpha(a.filter(ImageFilter.GaussianBlur(size / 9)).point(lambda v: min(255, int(v * 1.35))))
        edge = Image.new('RGBA', ink.size, (20, 34, 60, 0))
        edge.putalpha(a.filter(ImageFilter.GaussianBlur(max(2, size / 40))).point(lambda v: int(v * 0.55)))
        im = Image.new('RGBA', ink.size, (0, 0, 0, 0))
        im.alpha_composite(glow); im.alpha_composite(edge); im.alpha_composite(ink)
        self._g[k] = (im, pad)
        return self._g[k]

    @staticmethod
    def alpha_mul(im, a):
        if a >= 0.999: return im
        r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * max(0.0, a)))); return r

    @staticmethod
    def reveal(im, frac, soft=26):
        """Pen reveal: the word appears left to right with a soft leading edge."""
        if frac >= 1: return im
        w = im.width
        edge = frac * (w + soft) - soft
        x = np.arange(w, dtype=np.float32)
        ramp = np.clip((edge + soft - x) / soft, 0, 1)
        m = (np.array(im.getchannel('A'), np.float32) * ramp[None, :]).astype(np.uint8)
        r = im.copy(); r.putalpha(Image.fromarray(m)); return r

    # ------------------------------------------------------------------ layout
    def layout(self, bi, b):
        if bi in self._lay: return self._lay[bi]
        rows = b['rows']; gap = 26; lead = int(b.get('lead', -18))
        rim = [[self.glyph(str(w), self.SIZES[sz]) for (w, wt, sz) in row] for row in rows]
        # rows measured on ink (without the glow pad)
        rw = [sum(i.width - 2 * p for i, p in r) + gap * (len(r) - 1) for r in rim]
        rh = [max(i.height - 2 * p for i, p in r) for r in rim]
        bw, bh = max(rw), sum(rh) + lead * (len(rh) - 1)
        corner = b.get('corner', 'tl'); align = b.get('align')
        if 'pos' in b:
            left, top = b['pos']
        else:
            if corner[0] == 't': top = PY0 + self.MARGIN
            elif corner[0] == 'b': top = PY0 + PH - self.MARGIN - bh
            else: top = PY0 + (PH - bh) // 2
            if corner[1] == 'l': left = PX0 + self.MARGIN
            elif corner[1] == 'r': left = PX0 + PW - self.MARGIN - bw
            else: left = PX0 + (PW - bw) // 2
            align = align or {'l': 'l', 'r': 'r', 'c': 'c'}[corner[1]]
        align = align or 'l'
        placed = []; y = top
        for r, w_, h_ in zip(rim, rw, rh):
            x = left + {'l': 0, 'c': (bw - w_) // 2, 'r': bw - w_}[align]
            for im, p in r:
                placed.append((im, x - p, y + h_ - (im.height - 2 * p) - p))
                x += im.width - 2 * p + gap
            y += h_ + lead
        res = (placed, (left, top, bw, bh))
        self._lay[bi] = res
        return res

    # ------------------------------------------------------------------ draw
    def write_dur(self, b, w):
        return min(float(b.get('write_max', self.WRITE_MAX)), max(3 / self.fps, float(b.get('write_s', self.WRITE)) * len(str(w))))

    def t_in(self, b, word):
        """output time the pen starts: the stroke is complete lead_frames before the sung onset; never before the
        block's not_before (song time, e.g. its picture cut): then the stroke is just faster"""
        t = self.S(word[1]) - self.LEAD - self.write_dur(b, word[0])
        if b.get('not_before') is not None:
            t = max(t, self.S(float(b['not_before'])))
        return t

    def draw_blocks(self, canvas, tt):
        S = self.S
        for bi, b in enumerate(self.blocks):
            words = [w for row in b['rows'] for w in row]
            start = self.t_in(b, words[0])
            end = S(b['end'])
            hold = b.get('hold') or b['end'] >= self.song_end
            if not (start <= tt < end): continue
            placed, (bx, by, bw, bh) = self.layout(bi, b)
            # the block's out: dissolve upward with a little blur (light, not a cut)
            out = 0.0 if hold else max(0.0, 1 - (end - tt) / self.OUT)
            tilt = float(b.get('tilt', 0))
            layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)) if (tilt or out > 0) else canvas
            for (im, x, y), (w, wt, sz) in zip(placed, words):
                t0 = self.t_in(b, (w, wt, sz)); dur = max(1 / self.fps, min(self.write_dur(b, w), S(wt) - self.LEAD - t0))
                if tt < t0: continue
                frac = (tt - t0) / dur
                g = self.reveal(im, frac)
                # the first frames of a word: a touch of extra glow (wet ink) that settles
                a = min(1.0, 0.55 + 0.45 * min(1, frac))
                layer.alpha_composite(self.alpha_mul(g, a), (int(x), int(y)))
            if layer is canvas: continue
            if out > 0:
                e = out * out
                layer = layer.filter(ImageFilter.GaussianBlur(1 + 7 * e))
                layer = self.alpha_mul(layer, 1 - e)
                layer = layer.transform(layer.size, Image.AFFINE, (1, 0, 0, 0, 1, 26 * e))
            if tilt:
                cx, cy = bx + bw / 2, by + bh / 2
                layer = layer.rotate(tilt, resample=Image.BICUBIC, center=(cx, cy))
            canvas.alpha_composite(layer)

    def draw_caption(self, canvas, tt):
        S = self.S
        for a, b, text in self.caps:
            if not (S(a) <= tt < S(b)): continue
            words = text.split()
            # word by word over the first 70% of the line's time (min 0.12 s per word)
            per = max(0.12, 0.7 * (S(b) - S(a)) / max(1, len(words)))
            n = min(len(words), int((tt - S(a)) / per) + 1)
            full, p = self.glyph(text, self.cap_size, self.capfont, self.CAP)
            part, _ = self.glyph(' '.join(words[:n]), self.cap_size, self.capfont, self.CAP)
            x = PX0 + (PW - (full.width - 2 * p)) // 2 - p
            y = PY0 + PH - self.MARGIN - (full.height - 2 * p) - p
            fade = min(1.0, (S(b) - tt) / 0.12)
            canvas.alpha_composite(self.alpha_mul(part, fade), (x, y))

    def draw(self, canvas, tt):
        self.draw_blocks(canvas, tt)
        self.draw_caption(canvas, tt)
