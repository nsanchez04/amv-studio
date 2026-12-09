"""Destiny (AMV #10): simple lyrics, borrowed from the game's own UI. Small white tracked caps (Rajdhani
SemiBold, the closest free cousin of Destiny 1's clean sans), a soft shadow and a thin pale rule beside each block
like the game's notification panels. Words just fade/slide up in over a few frames; no slashes, glitches or
effects (the user asked for simple lyric styling). Layout, blocks and captions come from tybw.Style.

Interface as hud.py: Style(spec, fps, fonts_dir).draw(canvas, tt). Everything stays inside x 240..1680, y 103..977.
"""
from .tybw import Style as _Base


class Style(_Base):
    def __init__(self, spec, fps, fonts_dir):
        t = spec.setdefault('text', {})
        f = t.setdefault('fonts', {})
        f.setdefault('serif', 'Rajdhani-SemiBold.ttf')
        f.setdefault('caption', 'Rajdhani-SemiBold.ttf')
        f.setdefault('tag', 'Rajdhani-SemiBold.ttf')
        t.setdefault('colors', {}).setdefault('accent', '#E9E4D6')
        super().__init__(spec, fps, fonts_dir)
        self.IN_F = t.get('in_frames', 4)

    def paste(self, canvas, im, x, y, age_f, seed, out_a=1.0):
        k = min(1.0, max(0.0, (age_f + 1) / self.IN_F))
        a = out_a * k
        dy = int(round((1 - k) ** 2 * 14))
        if a < 1: im = self.alpha(im, a)
        self.shadow(canvas, im, x, y + dy)
        canvas.alpha_composite(im, (x, y + dy))
