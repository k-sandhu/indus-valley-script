"""Exploratory follow-up to endings.py. Broader preservation filter, graphic and contact checks."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import endings as base

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RACK = ('422', '423', '424', '426')  # working pool for Helsinki crosswalk, after inspecting plates
COMMON = ('255', '435', '690', '740')


def clean(r):
    return (r['clean_rtl_singleline'] and r['metadata']['complete'] == 'Y'
            and r['metadata']['condition'].strip().casefold() in {'fine', 'good', 'fair'})


def matches(r, values):
    return any(x in values for x in base.sign(r))


def pooled(r):
    return tuple('R' if x in RACK else x for x in base.sign(r))


def main():
    rows = base.load()
    south = [r for r in rows if base.south(r)]
    strict = [r for r in south if clean(r)]
    northern = [r for r in rows if r['region'] == 'Central Asia']
    yahya, = [r for r in rows if r['site'] == 'Tepe Yahya']
    assert base.sign(yahya) == ('000', '095', '002')
    pairs = [r for r in northern if len(base.sign(r)) == 2]
    gonur, = [r for r in northern if len(base.sign(r)) > 2]
    spans = [base.sign(r) for r in pairs] + [base.sign(gonur)[-4:], base.sign(gonur)[-3:]]
    counts = {' '.join(seq): base.occurrences(seq, strict) for seq in spans}
    prefix = base.occurrences(COMMON, south)
    tagged = {i for k in ('whole', 'prefix') for i in prefix[k]['records']}
    series = {r['object_family_id'] for r in south if r['record_id'] in tagged}
    controls = {' '.join(seq): base.occurrences(seq, south) for seq in [
        ('095',), ('095', '002'), ('002', '095'), ('817', '013'), ('692', '060')]}
    hits = [r for r in south if len(pooled(r)) > 2 and pooled(r)[-2:] == ('003', 'R')]
    by_graph = {}
    for n in map(str, range(420, 430)):
        by_graph[n] = []
        for r in rows:
            s = base.sign(r)
            for i, code in enumerate(s):
                if code != n:
                    continue
                by_graph[n].append([r['record_id'], base.label(r), s[i-1] if i else 'START',
                                    'terminal' if i == len(s)-1 else 'nonterminal'])
    out = {'source_sha256': base.digest(base.SOURCE), 'excluded': sorted(base.EXCLUDED),
           'exposed': len(rows), 'south': len(south), 'strict': len(strict),
           'new_condition_filter_including_fine': counts, 'strict_specificity': base.specificity(strict),
           'yahya': base.detail(yahya), 'controls': controls, 'codes_420_to_429': by_graph,
           'pooled_codes': RACK, 'all_longer_south_003_R_endings': [base.detail(r) for r in hits],
           'strict_longer_south_003_R_endings': [base.detail(r) for r in hits if clean(r)],
           '255_435_690_740': prefix,
           'whole_and_prefix_objects': [base.detail(r) for r in south if r['object_family_id'] in series]}
    path = HERE / 'bridges.json'
    content = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf8') == content
    else:
        with path.open('x', encoding='utf8', newline='\n') as f:
            f.write(content)


if __name__ == '__main__':
    main()
