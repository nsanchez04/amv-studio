"""amv-studio command line.  python -m amv <command> ...

  fetch      download a Drive file by id (or a song / lyrics by name)   fetch song Shine work/amv06/src
  songmap    song map from demucs stems (sections, drop, fills, 8th grid)  songmap SONG.wav OUTDIR [--from s --to s]
  align      per-line lyric alignment (MMS_FA + onset snap + spectrogram) align SONG.wav LYRICS.md OUTDIR --from s --to s
  scan       clip scan (scene cuts, burned-in subs, transcript, sheets, insert song)  scan CLIP.mp4 OUTDIR
  dialogue   dialogue stem for a spec (htdemucs_ft -> DeepFilterNet3; RoFormer windows)  dialogue SPEC
  build      render a spec: build SPEC [video] [text] [audio] [mux]   (env VER=v1)
  qa         automatic QA of a built version: qa SPEC [--ver v1] [--fast]
  plan       plan page (HTML) for approval: plan SPEC [--songmap DIR] [--scan DIR ...] -> work/<amv>/plan/plan.html
  stills     one still per shot (contact sheet): stills SPEC
  doctor     check that every tool, model and font is installed
"""
import sys


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__); return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'build':
        from .build import main as m; m(args)
    elif cmd == 'fetch':
        from .drive import main as m; m(args)
    elif cmd == 'songmap':
        from .analyze.songmap import main as m; m(args)
    elif cmd == 'align':
        from .analyze.align import main as m; m(args)
    elif cmd == 'scan':
        from .analyze.clipscan import main as m; m(args)
    elif cmd == 'dialogue':
        from . import spec as S, dialogue as D
        D.from_spec(S.load(args[0]))
    elif cmd == 'qa':
        from .qa import main as m; m(args)
    elif cmd == 'doctor':
        from .doctor import main as m; sys.exit(0 if m(args) else 1)
    elif cmd in ('plan', 'stills'):
        from .plan import main as m; m([cmd] + args)
    else:
        print('unknown command', cmd); print(__doc__); sys.exit(2)


if __name__ == '__main__':
    main()
