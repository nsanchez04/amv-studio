"""Generic AMV build driven by an edit spec (specs/*.yaml).

python -m amv build SPEC [video] [text] [audio] [mux]   (default: all four)
  video : every shot rendered from its source (engine.render_video) -> work/<ver>/base_video.mp4 (no text)
  text  : the text style composited per frame (PIL)                 -> video_text.mp4
  audio : song + dialogue pieces + shot sfx, carved/dipped, master  -> mix.wav (-14 LUFS, -1 dBTP)
  mux   : 16:9 master + the zoomed 9:16 (the one we post)           -> out/<slug>_<ver>_9x16_zoomed.mp4
Version folder: env VER (default v1).
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
from PIL import Image
from . import engine as L, spec as SP, styles

SR = 48000


class Build:
    def __init__(self, spec_path, ver=None):
        self.spec = SP.load(spec_path)
        sp = self.spec
        L.set_fps(sp['fps'])
        self.fps = L.FPS
        for k, v in sp['grades'].items(): L.GRADES[k] = v
        self.ver = ver or os.environ.get('VER', 'v1')
        self.wd = sp['workdir']
        self.out = os.path.join(self.wd, self.ver)
        self.fin = os.path.join(self.wd, 'out')
        os.makedirs(self.out, exist_ok=True); os.makedirs(self.fin, exist_ok=True)
        self.s0, self.s1 = sp['song']['start'], sp['song']['end']
        self.total = L.q(self.s1 - self.s0)
        self.shots = SP.shots(sp)
        self.song = SP.path(sp, sp['song']['file'])
        self.slug = os.path.splitext(os.path.basename(sp['_path']))[0]
        for a, b, s, spd, fx in self.shots: assert b > a, ('empty shot', a, b, s)

    def S(self, t): return t - self.s0

    @property
    def frames(self): return int(round(self.total * self.fps))

    # ------------------------------------------------------------------ video
    def video(self, only=None):
        main = self.shots[0][4]['src']
        L.render_video(main, [(a, b, s, sp, {k: v for k, v in fx.items() if not k.startswith('_')})
                              for a, b, s, sp, fx in self.shots], self.out, only=only)

    # ------------------------------------------------------------------ text
    def text(self):
        t = self.spec.get('text') or {}
        base, dst = f"{self.out}/base_video.mp4", f"{self.out}/video_text.mp4"
        if not t.get('style'):
            L.ff('-i', base, '-c', 'copy', dst); return
        st = styles.get(t['style'])(self.spec, self.fps, t.get('fonts_dir', ''))
        W, H = 1920, 1080
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(self.fps),
                                '-i', '-', *L.ENC, dst], stdin=subprocess.PIPE)
        n, outside = 0, []
        while True:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            tt = n / self.fps
            frame = np.frombuffer(b, np.uint8).reshape(H, W, 3)
            canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            st.draw(canvas, tt)
            a = np.array(canvas)
            if a[..., 3].any():
                al = a[..., 3:4].astype(np.float32) / 255
                frame = (frame * (1 - al) + a[..., :3] * al).astype(np.uint8)
                # QA: text must stay inside the zoomed 9:16 window (x 240..1680) and the picture (y 103..977)
                m = a[..., 3] > 40
                if m[:, :240].any() or m[:, 1680:].any() or m[:103].any() or m[977:].any(): outside.append(n)
            enc.stdin.write(np.ascontiguousarray(frame).tobytes()); n += 1
        enc.stdin.close(); enc.wait(); dec.wait()
        json.dump({'frames': n, 'text_outside_916_window': outside}, open(f"{self.out}/text_report.json", 'w'))
        print('text frames', n, '| frames with text outside the 9:16 window:', len(outside))

    # ------------------------------------------------------------------ audio
    def load(self, path, ss, dur, tempo=1.0):
        tmp = f"{self.out}/tmp_load.wav"
        af = f"atempo={tempo}" if tempo != 1 else "anull"
        L.ff('-ss', f"{max(0, ss):.4f}", '-t', f"{dur * tempo + 0.05:.4f}", '-i', path, '-vn', '-af', af, '-ar', str(SR), '-ac', '2',
             '-c:a', 'pcm_f32le', tmp)
        y, _ = sf.read(tmp, dtype='float32'); n = int(round(dur * SR))
        if y.ndim == 1: y = np.stack([y, y], 1)
        return np.vstack([y, np.zeros((max(0, n - len(y)), 2), np.float32)])[:n]

    @staticmethod
    def rms_db(x):
        x = x[np.abs(x).max(1) > 1e-4] if len(x) else x
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) if len(x) else -120

    @staticmethod
    def ramp(n, k):
        e = np.ones(n, np.float32); k = min(k, n // 2)
        if k > 0: e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k)
        return e[:, None]

    def music_db(self, t):
        """song level envelope from audio.music_db: [[time, dB, shape], ...] (song times)"""
        pts = (self.spec.get('audio') or {}).get('music_db') or [[self.s0, 0.0]]
        pts = [(self.S(p[0]), p[1], p[2] if len(p) > 2 else 'lin') for p in pts]
        db = np.full_like(t, pts[0][1], dtype=np.float64)
        for (t0, d0, _), (t1, d1, shape) in zip(pts, pts[1:]):
            p = np.clip((t - t0) / max(1e-6, t1 - t0), 0, 1)
            if shape == 'pow2': p = p ** 2
            elif shape == 'sqrt': p = np.sqrt(p)
            db = np.where(t >= t0, d0 + (d1 - d0) * p, db)
        return np.where(t >= pts[-1][0], pts[-1][1], db)

    def audio(self):
        sp, A = self.spec, self.spec.get('audio') or {}
        n = int(round(self.total * SR)); t = np.arange(n) / SR
        song = self.load(self.song, self.s0, self.total)
        carve = A.get('carve', 'equalizer=f=2300:t=q:w=0.9:g=-7,equalizer=f=1100:t=q:w=1.0:g=-3')
        L.ff('-ss', f"{self.s0:.4f}", '-t', f"{self.total + 0.05:.4f}", '-i', self.song, '-af', carve,
             '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', f"{self.out}/song_carved.wav")
        carved, _ = sf.read(f"{self.out}/song_carved.wav", dtype='float32')
        carved = np.vstack([carved, np.zeros((max(0, n - len(carved)), 2), np.float32)])[:n]
        D = sp.get('dialogue') or {}
        pieces = D.get('pieces') or []
        dsrc = SP.path(sp, D['file']) if pieces else None
        dlg = np.zeros_like(song); speech = np.zeros(n, np.float32)
        for p in pieces:
            tempo = p.get('tempo', 1.0); tail = A.get('dialogue_tail', 0.0)
            dur = (p['to'] - p['from']) / tempo + tail          # the tail lets the line ring out (the stem fades it)
            x = self.load(dsrc, p['from'], dur, tempo) * self.ramp(int(round(dur * SR)), int(0.05 * SR) if not tail else int(0.01 * SR))
            x *= 10 ** ((A.get('dialogue_rms_db', -20) - self.rms_db(x)) / 20)
            i0 = int(round(self.S(p['at']) * SR)); m = min(len(x), n - i0)
            dlg[i0:i0 + m] += x[:m]; speech[i0:i0 + m] = 1
        k = int(A.get('dip_smooth', 0.08) * SR); sm = np.convolve(speech, np.ones(k) / k, mode='same')[:, None]
        g = (10 ** ((self.music_db(t) - A.get('dip_db', 2.5) * sm[:, 0]) / 20)).astype(np.float32)[:, None]
        mus = (song * (1 - sm) + carved * sm) * g
        ref = A.get('sfx_ref') or [self.s0, self.s1]
        mc = self.rms_db(mus[int(self.S(ref[0]) * SR):int(self.S(ref[1]) * SR)])
        if pieces:
            sf.write(f"{self.out}/dlg_raw.wav", dlg, SR, subtype='FLOAT')
            L.ff('-i', f"{self.out}/dlg_raw.wav", '-af', A.get('dialogue_fx', 'acompressor=threshold=0.08:ratio=3:attack=5:release=120:makeup=1,'
                                                              'equalizer=f=3000:t=q:w=1:g=2'), '-c:a', 'pcm_f32le', f"{self.out}/dlg.wav")
            dlg, _ = sf.read(f"{self.out}/dlg.wav", dtype='float32')
            dlg = np.vstack([dlg, np.zeros((max(0, n - len(dlg)), 2), np.float32)])[:n]
            rules = A.get('dialogue_over_music') or [[None, 0.0]]
            for p in pieces:
                i0 = int(round(self.S(p['at']) * SR)); i1 = min(n, i0 + int(round((p['to'] - p['from']) / p.get('tempo', 1.0) * SR)))
                target = p.get('over_music_db')
                if target is None:
                    target = next(db for until, db in rules if until is None or p['at'] < until)
                want = self.rms_db(mus[i0:i1]) + target
                if self.rms_db(mus[i0:i1]) < -40:          # (almost) no music under the line: keep its normal level
                    want = max(want, A.get('dialogue_rms_db', -20))
                i2 = min(n, i1 + int(round(A.get('dialogue_tail', 0.0) * SR)))
                dlg[i0:i2] *= 10 ** ((want - self.rms_db(dlg[i0:i1])) / 20)
        sf.write(f"{self.out}/dlg_final.wav", dlg, SR, subtype="FLOAT")
        # shot sfx: fx aud = {stem: path relative to workdir, db: level vs music ref (default -11)}
        sfx = np.zeros_like(song)
        for a, b, s, spd, fx in self.shots:
            au = fx.get('aud')
            if not au: continue
            au = au if isinstance(au, dict) else {'stem': (A.get('sfx_stem') or 'sep/htdemucs/clip_audio/drums.wav')}
            a, b = L.q(a), L.q(b); i0 = int(round(a * SR))
            x = self.load(SP.path(sp, au['stem']), s, b - a) * self.ramp(int(round((b - a) * SR)), int(0.01 * SR))
            x *= 10 ** (au.get('gain_db', 0) / 20)
            sfx[i0:i0 + len(x)] += x[:n - i0]
        if np.abs(sfx).max() > 0: sfx *= 10 ** ((mc + A.get('sfx_db', -11) - self.rms_db(sfx)) / 20)
        fi = np.clip(t / A.get('fadein', 0.12), 0, 1) if A.get('fadein', 0.12) > 0 else np.ones_like(t)
        fo = A.get('fade_out') or [self.s1, self.s1]
        fst = self.S(fo[0]); fend = self.S(fo[1])
        end_f = np.clip(1 - (t - fst) / max(1e-6, fend - fst), 0, 1) ** A.get('fade_power', 1.4)
        mix = (mus + dlg + sfx) * (fi * end_f)[:, None]
        sf.write(f"{self.out}/music_bed.wav", (mus + sfx) * (fi * end_f)[:, None], SR, subtype='FLOAT')   # for the QA dropout check
        self.master(mix, 'mix', A.get('lufs', -14), A.get('true_peak', -1))

    def master(self, mix, name, I=-14, TP=-1):
        raw = f"{self.out}/{name}_raw.wav"; sf.write(raw, mix, SR, subtype='FLOAT')
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
        L.ff('-i', raw, '-af', f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
             f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000,"
             f"alimiter=limit={10 ** ((TP - 0.8) / 20):.4f}:attack=2:release=60:level=false",   # loudnorm alone can overshoot TP
             '-c:a', 'pcm_s24le', f"{self.out}/{name}.wav")
        print(name, 'input', j['input_i'], 'LUFS ->', I)

    # ------------------------------------------------------------------ mux
    @property
    def wide(self): return f"{self.out}/{self.slug}_{self.ver}_16x9.mp4"

    @property
    def final(self): return f"{self.fin}/{self.slug}_{self.ver}_9x16_zoomed.mp4"

    def mux(self):
        L.ff('-i', f"{self.out}/video_text.mp4", '-i', f"{self.out}/mix.wav", '-map', '0:v', '-map', '1:a',
             '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
             '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-shortest', self.wide)
        L.vertical_zoomed(self.wide, self.final, bg_src=f"{self.out}/base_video.mp4")
        print('final ->', self.final)

    def run(self, steps):
        if 'video' in steps: self.video()
        if 'text' in steps: self.text()
        if 'audio' in steps: self.audio()
        if 'mux' in steps: self.mux()


def main(argv):
    spec, steps = argv[0], argv[1:] or ['video', 'text', 'audio', 'mux']
    Build(spec).run(steps)


if __name__ == '__main__':
    main(sys.argv[1:])
