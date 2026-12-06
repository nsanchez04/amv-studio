import subprocess, json, sys, os
SRC = '/home/user/amv/src/kizu.mkv'
SONG = '/home/user/amv/src/song.wav'
OUT = '/home/user/amv/work/v9'
os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
T0 = 2.0          # black intro length (output seconds) before the song starts
SONG_END = 22.6   # song time where the video ends (tail fades)

# (start_out_or_song, end, src_start, fx)   cold-open rows use output time, the rest song time
cold = [
  (0.0, 2.0, 12.2, dict(black_at=0)),   # black screen while the swell rises
]
song = [
  # build: cold, desaturated, blue-ish
  (0.00, 1.03, 35.6, dict(push=0.03, grade='cool')),
  (1.03, 2.10, 38.3, dict(push=0.04, grade='cool')),
  # the hold: colour "ignites" as the flames spread, firelight flicker grows
  (2.10, 4.27, 42.7, dict(push=0.06, grade='ignite')),
  # DROP: warm fire grade + glow from here on
  (4.27, 5.50, 45.0, dict(flash='white', rgb=1, punch=0.18, shake=10, grade='fire', glow=1)),
  (5.50, 6.13, 46.3, dict(punch=0.08, grade='fire', glow=1)),
  (6.13, 6.76, 47.6, dict(punch=0.08, grade='fire', glow=1)),
  (6.76, 7.45, 48.3, dict(punch=0.10, shake=4, grade='fire', glow=1)),
  (7.45, 8.15, 51.0, dict(punch=0.10, grade='fire', glow=1)),
  (8.15, 8.50, 53.0, dict(punch=0.12, shake=8, rgb=1, grade='fire', glow=1)),
  (8.50, 8.85, 54.2, dict(flash='orange', punch=0.12, grade='fire', glow=1)),
  (8.85, 10.24, 55.3, dict(push=0.05, grade='fire', glow=1, flicker=1, trans=('zoomin', 0.17))),
  (10.24, 10.94, 59.0, dict(punch=0.10, grade='fire', glow=1)),
  (10.94, 11.63, 64.2, dict(flash='red', punch=0.14, shake=8, rgb=1, grade='fire', glow=1)),
  (11.63, 12.33, 65.95, dict(punch=0.08, grade='fire', glow=1)),
  (12.33, 13.03, 61.5, dict(punch=0.08, grade='fire', glow=1)),
  (13.03, 13.72, 72.3, dict(push=0.06, grade='fire', trans=('smoothleft', 0.17))),
  (13.72, 14.08, 74.4, dict(punch=0.12, shake=8, rgb=1, grade='fire', glow=1)),
  (14.08, 14.44, 75.1, dict(flash='orange', punch=0.12, grade='fire', glow=1)),
  (14.44, 15.84, 76.4, dict(push=0.05, grade='fire', glow=1, flicker=1, trans=('zoomin', 0.17))),
  (15.84, 16.53, 85.2, dict(punch=0.10, grade='fire', glow=1)),
  (16.53, 17.23, 92.2, dict(punch=0.10, shake=4, grade='fire', glow=1)),
  (17.23, 17.90, 95.1, dict(punch=0.08, grade='fire', glow=1, trans=('smoothup', 0.15))),
  (17.90, 18.62, 96.1, dict(punch=0.10, grade='fire', glow=1)),
  (18.62, 19.32, 98.0, dict(punch=0.08, grade='fire', glow=1)),
  (19.32, 19.67, 100.5, dict(punch=0.12, shake=8, rgb=1, grade='fire', glow=1)),
  (19.67, 20.02, 102.3, dict(flash='red', punch=0.12, shake=8, grade='fire', glow=1)),
  (20.02, 21.05, 104.3, dict(punch=0.16, shake=6, rgb=1, grade='fire', glow=1)),
  # burn out to white, then the quiet aftermath (desaturated again)
  (21.05, SONG_END, 107.5, dict(push=0.02, fadeout=1.0, grade='after', trans=('fadewhite', 0.35))),
]
segs = [(a, b, s, fx) for a, b, s, fx in cold] + [(T0+a, T0+b, s, fx) for a, b, s, fx in song]

def q(x):  # snap output times to 24fps frames
    return round(x*24)/24

def vf_for(fx, dur, vertical):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    push, punch, shake = fx.get('push', 0), fx.get('punch', 0), fx.get('shake', 0)
    base = 1.0 + (0.04 if shake else 0)
    Z = f"({base}+{push}*t+{punch}*exp(-7*t))"
    if vertical:
        # crop a 9:16 window out of the 16:9 frame; cx = horizontal centre (0..1)
        cx = fx.get('cx', 0.5)
        sw = f"trunc(1920*{Z}*1920/1080/2)*2"  # scale so height fills 1920
        sh = f"trunc(1920*{Z}/2)*2"
        xexpr = f"max(0,min(iw-{W},iw*{cx}-{W}/2+sin(t*55)*{shake}))"
    else:
        H = 874   # picture area inside the source's letterbox; bars are re-added below
        sw = f"trunc(1920*{Z}/2)*2"
        sh = f"trunc(874*{Z}/2)*2"
        xexpr = f"(iw-{W})/2+sin(t*55)*{shake}"
    yexpr = f"(ih-{H})/2+cos(t*47)*{shake}"
    f = ["crop=1920:874:0:102",
         f"scale=w='{sw}':h='{sh}':eval=frame:flags=bicubic",
         f"crop={W}:{H}:x='{xexpr}':y='{yexpr}'",
         ]
    g = fx.get('grade')
    if g == 'cool':
        f.append("eq=contrast=1.05:saturation=0.55:gamma_r=0.92:gamma_b=1.12:brightness=-0.03")
    elif g == 'ignite':
        p = f"(t/{dur:.3f})"
        f.append(f"eq=contrast=1.05+0.07*{p}:saturation=0.55+0.75*{p}*{p}:gamma_r=0.92+0.22*{p}:gamma_b=1.12-0.24*{p}"
                 f":brightness=-0.03+0.06*{p}*{p}*(0.6+0.4*sin(t*29)*sin(t*13)):eval=frame")
    elif g == 'fire':
        f.append("eq=contrast=1.12:saturation=1.28")
        f.append("colorbalance=rs=0.06:rm=0.04:bs=-0.05:bm=-0.03")
    elif g == 'after':
        f.append("eq=contrast=1.04:saturation=0.6:gamma_b=1.06")
    else:
        f.append("eq=contrast=1.08:saturation=1.12")
    if fx.get('flicker'):
        f.append("eq=brightness='0.035*sin(t*31)*sin(t*17)':eval=frame")
    if fx.get('glow'):
        f.append("format=gbrp,split[gA][gB];[gB]gblur=sigma=22[gC];[gA][gC]blend=all_mode=screen:all_opacity=0.32,format=yuv420p")
    f.append("vignette=PI/5")
    if 'dark' in fx:
        f.append(f"eq=brightness={-(1-fx['dark'])*0.25:.3f}")
    if fx.get('text'):
        fs = 66 if not vertical else 58
        f.append(f"drawtext=fontfile={FONT}:text='{fx['text']}':fontcolor=white:fontsize={fs}:"
                 f"x=(w-text_w)/2:y=(h-text_h)/2:alpha='min(1,max(0,(t-0.5)/0.6))'")
    if fx.get('fadein'):
        f.append(f"fade=in:st=0:d={fx['fadein']}")
    if fx.get('flash'):
        col = {'white': 'white', 'orange': '0xFF8A2A', 'red': '0xD01E1E', 1: 'white'}[fx['flash']]
        f.append(f"fade=in:st=0:d=0.17:color={col}")
    if fx.get('rgb'):
        f.append("rgbashift=rh=-10:bh=10:enable='lt(t,0.125)'")
    if not vertical:  # re-add letterbox after flashes so the bars stay black
        f.append("pad=1920:1080:0:103:black")
    if fx.get('fade_black'):
        st, d = fx['fade_black']
        f.append(f"fade=out:st={st}:d={d}")
    if fx.get('black_at') is not None:
        f.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='gte(t,{fx['black_at']})'")
    if fx.get('fadeout'):
        f.append(f"fade=out:st={dur-fx['fadeout']:.3f}:d={fx['fadeout']}")
    f.append("setsar=1,fps=24,format=yuv420p")
    return ",".join(f)

def render(vertical, crops=None):
    tag = 'vert' if vertical else 'wide'
    files, durs, trans = [], [], []
    for i, (a, b, s, fx) in enumerate(segs):
        fx = dict(fx)
        if crops and i in crops: fx['cx'] = crops[i]
        a, b = q(a), q(b); dur = b - a
        # if the NEXT segment transitions in, render this one longer so they can overlap
        ext = q(segs[i+1][3]['trans'][1]) if i+1 < len(segs) and segs[i+1][3].get('trans') else 0
        out = f"{OUT}/{tag}_{i:02d}.mp4"
        cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(s), '-t', f"{dur+ext+1.0:.4f}", '-i', SRC,
               '-vf', vf_for(fx, dur, vertical), '-frames:v', str(round((dur+ext)*24)), '-an',
               '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out]
        subprocess.run(cmd, check=True)
        files.append(out); durs.append(dur); trans.append(fx.get('trans'))
    def ff(*args):
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)
    enc = ['-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', '24']
    pieces = []
    head_cut = 0  # frames already used by a transition at the start of the current segment
    for i in range(len(files)):
        d_in = q(trans[i][1]) if trans[i] else 0
        d_out = q(trans[i+1][1]) if i+1 < len(files) and trans[i+1] else 0
        # main body of this segment: skip the part used by the incoming transition, stop at its own end
        body = f"{OUT}/{tag}_{i:02d}_body.mp4"
        ff('-i', files[i], '-vf', f"trim=start_frame={round(d_in*24)}:end_frame={round(durs[i]*24)},setpts=PTS-STARTPTS", *enc, body)
        pieces.append(body)
        if d_out:
            # transition clip: this segment's extra tail crossed with the next segment's head
            tr = f"{OUT}/{tag}_{i:02d}_trans.mp4"
            kind = trans[i+1][0]
            ff('-i', files[i], '-i', files[i+1], '-filter_complex',
               f"[0:v]trim=start_frame={round(durs[i]*24)}:end_frame={round((durs[i]+d_out)*24)},setpts=PTS-STARTPTS,settb=1/24000[a];"
               f"[1:v]trim=start_frame=0:end_frame={round(d_out*24)},setpts=PTS-STARTPTS,settb=1/24000[b];"
               f"[a][b]xfade=transition={kind}:duration={d_out:.4f}:offset=0" + ("" if vertical else ",drawbox=y=0:w=iw:h=103:color=black:t=fill,drawbox=y=977:w=iw:h=103:color=black:t=fill") + "[o]", '-map', '[o]', *enc, tr)
            pieces.append(tr)
    open(f"{OUT}/{tag}.txt", 'w').write("\n".join(f"file '{x}'" for x in pieces))
    ff('-f', 'concat', '-safe', '0', '-i', f"{OUT}/{tag}.txt", '-c', 'copy', f"{OUT}/{tag}_video.mp4")

def audio():
    total = q(T0 + SONG_END)
    fc = (
      # reverse swell (made by swell.py): reversed reverb of the first guitar chord, rising into the first note at T0
      f"[2:a]anull[swell];"
      # song: guitar intro starts quietly and rises into the band entry, tail fades into the verse
      f"[1:a]atrim=0:{SONG_END},asetpts=N/SR/TB,afade=in:d=0.01,"
      f"afade=out:st={SONG_END-1.4}:d=1.4,adelay={int(T0*1000)}|{int(T0*1000)}[mus];"
      f"[swell][mus]amix=inputs=2:normalize=0:duration=longest,atrim=0:{total}[out]"
    )
    swell = f"{OUT}/swell.wav"
    subprocess.run(['python3', '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'swell.py'), SONG, swell, str(T0), '0.4'], check=True)
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', SRC, '-i', SONG, '-i', swell,
                    '-filter_complex', fc, '-map', '[out]', '-c:a', 'pcm_s24le', f"{OUT}/mix.wav"], check=True)

def mux(tag, name):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', f"{OUT}/{tag}_video.mp4", '-i', f"{OUT}/mix.wav",
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-profile:v', 'high',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '320k', '-shortest', name], check=True)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'wide':
        render(False); audio(); mux('wide', '/home/user/amv/work/v9_wide.mp4')
    elif mode == 'vert':
        crops = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        crops = {int(k): v for k, v in crops.items()}
        render(True, crops); audio(); mux('vert', '/home/user/amv/work/v1_vertical.mp4')
