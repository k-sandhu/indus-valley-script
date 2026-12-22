"""Discovery only. Count sign environments, keep witnesses on the local data drive."""
import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LOCAL = ROOT / 'data/raw/2026-12-13-seven-jar'
INPUT = ROOT / 'data/normalized/lipi_observed_faces.jsonl'
PREVIOUS = ROOT / 'experiments/2026-12-13-embedded-endings/inspected.json'
TARGETS = ['017 575 740','017 585 740','032 877 740']
EXCLUDE = {'3898.1','6000.1'}


def save(path, data):
    rendered = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf8') == rendered, path
    else:
        with path.open('x',encoding='utf8',newline='\n') as out:
            out.write(rendered)


def signs(r):
    return tuple(r['signs_reading_rtl'])


def phrases(t,n):
    return [t[i:i+n] for i in range(len(t)-n+1)]


def texts(rows):
    return sorted(set(signs(r) for r in rows))


def no_split(rows):
    # If both pairs always have the same third neighbour, the three counts agree.
    ts = texts(rows)
    two = Counter(s for t in ts for s in phrases(t,2))
    three = Counter(s for t in ts for s in phrases(t,3))
    hit = [(' '.join(k),v) for k,v in three.items() if v>=4 and v==two[k[:2]]==two[k[1:]]]
    return dict(faces=len(rows), unique_texts=len(ts), types=len(three),
                types_at_least_four=sum(v>=4 for v in three.values()),
                all_matches=sorted(hit,key=lambda x:(-x[1],x[0])))


def contexts(ts, seq, internal=False):
    a,b,c=seq.split()
    # Include boundaries explicitly. Do not impute signs at a break.
    counts=Counter()
    for t in ts:
        for i,sign in enumerate(t):
            if sign!=b or (internal and (i==0 or i==len(t)-1)):
                continue
            l = i>0 and t[i-1]==a
            r = i+1<len(t) and t[i+1]==c
            counts[{(True,True):'both',(True,False):'left_only',
                    (False,True):'right_only',(False,False):'neither'}[l,r]]+=1
    return {k:counts[k] for k in ('both','left_only','right_only','neither')}


def context_table(ts):
    return {x:contexts(ts,x) for x in TARGETS}


def faces(rows):
    # Work on physical families with complete faces in either direction.
    by=defaultdict(list)
    for r in rows:
        if r['object_type'].startswith('SEAL:') and r['length']>=2:
            by[r['object_family_id']].append(r)
    patterns=defaultdict(list)
    for g in by.values():
        for a,b in itertools.combinations(sorted(g,key=lambda x:x['length']),2):
            u,v=signs(a),signs(b)
            which=('same' if u==v else 'shorter_at_end' if u==v[-len(u):] else
                   'shorter_at_start' if u==v[:len(u)] else 'different')
            patterns[which].append([a['record_id'],b['record_id'],a['direction']==b['direction']])
    return dict(pair_count=sum(map(len,patterns.values())),groups=patterns)


def circles():
    # Centres of seven bold rings and the centre of the drawing. Pixel coordinates
    # on the 770-pixel wide rendering of fig. 59, printed p. 88.
    centres=[(387,504),(444,385),(422,285),(373,230),(178,214),(89,378),(188,533)]
    def gaps(x,y):
        theta=sorted(math.degrees(math.atan2(b-y,a-x))%360 for a,b in centres)
        return [v-u for u,v in zip(theta,theta[1:]+[theta[0]+360])]
    g=gaps(261,375)
    assert abs(sum(g)-360)<1e-8
    return dict(centres=centres,origin=[261,375],gaps_degrees=[round(v,1) for v in g],
                mean=sum(g)/len(g), regular_six=360/6, regular_seven=360/7,
                range_of_ranges_if_origin_shifts_five_pixels=[round(min(max(gaps(x,y))-min(gaps(x,y))
                  for x in range(256,267) for y in range(370,381)),2),
                  round(max(max(gaps(x,y))-min(gaps(x,y)) for x in range(256,267) for y in range(370,381)),2)])


def main():
    raw=INPUT.read_bytes()
    basis=json.loads(PREVIOUS.read_text(encoding='utf8'))
    digest=hashlib.sha256(raw).hexdigest()
    assert basis['opened'] and basis['input_sha256']==digest
    data=[json.loads(l) for l in raw.splitlines()]
    assert len(data)==5680 and len({r['record_id'] for r in data})==5680
    use=[r for r in data if r['record_id'] not in EXCLUDE]
    clean=[r for r in use if r['clean_rtl_singleline']]
    complete=[r for r in use if r['single_line'] and r['complete_observed'] and
              not r['has_unknown_sign'] and r['direction'] in ('R/L','L/R')]
    assert {r['record_id'] for r in clean}<={r['record_id'] for r in complete}
    ids={r['record_id']:r for r in use}
    rpr={r['record_id'] for r in data if r['object_family_id']=='3872'}
    assert rpr=={'3872.1','3872.2','3872.3'}
    sites=['Harappa','Mohenjo-daro']
    panels={'clean':clean,'both_directions':complete,
        'seals':[r for r in clean if r['object_type'].startswith('SEAL:')],
        'square':[r for r in clean if r['object_type']=='SEAL:S'],
        'no_ropar':[r for r in clean if r['object_family_id']!='3872'],
        'no_jar_ropar_or_reversed_pair':[r for r in clean if r['object_family_id'] not in {'3872','3679','2176'}]}
    for site in sites:
        panels[site]=[r for r in clean if r['site']==site]
    results={}
    for key,rows in panels.items():
        ts=texts(rows)
        results[key]=dict(search=no_split(rows), distinct=context_table(ts),
            tokens=context_table(list(map(signs,rows))),
            internal={x:contexts(ts,x,True) for x in TARGETS})
    counts=Counter(tri for t in texts(panels['seals']) for tri in phrases(t,3))
    assert [counts[tuple(q.split())] for q,_ in results['clean']['search']['all_matches']] == [9,6,3,0]
    merged=sorted(set(tuple('575' if x=='585' else x for x in t) for t in texts(clean)))
    both=contexts(merged,TARGETS[0])
    # Do two impressions of the same object belong to families that recur elsewhere?
    # Remove all of Ropar before counting and show every full or final match.
    external={}
    for face in ('3872.1','3872.2'):
        q=signs(ids[face])
        other=panels['no_ropar']
        by_len={}
        for n in range(3,len(q)+1):
            hits=[r for r in other if signs(r)[-n:]==q[-n:]]
            by_len[str(n)]={'faces':[r['record_id'] for r in hits],
                'catalogue':[r['source_cisi'] for r in hits], 'unique_texts':len(texts(hits)),
                'exact_full':[r['record_id'] for r in hits if signs(r)==q]}
        external[face]=by_len
    ts=texts(clean)
    assert Counter(t[-1] for t in ts).most_common(1) == [('740',655)]
    assert sum('740' in t for t in ts) == 891
    ends={last:{t[:-1] for t in ts if len(t)>=2 and t[-2:]==('740',last)}
          for last in ('400','679','090')}
    regional={k:dict(types=len(v),sites=Counter(r['site'] for r in clean
            if signs(r)[-2:]==('740',k))) for k,v in ends.items()}
    switches={a+' to '+b:len(ends[a]&ends[b]) for a,b in itertools.combinations(ends,2)}
    assert ends['400']&ends['679']=={signs(ids['749.2'])[:-1]}=={signs(ids['2176.1'])[:-1]}
    # Alternate bounding test uses any sign before 575, not just visible numbers.
    exceptions={seq:[] for seq in (TARGETS[0],TARGETS[2])}
    for k in exceptions:
        a,b,c=k.split()
        for r in use:
            t=signs(r)
            if any(((i>0 and t[i-1]==a) != (i+1<len(t) and t[i+1]==c))
                   for i,x in enumerate(t) if x==b):
                exceptions[k].append(dict(record=r['record_id'],catalogue=r['source_cisi'],
                     direction=r['direction'],complete=r['complete_observed']))
    n_33=Counter()
    for t in ts:
        for i,v in enumerate(t):
            if v=='033':
                n_33['three_tall']+=1
                attached=i>0 and t[i-1] in ('705','706')
                n_33['after_705_or_706']+=attached
                if i<len(t)-1 and t[i+1]=='017':
                    n_33['before_seven']+=1
                    n_33['between_both']+=attached
    # Independently recount the matching triples from index sets.
    for label,rows in panels.items():
        tt=texts(rows)
        for key in TARGETS:
            a,b,c=key.split()
            left={(t,i+1) for t in tt for i in range(len(t)-1) if t[i:i+2]==(a,b)}
            right={(t,i) for t in tt for i in range(len(t)-1) if t[i:i+2]==(b,c)}
            d=results[label]['distinct'][key]
            assert (len(left&right),len(left-right),len(right-left))==(d['both'],d['left_only'],d['right_only'])
    pairs=faces(complete)
    assert pairs['groups']['shorter_at_end']==[['2176.2','2176.1',False]]
    assert [signs(ids[k]) for k in ('749.1','1318.2')]==[('032','700'),('033','700')]
    assert signs(ids['749.2'])[1:]==signs(ids['1318.1'])[1:]
    assert all(signs(ids[k])[-3:]==('017','575','740') for k in ('3679.1','1969.1'))
    save(HERE/'observations.json',dict(input_sha256=digest, opened_prior_split=basis['split_id'],
        scope='exploratory reuse of previously examined transcription export',panels=results,
        merged_575_585=both, Ropar_outside_matches=external, exceptions_in_broader_export=exceptions,
        related_seal_pairs=pairs, other_endings=regional, changes_after_740=switches,
        three_tall=n_33, figure59=circles()))


if __name__=='__main__':
    main()
