"""Replay the four-figure source audit on previously exposed rows and two plate scans."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import json
import re
import sys

import fitz  # PyMuPDF, read native scanned pixels only

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'ideas/two-sides'))
from study import EXCLUDED, SOURCE, families, label, load, ok, sign  # noqa: E402

RAW = 'data/raw/2026-12-13-four-figures/'
OLD = 'data/raw/2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/'
FILES = {
    'Marshall III IGNCA': 'data/raw/2026-10-21-town-axes/plan-A/downloads/marshall1931v3/48270.pdf',
    'Marshall III DLI': RAW + 'ma3b.pdf',
    'Marshall II': RAW + 'ma2.pdf',
    'HARP 1990': RAW + 'h90.pdf',
    'HARP 1994–95': RAW + 'hrt95.pdf',
    'CISI I': 'research/literature/sources/joshi_parpola_1987_cisi1.pdf',
    'CISI II': OLD + 'cisi2-archive.pdf',
    'Helsinki 1979': 'research/corpus/primary/koskenniemi_parpola1979.pdf',
    'Mahadevan 1977': OLD + 'mahadevan1977-full.pdf',
    'Parpola 2020': 'research/corpus/primary/parpola2020_bone_rods.pdf',
    'Kenoyer and Meadow': 'research/corpus/primary/kenoyer_meadow2010_inscribed_objects.pdf',
    'CISI I basic data': 'data/raw/2026-10-13-cisi-basic-data-full/assembled/cisi1-basic-data.jsonl',
    'CISI II basic data': 'data/raw/2026-10-13-cisi-basic-data-full/assembled/cisi2-basic-data.jsonl',
    'Older field match': 'experiments/2026-10-13-mackay-marshall-tables/run-2026-10-13/row-dispositions.csv',
    'Discovery loader': 'ideas/two-sides/study.py',
    'Lipi': str(SOURCE.relative_to(ROOT).as_posix()),
}
NUM = {f'{i:03}' for i in [*range(1, 10), *range(31, 40)]}
FIG = {'090', '097', '110'}
BANNER = ('415', '220', '520')


def save(name, value):
    path = HERE / name
    data = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf8') == data, name
    else:
        with path.open('x', encoding='utf8', newline='\n') as fp:
            fp.write(data)
    print(name, sha256(data.encode()).hexdigest())


def source_index():
    files = {}
    for key, source in FILES.items():
        path = ROOT / source
        entry = {'path': source, 'bytes': path.stat().st_size,
                 'sha256': sha256(path.read_bytes()).hexdigest()}
        if source.startswith(RAW):
            record = json.loads(path.with_suffix('.json').read_text(encoding='utf8'))
            assert record['sha256'] == entry['sha256'] and record['logical'] == source
            entry.update({k: record[k] for k in ['url', 'physical', 'date']})
        files[key] = entry
    return files


def native(key):
    with fitz.open(ROOT / FILES[key]) as pdf:
        image, = pdf[205].get_images()
        p = fitz.Pixmap(pdf, image[0])
        return p


def dips(p, a, b, channel, minimum):
    # Average native intensity across x=[a,b). Record local minima and
    # contrast against both shoulders in a three-pixel neighbourhood.
    v = {y: sum(p.pixel(x, y)[channel] for x in range(a, b)) / (b-a)
         for y in range(921, 989)}
    marks = []
    for y in range(927, 986):
        if min(v[y-k] for k in (-2, -1, 1, 2)) <= v[y]:
            continue
        depth = min(max(v[y-k] for k in (1, 2, 3)), max(v[y+k] for k in (1, 2, 3))) - v[y]
        if depth >= minimum:
            marks.append([y, round(depth, 2)])
    return marks


def runs(p, a, b, percent):
    # Native bilevel scan. Return inclusive y intervals with this proportion
    # of dark pixels, discarding tiny runs shorter than three pixels.
    bar = ''.join('1' if 100 * sum(p.pixel(x, y)[0] == 0 for x in range(a, b))
                  >= percent*(b-a) else '0' for y in range(2807, 2968))
    return [[2807 + m.start(), 2806 + m.end()] for m in re.finditer('1{3,}', bar)]


def plate():
    p, q = native('Marshall III IGNCA'), native('Marshall III DLI')
    assert (p.width, p.height, p.n) == (867, 1161, 3)
    assert (q.width, q.height, q.n) == (2646, 3516, 1)
    out = {'IGNCA': {}, 'DLI': {}, 'IGNCA_sensitivity': [], 'DLI_sensitivity': []}
    for a, b in [(474, 485), (517, 520), (521, 524), (526, 534), (534, 542), (542, 550)]:
        out['IGNCA'][f'{a}-{b}'] = dips(p, a, b, 1, 25)
    for a in (1600, 1620, 1640, 1660):
        out['DLI'][f'{a}-{a+20}'] = runs(q, a, a+20, 60)
    # The windows were chosen after seeing the scans. Include context above.
    for a in (526, 534, 542):
        for channel in range(3):
            for minimum in (20, 30, 40):
                centres = [y for y, _ in dips(p, a, a+8, channel, minimum) if 927 <= y <= 961]
                out['IGNCA_sensitivity'].append([a, channel, minimum, centres])
    for a in (1620, 1640, 1660):
        for percent in (50, 60, 70):
            plausible = [[y, z] for y, z in runs(q, a, a+20, percent) if 2819 <= y <= 2898]
            out['DLI_sensitivity'].append([a, percent, plausible])
    for k in ('IGNCA', 'DLI'):
        out[k+'_counts'] = dict(Counter(str(len(x[-1])) for x in out[k+'_sensitivity']))
    return out


def face(r):
    return [r['record_id'], label(r), ' '.join(sign(r)), r['direction'],
            r['object_type'], r['metadata']['condition']]


def object_card(g):
    m = g[0]['metadata']
    return {'faces': [face(r) for r in g], 'metadata': {
        k: m[k] for k in ['excavation-idno', 'area-section', 'material', 'shape',
                           'cross-section', 'horizontal(mm)', 'vertical(mm)', 'thickness(mm)']}}


def joins(rows, groups):
    rods = [r for r in rows if r['object_type'] == 'ROD' and ok(r) and len(sign(r)) >= 4]
    tabs = [g for g in groups.values() if len(g) == 2 and all(ok(r) and
            r['object_type'] in ('TAB:I', 'TAB:B') and len(sign(r)) >= 2 for r in g)]
    out = {'rods': [face(r) for r in rods], 'distinct_rods': len({sign(r) for r in rods}),
           'eligible_tablets': len(tabs), 'matches': {}}
    for first in ['034', '033']:
        for short in [False, True]:
            for trim in [False, True]:
                k = '_'.join([first, 'pair' if short else 'literal', 'trim' if trim else 'keep'])
                hits = []
                for g in tabs:
                    for a, b in permutations(g):
                        pieces = []
                        for r in [a, b]:
                            s = sign(r)
                            if trim and s[-1] == '400':
                                s = s[:-1]
                            if short and s[:2] == (('004' if first == '034' else '003'), '700'):
                                s = (first,) + s[1:]
                            pieces.append(s)
                        if min(map(len, pieces)) < 2:
                            continue
                        for rod in rods:
                            target = sign(rod)
                            if label(rod) == 'M-2104':
                                assert target == ('034', '700', '097', '151')
                                target = (first,) + target[1:]
                            if pieces[0] + pieces[1] == target:
                                hits.append([label(rod), label(a), a['record_id'], b['record_id'],
                                             ' '.join(pieces[0]), ' '.join(pieces[1])])
                out['matches'][k] = hits
    return out


def scan():
    rows = load()
    groups = families(rows)
    out = {'exposed': len(rows), 'excluded': sorted(EXCLUDED), 'families': len(groups),
           'face_fields': ['record', 'label', 'normalized', 'direction', 'type', 'condition'],
           'joins': joins(rows, groups)}
    out['fixed_group'] = {k: object_card(g) for k, g in groups.items()
                          if any(sign(r) == BANNER for r in g)}
    out['other_figure_codes'] = [object_card(g) for g in groups.values()
                                 if any(sign(r) in [('090', '700'), ('700', '090'), ('110',)]
                                        for r in g) and all(sign(r) != BANNER for r in g)]
    out['004_and_V'] = [object_card(g) for g in groups.values()
                        if any({'700', '004'} <= set(sign(r)) for r in g)]
    out['number_V_figure'] = [face(r) for r in rows if '700' in sign(r)
                              and FIG.intersection(sign(r)) and NUM.intersection(sign(r))]
    out['adjacent_097_151'] = [face(r) for r in rows if '097 151' in ' '.join(sign(r))]
    out['shape_control'] = {}
    for n in ('004', '034', '003', '033'):
        cases = [r for r in rows if r['object_type'] == 'TAB:B' and
                 sign(r) in [(n, '700'), ('700', n)]]
        out['shape_control'][n] = {'forms': dict(Counter(r['metadata']['shape'] for r in cases)),
                                   'cases': [face(r) for r in cases]}
    out['HARP_22'] = [face(r) + [r['metadata']['excavation-idno']] for r in rows
                      if r['site'] == 'Harappa' and 'Figure 22.' in r['metadata']['excavation-idno']]
    out['control_objects'] = [object_card(g) for g in groups.values()
                              if label(g[0]) in {'H-1867', 'H-1868', 'H-1869', 'H-1908', 'H-2145',
                                                 'M-2104', 'M-2107', 'M-2108', 'M-2109'}]
    return out


if __name__ == '__main__':
    save('sources.json', source_index())
    save('traces.json', plate())
    save('comparisons.json', scan())
