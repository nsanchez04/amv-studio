"""Dark Souls typography (AMV #6): Cinzel caps (the Souls serif), three looks borrowed from the game's own UI.

- banner: the "YOU DIED" / "BONFIRE LIT" message. A dark smoke band across the picture, the words in wide-tracked
  caps, slowly growing while they hold (text only, the picture never moves), fading in/out. Colour per block
  (gold = BONFIRE LIT, red = YOU DIED, bone white).
- boss: the boss name over a health bar, low in the frame (left or right): small caps, then the thin red bar
  fills in from the left.
- line: a plain line of caps with a soft shadow, placed by `corner` (tl tr ml mr bl br, or c), for quieter words.

Lyric blocks in the spec: {kind, corner, end, color, size, rows: [[[WORD, sung onset, size?], ...], ...]}. Every
word fades in from its own onset (minus lead_frames), so words land on the syllables. Same interface as hud.py:
Style(spec, fps, fonts_dir).draw(canvas_rgba_1920x1080, t_out). Everything stays inside x 240..1680, y 103..977.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .common import hexrgb, PX0, PY0, PW, PH, font_path


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


class Style:
    def __init__(self, spec, fps, fonts_dir):
        t = spec.get('text') or {}
        self.fps = fps
        self.s0 = spec['song']['start']
        self.song_end = spec['song']['end']
        self.font = font_path(fonts_dir, t.get('fonts', {}).get('serif', 'Cinzel-Variable.ttf'))
        self.wght = t.get('weight', 520)
        c = t.get('colors', {})
        self.COL = {k: hexrgb(v) for k, v in {'gold': '#E8C878', 'red': '#B3201C', 'bone': '#E9E4D8',
                                              'ash': '#BDB6A8', **c}.items()}
        self.SIZES = t.get('sizes', {'XL': 150, 'L': 110, 'M': 78, 'S': 56})
        self.track = t.get('tracking', 0.10)          # letter spacing, fraction of the size
        self.MARGIN = t.get('margin', 70)
        self.LEAD = t.get('lead_frames', 2) / fps
        self.fade_in = t.get('fade_in', 0.30)
        self.fade_out = t.get('fade_out', 0.35)
        self.grow = t.get('grow', 0.05)                # banner growth over its life (text only)
        self.blocks = spec.get('lyrics', [])
        self._fc = {}; self._gc = {}

    def S(self, t): return t - self.s0

    def f(self, size):
        if size not in self._fc:
            fo = ImageFont.truetype(self.font, size)
            try: fo.set_variation_by_axes([self.wght])
            except Exception: pass
            self._fc[size] = fo
        return self._fc[size]

    def word_img(self, w, size, col):
        """The word as an RGBA image, tracked caps, rendered at 2x then downsampled (clean edges at any scale)."""
        k = (w, size, col)
        if k in self._gc: return self._gc[k]
        big = self.f(size * 2); tr = int(size * 2 * self.track)
        widths = [big.getbbox(ch)[2] - big.getbbox(ch)[0] if ch.strip() else size for ch in w]
        asc, desc = big.getmetrics()
        im = Image.new('RGBA', (sum(widths) + tr * (len(w) - 1) + 40, asc + desc + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im); x = 20
        for ch, wd in zip(w, widths):
            if ch.strip():
                d.text((x - big.getbbox(ch)[0], 20), ch, font=big, fill=col + (255,))
            x += wd + tr
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        bb = im.getbbox() or (0, 0, 1, 1)
        im = im.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
        self._gc[k] = im
        return im

    @staticmethod
    def alpha(im, a):
        r = im.copy(); r.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return r

    def glow(self, im, col, blur, a):
        g = Image.new('RGBA', im.size, col + (0,)); g.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
        pad = blur * 3
        out = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        out.alpha_composite(g, (pad, pad))
        return out.filter(ImageFilter.GaussianBlur(blur)), pad

    # ------------------------------------------------------------------ layout
    def rows_imgs(self, b, scale=1.0):
        col = self.COL.get(b.get('color', 'bone'), self.COL['bone'])
        base = b.get('size', 'M')
        out = []
        for row in b['rows']:
            r = []
            for w in row:
                key = w[2] if len(w) > 2 else base
                sz = key if isinstance(key, int) else self.SIZES[key]
                im = self.word_img(str(w[0]), sz, col)
                if scale != 1.0:
                    im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
                r.append((im, w))
            out.append(r)
        return out

    def place(self, rows, corner, center_y=None):
        gap = int(max(im.height for r in rows for im, _ in r) * 0.38); lead = 8
        heights = [max(im.height for im, _ in r) for r in rows]
        total_h = sum(heights) + lead * (len(rows) - 1)
        m = self.MARGIN
        if center_y is not None: top = int(center_y - total_h / 2)
        elif corner[0] == 't': top = PY0 + m
        elif corner[0] == 'b': top = PY0 + PH - m - total_h
        else: top = PY0 + (PH - total_h) // 2
        placed = []; y = top
        for r, hgt in zip(rows, heights):
            width = sum(im.width for im, _ in r) + gap * (len(r) - 1)
            h = corner[-1]
            if h == 'l': x = PX0 + m
            elif h == 'r': x = PX0 + PW - m - width
            else: x = PX0 + (PW - width) // 2
            for im, w in r:
                placed.append((im, x, y + (hgt - im.height) // 2, w)); x += im.width + gap
            y += hgt + lead
        return placed, top, total_h

    # ------------------------------------------------------------------ draw
    def block_alpha(self, b, tt):
        start = self.S(b['rows'][0][0][1]) - self.LEAD
        end = self.S(b['end'])
        if not (start <= tt < end): return None, start, end
        a_out = 1.0 if b['end'] >= self.song_end else ease((end - tt) / self.fade_out)
        return a_out, start, end

    def word_a(self, w, tt):
        return ease((tt - (self.S(w[1]) - self.LEAD)) / self.fade_in)

    def draw_banner(self, canvas, b, tt):
        a_out, start, end = self.block_alpha(b, tt)
        if a_out is None: return
        life = max(0.5, end - start)
        sc = 1.0 + self.grow * ease((tt - start) / life)
        rows = self.rows_imgs(b, sc)
        cy = PY0 + PH * b.get('y', 0.5)
        placed, top, th = self.place(rows, 'cc', cy)
        # smoke band: black, soft top/bottom edges, fades at the sides
        band_a = ease((tt - start) / 0.45) * a_out * b.get('band', 0.62)
        bh = th + 120
        yy = np.arange(bh)[:, None]; xx = np.arange(PW)[None, :]
        vy = np.clip(np.minimum(yy, bh - 1 - yy) / 55.0, 0, 1)
        vx = np.clip(np.minimum(xx, PW - 1 - xx) / 260.0, 0, 1)
        A = (vy * vx * 255 * band_a).astype(np.uint8)
        band = Image.new('RGBA', (PW, bh), (0, 0, 0, 0)); band.putalpha(Image.fromarray(A))
        canvas.alpha_composite(band, (PX0, int(top - 60)))
        col = self.COL.get(b.get('color', 'bone'), self.COL['bone'])
        for im, x, y, w in placed:
            a = self.word_a(w, tt) * a_out
            if a <= 0: continue
            g, pad = self.glow(im, col, 14, 0.55 * a)
            canvas.alpha_composite(g, (x - pad, y - pad))
            canvas.alpha_composite(self.alpha(im, a), (x, y))

    def draw_boss(self, canvas, b, tt):
        a_out, start, end = self.block_alpha(b, tt)
        if a_out is None: return
        corner = b.get('corner', 'bl')
        rows = self.rows_imgs(b)
        bar_w = int(PW * b.get('bar', 0.62)); bar_h = 11
        placed, top, th = self.place(rows, corner)
        dy = -(bar_h + 26)                              # name sits above the bar
        x0 = PX0 + self.MARGIN if corner[-1] == 'l' else PX0 + PW - self.MARGIN - bar_w
        by = top + th + 18 + dy
        for im, x, y, w in placed:
            a = self.word_a(w, tt) * a_out
            if a <= 0: continue
            sh = self.alpha(im, 0.0); sh.putalpha(im.getchannel('A').point(lambda v: int(v * 0.8 * a)))
            canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), (x + 2, y + 3 + dy))
            canvas.alpha_composite(self.alpha(im, a), (x, y + dy))
        fill = ease((tt - start - 0.15) / b.get('fill_s', 0.9))
        d = ImageDraw.Draw(canvas)
        frame_a = int(200 * a_out * ease((tt - start) / 0.25))
        d.rectangle([x0 - 2, by - 2, x0 + bar_w + 2, by + bar_h + 2], fill=(10, 8, 8, frame_a))
        d.rectangle([x0 - 2, by - 2, x0 + bar_w + 2, by + bar_h + 2], outline=(120, 104, 80, frame_a))
        if fill > 0:
            red = self.COL['red']
            d.rectangle([x0, by, x0 + int(bar_w * fill), by + bar_h], fill=red + (int(235 * a_out),))
            d.rectangle([x0, by, x0 + int(bar_w * fill), by + 3], fill=(225, 80, 60, int(160 * a_out)))

    def draw_line(self, canvas, b, tt):
        a_out, start, end = self.block_alpha(b, tt)
        if a_out is None: return
        rows = self.rows_imgs(b)
        corner = b.get('corner', 'bl')
        placed, top, th = self.place(rows, corner if len(corner) == 2 else 'mc')
        for im, x, y, w in placed:
            a = self.word_a(w, tt) * a_out
            if a <= 0: continue
            sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').point(lambda v: int(v * 0.85 * a)))
            canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (x + 2, y + 4))
            canvas.alpha_composite(self.alpha(im, a), (x, y))

    def draw(self, canvas, tt):
        for b in self.blocks:
            k = b.get('kind', 'line')
            if k == 'banner': self.draw_banner(canvas, b, tt)
            elif k == 'boss': self.draw_boss(canvas, b, tt)
            else: self.draw_line(canvas, b, tt)
