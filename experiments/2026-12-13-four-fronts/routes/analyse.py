"""Exact position permutations and graphic-class inputs on exposed signs only."""
from collections import Counter, defaultdict
from itertools import permutations
from math import factorial
from pathlib import Path
import json, sys, platform
from fractions import Fraction
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'ideas/two-sides'))
from study import load,ok,sign,digest,SOURCE
OLD=ROOT/'ideas/six-fronts/crossings.json'
RAW=ROOT/'data/raw/2026-12-13-four-routes'
REGIONS={'Inter-Riverine','Lower Indus','Gujarat/Kutch','Eastern Headwaters','Upper Indus'}
FIG={'090','091','093'}
SQUARE='SEAL:S'
ROUND='SEAL:C'


def write(path,body):
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf8')==body, path
    else:
        with path.open('x',encoding='utf8',newline='\n') as out:out.write(body)


def dump(path,data):
    write(path,json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+'\n')


def graph_inputs(rows):
    selected=[r for r in rows if r['object_type'] in {SQUARE,ROUND} and
              r['site']!='Unknown' and r['record_id'] not in ('5228.1','5230.1')
              and sum(z not in ('000','999') for z in sign(r))>=2]
    # Join overlapping family numbers, CISI aliases, and complete normalized lines.
    groups={}
    def find(k):
        groups.setdefault(k,k)
        while k!=groups[k]:
            groups[k]=groups[groups[k]]; k=groups[k]
        return k
    for r in selected:
        f='f'+r['object_family_id']
        keys=[f]
        if r['source_cisi'] not in ('','-','--','?'): keys.append('id'+r['source_cisi'])
        if r['complete_observed'] and not r['has_unknown_sign'] and r['single_line']:
            keys.append('t'+' '.join(sign(r)))
        for k in keys:
            a,b=find(f),find(k)
            groups[max(a,b)]=min(a,b)
    by=defaultdict(list)
    for r in selected:by[find('f'+r['object_family_id'])].append(r)
    obs=[];closure={}
    for group,rs in sorted(by.items()):
        closure[group]=[r['record_id'] for r in rs]
        if len({r['object_type'] for r in rs})!=1:continue
        z=sorted({s for r in rs for s in sign(r)}-{'000','999'})
        obs.append(dict(component=group,signs=z,properties=dict(round=int(rs[0]['object_type']==ROUND))))
    freq=Counter(s for r in obs for s in r['signs'])
    mapping={s:('figure' if s in FIG else 'other') for s,n in freq.items() if n>=2}
    dump(RAW/'objects.json',obs);dump(RAW/'closure.json',closure);dump(RAW/'map.json',mapping)
    counts={}
    for shape in (0,1):
        subset=[r['signs'] for r in obs if r['properties']['round']==shape]
        counts[['square','round'][shape]]=dict(groups=len(subset),
            any_figure=sum(bool(FIG.intersection(t)) for t in subset),
            by_sign={s:sum(s in t for t in subset) for s in sorted(FIG)})
    return dict(selected_faces=len(selected),groups=len(by),mixed_omitted=len(by)-len(obs),
                eligible=len(mapping),included_figures=sorted(FIG.intersection(mapping)),counts=counts)


def pairs(t):return list(zip(t,t[1:]))


def moments(dist,obs):
    n=sum(dist.values());m=Fraction(sum(i*k for i,k in dist.items()),n)
    return dict(observed=obs,permutations=n,expected=float(m),possible_max=max(dist),
        attained_gain=float((obs-m)/(max(dist)-m)) if max(dist)>m else None,
        at_least=sum(k for i,k in dist.items() if i>=obs)/n,
        at_most=sum(k for i,k in dist.items() if i<=obs)/n,
        ways=dict(sorted(dist.items())))


def total(parts):
    d=Counter({0:1});s=0
    for part in parts:
        c=Counter()
        for i,ni in d.items():
            for j,nj in part['ways'].items():c[i+j]+=ni*nj
        d=c;s+=part['observed']
    return moments(d,s)


def compare(rows):
    index={r['record_id']:r for r in rows}
    old=json.loads(OLD.read_bytes())['travel']
    home=[r for r in rows if r['region'] in REGIONS and ok(r) and r['object_type'].startswith('SEAL')]
    types=set(map(sign,home))
    assert len(types)==old['home_seal_types']==1309
    pool=set(p for t in types for p in pairs(t))
    vocab=set(s for t in types for s in t)
    suppliers=defaultdict(set)
    for r in home:
        for p in pairs(sign(r)):suppliers[p].add(r['site'])
    def scan(t,mask):
        allowed={p for p in pool if not mask or not FIG.intersection(p)}
        observed=[p for p in pairs(t) if not mask or not FIG.intersection(p)]
        def score(v):return sum(p in allowed for p in pairs(v))
        hist=Counter(score(v) for v in permutations(t))
        assert sum(hist.values())==factorial(len(t))
        # A directed pair of labelled positions is adjacent with probability 1/n.
        assert sum(j*n for j,n in hist.items())==sum(p in allowed for p in permutations(t,2))*factorial(len(t)-1)
        return dict(positions=len(observed),familiar=sum(a in vocab and b in vocab for a,b in observed),
            either=sum(p in allowed or p[::-1] in allowed for p in observed),
            all_starts_both_ways=max(score(v[i:]+v[:i]) for i in range(len(t)) for v in (t,t[::-1])),
            reverse=score(t[::-1]),cross_sites=sum(len(suppliers.get(p,()))>=2 for p in observed),
            **moments(hist,score(t)))
    alternatives=defaultdict(set)
    for t in types:
        for p in pairs(t):alternatives[p].add(t)
    def baseline(r):
        sq=[a for a in home if a['object_type']==SQUARE and len(sign(a))==len(sign(r))]
        same=[a for a in sq if a['symbol'].split(':')[0]==r['symbol'].split(':')[0]]
        def distribution(use):
            origins=defaultdict(set)
            for q in use:origins[sign(q)].add(q['site'])
            # When an identical control occurs at two sites, remove both for the site check.
            whole=Counter();away=Counter()
            for t,sites in origins.items():
                whole[sum(bool(alternatives[p]-{t}) for p in pairs(t))]+=1
                away[sum(any(a['site'] not in sites and sign(a)!=t and p in pairs(sign(a)) for a in home)
                         for p in pairs(t))]+=1
            return dict(types=len(origins),other_text=dict(whole),different_site_and_text=dict(away))
        return dict(all_length=distribution(sq),same_symbol=distribution(same))
    details=[]
    by={}
    for shape in ('square','round'):
        focal=[index[r['id']] for r in old['remote_'+shape]['details']]
        subset=[]
        for r in focal:
            t=sign(r);result=scan(t,False)
            item=dict(id=r['record_id'],site=r['site'],symbol=r['symbol'],shape=shape,length=len(t),
                      direct=result,omit_person_pairs=scan(t,True),controls=baseline(r))
            details.append(item);subset.append(item)
        def group(rr,key):
            return dict(**total([r[key] for r in rr]),
               **{k:sum(x[key][k] for x in rr) for k in ('positions','familiar','either',
               'all_starts_both_ways','reverse','cross_sites')})
        by[shape]=group(subset,'direct')
        assert by[shape]['observed']==old['remote_'+shape]['known']
        if shape=='square':
            by['without_kish_gonur']=group([x for x in subset if x['site'] not in ('Kish','Gonur Depe')],'direct')
        else:by['round_omit_person_pairs']=group(subset,'omit_person_pairs')
    return dict(signs=len(vocab),pairs=len(pool),totals=by,objects=details)


def main():
    assert RAW.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    RAW.mkdir(exist_ok=True)
    rows=load()
    a=compare(rows)
    a['bench_inputs']=graph_inputs(rows)
    a['hashes']={f.relative_to(ROOT).as_posix():digest(f) for f in [OLD,SOURCE,HERE/'analyse.py',
        ROOT/'ideas/two-sides/study.py',HERE/'PROTOCOL.md',HERE/'prediction.json',
        RAW/'objects.json',RAW/'closure.json',RAW/'map.json']}
    a['python']=platform.python_version()
    dump(HERE/'orders-v1.json',a)
    print('Checked' if '--check' in sys.argv else 'Created','orders-v1.json and local components')


if __name__=='__main__':main()
