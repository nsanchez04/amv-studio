"""Shared bits for text styles."""
import os

W, H = 1920, 1080
PX0, PY0, PW, PH = 240, 103, 1440, 874      # picture area that survives the zoomed 9:16 crop
FONT_DIRS = [os.environ.get('AMV_FONTS', ''), '/opt/amv/fonts', os.path.expanduser('~/amv/fonts')]


def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font_path(fonts_dir, name):
    for d in [fonts_dir, *FONT_DIRS]:
        if d and os.path.exists(os.path.join(d, name)): return os.path.join(d, name)
    raise FileNotFoundError(f"font {name} not found (looked in {fonts_dir}, {FONT_DIRS}); run scripts/setup_env.sh")
