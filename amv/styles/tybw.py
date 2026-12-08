"""Bleach: Thousand-Year Blood War typography (AMV #9): the show's title-card look. Stark white serif caps
(Shippori Mincho B1 ExtraBold), wide tracking, a thin blood-red blade rule; each word SLASHES in: for the first
frames it is cut along a diagonal, the two halves offset along the cut with a red edge, then it closes clean.
Lyric blocks sit on the edges (corners, or an explicit `pos` to follow the action), small. Dialogue captions:
speaker in small red tracked caps over the line, typed word by word, bottom-left.

Interface as hud.py: Style(spec, fps, fonts_dir).draw(canvas, tt). Everything stays inside x 240..1680, y 103..977.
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
        self.serif = font_path(fonts_dir, f.get('serif', 'ShipporiMinchoB1-ExtraBold.ttf'))
        self.cap_font = font_path(fonts_dir, f.get('caption', 'ShipporiMinchoB1-Bold.ttf'))
        self.tag_font = font_path(fonts_dir, f.get('tag', 'Rajdhani-SemiBold.ttf'))
        c = t.get('colors', {})
        self.WHITE = hexrgb(c.get('main', '#F4F1EA')); self.RED = hexrgb(c.get('accent', '#D3141C'))
        self.SIZES = t.get('sizes', {'XL': 150, 'L': 112, 'M': 80, 'S': 56})
        self.TRACK = t.get('tracking', 0.14)          # letter spacing, fraction of the size
        self.MARGIN = t.get('margin', 70)
        self.LEAD = t.get('lead_frames', 2) / fps
        self.SLASH_F = t.get('slash_frames', 4)
        cap = t.get('caption', {})
        self.cap_size, self.wps = cap.get('size', 44), cap.get('wps', 5.0)
        self.blocks = []
        for b in spec.get('lyrics', []):
            self.blocks.append(dict(corner=b.get('corner', 'tl'), pos=b.get('pos'), align=b.get('align'),
                                    rows=[[tuple(w) for w in row] for row in b['rows']], end=b['end']))
        self.caps = [tuple(c) for c in spec.get('captions', [])]
        self._wc = {}

    def S(self, t): return t - self.s0

    # ---------------------------------------------------------------- glyphs
    def word(self, text, size, font=None, color=None, track=None):
        font = font or self.serif; color = color or self.WHITE
        track = self.TRACK if track is None else track
        k = (text, size, font, color, track)
        if k in self._wc: return self._wc[k]
        f = ImageFont.truetype(font, size)
        sp = int(size * track)
        widths = [f.getlength(ch) for ch in text]
        asc, desc = f.getmetrics()
        w = int(sum(widths) + sp * (len(text) - 1)) + 24
        im = Image.new('RGBA', (w, asc + desc + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im); x = 12
        for ch, cw in zip(text, widths):
            d.text((x, 12), ch, font=f, fill=color); x += cw + sp
        bb = im.getbbox() or (0, 0, w, asc + desc + 24)
        im = im.crop((max(0, bb[0] - 6), max(0, bb[1] - 6), min(im.width, bb[2] + 6), min(im.height, bb[3] + 6)))
        self._wc[k] = im
        return im

    @staticmethod
    def alpha(im, a):
        r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

    @staticmethod
    def tint(im, col, a=1.0):
        r = Image.new('RGBA', im.size, col + (0,)); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

    def shadow(self, canvas, im, x, y):
        canvas.alpha_composite(self.tint(im, (0, 0, 0), 0.75).filter(ImageFilter.GaussianBlur(7)), (x + 2, y + 5))

    def slashed(self, im, k, seed):
        """Word cut along a diagonal; halves offset along the cut, closing over k = 0..1. Returns (im, dx, dy)."""
        w, h = im.size
        rng = np.random.default_rng(seed)
        slope = 0.22 + 0.12 * rng.random()                 # rising cut, like a katana stroke
        y0 = h * (0.45 + 0.2 * rng.random())
        yy, xx = np.mgrid[0:h, 0:w]
        upper = yy < (y0 - slope * (xx - w / 2))
        a = np.array(im.getchannel('A'))
        top = im.copy(); top.putalpha(Image.fromarray(np.where(upper, a, 0).astype(np.uint8)))
        bot = im.copy(); bot.putalpha(Image.fromarray(np.where(upper, 0, a).astype(np.uint8)))
        off = (1 - k) ** 2 * max(18, w * 0.09)
        ux, uy = 1 / np.hypot(1, slope), -slope / np.hypot(1, slope)
        pad = int(off) + 4
        out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        out.alpha_composite(top, (int(pad + ux * off), int(pad + uy * off)))
        out.alpha_composite(bot, (int(pad - ux * off), int(pad - uy * off)))
        # the red edge of the cut, fading as it closes
        d = ImageDraw.Draw(out)
        ext = w * 0.18
        xa, xb = -ext, w + ext
        ya, yb = y0 - slope * (xa - w / 2), y0 - slope * (xb - w / 2)
        d.line([(pad + xa, pad + ya), (pad + xb, pad + yb)], fill=self.RED + (int(255 * (1 - k * 0.8)),), width=max(2, h // 22))
        return out, pad, pad

    def paste(self, canvas, im, x, y, age_f, seed, out_a=1.0):
        if age_f < self.SLASH_F:
            k = max(0.0, age_f / self.SLASH_F)
            s, dx, dy = self.slashed(im, k, seed)
            if out_a < 1: s = self.alpha(s, out_a)
            canvas.alpha_composite(s, (x - dx, y - dy))
            return
        if out_a < 1: im = self.alpha(im, out_a)
        self.shadow(canvas, im, x, y)
        canvas.alpha_composite(im, (x, y))

    # ---------------------------------------------------------------- layout
    def layout(self, blk):
        rows, corner = blk['rows'], blk['corner']
        rim = [[self.word(w, self.SIZES[sz]) for (w, wt, sz) in row] for row in rows]
        gap = 26; lead = 8
        heights = [max(i.height for i in r) for r in rim]
        widths = [sum(i.width for i in r) + gap * (len(r) - 1) for r in rim]
        total_h = sum(heights) + lead * (len(rim) - 1); maxw = max(widths)
        if blk['pos']:                                # explicit anchor in picture fractions (0..1) inside the 9:16 window
            ax, ay = blk['pos']
            left = int(PX0 + self.MARGIN + ax * (PW - 2 * self.MARGIN - maxw))
            top = int(PY0 + self.MARGIN + ay * (PH - 2 * self.MARGIN - total_h))
            side = blk['align'] or ('r' if ax > 0.6 else 'l')
        else:
            side = corner[1]
            top = PY0 + self.MARGIN if corner[0] == 't' else (PY0 + PH - self.MARGIN - total_h if corner[0] == 'b'
                                                            else PY0 + (PH - total_h) // 2)
            left = PX0 + self.MARGIN + 26 if side == 'l' else PX0 + PW - self.MARGIN - 26 - maxw
        out = []; y = top
        for r, hgt, wd in zip(rim, heights, widths):
            x = left if side == 'l' else left + maxw - wd
            for i in r:
                out.append((i, x, y + hgt - i.height)); x += i.width + gap
            y += hgt + lead
        return out, left, top, maxw, total_h, side

    # ---------------------------------------------------------------- draw
    def draw_blocks(self, canvas, tt):
        S = self.S
        for bi, blk in enumerate(self.blocks):
            rows, end = blk['rows'], blk['end']
            start = S(rows[0][0][1]) - self.LEAD
            if not (start <= tt < S(end)): continue
            placed, left, top, maxw, th, side = self.layout(blk)
            words = [w for row in rows for w in row]
            out_a = 1.0 if end >= self.song_end else min(1.0, (S(end) - tt) / 0.25)
            # the blade rule: a thin red line beside the block, drawn out from the first word
            age0 = (tt - start) * self.fps
            ln = min(1.0, age0 / 5)
            d = ImageDraw.Draw(canvas)
            bx = left - 22 if side == 'l' else left + maxw + 16
            d.rectangle([bx, top + 6, bx + 5, top + 6 + int((th - 10) * ln)], fill=self.RED + (int(235 * out_a),))
            for wi, ((im, x, y), (w, wt, sz)) in enumerate(zip(placed, words)):
                if tt < S(wt) - self.LEAD: continue
                age_f = (tt - (S(wt) - self.LEAD)) * self.fps
                self.paste(canvas, im, x, y, age_f, bi * 131 + wi * 17, out_a)

    def draw_caption(self, canvas, tt):
        S = self.S
        for cap in self.caps:
            a, b, text = cap[0], cap[1], cap[2]
            who = cap[3] if len(cap) > 3 else None
            if not (S(a) <= tt < S(b)): continue
            words = text.split(' ')
            n = min(len(words), int((tt - S(a)) * self.wps) + 1)
            out_a = min(1.0, (S(b) - tt) / 0.12)
            line = self.word(' '.join(words[:n]), self.cap_size, self.cap_font, self.WHITE, 0.02)
            full = self.word(text, self.cap_size, self.cap_font, self.WHITE, 0.02)
            x = PX0 + self.MARGIN + 6
            y = PY0 + PH - self.MARGIN - full.height
            if who:
                tag = self.word(who.upper(), 32, self.tag_font, self.RED, 0.35)
                canvas.alpha_composite(self.alpha(tag, out_a), (x, y - tag.height - 6))
            self.shadow(canvas, self.alpha(line, out_a), x, y)
            canvas.alpha_composite(self.alpha(line, out_a), (x, y))

    def draw(self, canvas, tt):
        self.draw_blocks(canvas, tt)
        self.draw_caption(canvas, tt)
