"""Google Drive downloads by file id (AMV CONTENT must be "Anyone with the link can view").

python -m amv fetch ID DEST                 any file by id
python -m amv fetch song NAME DESTDIR       a Midnight Coup WAV (Cassette, Hanging by a Thread, Shine, Silk, Waterfall)
python -m amv fetch lyrics NAME DESTDIR     the song's lyrics .md
python -m amv fetch notes DESTDIR           README + guides from Project files

Clip ids: look them up with the Drive connector (search_files: parentId = AMV Clips folder below).
Uploads: the Drive connector's create_file caps uploads from the cloud at ~10 MB. Bigger finals go through the
user's computer (Remote Control) into their Google Drive sync folder - see CLAUDE.md.
"""
import os, sys, subprocess

FOLDERS = {
    'AMV CONTENT': '1OmDJaRekgP-Mh7A2V9yG8JCTask2nWRg',
    'Project files': '1BHFdAoyXTs_2QZoqJNFoFVgRFwd-a2aB',
    'Midnight Coup Songs': '1dIbSP_6008m_HZ0pv8y6eEUKkbrmBSPa',
    'Lyrics': '1voqfqxDuCK30Lpoxnr4W17R8zzR0Laez',
    'AMV Clips': '1Nc9zVbWFgfbEBG0nVcenZnKCcK_JfIrM',
    'AMV References': '184pkvn_4MVx39m0n8nS9MnO-ze7_a1Vu',
    'FINISHED AMV': '1KODkAUKqz4wEinkocy6sNmYCOUCHy2hK',
}
SONGS = {   # WAVs, 48 kHz
    'Cassette': '1_uRLnGHAHA4WyDKgPOjTcW4Nb1tBIn6Z',
    'Hanging by a Thread': '1HEuJ5UBSd_AhpQfRhsSfYnRGij-XW0AZ',
    'Shine': '1mmouk1TzRJOGdiGyUfEs71v78DTXb98u',
    'Silk': '1Xan7t3Mdw_hxBsNVwEK0B8V_Ks6cx6_2',
    'Waterfall': '1NbiKpEXK4lruoIpuoMjIYWUadzCqDAeZ',
}
LYRICS = {
    'Cassette': '1RCphmUT8jH5hJ3wgpXnKFRm5UzITcn6v',
    'Hanging by a Thread': '1qd-XyRgSvhwdVrQFsV9-LNC-m02Nr4zN',
    'Shine': '1Pm3wlbjD1xTMdssZFMX69rIHS2lmNvTI',
    'Silk': '1-6roHIxNVXwRk1CUEY9pE4YH__VAG8ab',
    'Waterfall': '1em8THST9-QD52WvvTi-D81mDisTNkXiJ',
}
NOTES = {   # Project files (current versions)
    'README.md': '1Q1BgPoTP2N8fs44gnQlGYBlmx5s_tmx8',
    'amv-05-guide.md': '1BY9YeB5pZ-s4tpPySH2qFmE0o1_U6ArO',
}
CLIPS_USED = {   # sources of finished AMVs (for re-cuts)
    '#1/#8 Kizumonogatari sunrise (Tekketsu)': '1xHt3cGTPHahghMwTxAmtABWrFV2wlN4P',
    '#4 Evangelion ep19 berserk': '1btxLgO0Kdjk-6frAD2UCTiK9FVqCKDFA',
    '#5 D cyberpunk edgerunner 2 ending.mp4': '1bdAyNE4PgJ09MNoBCAx4783ovJnNYEB-',
    '#5 D (David) scene pack': '1l_FM1NDABQONU3M5FIVeT3CEOKUzVS7K',
}


def fetch(file_id, dest):
    os.makedirs(os.path.dirname(os.path.abspath(dest)) or '.', exist_ok=True)
    url = f"https://drive.usercontent.google.com/download?id={file_id}&export=download&confirm=t"
    subprocess.run(['curl', '-sSLf', '--retry', '4', '-o', dest, url], check=True)
    with open(dest, 'rb') as f:
        head = f.read(512)
    if head.lstrip().lower().startswith((b'<!doctype html', b'<html')):
        os.remove(dest)
        raise SystemExit(f"Drive returned an HTML page for {file_id}: the file isn't link-shared. "
                         "Ask the user to set AMV CONTENT to 'Anyone with the link can view', or use the Drive connector.")
    print('fetched', dest, os.path.getsize(dest), 'bytes')
    return dest


def _match(table, name):
    for k, v in table.items():
        if k.lower() == name.lower(): return k, v
    raise SystemExit(f"unknown name {name!r}; known: {', '.join(table)}")


def main(argv):
    if not argv: print(__doc__); return
    kind = argv[0]
    if kind == 'song':
        k, i = _match(SONGS, argv[1]); fetch(i, os.path.join(argv[2], f'{k}.wav'))
    elif kind == 'lyrics':
        k, i = _match(LYRICS, argv[1]); fetch(i, os.path.join(argv[2], f'{k}.md'))
    elif kind == 'notes':
        for k, i in NOTES.items(): fetch(i, os.path.join(argv[1], k))
    else:
        fetch(argv[0], argv[1])


if __name__ == '__main__':
    main(sys.argv[1:])
