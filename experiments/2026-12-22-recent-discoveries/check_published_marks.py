"""Recount two published claims on the local copy of the ICIT-derived text file.

1. Raj 2026 (v0.7, register M9): signs 840, 061 and 705/706 are commoner on
   bangles or copper tablets than elsewhere. Does this hold when identical texts
   count once, and which texts carry the signs?
2. Gokhale & Ameri 2026, note 18: seal sign sequences hardly overlap with those
   on other objects, whichever way the seals are read. Complete texts of two or
   more signs only.

Exploratory. It reads full-corpus counts for these pairs, so they are spent.
Run from the repository root: python experiments/2026-12-22-recent-discoveries/check_published_marks.py
"""
import csv, glob, json, re
from collections import Counter, defaultdict
from math import comb

PATH = sorted(glob.glob('data/lipi/src/assets/data/inscriptions.csv'))[0]
rows = list(csv.DictReader(open(PATH, encoding='utf-8-sig')))

def signs(r):
    return tuple(s for s in re.findall(r'\d{3}', r['text']) if s not in ('000', '999'))

def fisher(a, n1, b, n2):
    """One-sided P(X >= a) for a of n1 against b of n2."""
    k, n = a + b, n1 + n2
    return sum(comb(k, i) * comb(n - k, n1 - i) for i in range(a, min(k, n1) + 1)) / comb(n, n1)

out = {'source': PATH.replace('\\', '/'), 'rows': len(rows), 'marks': {}, 'overlap': {}}
for name, marks, cls in [('840 on bangles', {'840'}, 'BNGL'), ('061 on copper tablets', {'061'}, 'TAB:C'),
                         ('705/706 on copper tablets', {'705', '706'}, 'TAB:C')]:
    res = {}
    inside = [r for r in rows if r['type'] == cls]
    other = [r for r in rows if r['type'] != cls]
    a, b = sum(bool(marks & set(signs(r))) for r in inside), sum(bool(marks & set(signs(r))) for r in other)
    res['every copy'] = dict(hit=a, n=len(inside), other_hit=b, other_n=len(other), p=fisher(a, len(inside), b, len(other)))
    di, do = {signs(r) for r in inside} - {()}, {signs(r) for r in other} - {()}
    a, b = sum(bool(marks & set(t)) for t in di), sum(bool(marks & set(t)) for t in do)
    res['distinct texts'] = dict(hit=a, n=len(di), other_hit=b, other_n=len(do), p=fisher(a, len(di), b, len(do)))
    c, where = Counter(), defaultdict(set)
    for r in inside:
        if marks & set(signs(r)):
            c[r['text']] += 1; where[r['text']].add(r['site'])
    res['texts'] = [dict(text=t, copies=n, sites=sorted(where[t])) for t, n in c.most_common()]
    out['marks'][name] = res

full = [r for r in rows if r['complete'] == 'Y' and '/' not in r['text'] and len(signs(r)) >= 2 and '000' not in r['text']]
def cls(r):
    t = r['type']
    return 'seal' if t.startswith('SEAL') else 'sealing' if t.startswith('TAG') else 'moulded or incised tablet' if t in ('TAB:B', 'TAB:I') else \
        'copper tablet' if t == 'TAB:C' else 'pottery' if t.startswith('POT') else 'other'
by = defaultdict(set)
for r in full: by[cls(r)].add(signs(r))
seals = by['seal']; rev = {t[::-1] for t in seals}
for c in ('sealing', 'moulded or incised tablet', 'copper tablet', 'pottery'):
    for m in (2, 3):
        o = {t for t in by[c] if len(t) >= m}
        out['overlap'][f'{c}, {m}+ signs'] = dict(distinct=len(o), same_order_as_a_seal=len(o & seals), reversed_order=len(o & rev))
out['overlap']['distinct seal texts'] = len(seals)
json.dump(out, open('experiments/2026-12-22-recent-discoveries/published-marks.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
