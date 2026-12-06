# amv-studio render engine (amvlib from AMV #1-#5).
# Shots are rendered one by one from the source clip(s), transitions rendered as their own short clips,
# then everything is joined frame-exact. 16:9 master with a 2.2:1 picture (1920x874 at y=103) and bars,
# then the zoomed 9:16 version (vertical_zoomed).
# Per-shot fx keys: see docs in specs/README.md (win, src, sy, grade, push, punch, shake, flash, rgb, impact,
# duo, neg, strobe, glow, trail, lift, black, freeze, fadein, fadeout, trans, ...).
# Slow motion: speeds < 1 are FRAME REPEATS. Motion interpolation only with fx['interp']=1 (it looks AI-made; the
# user rejected it on #3 - don't use it).
import subprocess, os

FPS = 30
W, H, Y0 = 1920, 874, 103
SRC_Y = 103          # picture crop row in the source (1920x1080 sources: 103; taller sources: set per project / per shot 'sy')

def q(x):
    return round(x * FPS) / FPS

def ff(*args):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)

GRADES = {
    # build: cold, desaturated steel-blue; embers stay a bit orange
    'cold':   ["eq=contrast=1.06:saturation=0.45:gamma_r=0.93:gamma_b=1.10:brightness=-0.04"],
    # pre-drop tension: colour slowly comes back (driven per frame like AMV #1 'ignite')
    'ignite': None,
    # after the drop: hot, punchy fire grade
    'fire':   ["eq=contrast=1.14:saturation=1.30:gamma=0.97", "colorbalance=rs=0.05:rm=0.03:bs=-0.04:bm=-0.02"],
    # cyan/teal for the lightning / Zenitsu / Tengen score moments (keeps blues but adds bite)
    'steel':  ["eq=contrast=1.14:saturation=1.20", "colorbalance=bs=0.05:bm=0.03:rh=0.03"],
    # aftermath: drained, warm-grey
    'after':  ["eq=contrast=1.05:saturation=0.55:gamma_b=1.04:brightness=-0.02"],
}

def vf_for(fx, dur):
    """filter chain for one shot; input = source frames at FPS, t = output time inside the shot"""
    push, punch, shake = fx.get('push', 0), fx.get('punch', 0), fx.get('shake', 0)
    base = 1.0 + (0.05 if shake else 0) + fx.get('zoom', 0)
    Z = f"({base}+{push}*t+{punch}*exp(-8*t))"
    cx, cy = fx.get('cx', 0.5), fx.get('cy', 0.5)
    sd = fx.get('shake_decay', 6)
    sx = f"sin(t*57)*{shake}*exp(-{sd}*t)" if shake else "0"
    sy = f"cos(t*43)*{shake}*exp(-{sd}*t)" if shake else "0"
    if fx.get('win'):        # AMV #5: arbitrary source window (x, y, w, h) scaled to the 2.2:1 picture (e.g. to drop burned-in subs)
        wx, wy, ww, wh = fx['win']
        f = [f"crop={ww}:{wh}:{wx}:{wy},scale={W}:{H}:flags=lanczos"]
    else:
        f = [f"crop={W}:{H}:0:{fx.get('sy', SRC_Y)}"]
    f += [f"scale=w='trunc({W}*{Z}/2)*2':h='trunc({H}*{Z}/2)*2':eval=frame:flags=bicubic",
         f"crop={W}:{H}:x='max(0,min(iw-{W},(iw-{W})*{cx}+{sx}))':y='max(0,min(ih-{H},(ih-{H})*{cy}+{sy}))'"]
    g = fx.get('grade', 'fire')
    if g == 'ignite':
        p0, p1 = fx.get('ig', (0.0, 1.0))
        p = f"({p0}+{p1 - p0}*min(1,t/{dur:.3f}))"
        f.append(f"eq=contrast='1.06+0.08*{p}':saturation='0.45+0.85*{p}*{p}':gamma_r='0.93+0.10*{p}':gamma_b='1.10-0.14*{p}'"
                 f":brightness='-0.04+0.04*{p}':eval=frame")
    else:
        f += GRADES[g]
    if fx.get('black'):      # black frame (title-card background)
        f.append("drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill")
    if fx.get('lift'):       # lift dark shots (gamma) so a held shot still reads
        f.append(f"eq=gamma={fx['lift']}:brightness=0.02")
    if fx.get('trail'):      # motion echo (Toji ref)
        f.append("tmix=frames=4:weights='1 1 2 4'")
    if fx.get('glow'):
        f.append("format=gbrp,split[gA][gB];[gB]gblur=sigma=24[gC];[gA][gC]blend=all_mode=screen:all_opacity=0.30,format=yuv420p")
    f.append("vignette=PI/4.6")
    # --- impact frames (Maki ref): hard red/black posterise for the first n frames
    if fx.get('impact'):
        n = fx['impact'] / FPS
        f.append(f"hue=s=0:enable='lt(t,{n:.4f})'")
        f.append(f"curves=all='0/0 0.32/0 0.44/1 1/1':enable='lt(t,{n:.4f})'")
        f.append(f"colorchannelmixer=rr=1:gg=0.13:bb=0.10:enable='lt(t,{n:.4f})'")
    # --- duotone impact frames (Cyber/Toji ref): threshold to navy / hot orange for n frames at offset
    (lo, hi) = fx.get('duo_c', ((18, 22, 78), (255, 128, 30)))     # dark / bright colour of the duotone
    for at, n in fx.get('duo', []):
        en = f"enable='between(t,{at:.4f},{at + n/FPS - 0.001:.4f})'"
        f.append(f"hue=s=0:{en}")
        f.append(f"lutrgb=r='if(gt(val,105),{hi[0]},{lo[0]})':g='if(gt(val,105),{hi[1]},{lo[1]})':b='if(gt(val,105),{hi[2]},{lo[2]})':{en}")
    # --- negative flash for n frames at a given offset (default start)
    for at, n in fx.get('neg', []):
        f.append(f"negate=enable='between(t,{at:.4f},{at + n/FPS - 0.001:.4f})'")
    # --- strobe: alternate bright frames (Cyber ref) over a window
    if fx.get('strobe'):
        a, b = fx['strobe']
        f.append(f"eq=brightness=0.28:contrast=1.3:enable='between(t,{a:.3f},{b:.3f})*lt(mod(n,4),2)'")
    if fx.get('fadein'):
        f.append(f"fade=in:st=0:d={fx['fadein']}")
    if fx.get('flash'):
        col = {'white': 'white', 'orange': '0xFF8A2A', 'red': '0xD01E1E', 'cyan': '0x7FE8FF'}[fx['flash']]
        f.append(f"fade=in:st=0:d={fx.get('flash_d', 0.17)}:color={col}")
    if fx.get('rgb'):
        r = fx['rgb'] if fx['rgb'] > 1 else 12
        f.append(f"rgbashift=rh=-{r}:bh={r}:rv=2:bv=-2:enable='lt(t,0.14)'")
    f.append(f"pad=1920:1080:0:{Y0}:black")
    if fx.get('fadeout'):
        f.append(f"fade=out:st={dur - fx['fadeout']:.4f}:d={fx['fadeout']:.4f}:color={fx.get('fadeout_col', 'black')}")
    f.append("setsar=1,format=yuv420p")
    return ",".join(f)

ENC = ['-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-r', str(FPS), '-pix_fmt', 'yuv420p']

def render_shot(src, s, dur, sp, fx, out):
    """s = source start, dur = output seconds, sp = speed (0.5 = half speed)"""
    pre = f"setpts=(PTS-STARTPTS)/{sp},"
    if fx.get('freeze'):     # hold one real frame (no interpolation) for the whole shot
        pre = f"trim=end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={dur + 1:.3f},fps={FPS},"
    elif sp < 0.8 and fx.get('interp') and not fx.get('nointerp'):
        pre += f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
    else:
        pre += f"fps={FPS},"
    ff('-ss', f"{s:.4f}", '-t', f"{(0.2 if fx.get('freeze') else dur * sp) + 0.6:.4f}", '-i', src, '-vf', pre + vf_for(fx, dur),
       '-frames:v', str(round(dur * FPS)), '-an', *ENC, out)

def render_video(src, shots, outdir, name='base_video.mp4', only=None):
    """shots: (out_start, out_end, src_start, speed, fx). fx['trans']=(xfade kind, dur) = transition INTO this shot."""
    os.makedirs(outdir, exist_ok=True)
    files, durs, trans = [], [], []
    for i, (a, b, s, sp, fx) in enumerate(shots):
        a, b = q(a), q(b); dur = b - a
        ext = q(shots[i+1][4]['trans'][1]) if i+1 < len(shots) and shots[i+1][4].get('trans') else 0
        out = f"{outdir}/shot_{i:02d}.mp4"
        if only is None or i in only or not os.path.exists(out):
            render_shot(fx.get('src', src), s, dur + ext, sp, fx, out)   # fx['src']: shot from another source file (AMV #5)
        files.append(out); durs.append(dur); trans.append(fx.get('trans'))
    pieces = []
    for i in range(len(files)):
        d_in = q(trans[i][1]) if trans[i] else 0
        d_out = q(trans[i+1][1]) if i+1 < len(files) and trans[i+1] else 0
        body = f"{outdir}/shot_{i:02d}_body.mp4"
        ff('-i', files[i], '-vf', f"trim=start_frame={round(d_in*FPS)}:end_frame={round(durs[i]*FPS)},setpts=PTS-STARTPTS", *ENC, body)
        pieces.append(body)
        if d_out:
            tr = f"{outdir}/shot_{i:02d}_trans.mp4"
            ff('-i', files[i], '-i', files[i+1], '-filter_complex',
               f"[0:v]trim=start_frame={round(durs[i]*FPS)}:end_frame={round((durs[i]+d_out)*FPS)},setpts=PTS-STARTPTS,settb=1/{FPS*1000}[a];"
               f"[1:v]trim=start_frame=0:end_frame={round(d_out*FPS)},setpts=PTS-STARTPTS,settb=1/{FPS*1000}[b];"
               f"[a][b]xfade=transition={trans[i+1][0]}:duration={d_out:.4f}:offset=0,"
               f"drawbox=y=0:w=iw:h={Y0}:color=black:t=fill,drawbox=y={Y0+H}:w=iw:h={1080-Y0-H}:color=black:t=fill[o]",
               '-map', '[o]', *ENC, tr)
            pieces.append(tr)
    open(f"{outdir}/list.txt", 'w').write("\n".join(f"file '{x}'" for x in pieces))
    ff('-f', 'concat', '-safe', '0', '-i', f"{outdir}/list.txt", '-c', 'copy', f"{outdir}/{name}")

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace(",", "\\,")

def vertical_zoomed(inp, out, bg_src=None):
    """tiktok_vertical.sh, zoomed version only, at FPS. bg_src = text-free picture for the blurred background
    (otherwise the lyrics/captions show up smeared in the blur above and below the picture)"""
    bg_in = ['-i', bg_src] if bg_src else []
    bgv = '[1:v]' if bg_src else '[b]'
    ff('-i', inp, *bg_in, '-filter_complex',
       "[0:v]crop=1920:874:0:103,split[a][b];" + (f"[b]nullsink;" if bg_src else "") +
       f"{bgv}crop=1920:874:0:103,scale=-2:1920,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12:saturation=0.9[bg];"
       "[a]scale=1440:-2,crop=1080:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]",
       '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-profile:v', 'high',
       '-r', str(FPS), '-movflags', '+faststart', '-c:a', 'copy', out)

def set_fps(fps):
    """switch the engine to another frame rate (e.g. 24 for 23.976 sources)"""
    global FPS, ENC
    FPS = fps
    ENC = ['-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-r', str(FPS), '-pix_fmt', 'yuv420p']

def render_frame(src, s, fx, out, t_in_shot=0.0, dur=1.0):
    """one preview still (PNG/JPG) of a shot: source time s, rendered through the same filter chain"""
    ff('-ss', f"{s:.4f}", '-i', src, '-vf', f"setpts=PTS-STARTPTS+{t_in_shot:.4f}/TB,fps={FPS}," + vf_for(fx, dur),
       '-frames:v', '1', '-q:v', '3', out)
