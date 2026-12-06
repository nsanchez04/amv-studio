"""The AMV #5 spec must reproduce legacy/build_amv05.py (the approved v4) exactly.
python3 tests/test_amv05_spec.py  (no media needed)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
import amv.engine, amv.spec as SP


def legacy():
    src = open(os.path.join(REPO, 'legacy/build_amv05.py')).read()
    src = src.replace("ROOT = '/tmp/claude-0/s/047643618392/scratchpad'", f"ROOT = {tempfile.mkdtemp()!r}")
    src = src.split("if __name__ == '__main__':")[0]
    sys.modules['amvlib'] = amv.engine
    g = {'__file__': os.path.join(REPO, 'legacy/build_amv05.py'), '__name__': 'legacy05'}
    exec(compile(src, 'legacy05', 'exec'), g)
    return g


def test():
    g = legacy(); sp = SP.load(os.path.join(REPO, 'specs/amv05_shine.yaml')); new = SP.shots(sp)
    assert len(g['SHOTS']) == len(new) == 23
    for (oa, ob, os_, osp, ofx), (na, nb, ns, nsp, nfx) in zip(g['SHOTS'], new):
        assert max(abs(oa - na), abs(ob - nb), abs(os_ - ns), abs(osp - nsp)) < 1e-9
        o = {k: v for k, v in ofx.items() if k not in ('nointerp', 'src')}
        n = {k: v for k, v in nfx.items() if not k.startswith('_') and k != 'src'}
        assert o == n, (o, n)
        assert os.path.basename(ofx.get('src', 'edgerunners.mp4')) == os.path.basename(nfx['src'])
    for (a, b, at, *tp), p in zip(g['DIALOGUE'], sp['dialogue']['pieces']):
        assert abs(a - p['from']) + abs(b - p['to']) + abs(at - p['at']) < 1e-9 and (tp[0] if tp else 1) == p.get('tempo', 1)
    for o, c in zip(g['CAPS'], sp['captions']):
        assert abs(o[0] - c[0]) + abs(o[1] - c[1]) < 1e-9 and o[2] == c[2]
    for o, b in zip(g['BLOCKS'], sp['lyrics']):
        assert o[0] == b['corner'] and abs(o[2] - b['end']) < 1e-9
        assert [list(map(tuple, r)) for r in o[1]] == [list(map(tuple, r)) for r in b['rows']]
    assert round(g['TOTAL'] * 30) == 1099
    print('OK: spec == legacy v4 (23 shots, 9 lines, 9 captions, 8 lyric blocks, 1099 frames)')


if __name__ == '__main__':
    test()
