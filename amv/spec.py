"""Edit spec loader: YAML -> plain Python with every time expression evaluated.

Numbers anywhere in the spec may be expressions of the names in `vars` ("HIT + 98.30 - 95.17").
Only arithmetic is allowed (+ - * / // % **, parentheses, unary minus, min/max/round/abs).
"""
import ast, math, operator, os, re
import yaml

# YAML 1.1 turns ON/OFF/YES/NO into booleans: lyric words must stay words. Only true/false are booleans here.
class _Loader(yaml.SafeLoader):
    pass

_Loader.yaml_implicit_resolvers = {k: [(t, r) for t, r in v if t != 'tag:yaml.org,2002:bool']
                                   for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
_Loader.add_implicit_resolver('tag:yaml.org,2002:bool', re.compile(r'^(?:true|false)$'), list('tf'))

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow,
        ast.USub: operator.neg, ast.UAdd: operator.pos}
_FUNCS = {'min': min, 'max': max, 'round': round, 'abs': abs, 'floor': math.floor, 'ceil': math.ceil}
_EXPR = re.compile(r'^[\sA-Za-z0-9_.+\-*/%(),]+$')


def safe_eval(expr, names):
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.Name):
            if n.id in names: return names[n.id]
            raise NameError(f"unknown name {n.id!r} in {expr!r}")
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS: return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS: return _OPS[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _FUNCS and not n.keywords:
            return _FUNCS[n.func.id](*[ev(a) for a in n.args])
        raise ValueError(f"not allowed in a spec expression: {expr!r}")
    return ev(ast.parse(expr, mode='eval'))


def _resolve(x, names, key=None):
    """evaluate strings that look like expressions of known names; leave other strings alone"""
    if isinstance(x, dict):
        return {k: _resolve(v, names, k) for k, v in x.items()}
    if isinstance(x, list):
        return [_resolve(v, names, key) for v in x]
    if isinstance(x, str) and key not in TEXT_KEYS and _EXPR.match(x):
        toks = set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', x))
        if toks and toks <= (set(names) | set(_FUNCS)) or (not toks and re.search(r'\d', x)):
            return safe_eval(x, names)
    return x


# keys whose string values are never expressions (words, names, paths, filters)
TEXT_KEYS = {'name', 'anime', 'note', 'text', 'file', 'style', 'carve', 'dialogue_fx', 'final_name', 'workdir',
             'corner', 'use', 'src', 'win', 'grade', 'flash', 'source'}


def load(path):
    raw = yaml.load(open(path), Loader=_Loader)
    names = {}
    for k, v in (raw.get('vars') or {}).items():
        names[k] = safe_eval(v, names) if isinstance(v, str) else float(v)
    spec = {k: (_resolve(v, names) if k not in ('vars', 'grades', 'captions', 'lyrics') else v) for k, v in raw.items()}
    spec['vars'] = names
    # captions: [on, off, text] -> resolve times only
    spec['captions'] = [[_resolve(a, names), _resolve(b, names), t] for a, b, t in (raw.get('captions') or [])]
    # lyrics: rows of [word, time, size]; words stay strings even if they look like numbers / names
    # (size is optional per word: it falls back to the block's 'size', then M; 'corner' is optional for styles
    # whose blocks place themselves, e.g. the souls banner)
    spec['lyrics'] = [dict(corner=b.get('corner', 'cc'), end=_resolve(b['end'], names),
                           rows=[[[str(w[0]), _resolve(w[1], names), str(w[2] if len(w) > 2 else b.get('size', 'M'))]
                                  for w in row] for row in b['rows']],
                           **{k: v for k, v in b.items() if k not in ('corner', 'end', 'rows')})
                      for b in (raw.get('lyrics') or [])]
    spec['grades'] = raw.get('grades') or {}
    spec['_path'] = os.path.abspath(path)
    repo = os.path.dirname(os.path.dirname(spec['_path']))
    wd = spec.get('workdir', 'work/' + os.path.splitext(os.path.basename(path))[0])
    spec['workdir'] = wd if os.path.isabs(wd) else os.path.join(repo, wd)
    spec.setdefault('fps', 30)
    return spec


def shots(spec):
    """-> list of (out_start, out_end, src_start, speed, fx) in OUTPUT time, contiguous, plus song-time list"""
    s0, s1 = spec['song']['start'], spec['song']['end']
    presets, windows = spec.get('presets') or {}, spec.get('windows') or {}
    srcs = {k: path(spec, v) for k, v in (spec.get('sources') or {}).items()}
    out = []
    raw = spec['shots']
    for i, sh in enumerate(raw):
        a = sh['at']; b = raw[i + 1]['at'] if i + 1 < len(raw) else s1
        if 'end' in sh: b = sh['end']
        fx = {}
        if sh.get('use'): fx.update(presets[sh['use']])
        fx.update({k: v for k, v in sh.items() if k not in ('at', 'end', 'from', 'speed', 'use', 'note')})
        if isinstance(fx.get('win'), str): fx['win'] = tuple(windows[fx['win']])
        elif fx.get('win') is not None: fx['win'] = tuple(fx['win'])
        fx['src'] = srcs[fx.get('src', 'main')]
        if fx.get('trans'): fx['trans'] = tuple(fx['trans'])
        for k in ('neg', 'duo'):
            if fx.get(k): fx[k] = [tuple(x) for x in fx[k]]
        fx['_note'] = sh.get('note', ''); fx['_srcname'] = sh.get('src', presets.get(sh.get('use'), {}).get('src', 'main'))
        out.append((a - s0, b - s0, float(sh['from']), float(sh.get('speed', 1)), fx))
    return out


def path(spec, p):
    return p if os.path.isabs(p) else os.path.join(spec['workdir'], p)
