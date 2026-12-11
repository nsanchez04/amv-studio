"""AMV #10 (Destiny NLB montage): write specs/amv10_<song>.yaml from the kill plan (work/amv10/kills/plan_<song>.json).
Build = clean aiming moments (no kills, no score pop-ups) cut on the beat; after the drop every shot is one kill whose
shot frame lands on a drum hit (cut one grid step before it, or on the cut itself); ending = the match's final blow
into the game's own YOU WON banner."""
import json, yaml, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIP = "nlb.mp4"   # Drive 1gDc6YY94ZY7kvC257vBCRxG0YgWq1JZR 'The No Land Beyondtage.mp4' (AMV Clips), 1080p 29.97
SONGS = {
 'cassette': dict(title='Cassette', file='Cassette.wav', start=67.86, drop=81.52, end=107.55, fade=[105.20, 107.55],
   lyrics=[
    dict(corner='tl', end=83.50, rows=[[['FIELDS', 81.802, 'L']], [['OF', 82.893, 'S'], ['US', 82.992, 'M']]]),
    dict(corner='tr', end=86.90, rows=[[['ARMS', 83.572, 'L']], [['IN', 83.834, 'S'], ['THE', 83.961, 'S'], ['AIR', 84.641, 'L']]]),
    dict(corner='tl', end=90.70, rows=[[['TO', 87.281, 'S'], ['DAWN', 87.444, 'L']], [['A', 88.791, 'S'], ['NEW', 88.930, 'M']], [['DAY', 89.330, 'XL']]]),
    dict(corner='tr', end=96.70, rows=[[['FIELDS', 95.178, 'L']], [['OF', 95.892, 'S'], ['US', 95.990, 'M']]]),
    dict(corner='tl', end=99.00, rows=[[['ARMS', 96.793, 'L']], [['IN', 96.973, 'S'], ['THE', 97.159, 'S'], ['AIR', 97.606, 'L']]]),
    dict(corner='mr', end='SONG_END + 1', rows=[[['TO', 100.471, 'S'], ['DAWN', 100.703, 'L']], [['A', 101.991, 'S'], ['NEW', 102.311, 'M']], [['DAY', 102.566, 'XL']]]),
   ]),
 'hanging': dict(title='Hanging by a Thread', file='Hanging by a Thread.wav', start=54.36, drop=70.38, end=91.30, fade=[89.20, 91.30],
   lyrics=[
    dict(corner='tr', end=57.40, rows=[[['HALF', 55.501, 'S'], ['OF', 55.797, 'S'], ['THE', 56.117, 'S']], [['MIRAGE', 56.389, 'L']]]),
    dict(corner='tl', end=64.60, rows=[[['WORLD', 62.858, 'S'], ['OF', 63.294, 'S']], [['SERPENTS', 63.439, 'L']]]),
    dict(corner='tr', end='HIT', rows=[[['REST', 69.142, 'S'], ['UNTIL', 69.467, 'S'], ['WE', 69.960, 'S']], [['CRYSTALLIZE', 70.117, 'L']]]),
    dict(corner='tl', end=72.85, rows=[[['FLOAT', 71.677, 'L']], [['ALONG', 72.112, 'M']]]),
    dict(corner='tr', end=75.70, rows=[[['FLOAT', 72.914, 'L']], [['ALONG', 73.105, 'M']], [['THROUGH', 73.961, 'S']], [['INFINITY', 74.107, 'L']]]),
    dict(corner='tl', end=77.05, rows=[[['FLOAT', 75.824, 'L']], [['ALONG', 76.289, 'M']]]),
    dict(corner='tr', end=80.60, rows=[[['THROUGH', 78.170, 'S'], ['THE', 78.333, 'S']], [['ENDLESS', 78.699, 'M']], [['SEA', 79.494, 'XL']]]),
    dict(corner='mr', end='SONG_END + 1', rows=[[['AND', 83.376, 'S'], ['I', 84.800, 'S']], [['RETURN', 85.850, 'L']], [['TO', 87.950, 'S'], ['BE', 88.300, 'M']]]),
   ]),
 'silk': dict(title='Silk', file='Silk.wav', start=26.70, drop=42.96, end=68.88, fade=[67.40, 68.88],
   lyrics=[
    dict(corner='tl', end=31.90, rows=[[['THE', 27.226, 'S'], ['PASSERBY', 27.592, 'M']], [['OPENS', 29.577, 'S'], ['THEIR', 30.535, 'S']], [['EYES', 31.214, 'L']]]),
    dict(corner='tr', end=37.60, rows=[[['FULL', 34.925, 'S'], ['OF', 35.506, 'S']], [['LIGHT', 35.802, 'L']]]),
    dict(corner='tl', end='HIT', rows=[[['AN', 38.841, 'S'], ['ASSEMBLY', 39.282, 'M']], [['LINE', 41.070, 'M']], [['BY', 41.784, 'S'], ['DESIGN', 42.179, 'L']]]),
    dict(corner='tr', end=46.40, rows=[[['MOTHS', 44.296, 'L']], [['TO', 44.476, 'S'], ['A', 44.656, 'S'], ['FLAME', 44.813, 'M']]]),
    dict(corner='tl', end=49.40, rows=[[['LIKE', 47.031, 'S'], ['PAWNS', 47.193, 'L']], [['TO', 47.489, 'S'], ['THE', 47.640, 'S'], ['KING', 47.727, 'M']]]),
    dict(corner='tr', end=52.50, rows=[[['THE', 49.986, 'S'], ['WEIGHT', 50.160, 'L']], [['OF', 50.363, 'S'], ['THE', 50.752, 'S'], ['EARTH', 50.839, 'M']]]),
    dict(corner='tl', end=55.70, rows=[[['FALLING', 53.031, 'M']], [['THROUGH', 53.606, 'S'], ['THE', 53.954, 'S']], [['SILK', 54.529, 'L'], ['WEB', 54.848, 'S'], ['LIE', 55.063, 'M']]]),
    dict(corner='tr', end=58.40, rows=[[['HERE’S', 55.978, 'S'], ['TO', 56.350, 'S'], ['THE', 56.420, 'S']], [['HEART', 56.495, 'L']]]),
    dict(corner='tl', end=61.20, rows=[[['MARROW', 58.858, 'L']], [['AND', 59.288, 'S'], ['BONE', 59.468, 'M']]]),
    dict(corner='tr', end=63.90, rows=[[['IT’S', 61.701, 'S'], ['ALL', 61.800, 'S'], ['THAT', 61.986, 'S']], [['REMAINS', 62.201, 'L']]]),
    dict(corner='mr', end='SONG_END + 1', rows=[[['FALLING', 64.680, 'M']], [['THROUGH', 65.226, 'S'], ['THE', 65.591, 'S']], [['SILK', 66.096, 'L'], ['WEB', 66.305, 'S'], ['LIE', 66.671, 'M']]]),
   ]),
}
HALF = 0.5 / (30000 / 1001)
GRAIN = 'noise=c0s=11:c0f=t+u'   # luma-only temporal grain (v4: a little more)
# v3 (Cassette, user): the build-up builds: clean aiming moments in clip order, cuts tightening toward the drop,
# then SUPER CHARGED -> the Golden Gun's white activation flash on the fill's big hit (79.66) -> the scope lining up
# the first kill, which fires on the drop. Every kill shows >= 2 beats of lineup (never cut in on the kill).
CASSETTE_BUILD = [  # (song at, source from, grade, fx)
    (67.860, 16.517 + 0.017, 'calm', {}),            # A: dark corridor, scope up (1.24)
    (69.101, 19.953 + 0.017, 'calm', {}),            # B: enemy steps into view (0.83)
    (69.929, 56.700 - 1.655, 'calm', {}),            # C: scoped scan (1.655)
    (71.584, 70.410 - 1.655, 'calm', {}),            # D: scoped on the wall, waiting (1.655)
    (73.239, 127.788 - 0.828, 'build', {'punch': 0.03}),   # F (0.83)
    (74.067, 129.723 - 0.828, 'build', {'punch': 0.03}),   # G (0.83)
    (74.895, 158.200 - 1.655, 'build', {'punch': 0.03}),   # H: green jungle, enemy appears (1.655)
    (76.550, 176.236 - 1.250, 'build', {'punch': 0.03}),   # I: mountain view (1.25)
    (77.800, 178.605 - 0.850, 'build', {'punch': 0.03}),   # J: Golden Gun drawn (0.85)
    (78.650, 189.056 + 0.017, 'hot', {'punch': 0.04}),     # K: SUPER CHARGED (1.01)
    (79.660, 190.924 + 0.017, 'hot', {'rgb': 10, 'shake': 6}),  # GG activation: white flash on the fill hit 79.66
]
for key, S in SONGS.items():
    plan = json.load(open(f'{R}/work/amv10/kills/plan_{key}.json'))
    shots = []
    build = plan['build'] if key != 'cassette' else []
    if key == 'cassette':
        for at, frm, gr, fx in CASSETTE_BUILD:
            shots.append(dict({'at': at, 'from': round(frm, 3), 'grade': gr, 'win': 'default', 'note': 'BUILD: no kill'}, **fx))
    for i, b in enumerate(build):
        at = S['start'] if i == 0 else b['at']
        frm = b['from'] + (at - b['at']) if i == 0 else b['from']
        shots.append({'at': round(at, 3), 'from': round(frm, 3), 'grade': 'calm', 'win': 'default',
                      'note': f"BUILD: clean aiming, no kill ({b['from']:.2f}-{b['from']+b['dur']:.2f} src)"})
    if shots: shots[0]['fadein'] = 0.15
    if key == 'cassette':
        # v4 (user): the kill frame (first damage number) lands on a snare backbeat; a small punch on each kill frame
        # marks the snare; the lineup (>= 0.8 s before the muzzle flash) stays.
        K4 = json.load(open(f'{R}/work/amv10/kills/kills_cassette_v5.json'))  # v5: the user's 16 marks (hit marker page)
        for i, k in enumerate(K4):
            last = i == len(K4) - 1
            shots.append({'at': k['at'], 'from': round(k['from'] - HALF, 3), 'grade': 'hot', 'win': 'default',
                          'note': f"LINEUP for the kill on {k['kill']:.3f} (flash src {k['flash']}, {k['lineup']} s of lineup)"})
            hitshot = {'at': k['kill'], 'from': round(k['hit'], 3), 'grade': 'hot', 'win': 'default',
                       'note': ('DROP: ' if i == 0 else '') + f"KILL frame on the {'drop' if i == 0 else 'snare'} {k['kill']:.3f} (hit src {k['hit']})"}
            hitshot.update({'punch': 0.07, 'shake': 8} if i == 0 else {'punch': 0.05} if k.get('kind') in ('gg', 'inst') else {'punch': 0.035})
            if k['at'] >= k['kill'] - 0.04:   # instant kill on the cut: one shot only
                shots.pop(); hitshot['from'] = round(k['from'], 3); hitshot['at'] = k['at']
            if last:
                hitshot['fadeout'] = 0.5
                hitshot['note'] = 'ENDING: final blow on the snare -> YOU WON! banner; ' + hitshot['note']
            shots.append(hitshot)
        plan['kills'] = []
    for i, k in enumerate(plan['kills']):
        s = {'at': round(k['at'], 3), 'from': round(k['from'] - HALF, 3), 'grade': 'hot', 'win': 'default',
             'note': f"KILL on the hit {k['kill']:.3f} (shot src {k['shot']:.3f}, {'on the cut' if k['pre'] < 0.01 else 'one step after the cut'})"}
        if i == 0 and k['pre'] < 0.01:
            s.update(flash='white', flash_d=0.10, punch=0.06, shake=8)
            s['note'] = 'DROP: ' + s['note']
        elif i == 0:
            s['note'] = 'LINEUP into the DROP: ' + s['note']
        elif k['pre'] < 0.01:
            s.update(punch=0.035)
        if i == len(plan['kills']) - 1:
            s['fadeout'] = 0.5
            s['note'] = 'ENDING: the final blow -> YOU WON! banner; ' + s['note']
        shots.append(s)
    spec = {
        'name': f"Destiny No Land Beyond x {S['title']}", 'number': 10, 'anime': 'Destiny No Land Beyond', 'fps': 30,
        'workdir': 'work/amv10',
        'sources': {'main': f'src/{CLIP}'},
        'song': {'file': f"src/{S['file']}", 'start': 'SONG0', 'end': 'SONG_END'},
        'vars': {'SONG0': S['start'], 'HIT': S['drop'], 'SONG_END': S['end'] if key != 'cassette' else 106.10},
        # v3 (user): a tiny bit of film grain on everything (D1 is old and nostalgic now)
        'grades': {'calm': ['eq=contrast=1.02:saturation=0.78:gamma=0.95', GRAIN], 'build': ['eq=contrast=1.04:saturation=0.92', GRAIN],
                   'hot': ['eq=contrast=1.07:saturation=1.08', GRAIN]},
        'windows': {'default': [0, 103, 1920, 873]},
        'shots': shots,
        'lyrics': S['lyrics'],
        'text': {'style': 'destiny', 'sizes': {'XL': 104, 'L': 80, 'M': 60, 'S': 44}, 'tracking': 0.12, 'margin': 64,
                 'lead_frames': 2, 'in_frames': 4},
        'audio': {'fadein': 0.04, 'fade_out': S['fade'] if key != 'cassette' else [104.30, 106.10], 'fade_power': 0.9, 'lufs': -14, 'true_peak': -1},
        'output': {'final_name': f"Destiny No Land Beyond x {S['title']}.mp4"},
    }
    out = f'{R}/specs/amv10_{key}.yaml'
    with open(out, 'w') as f:
        f.write(f"# AMV #10: Destiny (No Land Beyond PvP montage) x \"{S['title']}\" (Midnight Coup). Generated by\n"
                f"# scripts/amv10_gen_specs.py from the kill plan; story read: clips/destiny-nlb-montage.md.\n"
                f"# Build: VER=v1 python -m amv build specs/amv10_{key}.yaml\n")
        yaml.safe_dump(spec, f, sort_keys=False, allow_unicode=True, width=140)
    print(out, len(shots), 'shots')
