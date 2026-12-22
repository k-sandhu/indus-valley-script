"""Which individual signs can replace a pair while every other sign stays fixed?"""
from collections import Counter, defaultdict
from itertools import product
import hashlib
import json
from compare import INPUT, EXCLUDE, HERE, save, signs

SEVEN = ('017', '585')
FISH = ('235',)
NEW = ['861 002 017 585 840 032 740', '017 585 032 877 740']


def scan(rows, show=False):
    labels = defaultdict(list)
    for row in rows:
        labels[signs(row)].append(row['record_id'])
    # Index ordered flanks, including the empty left or right flank.
    # Keep every other sign exactly as transcribed. Require at least one.
    frames = defaultdict(lambda: {1: set(), 2: set()})
    for t in labels:
        for width in (1, 2):
            for i in range(len(t) - width + 1):
                key = t[:i], t[i + width:]
                if any(key):
                    frames[key][width].add(t[i:i + width])
    hits = defaultdict(list)
    for f, parts in frames.items():
        for k in product(parts[2], parts[1]):
            hits[k].append(f)
    examples = []
    for left, right in sorted(hits[SEVEN, FISH], key=lambda x: len(x[0] + x[1])):
        examples.append(dict(before=' '.join(left), after=' '.join(right),
                             pair_records=labels[left + SEVEN + right],
                             single_records=labels[left + FISH + right],
                             alternative_singles=sorted(x[0] for x in frames[left, right][1])))
    # Check every replacement of interest by direct lookup without the frame index.
    direct = Counter()
    for t in labels:
        for i in range(len(t) - 1):
            if t[i:i+2] == SEVEN and len(t) > 2:
                for u in labels:
                    if len(u) == len(t)-1 and u[:i] == t[:i] and u[i+1:] == t[i+2:]:
                        direct[u[i]] += 1
    assert direct == {b[0]: len(v) for (a, b), v in hits.items() if a == SEVEN}
    out = dict(distinct=len(labels), examples=examples)
    for name, keep in [('all', lambda a,b: True), ('two_or_more_fixed', lambda a,b: len(a+b) >= 2),
                       ('both_flanks', lambda a,b: a and b)]:
        matches = {k: [f for f in vv if keep(*f)] for k,vv in hits.items()}
        counts = Counter(len(v) for v in matches.values() if v)
        repeat = {b[0]: len(v) for (a,b),v in matches.items() if a == SEVEN and len(v) > 1}
        out[name] = dict(target_contexts=len(matches[SEVEN,FISH]),
                         single_sign_options=sum(a == SEVEN and bool(v) for (a,b),v in matches.items()),
                         repeated_with_017_585=repeat, whole_inventory_by_context_count=counts,
                         three_different_nonempty_right_flanks=sum(
                             len({b for a,b in v if b}) >= 3 for v in matches.values()))
    if show:
        out['following_017_585'] = Counter(' '.join(t[i+2:]) for t in labels
                                          for i in range(len(t)-1) if t[i:i+2] == SEVEN)
        out['following_017_575'] = Counter(' '.join(t[i+2:]) for t in labels
                                          for i in range(len(t)-1) if t[i:i+2] == ('017','575'))
    return out


def main():
    raw = INPUT.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == json.loads((HERE/'observations.json').read_text(encoding='utf8'))['input_sha256']
    data = [r for r in map(json.loads, raw.splitlines()) if r['record_id'] not in EXCLUDE]
    rows = [r for r in data if r['clean_rtl_singleline']]
    results = {'all': scan(rows, True),
               'without_Ropar': scan([r for r in rows if r['object_family_id'] != '3872']),
               'seals': scan([r for r in rows if r['object_type'].startswith('SEAL:')]),
               'omit_H_1048': scan([r for r in rows if r['record_id'] != '3925.1'])}
    labels = {k for eg in results['all']['examples'] for k in eg['pair_records'] + eg['single_records']}
    ids = {r['record_id']: r for r in rows}
    assert [len(results[k]['examples']) for k in results] == [3,3,1,2]
    assert signs(ids['3513.1'])[1:] == signs(ids['3925.1'])[1:]
    projected = {t: [r['record_id'] for r in data if t in ' '.join(signs(r))] for t in NEW}
    assert not any(projected.values())
    save(HERE/'swaps.json', dict(input_sha256=digest, scope='post hoc exact replacements', results=results,
        catalogue={k: [ids[k]['source_cisi'],ids[k]['site'],ids[k]['object_type']] for k in labels},
        proposed_unseen_sequences_and_current_matches=projected))


if __name__ == '__main__':
    main()
