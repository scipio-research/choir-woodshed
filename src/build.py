#!/usr/bin/env python3
"""Builds the Woodshed site: a home page and one self-contained practice page per song.

    python3 src/build.py               writes into site/
    python3 src/build.py --out DIR     writes into DIR

Edit the sources below and run this; do not edit the built pages.

    engine.html          the practice page, shared by every song
    home.html            the home page
    catalog.json         the sets of songs, in the order shown. Each set has: id (its folder in songs/), title,
                         prefix (put before the file name of each of its pages), suffix (added to the browser
                         tab title), credit (HTML for the foot of its pages and of the home page)
    songs/<set>/*.json   the music, one file per song, shown in file-name order
    logo.png
    moved.html           not built: a forwarding page for an address a practice page used to have

Song format: id, no (number in the score, or null), title, file (name of its page), first (printed number of
the first bar), ts ([beats, unit]), lens (length of each bar in quarter notes), tempi ([bar, offset in quarter
notes, number, unit, word, 1 if the number is printed in the score]), sections ([name, from bar, to bar]),
letters ([bar, rehearsal letter]), tail ([from, to] bars left out after the last sung bar, or null), voices.
Each voice has a clef and one {k: key signature, ev: [...]} per bar; a note is {d: length in quarter notes,
m: [MIDI], n: [name], dd: [staff position], a: [accidental shown], l: syllable, h: 1 if a hyphen follows,
tie: 1, f: 1 for a pause, t3: 1 for a triplet note}; {d, r: 1} is a rest.

A note may also have tr: 1 for a trill.

A song may also have: what ("song", "air" or "recitative" where the wording should not say "chorus"), metres
([bar, beats, unit] wherever the metre changes after the start), texts ([bar, offset in quarter notes, words]
printed over the staff that are not tempos, such as "ad lib." or "Fine"), credit (HTML for the foot of its
page, where the credit of its set does not fit), beams ("beat" to beam notes by
the beat only), bpmRange ([slowest, fastest] for the tempo control), old (names of records an earlier page saved
its settings and test history under, taken over once), and rec, which switches on singing along with the
singer's own copy of a recording: name, title, source (wording), store (name the chosen file is kept under on
the singer's device), bpm, map ([score beat, seconds into the recording]), fp (fingerprint used to recognise
and line up the file). The recording itself is never part of the song file.

In the built pages a song's id is "<set id>-<id>", which is also the name its saved settings are kept under.
"""
import argparse
import base64
import json
from pathlib import Path

SRC = Path(__file__).resolve().parent


def put(text, mark, value):
    start, end = f'/*{mark}*/', '/*END*/'
    i = text.index(start)
    j = text.index(end, i) + len(end)
    return text[:i] + json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + text[j:]


def swap(text, mark, value):
    assert mark in text, mark
    return text.replace(mark, value)


def check(song):
    """Every voice has every bar, and every bar is exactly as long as the song says."""
    for name, voice in song['voices'].items():
        assert len(voice['bars']) == len(song['lens']), (song['id'], name, 'number of bars')
        for i, (length, bar) in enumerate(zip(song['lens'], voice['bars'])):
            assert abs(sum(e['d'] for e in bar['ev']) - length) < 1e-9, (song['id'], name, 'bar', song['first'] + i)


def part_facts(song, voice):
    """How many notes the part sings (tied notes count once) and the bar of its first note."""
    notes, first, tied = 0, None, None
    for i, bar in enumerate(voice['bars']):
        for e in bar['ev']:
            if e.get('r'):
                tied = None
                continue
            if tied != e['m']:
                notes += 1
                if first is None:
                    first = song['first'] + i
            tied = e['m'] if e.get('tie') else None
    return {'notes': notes, 'first': first}


def load():
    catalog = json.loads((SRC / 'catalog.json').read_text(encoding='utf8'))
    sets = []
    for st in catalog['sets']:
        songs = [json.loads(p.read_text(encoding='utf8')) for p in sorted((SRC / 'songs' / st['id']).glob('*.json'))]
        for s in songs:
            check(s)
            s['id'] = f"{st['id']}-{s['id']}"
            s['file'] = st['prefix'] + s['file']
        if songs:
            sets.append((st, songs))
    everything = [s for _, songs in sets for s in songs]
    for key in ('id', 'file'):
        assert len({s[key] for s in everything}) == len(everything), f'two songs share one {key}'
    assert all(s['file'] != 'index.html' for s in everything)
    return sets


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', type=Path, default=SRC.parent / 'site', help='folder to write the pages into (default: site/)')
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)

    sets = load()
    logo = 'data:image/png;base64,' + base64.b64encode((SRC / 'logo.png').read_bytes()).decode()
    engine = (SRC / 'engine.html').read_text(encoding='utf8')
    menu = [{'set': st['id'], 'setTitle': st['title'], 'id': s['id'], 'no': s['no'], 'title': s['title'], 'file': s['file']}
            for st, songs in sets for s in songs]

    for st, songs in sets:
        for s in songs:
            page = swap(engine, '__PAGETITLE__', s['title'] + (f" ({st['suffix']})" if st['suffix'] else ''))
            page = swap(page, '__LOGO__', logo)
            credit = s.get('credit', st['credit'])
            page = swap(page, '<footer>__CREDIT__</footer>', f"<footer>{credit}</footer>" if credit else '')
            page = put(put(page, 'SONG', s), 'SONGS', menu)
            (out / s['file']).write_text(page, encoding='utf8')
            print(f"{s['file']}  {len(page) // 1024} KB")

    catalog = {'sets': [{
        'id': st['id'], 'title': st['title'], 'credit': st['credit'],
        'songs': [{'id': s['id'], 'no': s['no'], 'title': s['title'], 'file': s['file'],
                   'first': s['first'], 'last': s['first'] + len(s['lens']) - 1, 'ts': s['ts'],
                   'tempo': s['tempi'][0][2:5], 'rec': bool(s.get('rec')), 'what': s.get('what'),
                   'metres': list(dict.fromkeys(f'{n}/{u}' for n, u in [s['ts']] + [m[1:] for m in s.get('metres', [])])),
                   'parts': {name: part_facts(s, v) for name, v in s['voices'].items()}} for s in songs],
    } for st, songs in sets]}
    home = put(swap((SRC / 'home.html').read_text(encoding='utf8'), '__LOGO__', logo), 'CATALOG', catalog)
    (out / 'index.html').write_text(home, encoding='utf8')
    print(f"index.html  {len(home) // 1024} KB")


if __name__ == '__main__':
    main()
