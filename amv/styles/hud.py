"""Cyberpunk HUD typography (AMV #5): yellow Rajdhani caps with a cyan offset shadow, glitch-in, HUD bar,
corner word blocks for lyrics; typed-out dialogue captions bottom-left with a cyan bar and a yellow block cursor.

A style module exposes `Style(spec, fps, fonts_dir)` with `.draw(canvas, tt)`; tt = output time in seconds,
canvas = RGBA PIL image 1920x1080 (the 16:9 master). Keep everything inside the zoomed 9:16 window:
x 240..1680, picture y 103..977.
"""
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .common import hexrgb, PX0, PY0, PW, PH, font_path


class Style:
    def __init__(self, spec, fps, fonts_dir):
        t = spec.get('text') or {}
        self.fps = fps
        self.s0 = spec['song']['start']
        self.song_end = spec['song']['end']
        self.bold = font_path(fonts_dir, t.get('fonts', {}).get('bold', 'Rajdhani-Bold.ttf'))
        self.semi = font_path(fonts_dir, t.get('fonts', {}).get('semi', 'Rajdhani-SemiBold.ttf'))
        c = t.get('colors', {})
        self.YEL = hexrgb(c.get('main', '#FCEE0A')); self.CYAN = hexrgb(c.get('accent', '#00E5FF'))
        self.RED = hexrgb(c.get('glitch', '#FF003C')); self.WHITE = hexrgb(c.get('caption', '#F2F2F2'))
        self.SIZES = t.get('sizes', {'XL': 230, 'L': 168, 'M': 112, 'S': 80})
        self.MARGIN = t.get('margin', 64)
        self.LEAD = t.get('lead_frames', 2) / fps
        cap = t.get('caption', {})
        self.cap_size, self.cps = cap.get('size', 50), cap.get('cps', 34)
        self.blocks = [(b['corner'], [[tuple(w) for w in row] for row in b['rows']], b['end']) for b in spec.get('lyrics', [])]
        self.caps = [tuple(c) for c in spec.get('captions', [])]
        self._wc = {}

    def S(self, t): return t - self.s0

    # ---------------------------------------------------------------- glyph helpers
    def glyphs(self, t, size, font=None, color=None):
        font = font or self.bold; color = color or self.YEL
        k = (t, size, font, color)
        if k in self._wc: return self._wc[k]
        f = ImageFont.truetype(font, size); x0, y0, x1, y1 = f.getbbox(t)
        im = Image.new('RGBA', (x1 - x0 + 24, y1 - y0 + 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12 - x0, 12 - y0), t, font=f, fill=color)
        self._wc[k] = im
        return im

    @staticmethod
    def tint(im, col, a=1.0):
        r = Image.new('RGBA', im.size, col + (0,)); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

    @staticmethod
    def fade(im, a):
        r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

    def shadow_of(self, im, blur=8, a=0.7):
        return self.tint(im, (0, 0, 0), a).filter(ImageFilter.GaussianBlur(blur))

    @staticmethod
    def slice_shift(im, seed, amt):
        rng = np.random.default_rng(seed)
        out = Image.new('RGBA', (im.width + 2 * amt, im.height), (0, 0, 0, 0))
        ys = sorted(rng.integers(0, im.height, 3).tolist()) + [im.height]
        y0 = 0
        for y1 in ys:
            if y1 <= y0: continue
            dx = int(rng.integers(-amt, amt + 1))
            out.alpha_composite(im.crop((0, y0, im.width, y1)), (amt + dx, y0)); y0 = y1
        return out, amt

    def paste_word(self, canvas, im, x, y, age_f, seed, out_f=None):
        sc = max(2, im.height // 26)
        glitch = age_f < 2 or (out_f is not None and out_f < 1)
        if glitch:
            g, off = self.slice_shift(im, seed + int(age_f), 14)
            canvas.alpha_composite(self.tint(g, self.CYAN, 0.9), (x - off + 9, y))
            canvas.alpha_composite(self.tint(g, self.RED, 0.9), (x - off - 9, y + 2))
            canvas.alpha_composite(self.fade(g, 0.85), (x - off, y))
            return
        canvas.alpha_composite(self.shadow_of(im), (x + 3, y + 7))
        canvas.alpha_composite(self.tint(im, self.CYAN, 0.95), (x + sc, y + sc))
        canvas.alpha_composite(im, (x, y))

    def layout_rows(self, rows, corner):
        gap = 22
        rim = [[self.glyphs(w, self.SIZES[sz]) for (w, wt, sz) in row] for row in rows]
        heights = [max(i.height for i in r) for r in rim]
        lead = -10
        total_h = sum(heights) + lead * (len(rim) - 1)
        if corner[0] == 't': top = PY0 + self.MARGIN
        elif corner[0] == 'b': top = PY0 + PH - self.MARGIN - total_h
        else: top = PY0 + (PH - total_h) // 2 - 30
        out = []; y = top
        for r, hgt in zip(rim, heights):
            width = sum(i.width for i in r) + gap * (len(r) - 1)
            x = PX0 + self.MARGIN + 18 if corner[1] == 'l' else PX0 + PW - self.MARGIN - 18 - width
            for i in r:
                out.append((i, x, y + hgt - i.height)); x += i.width + gap
            y += hgt + lead
        return out, top, total_h

    # ---------------------------------------------------------------- lyrics + captions
    def draw_blocks(self, canvas, tt):
        S = self.S
        for bi, (corner, rows, end) in enumerate(self.blocks):
            start = S(rows[0][0][1]) - self.LEAD
            if not (start <= tt < S(end)): continue
            placed, top, th = self.layout_rows(rows, corner)
            words = [w for row in rows for w in row]
            shown = [p for p, w in zip(placed, words) if tt >= S(w[1]) - 0.03]
            if shown:
                bot = max(y + im.height for im, x, y in shown) - 10
                bx = PX0 + self.MARGIN if corner[1] == 'l' else PX0 + PW - self.MARGIN - 8
                d = ImageDraw.Draw(canvas)
                d.rectangle([bx, top + 10, bx + 7, bot], fill=self.YEL + (255,))
                d.rectangle([bx + (10 if corner[1] == 'l' else -6), top + 10, bx + (13 if corner[1] == 'l' else -3), top + 46],
                            fill=self.CYAN + (255,))
            out_f = (S(end) - tt) * self.fps
            for (im, x, y), (w, wt, sz) in zip(placed, words):
                if tt < S(wt) - self.LEAD: continue
                age_f = (tt - (S(wt) - self.LEAD)) * self.fps
                # stable per-word seed (legacy used hash(), which is salted per run)
                self.paste_word(canvas, im, x, y, age_f, bi * 97 + zlib.crc32(w.encode()) % 50, out_f if end < self.song_end else None)

    def draw_caption(self, canvas, tt):
        S = self.S
        for a, b, text in self.caps:
            if not (S(a) <= tt < S(b)): continue
            n = min(len(text), int((tt - S(a)) * self.cps) + 1)
            full = self.glyphs(text, self.cap_size, self.semi, self.WHITE)
            part = self.glyphs(text[:n], self.cap_size, self.semi, self.WHITE)
            x = PX0 + self.MARGIN + 22; y = PY0 + PH - self.MARGIN - full.height + 10
            d = ImageDraw.Draw(canvas)
            d.rectangle([PX0 + self.MARGIN, y + 14, PX0 + self.MARGIN + 6, y + full.height - 12], fill=self.CYAN + (255,))
            canvas.alpha_composite(self.shadow_of(part, 6, 0.85), (x + 2, y + 4))
            canvas.alpha_composite(part, (x, y))
            if n < len(text) or int(tt * 4) % 2 == 0:
                cx = x + part.width - 10
                d.rectangle([cx, y + 18, cx + 16, y + full.height - 14], fill=self.YEL + (230,))

    def draw(self, canvas, tt):
        self.draw_blocks(canvas, tt)
        self.draw_caption(canvas, tt)
