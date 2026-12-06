"""Your Name ("kimi no na wa") typography (AMV #7): the film's own title language - thin, lowercase serif in warm
white with a soft twilight glow (Instrument Serif), words that breathe in (fade + rise + blur-to-sharp), and a thin
red braided-cord line (Mitsuha's kumihimo) that draws itself under a block. Dialogue captions: italic serif,
centred low, revealed word by word.

Lyric blocks (spec `lyrics`): `corner` (tl tr ml mr bl br) or `at: [x, y]` (top-left / top-right / top-centre of the
block in master pixels, by `align` l|r|c), `end`, `rows` of [word, sung onset, size], optional `cord: true`,
`italic: true`. Everything stays inside the zoomed 9:16 window (x 240..1680, picture y 103..977).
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
        self.reg = font_path(fonts_dir, f.get('regular', 'InstrumentSerif-Regular.ttf'))
        self.ital = font_path(fonts_dir, f.get('italic', 'InstrumentSerif-Italic.ttf'))
        c = t.get('colors', {})
        self.INK = hexrgb(c.get('main', '#FFF8EE'))
        self.GLOW = hexrgb(c.get('glow', '#FFB08A'))
        self.SHADE = hexrgb(c.get('shade', '#16203A'))
        self.CORD = hexrgb(c.get('cord', '#D7263D'))
        self.SIZES = t.get('sizes', {'XL': 190, 'L': 150, 'M': 112, 'S': 84})
        self.MARGIN = t.get('margin', 70)
        self.LEAD = t.get('lead_frames', 2) / fps
        self.IN_F = t.get('in_frames', 6)          # breathe-in length (frames)
        self.OUT_F = t.get('out_frames', 6)
        cap = t.get('caption', {})
        self.cap_size, self.cps = cap.get('size', 56), cap.get('cps', 16)
        self.cap_y = cap.get('y', PY0 + PH - 70)    # baseline-ish bottom of the caption
        self.blocks = spec.get('lyrics') or []
        self.caps = [tuple(x) for x in spec.get('captions', [])]
        self._wc = {}

    def S(self, t): return t - self.s0

    # ------------------------------------------------------------------ glyphs
    def word(self, text, size, italic=False, sh=0.68):
        k = (text, size, italic, sh)
        if k in self._wc: return self._wc[k]
        font = ImageFont.truetype(self.ital if italic else self.reg, size)
        x0, y0, x1, y1 = font.getbbox(text)
        pad = max(16, size // 4)
        a = Image.new('L', (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), 0)
        ImageDraw.Draw(a).text((pad - x0, pad - y0), text, font=font, fill=255)
        ink = Image.new('RGBA', a.size, self.INK + (0,)); ink.putalpha(a)
        glow = Image.new('RGBA', a.size, self.GLOW + (0,))
        glow.putalpha(a.filter(ImageFilter.GaussianBlur(max(4, size // 10))).point(lambda v: int(min(255, v * 1.6) * 0.55)))
        shade = Image.new('RGBA', a.size, self.SHADE + (0,))
        shade.putalpha(a.filter(ImageFilter.GaussianBlur(max(5, size // 9))).point(lambda v: int(min(255, v * 1.8) * sh)))
        tight = Image.new('RGBA', a.size, self.SHADE + (0,))
        tight.putalpha(a.filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v * sh * 0.6)))
        full = Image.new('RGBA', a.size, (0, 0, 0, 0))
        full.alpha_composite(shade, (0, 3)); full.alpha_composite(tight, (1, 2)); full.alpha_composite(glow); full.alpha_composite(ink)
        soft = full.filter(ImageFilter.GaussianBlur(max(3, size // 18)))
        self._wc[k] = (full, soft, pad, y1 - y0, y0)
        return self._wc[k]

    @staticmethod
    def alpha(im, a):
        if a >= 0.999: return im
        r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * max(0.0, a)))); return r

    def put(self, canvas, g, x, y, age_f, a_out=1.0):
        """Breathe in: fade + 10 px rise + blur-to-sharp over IN_F frames."""
        full, soft, pad = g[0], g[1], g[2]
        k = min(1.0, max(0.0, age_f / self.IN_F))
        e = 1 - (1 - k) ** 2
        dy = int(round(10 * (1 - e)))
        im = Image.blend(soft, full, e) if e < 1 else full
        canvas.alpha_composite(self.alpha(im, e * a_out), (int(x - pad), int(y - pad + dy)))

    # ------------------------------------------------------------------ layout
    def layout(self, blk):
        italic = bool(blk.get('italic'))
        rows = [[(w, t, self.word(w, self.SIZES[sz], italic)) for (w, t, sz) in row] for row in blk['rows']]
        lead = int(blk.get('leading', -6))
        heights = [max(g[3] + g[4] for _, _, g in r) for r in rows]
        total_h = sum(heights) + lead * (len(rows) - 1)
        widths = []
        for r in rows:
            sp = [int(self.SIZES['S'] * 0.28)] * (len(r) - 1)
            widths.append(sum(g[0].width - 2 * g[2] for _, _, g in r) + sum(sp))
        align = blk.get('align')
        if blk.get('at'):
            ax, ay = blk['at']; align = align or 'l'; top = ay
        else:
            corner = blk.get('corner', 'tl'); align = align or ('l' if corner[1] == 'l' else 'r')
            ax = PX0 + self.MARGIN if corner[1] == 'l' else PX0 + PW - self.MARGIN
            top = (PY0 + self.MARGIN if corner[0] == 't' else PY0 + PH - self.MARGIN - total_h if corner[0] == 'b'
                   else PY0 + (PH - total_h) // 2)
        placed = []; y = top
        for r, hgt, wd in zip(rows, heights, widths):
            x = ax if align == 'l' else ax - wd if align == 'r' else ax - wd // 2
            for w, t, g in r:
                placed.append((w, t, g, x, y + g[4]))
                x += g[0].width - 2 * g[2] + int(self.SIZES['S'] * 0.28)
            y += hgt + lead
        lastrow = (min(p[3] for p in placed[-len(rows[-1]):]), y - lead, widths[-1])
        return placed, lastrow

    # ------------------------------------------------------------------ draw
    def draw_blocks(self, canvas, tt):
        S = self.S
        for blk in self.blocks:
            words = [w for row in blk['rows'] for w in row]
            start = S(words[0][1]) - self.LEAD
            end = S(blk['end'])
            if not (start <= tt < end): continue
            last = blk['end'] >= self.song_end
            a_out = 1.0 if last else min(1.0, (end - tt) * self.fps / self.OUT_F)
            placed, (lx, ly, lw) = self.layout(blk)
            if blk.get('cord'):
                k = min(1.0, max(0.0, (tt - start) / 0.45)); k = 1 - (1 - k) ** 3
                if k > 0:
                    d = ImageDraw.Draw(canvas)
                    yy = ly + 14
                    x0 = lx - 6; x1 = x0 + int((lw + 12) * k)
                    col = self.CORD + (int(235 * a_out),)
                    d.line([(x0, yy), (x1, yy)], fill=col, width=4)
                    d.line([(x0, yy + 5), (x1, yy + 5)], fill=self.CORD + (int(120 * a_out),), width=2)
            for w, t, g, x, y in placed:
                if tt < S(t) - self.LEAD: continue
                self.put(canvas, g, x, y, (tt - (S(t) - self.LEAD)) * self.fps, a_out)

    def draw_caption(self, canvas, tt):
        S = self.S
        for a, b, text in self.caps:
            if not (S(a) <= tt < S(b)): continue
            words = text.split(' ')
            gs = [self.word(w, self.cap_size, True, 0.9) for w in words]
            gap = int(self.cap_size * 0.26)
            wd = sum(g[0].width - 2 * g[2] for g in gs) + gap * (len(gs) - 1)
            x = 960 - wd // 2
            hgt = max(g[3] + g[4] for g in gs)
            a_out = min(1.0, (S(b) - tt) * self.fps / 5)
            n_chars = 0
            for w, g in zip(words, gs):
                t_w = S(a) + n_chars / self.cps
                n_chars += len(w) + 1
                if tt >= t_w:
                    self.put(canvas, g, x, self.cap_y - hgt + g[4], (tt - t_w) * self.fps * 1.5, a_out)
                x += g[0].width - 2 * g[2] + gap

    def draw(self, canvas, tt):
        self.draw_blocks(canvas, tt)
        self.draw_caption(canvas, tt)
