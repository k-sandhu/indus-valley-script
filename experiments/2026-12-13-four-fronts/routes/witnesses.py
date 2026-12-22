"""Offline cross-checks, retrospective object queries and AO 6064 source ledger."""
from collections import Counter
from fractions import Fraction
from itertools import combinations,product
from math import isclose
import json,re
from analyse import HERE,ROOT,RAW,REGIONS,FIG,digest,dump,sign,ok,load


def read(name):
    return json.loads(name.read_bytes())


def lines(r):
    """A slash ends a line. Keep unknowns in place, even in the broadest search."""
    for item in r['text_code_visual_ltr'].split('/'):
        yield tuple(re.findall('[0-9]{3}',item)[::-1])


def edges(r):
    return [(a,b) for t in lines(r) for a,b in zip(t,t[1:]) if not {'000','999'} & {a,b}]


def distribution(t,pool):
    # Count paths by visited set, final labelled position and current score.
    states=Counter({(1<<j,j,0):1 for j in range(len(t))})
    for _ in range(len(t)-1):
        step=Counter()
        for (mask,i,s),v in states.items():
            for j,b in enumerate(t):
                if not mask&(1<<j):
                    step[mask|(1<<j),j,s+int((t[i],b) in pool)]+=v
        states=step
    result=Counter()
    for (_,_,s),v in states.items():result[str(s)]+=v
    return dict(result)


def rank_check():
    obs=read(RAW/'objects.json')
    classes=read(RAW/'map.json')
    n=Counter(s for o in obs for s in o['signs'])
    hits=Counter(s for o in obs if o['properties']['round'] for s in o['signs'])
    assert {k for k in classes if classes[k]=='figure'}==FIG and set(classes)=={s for s in n if n[s]>=2}
    frac={s:Fraction(hits[s],n[s]) for s in classes}
    # Twice the midrank is integral. Background subtraction has no effect on rank.
    ranks={s:1+sum((x<v)+(x<=v) for x in frac.values()) for s,v in frac.items()}
    bands=Counter(n[s].bit_length()-1 for s in FIG)
    options={k:[s for s in classes if n[s].bit_length()-1==k] for k in bands}
    benchmark=sum(ranks[s] for s in FIG)
    ways=at_least=0
    for selection in product(*(combinations(options[b],size) for b,size in sorted(bands.items()))):
        ways+=1
        at_least+=sum(ranks[s] for grp in selection for s in grp)>=benchmark
    effect=(benchmark/3-(sum(ranks.values())-benchmark)/(len(classes)-3))/(2*len(classes))
    current=read(HERE/'meaning-v1.json')
    assert isclose(effect,current['components']['person_signs_on_round_seals']['score'])
    for row in current['provenance']:assert digest(ROOT/row['path'])==row['sha256']
    return dict(available={str(k):len(v) for k,v in options.items()},assigned=dict(bands),
                score=effect,at_least=at_least,placements=ways,inclusive_fraction=at_least/ways)


def main():
    rows=load()
    index={r['record_id']:r for r in rows}
    home=[r for r in rows if r['region'] in REGIONS]
    clean=[r for r in home if ok(r)]
    seals=[r for r in clean if r['object_type'].startswith('SEAL')]
    pool={p for r in seals for p in edges(r)}
    expected=read(HERE/'orders-v1.json')
    assert len(pool)==expected['pairs']
    for item in expected['objects']:
        r=index[item['id']]
        t,=lines(r)
        assert t==sign(r)
        for k,p in [('direct',pool),('omit_person_pairs',{e for e in pool if not FIG.intersection(e)})]:
            assert distribution(t,p)==item[k]['ways']
            assert sum(e in p for e in edges(r))==item[k]['observed']
    details={}
    for code in ['5222.1','3881.1','2153.1']:
        x=index[code]
        details[code]=[dict(pair=' '.join(p),both_anywhere=sum(set(p)<=set(sign(r)) for r in home),
             clean=[r['record_id'] for r in clean if p in edges(r)],
             broad=[r['record_id'] for r in home if p in edges(r)]) for p in edges(x)]
    supports=[dict(face=r['record_id'],cisi=r['source_cisi'],site=r['site']) for r in seals
              if ('455','220') in edges(r)]
    images=[]
    for name,num,size in [('0000276086.jpg',86,'small'),('0000276087.jpg',87,'small'),('ao6064-large.jpg',86,'large')]:
        f=RAW/name
        url=f'https://collections.louvre.fr/media/cache/{size}/0000000021/0000166753/00002760{num}_OG.JPG'
        images.append(dict(url=url,logical=f.relative_to(ROOT).as_posix(),physical=f.resolve().as_posix(),
            sha256=digest(f),bytes=f.stat().st_size,rights='local only',date='2026-12-13'))
    result=dict(comparisons=2*len(expected['objects']),rank=rank_check(),core=len(home),clean=len(clean),
        reference_seal_faces=len(seals),western_comparisons=details,karzakan_support=supports,
        AO6064=images,script_sha256=digest(HERE/'witnesses.py'))
    dump(HERE/'witnesses-v1.json',result)
    print(result['rank'],details,supports)


if __name__=='__main__':main()
