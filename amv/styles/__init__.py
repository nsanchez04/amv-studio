"""Text styles. Each module defines Style(spec, fps, fonts_dir).draw(canvas_rgba, t_out).
Existing: hud (Cyberpunk HUD, #5). The #2-#4 looks live in legacy/ (Unbounded difference blend, gritty Anton +
kanji, Evangelion title cards); port one into a module here when an AMV reuses it. New show -> new module."""
import importlib


def get(name):
    return importlib.import_module(f'amv.styles.{name}').Style
