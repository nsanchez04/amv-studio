"""Plan page for the user's approval (ONE page per AMV, before v1 is rendered), and shot stills.

python -m amv plan SPEC [--songmap DIR] [--align DIR] [--scan DIR ...] [--out FILE]
python -m amv stills SPEC          -> work/<amv>/plan/stills/shot_NN.jpg (the 9:16-visible area, text drawn on)

The page shows: the song section on the song map (drop, fills, grid), the shot list with a still per shot (rendered
through the real engine: window, grade, effects; with the spec's text at that moment), dialogue + lyric timings,
the text style, the ending idea and open questions (spec 'plan:' block: summary, text_style, ending, questions).
It is self-contained HTML (images inlined). Publish it with the Artifact tool and wait for the user's go.
"""
import os, sys, io, json, base64, html, argparse, subprocess
from PIL import Image
from . import engine as L, styles
from .build import Build


def stills(b, scale=480):
    d = os.path.join(b.wd, 'plan', 'stills'); os.makedirs(d, exist_ok=True)
    t = b.spec.get('text') or {}
    st = styles.get(t['style'])(b.spec, b.fps, t.get('fonts_dir', '')) if t.get('style') else None
    out = []
    for i, (a, e, s, sp, fx) in enumerate(b.shots):
        a, e = L.q(a), L.q(e); dur = e - a
        mid = dur * (0.5 if dur < 3 else 0.35)
        raw = os.path.join(d, f'shot_{i:02d}_raw.png')
        fxx = {k: v for k, v in fx.items() if not k.startswith('_') and k not in ('trans',)}
        L.render_frame(fx['src'], s + mid * sp, fxx, raw, t_in_shot=mid, dur=dur)
        im = Image.open(raw).convert('RGBA')
        if st:
            canvas = Image.new('RGBA', im.size, (0, 0, 0, 0)); st.draw(canvas, a + mid); im.alpha_composite(canvas)
        im = im.crop((240, 103, 1680, 977)).convert('RGB')          # what survives the zoomed 9:16
        im.thumbnail((scale, scale))
        f = os.path.join(d, f'shot_{i:02d}.jpg'); im.save(f, quality=82); os.remove(raw)
        out.append(dict(i=i, file=f, out_t=a, dur=dur, song_t=a + b.s0, src=s, speed=sp, fx=fx))
    return out


def b64(path, maxw=None):
    im = Image.open(path).convert('RGB')
    if maxw and im.width > maxw: im.thumbnail((maxw, maxw * 4))
    bio = io.BytesIO(); im.save(bio, 'JPEG', quality=80)
    return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()


CSS = """
:root{--bg:#f6f5f2;--fg:#1b1b1f;--muted:#5d5d66;--card:#fff;--line:#dedbd4;--accent:#b4281e;--chip:#efece6}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#121215;--fg:#ececef;--muted:#a0a0aa;--card:#1c1c21;--line:#2d2d34;--accent:#ff6a5c;--chip:#26262c}}
:root[data-theme="dark"]{--bg:#121215;--fg:#ececef;--muted:#a0a0aa;--card:#1c1c21;--line:#2d2d34;--accent:#ff6a5c;--chip:#26262c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 64px}h1{font-size:26px;margin:0 0 4px}h2{font-size:18px;margin:32px 0 10px}
.sub{color:var(--muted)}img{max-width:100%;height:auto;display:block;border-radius:6px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin:10px 0}
.shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.shot .meta{font-size:13px;color:var(--muted);margin-top:6px}.shot b{color:var(--fg)}
.chip{display:inline-block;background:var(--chip);border-radius:99px;padding:1px 8px;margin:2px 4px 0 0;font-size:12px}
.drop{color:var(--accent);font-weight:600}table{border-collapse:collapse;width:100%;font-size:14px}
td,th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.scroll{overflow-x:auto}ol li{margin:6px 0}
"""


def page(b, sts, songmap=None, align=None, scans=()):
    sp = b.spec; P = sp.get('plan') or {}
    esc = html.escape
    v = sp['vars']
    drop_t = v.get('HIT') or v.get('DROP')
    parts = [f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
             f"<title>AMV {sp.get('number', '')} plan</title><style>{CSS}</style></head><body><main>",
             f"<h1>{esc(sp['name'])}</h1><div class='sub'>Plan for approval · {b.total:.1f} s · {b.frames} frames @ {b.fps} fps · "
             f"song {b.s0:.2f} → {b.s1:.2f}</div>"]
    if P.get('summary'): parts.append(f"<div class='card'>{esc(P['summary'])}</div>")
    if P.get('story') or P.get('lineup'):
        parts.append("<h2>Story read ↔ song</h2><div class='card'>")
        if P.get('story'): parts.append(f"<p>{esc(P['story'])}</p>")
        if P.get('lineup'):
            parts.append("<div class='scroll'><table><tr><th>Clip time</th><th>Story beat</th><th>Song time</th><th>Song moment</th></tr>"
                         + ''.join(f"<tr><td>{esc(str(r[0]))}</td><td>{esc(str(r[1]))}</td><td>{esc(str(r[2]))}</td><td>{esc(str(r[3]))}</td></tr>"
                                   for r in P['lineup']) + "</table></div>")
        if P.get('song_choice'): parts.append(f"<p><b>Song choice:</b> {esc(P['song_choice'])}</p>")
        parts.append("</div>")
    if songmap:
        z = os.path.join(songmap, 'songmap_zoom.png'); f = z if os.path.exists(z) else os.path.join(songmap, 'songmap.png')
        parts.append("<h2>Song section</h2><div class='card'>")
        if os.path.exists(f): parts.append(f"<img alt='song map' src='{b64(f, 1600)}'>")
        j = os.path.join(songmap, 'songmap.json')
        if os.path.exists(j):
            m = json.load(open(j))
            rows = [f"<tr><td>{s['start']:.2f}–{s['end']:.2f}</td><td>{esc(s['label'])}</td></tr>" for s in m['sections']
                    if s['end'] >= b.s0 - 5 and s['start'] <= b.s1 + 2]
            dr = [f"{d['time']:.2f}" + (f" (fill hits before: {', '.join(map(str, d['fill_hits_before']))})" if d.get('fill_hits_before') else '')
                  for d in m['drops'] if b.s0 - 5 <= d['time'] <= b.s1]
            gr = [f"{g['period']:.5f} s ({g['bpm']} bpm) anchored {g['anchor']:.2f}" for g in m['grids'] if g['end'] >= b.s0 and g['start'] <= b.s1]
            parts.append(f"<div class='scroll'><table><tr><th>Song time</th><th>Section</th></tr>{''.join(rows)}</table></div>"
                         f"<p><span class='drop'>Landings (drop candidates):</span> {esc('; '.join(dr)) or 'none'}<br>"
                         f"8th grid: {esc('; '.join(gr)) or 'n/a'}</p>")
        parts.append("</div>")
    parts.append("<h2>Shot list</h2><div class='shots'>")
    caps = sp.get('captions') or []; pieces = (sp.get('dialogue') or {}).get('pieces') or []
    for s in sts:
        fx = s['fx']; a, e = s['song_t'], s['song_t'] + s['dur']
        chips = [c for c in (fx.get('grade'), f"{s['speed']}×" if s['speed'] != 1 else None,
                             'flash' if fx.get('flash') else None, f"{fx['trans'][0]} {fx['trans'][1]}s in" if fx.get('trans') else None,
                             'rgb' if fx.get('rgb') else None, 'punch' if fx.get('punch') else None) if c]
        lines = [p['text'] for p in pieces if a - 0.05 <= p['at'] < e]
        words = [w for blk in sp.get('lyrics') or [] for row in blk['rows'] for w, t, _ in row if a <= t < e]
        mark = " <span class='drop'>DROP</span>" if drop_t and abs(a - drop_t) < 0.02 else ''
        parts.append(f"<div class='card shot'><img alt='shot {s['i']}' src='{b64(s['file'])}'><div class='meta'>"
                     f"<b>#{s['i']:02d}</b> {a:.2f}–{e:.2f} ({s['dur']:.2f} s){mark} · {esc(fx.get('_srcname', 'main'))} @ {s['src']:.2f}<br>"
                     f"{esc(fx.get('_note', ''))}<br>{''.join(f'<span class=chip>{esc(c)}</span>' for c in chips)}"
                     + (f"<br>🗨 {esc(' / '.join(lines))}" if lines else '') + (f"<br>♪ {esc(' '.join(words))}" if words else '')
                     + "</div></div>")
    parts.append("</div>")
    if P.get('text_style') or sp.get('text'):
        t = sp.get('text') or {}
        parts.append(f"<h2>Text style</h2><div class='card'>{esc(P.get('text_style', ''))}<br>"
                     f"<span class='sub'>style module: {esc(str(t.get('style')))} · fonts: {esc(', '.join((t.get('fonts') or {}).values()))}</span></div>")
    if P.get('ending'): parts.append(f"<h2>Ending</h2><div class='card'>{esc(P['ending'])}</div>")
    if P.get('questions'):
        parts.append("<h2>Questions for you</h2><div class='card'><ol>" + ''.join(f"<li>{esc(q)}</li>" for q in P['questions']) + "</ol></div>")
    for sc in scans:
        f = os.path.join(sc, 'scenes.jpg')
        if os.path.exists(f): parts.append(f"<h2>Source scenes: {esc(os.path.basename(sc.rstrip('/')))}</h2><div class='card'><img alt='scenes' src='{b64(f, 1400)}'></div>")
    parts.append("<p class='sub'>Reply in the chat with changes, or “go” to render v1.</p></main></body></html>")
    return '\n'.join(parts)


def main(argv):
    p = argparse.ArgumentParser(prog='amv plan')
    p.add_argument('cmd'); p.add_argument('spec')
    p.add_argument('--songmap'); p.add_argument('--align'); p.add_argument('--scan', nargs='*', default=[]); p.add_argument('--out')
    a = p.parse_args(argv)
    b = Build(a.spec, 'plan')
    sts = stills(b)
    if a.cmd == 'stills':
        print('\n'.join(s['file'] for s in sts)); return
    out = a.out or os.path.join(b.wd, 'plan', 'plan.html')
    open(out, 'w').write(page(b, sts, a.songmap, a.align, a.scan))
    print('plan page ->', out, f'({os.path.getsize(out) / 1e6:.1f} MB)')


if __name__ == '__main__':
    main(sys.argv[1:])
