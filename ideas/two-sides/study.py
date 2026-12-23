"""Reused discovery material. All signs are in the source's normalized reading order."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT/'data/raw/2026-12-13-two-sides'
SOURCE = ROOT/'data/normalized/lipi_observed_faces.jsonl'
EXCLUDED = {'3898.1','6000.1'}
FIXED = ('176','740','400')
THREE = ('033','700')


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def save(name, obj):
    f = HERE/name
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n'
    if '--check' in sys.argv:
        assert f.read_text(encoding='utf8') == s, f
    else:
        with f.open('x', encoding='utf8', newline='\n') as out:
            out.write(s)


def load():
    prev = json.loads((HERE.parent/'seven/observations.json').read_text(encoding='utf8'))
    assert digest(SOURCE) == prev['input_sha256']
    rows = [r for r in map(json.loads, SOURCE.read_bytes().splitlines()) if r['record_id'] not in EXCLUDED]
    assert len(rows) == len({r['record_id'] for r in rows}) == 5678
    return rows


def sign(r):
    return tuple(r['signs_reading_rtl'])


def ok(r):
    return r['complete_observed'] and r['single_line'] and not r['has_unknown_sign'] and r['direction'] in ('R/L','L/R')


def label(r):
    return r['source_cisi'] if r['source_cisi'] != '-' else 'record ' + r['object_family_id']


def families(rows):
    f = defaultdict(list)
    for r in rows:
        f[r['object_family_id']].append(r)
    return f


def tally(t):
    if len(t) == 2 and t[0].startswith('03') and t[0][-1] != '0' and t[1] == '700':
        return int(t[0][-1])
    return None


def scan(rows, mode):
    # Input normalizes the reading order even when original directions differ.
    # The 'flip' branch deliberately undoes that normalization as a stress test.
    def token(r):
        x = sign(r)
        if mode == 'flip' and r['direction'] == 'L/R':
            return x[::-1]
        return min(x,x[::-1]) if mode == 'undirected' else x
    def possible(a,b):
        for l,r in ((a,b),(b,a)):
            yield l+r
            if mode == 'undirected':
                yield l[::-1]+r
                yield l+r[::-1]
                yield l[::-1]+r[::-1]
    use = [r for r in rows if ok(r) and r['length'] >= 2 and
           (mode != 'rtl' or r['clean_rtl_singleline']) and
           (mode != 'body_complete' or r['metadata']['preservation'] == 'complete') and
           (mode != 'good' or r['metadata']['condition'] in ('Good','Fine'))]
    full = defaultdict(list)
    for r in use:
        full[token(r)].append(r)
    pairs = defaultdict(list)
    for ff in families(use).values():
        for a,b in combinations(ff,2):
            key = tuple(sorted((token(a),token(b))))
            pairs[key].append(a)
    found = []
    for (a,b), carriers in sorted(pairs.items()):
        for t in sorted(set(possible(a,b)) & full.keys()):
            src = [r for r in carriers if any(q['object_family_id'] != r['object_family_id'] for q in full[t])]
            dst = [q for q in full[t] if any(q['object_family_id'] != r['object_family_id'] for r in carriers)]
            if src and dst:
                found.append(dict(parts=[' '.join(a),' '.join(b)], joined=' '.join(t),
                    separate=sorted(set(label(r) for r in src)), joined_on=[label(r) for r in dst]))
    return dict(faces=len(use), comparisons=sum(map(len,pairs.values())), distinct_pairs=len(pairs), matches=found)


def common_suffix(rows):
    pairs = defaultdict(list)
    for ff in families([r for r in rows if ok(r) and r['length']>=2]).values():
        for a,b in combinations(ff,2):
            if sign(a) != sign(b):
                pairs[tuple(sorted((sign(a),sign(b))))].append(label(a))
    result = []
    for (a,b),long in pairs.items():
        for n in range(1,min(len(a),len(b))-1):
            if a[-n:] != b[-n:]:
                break
            shorter = tuple(sorted((a[:-n],b[:-n])))
            if shorter in pairs:
                result.append(dict(extended=long, base=pairs[shorter], suffix=' '.join(a[-n:])))
    return dict(distinct_unequal_pairs=len(pairs), shared_extensions=result)


def strict_pairs(rows):
    d = defaultdict(list)
    for ff in families(rows).values():
        if len(ff)!=2 or ff[0]['site']!='Harappa' or not ff[0]['object_type'].startswith('TAB:'):
            continue
        if not all(r['clean_rtl_singleline'] for r in ff) or sum(bool(tally(sign(r))) for r in ff)!=1:
            continue
        a,b = sorted(ff,key=lambda r:bool(tally(sign(r))))
        d[sign(a)].append((tally(sign(b)),a))
    def summary(entries):
        return dict(values=dict(sorted(Counter(n for n,_ in entries).items())),
                    carriers=sorted(label(r) for _,r in entries))
    variable = {t:v for t,v in d.items() if len({n for n,_ in v})>1}
    anchor = d[FIXED]
    def shapes(entries):
        return {k:summary([(n,r) for n,r in entries if (r['metadata']['shape']=='prism') == yes])
                for k,yes in [('prisms',True),('others',False)]}
    return dict(carriers=sum(map(len,d.values())), texts=len(d), repeated=sum(len(v)>1 for v in d.values()),
                multiple_values=len(variable), variable_examples=sorted([summary(v) for v in variable.values()],
                key=lambda x:x['carriers']), fixed_group=shapes(anchor), other_groups=shapes(
                   [(n,r) for k,v in d.items() if k!=FIXED for n,r in v]),
                fixed_good=summary([(n,r) for n,r in anchor if r['metadata']['condition']=='Good']),
                suspected_collision=[label(r) for n,r in anchor if r['metadata']['excavation-idno']=='2480'])


def all_counts(rows):
    # Count families once even where the same amount occurs on two faces.
    group = defaultdict(list)
    for ff in families(rows).values():
        if ff[0]['site']!='Harappa' or not any(ok(r) and sign(r)==FIXED for r in ff):
            continue
        marks = [tally(sign(r)) for r in ff if ok(r) and tally(sign(r))]
        if not marks:
            continue
        assert len(set(marks))==1
        prism = ff[0]['metadata']['shape']=='prism'
        group[('prism' if prism else 'other')+' '+str(marks[0])].append(label(ff[0]))
    return dict(group)


def alternatives(rows):
    # Under the null, keep the non-tally faces and permute tallies within
    # Harappa body classes preserving the length of the partner. The expected
    # number of hits sums marginal chances, without assuming independent rows.
    full = {sign(r) for r in rows if ok(r)}
    groups = defaultdict(list)
    for ff in families(rows).values():
        if len(ff)!=2 or ff[0]['site']!='Harappa' or not all(ok(r) and r['length']>=2 for r in ff):
            continue
        if sum(bool(tally(sign(r))) for r in ff)!=1:
            continue
        a,b = sorted(ff,key=lambda r:bool(tally(sign(r))))
        groups[a['object_type'],a['length']].append((sign(a),sign(b)))
    def compute(dedup):
        total = observed = 0
        exp = 0
        for v in groups.values():
            local = sorted(set(v)) if dedup else v
            def hit(x,y):
                return int(x+y in full or y+x in full)
            total += len(local)
            observed += sum(hit(a,b) for a,b in local)
            exp += sum(hit(a,d) for a,_ in local for _,d in local)/len(local)
        return dict(eligible=total,observed=observed,mean_reassignment=round(exp,4))
    return dict(by_object=compute(False),within_type_distinct=compute(True))


def rings(rows):
    # Independent side C tally, then audit by eye against views A, B and C bis.
    read = {352:3,353:3,354:3,356:3,357:3,361:3,362:2,854:2,978:3,979:3,982:3,983:3}
    photos = ROOT/'data/lipi/public/seal_images'
    out = []
    for ff in families(rows).values():
        r=ff[0]
        if r['site']!='Harappa' or r['symbol']!='Bult':
            continue
        hits=[tally(sign(q)) for q in ff if ok(q) and tally(sign(q))]
        if not hits:
            continue
        ident=label(r)
        available=(photos/(ident+'_C.jpg')).exists()
        n=read.get(int(ident.split('-')[1]))
        assert available==bool(n)
        out.append(dict(id=ident, strokes=hits[0], rings=n, suggested_by=ident in ['H-353','H-357'],
                        same_text=any(sign(q)==FIXED for q in ff)))
    return sorted(out,key=lambda c:c['id'])


def main():
    rows = load()
    analyses = {mode:scan(rows,mode) for mode in ['catalogue','undirected','flip','rtl','body_complete','good']}
    both = analyses['catalogue']
    assert (both['comparisons'],both['distinct_pairs'],len(both['matches']))==(558,387,3)
    assert {x['joined_on'][0] for x in both['matches']}=={'H-706','H-787','H-1862'}
    assert all('033 700' in x['parts'] for x in both['matches'])
    assert not analyses['rtl']['matches'] and not analyses['flip']['matches']
    double = common_suffix(rows)
    assert double['shared_extensions']==[dict(extended=['H-1862'],base=['H-1863'],suffix='033 700')]
    strict = strict_pairs(rows)
    assert (strict['carriers'],strict['texts'],strict['multiple_values'])==(194,128,15)
    result = dict(input_sha256=digest(SOURCE),exploratory=True, scoping=analyses, double=double,
                  restricted=strict,expanded_fixed=all_counts(rows),ring_audit=rings(rows),
                  quantity_permutation_expectation=alternatives(rows))
    save('tablets.json',result)


if __name__=='__main__':
    main()
