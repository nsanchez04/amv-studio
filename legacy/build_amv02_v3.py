# AMV #2 v3 (English) — experimental pass on top of v2 (v2 stays the fallback):
#  1. lyric words go BEHIND the characters on the two-shot and the "Ichigo alone" shot
#     (anime-seg ISNet masks, tools/segment.py); the flashback keeps the difference look for readability
#  2. the slowed shots at the end are motion-interpolated (minterpolate) instead of frame-repeated
#  3. a ~34 s short cut with a 0.5 s slap hook at the front, alongside the full 45 s cut
#  4. key lyric words pop (scale) and FOUND gets a small decaying shake
#  5. the dub background after the slap keeps only effects/foley (+ early forest ambience), no anime score;
#     final masters loudness-normalised to -14 LUFS / -1 dBTP
import sys, os, subprocess, json
import numpy as np, soundfile as sf
sys.path.insert(0, '/home/user/amv')
import build_amv02 as B
import build_amv02_v2 as V
from PIL import ImageFont

OUT = '/home/user/amv/work/v3'; os.makedirs(OUT, exist_ok=True)
B.OUT = OUT; V.OUT = OUT
FIN = B.FIN
S, SLAP, TOTAL, FADE_ST, DUB0, SONG0 = B.S, B.SLAP, B.TOTAL, B.FADE_ST, B.DUB0, B.SONG0
SR = V.SR
MASK = '/home/user/amv/work/v1/mask_1870_stable.mkv'; MASK0 = 18.70      # masks for out 18.70 .. 30.60
OCCLUDE = [(27.66, 30.57)]                                           # Ichigo alone only (two-shot hid MILES)
LOW = (27.60, 30.57)                                                 # words sit lower here so her head covers them
POP = {'WATERFALL', 'LIGHT', 'CELEBRATE', 'FOUND'}
SHORT = (4.35, 37.80)                                                # short cut window (output time of the full cut)
STEMS4 = '/home/user/amv/work/sep4/htdemucs/dub_sect'

# v3.1 shot fixes ------------------------------------------------------------
# shots 2-5 back to real time (anime's own cut at 34.535) so Ichigo's lines stay continuous
_mood = lambda **k: dict(grade='mood', glow=1, **k)
_new = []
for sh in B.shots:
    a, b, s, sp, fx = sh
    if s == 30.614: sh = (a, 34.535 - DUB0, s, 1, fx)
    elif s == 34.535: sh = (34.535 - DUB0, 35.619 - DUB0, s, 1, fx)
    elif s == 35.619: sh = (35.619 - DUB0, 37.12 - DUB0, s, 1, fx)
    elif s == 37.12: sh = (37.12 - DUB0, b, s, 1, fx)
    elif s == 59.142:   # v3.3 ending: the FOUND landscape runs to the end, slowly fading to black through the acoustic bridge
        sh = (a, TOTAL, s, 0.28, _mood(push=0.012, trans=('fade', 0.50), fadeout=TOTAL - S(169.20)))
    elif s == 51.385:   # headband shot no longer used
        continue
    _new.append(sh)
B.shots[:] = _new
# "What they said is true." joins the big lines (she says it on screen right after "You're heartless.")
V.LYR_WORDS[-1] = ('FOUND', 166.37, TOTAL + SONG0)   # FOUND stays to the end, fading with the picture
FOUND_FADE = (S(169.20), TOTAL)
V.BIG.insert(1, ([('What', 33.74), ('they', 33.82), ('said', 33.95), ('is', 34.14), ('true.', 34.36)], 34.66))

for i, sh in enumerate(B.shots):          # smooth slow motion on every slowed shot
    if sh[3] < 1: sh[4]['interp'] = 1

# ---------------- text ----------------
def maki_filter():
    font = ImageFont.truetype(B.MAKI_FONT, 100)
    w = [(t, S(a), S(b) if b else None) for t, a, b in V.LYR_WORDS]
    dt = []
    for i, (t, a, b) in enumerate(w):
        nxt = w[i+1][1] if i+1 < len(w) else (b or a + 1)   # last word holds to its own end
        end = min(b, nxt) if b else nxt
        x0, y0, x1, y1 = font.getbbox(t)
        size = int(0.85 * min(240, 100 * 1300 / (x1 - x0)))
        yc = 615 if LOW[0] <= a < LOW[1] else 500
        a0 = a - 0.04
        steps = [(1.0, a0, end - 0.041)]
        if t in POP:   # 3-frame scale pop, then rest size
            steps = [(1.14, a0, a0 + 1/24), (1.07, a0 + 1/24, a0 + 2/24), (1.03, a0 + 2/24, a0 + 3/24), (1.0, a0 + 3/24, end - 0.041)]
        for k, (sc, s0, s1) in enumerate(steps):
            fs = int(size * sc)
            shake = f"+9*sin((t-{a0:.3f})*70)*exp(-5*(t-{a0:.3f}))" if t == 'FOUND' else ""
            al = f":alpha='if(gt(t,{FOUND_FADE[0]:.3f}),max(0,1-(t-{FOUND_FADE[0]:.3f})/{FOUND_FADE[1]-FOUND_FADE[0]:.3f}),1)'" if t == 'FOUND' else ""
            dt.append(f"drawtext=fontfile={B.MAKI_FONT}:text='{B.esc(t)}':fontsize={fs}:fontcolor=0xDCD4EC{al}:"
                      f"x='(w-text_w)/2{shake}':y={yc}-{int(fs*0.36)}:enable='between(t,{s0:.3f},{s1-0.0001:.3f})'")
    return ",".join(dt)

def add_text():
    occ = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in OCCLUDE)
    fc = (f"[0:v]split[b0][b1];[b0]format=gbrp[v];"
          f"color=c=black:s=1920x1080:r=24:d={TOTAL+1:.3f},format=gbrp,{maki_filter()}[t];"
          f"[v][t]blend=all_mode=difference:shortest=1,format=yuv420p[dv];"
          # characters on top of the text: original pixels where the mask says "character"
          f"[1:v]format=gray,pad=1920:1080:0:103:black,setpts=PTS-STARTPTS+{MASK0}/TB[m];"
          f"[b1]format=rgba[b1a];[b1a][m]alphamerge[fg];"
          f"[dv][fg]overlay=eof_action=pass:enable='{occ}',{V.sub_filter()}[o]")
    B.ff('-i', f"{OUT}/base_video.mp4", '-i', MASK, '-filter_complex', fc, '-map', '[o]',
         '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f"{OUT}/video_v3.mp4")

# ---------------- audio ----------------
def build_mix(start, end, ramp_db, fade_st):
    n = int(round(TOTAL * SR)); t = np.arange(n) / SR
    song = V.load(B.SONG, SONG0, TOTAL)
    dub = V.load(B.SRC, DUB0, TOTAL)
    drums = V.load(f"{STEMS4}/drums.wav", DUB0 - 16.0, TOTAL)    # effects / foley
    other = V.load(f"{STEMS4}/other.wav", DUB0 - 16.0, TOTAL)    # forest ambience early, anime score later
    B.ff('-i', f"{V.STEMS}/vocals.wav", '-af', "highpass=f=90,acompressor=threshold=-24dB:ratio=3:attack=5:release=80:makeup=2,"
         "equalizer=f=3000:t=o:w=1.5:g=2.5", '-c:a', 'pcm_f32le', f"{OUT}/voc_proc.wav")
    voc = V.load(f"{OUT}/voc_proc.wav", 0, 52.0)
    B.ff('-ss', f"{SONG0:.4f}", '-t', f"{TOTAL:.4f}", '-i', B.SONG, '-af',
         "equalizer=f=2200:t=o:w=1.6:g=-6,equalizer=f=1000:t=o:w=1:g=-2", '-c:a', 'pcm_f32le', f"{OUT}/song_carved.wav")
    carved = V.load(f"{OUT}/song_carved.wav", 0, TOTAL)

    lead_gain = 10 ** ((-19.0 - V.rms_db(dub[int(start*SR):int(SLAP*SR)])) / 20)
    fo = np.clip(1 - (t - (SLAP + 0.35)) / 0.7, 0, 1)
    mix_dub = dub * (lead_gain * fo)[:, None]
    p = np.clip((t - start) / (SLAP - start), 0, 1)
    song_g = np.where(t < SLAP, 10 ** ((ramp_db - ramp_db * p ** 2) / 20), 1.0)

    # background after the slap: effects always, ambience only until the score starts (~out 19)
    amb = np.clip(1 - (t - 18.5) / 1.5, 0, 1)
    bg = drums + other * amb[:, None]
    mix_bg = bg * (lead_gain * 10 ** (-4 / 20) * (1 - fo))[:, None]

    mix_voc = np.zeros_like(song); duck = []
    for words, e in V.BIG:
        s0, s1 = words[0][1] - 0.08, e + 0.30
        clip = voc[int((s0 - V.STEM0) * SR):int((s1 - V.STEM0) * SR)].copy()
        k = int(0.03 * SR); clip[:k] *= np.linspace(0, 1, k)[:, None]; clip[-k:] *= np.linspace(1, 0, k)[:, None]
        g = 10 ** ((-13.5 - V.rms_db(clip)) / 20)
        o = V.src_to_out(words[0][1]) - 0.08
        i0 = int(o * SR); mix_voc[i0:i0+len(clip)] += clip[:n-i0] * g
        duck.append((o + 0.05, V.src_to_out(e) + 0.15))
    song_g = song_g * V.ramp_env(n, duck, -2.5, r=0.2)
    m = (1 - V.ramp_env(n, duck, -200, r=0.2))[:, None]
    song_mix = (song * (1 - m) + carved * m) * song_g[:, None]

    end_f = np.clip(1 - (t - fade_st) / (end - fade_st), 0, 1)
    mix = (song_mix + mix_dub + mix_bg + mix_voc) * end_f[:, None]
    return mix[int(start*SR):int(end*SR)]

def hook_audio():
    """0.5 s: the slap hit from the dub + the song's drop, for the front of the short cut"""
    L = 0.5; n = int(L * SR)
    slap = V.load(B.SRC, 28.42, L); hit = V.load(B.SONG, 142.25, L)
    a = slap * 10 ** ((-12 - V.rms_db(slap)) / 20) + hit * 10 ** (-2 / 20)
    k = int(0.06 * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]
    return a

def master(mix, name):
    raw = f"{OUT}/{name}_raw.wav"; sf.write(raw, mix, SR, subtype='FLOAT')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}')+1])
    B.ff('-i', raw, '-af', f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
         f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
         '-c:a', 'pcm_s24le', f"{OUT}/{name}.wav")
    print(name, 'input', j['input_i'], 'LUFS ->', -14)

def audio():
    master(build_mix(0.0, TOTAL, -22, FADE_ST), 'mix_full')
    short = build_mix(SHORT[0], SHORT[1], -16, SHORT[1] - 1.5)
    master(np.vstack([hook_audio(), short]), 'mix_short')

def mux():
    v = f"{OUT}/video_v3.mp4"
    full = f"{FIN}/amv02_v3_full_16x9.mp4"
    B.ff('-i', v, '-i', f"{OUT}/mix_full.wav", '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
         '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '320k', '-shortest', full)
    # short: 12-frame hook (slap close-up with its white flash), then the window SHORT of the full cut
    a, b = SHORT
    short = f"{FIN}/amv02_v3_short_16x9.mp4"
    B.ff('-i', v, '-i', f"{OUT}/mix_short.wav", '-filter_complex',
         f"[0:v]trim=start={SLAP:.4f}:duration=0.5,setpts=PTS-STARTPTS[h];"
         f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS,fade=in:st=0:d=0.12[m];"
         f"[h][m]concat=n=2:v=1:a=0[vv]", '-map', '[vv]', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
         '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '24', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '320k', '-shortest', short)
    for w, nm in [(full, 'amv02_v3_full')]:   # only the full cut is used now
        subprocess.run(['bash', '/home/user/amv/tiktok_vertical.sh', w, f"{FIN}/{nm}"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if __name__ == '__main__':
    steps = sys.argv[1:] or ['video', 'text', 'audio', 'mux']
    if 'video' in steps: B.render_video()
    if 'text' in steps: add_text()
    if 'audio' in steps: audio()
    if 'mux' in steps: mux()
