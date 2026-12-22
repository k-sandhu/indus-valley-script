"""Explore already-seen northern endings, with direction and preservation checks."""
from collections import defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'ideas/two-sides'))
from study import load, sign, label, digest, SOURCE, EXCLUDED  # noqa: E402


def detail(r):
    return [r['record_id'], label(r), r['site'], ' '.join(sign(r)), r['direction'],
            r['object_type'], r['metadata']['condition'], r['complete_observed']]


def south(r):
    return (r['region'] not in ('Other', 'Persian Gulf', 'Mesopotamia', 'Central Asia')
            and r['site'] not in ('Luristan', 'Susa', 'Tepe Yahya'))


def robust(r):
    return (r['clean_rtl_singleline'] and r['metadata']['condition'] in ('Good', 'Fair')
            and r['metadata']['complete'] == 'Y')


def occurrences(seq, pool):
    # An exact two-sign text is a different case from two final signs of a longer text.
    out = {}
    for r in pool:
        s = sign(r)
        for i in range(len(s) - len(seq) + 1):
            if s[i:i + len(seq)] != seq:
                continue
            if len(s) == len(seq):
                pos = 'whole'
            elif i == 0:
                pos = 'prefix'
            elif i + len(seq) == len(s):
                pos = 'suffix'
            else:
                pos = 'internal'
            out.setdefault(pos, {})[r['record_id']] = r
    return {pos: {'faces': len(rs),
                  'families': len({r['object_family_id'] for r in rs.values()}),
                  'records': list(rs)}
            for pos, rs in out.items()}


def specificity(pool):
    # Collapse repeated transcriptions of one ending per object family. Exclude
    # families with conflicting penultimate signs for a given terminal.
    by_terminal = defaultdict(lambda: defaultdict(set))
    for r in pool:
        s = sign(r)
        if len(s) > 2 and r['object_type'].startswith('SEAL:'):
            by_terminal[s[-1]][r['object_family_id']].add(s[-2])
    triples = {last: sorted(set.union(*groups.values()))
               for last, groups in by_terminal.items()
               if len(groups) == 3 and all(len(vals) == 1 for vals in groups.values())}
    pairs = {seq for r in pool if len(seq := sign(r)) == 2 and r['object_type'] == 'SEAL:S'}
    counts = {' '.join(seq): sum(seq[0] in vals for vals in by_terminal[seq[1]].values())
              for seq in sorted(pairs)}
    return {'three_family_terminals_with_predecessors': triples,
            'fixed_predecessor': sorted(s for s, vals in triples.items() if len(vals) == 1),
            'two_sign_square_seal_types': len(pairs),
            'seen_as_suffix_of_longer_seals': sum(n > 0 for n in counts.values()),
            'seen_in_at_least_three_longer_seal_families': sum(n >= 3 for n in counts.values()),
            'types_and_support': counts,
            'other_partners_after_003_in_final_pairs': sorted(
                s for s, groups in by_terminal.items()
                if s != '426' and any('003' in vals for vals in groups.values()))}


def main():
    rows = load()
    northern = [r for r in rows if r['region'] == 'Central Asia']
    southern = [r for r in rows if south(r)]
    strict = [r for r in southern if robust(r)]
    assert len(northern) == 3 and len(southern) == 5617
    out = {'source_sha256': digest(SOURCE), 'excluded': sorted(EXCLUDED),
           'explored_faces': len(rows), 'south': len(southern), 'strict_south': len(strict),
           'detail_fields': ['id', 'label', 'site', 'normalized_sequence', 'direction',
                             'type', 'condition', 'complete_observed'],
           '426_witnesses': [detail(r) for r in rows if '426' in sign(r)],
           'specificity_strict_south': specificity(strict), 'north': {}}
    for r in northern:
        s = sign(r)
        spans = [s[-k:] for k in range(2, len(s) + 1)] + [s[::-1]]
        sample = {'source': detail(r)}
        for key, pool in [('all', southern), ('strict', strict)]:
            sample[key] = {' '.join(seq): occurrences(seq, pool) for seq in spans}
        sample['best_suffix'] = max((seq for seq in spans[:-1]
                                    if 'suffix' in sample['all'][' '.join(seq)]),
                                    key=len, default=())
        if sample['best_suffix']:
            ids = sample['all'][' '.join(sample['best_suffix'])]['suffix']['records']
            sample['supports'] = [detail(q) for q in southern if q['record_id'] in ids]
        out['north'][r['site']] = sample
    content = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
    path = HERE / 'endings.json'
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf8') == content
    else:
        with path.open('x', encoding='utf8', newline='\n') as f:
            f.write(content)


if __name__ == '__main__':
    main()
