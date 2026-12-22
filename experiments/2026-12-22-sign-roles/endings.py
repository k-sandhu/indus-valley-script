"""Exploration: with the same stem held fixed, which endings alternate, and on which objects?"""
import json, collections, sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
rows=[json.loads(l) for l in open(R/'data/normalized/lipi_observed_faces.jsonl',encoding='utf8')]
def med(t):
    return 'seal' if t.startswith('SEAL') else 'mould' if t in('TAB:B',) else 'incised' if t=='TAB:I' else 'copper' if t=='TAB:C' else 'sealing' if t.startswith('TAG') else 'pot' if t.startswith('POT') else 'other'
T=collections.defaultdict(lambda: collections.defaultdict(set))
for r in rows:
    if r['record_id'] in('3898.1','6000.1') or not(r['complete_observed'] and r['single_line'] and not r['has_unknown_sign']): continue
    T[tuple(r['signs_reading_rtl'])][med(r['object_type'])].add((r['object_family_id'],r['site']))
if __name__=='__main__':
    fin=collections.Counter(); by=collections.defaultdict(collections.Counter)
    for t,m in T.items():
        for k in m: by[k][t[-1]]+=1
    for k,c in by.items():
        n=sum(c.values()); print(k,n,'distinct texts; final signs:',[(s,round(v/n,3)) for s,v in c.most_common(8)])
    alt=collections.Counter(); ex=collections.defaultdict(list)
    for t in T:
        for k in (1,2):
            if len(t)-k>=2 and t[:-k] in T:
                alt[t[-k:]]+=1; ex[t[-k:]].append(t)
    print('\nadditions that extend a complete text of >=2 signs (count of stems)')
    for e,n in alt.most_common(25):
        stems=[t[:-len(e)] for t in ex[e]]
        c=collections.Counter()
        for s in stems:
            a=set(T[s]); b=set(T[s+e]); c['short only on: '+'/'.join(sorted(a-b))+' | long only on: '+'/'.join(sorted(b-a))]+=1
        print(e,n,c.most_common(5))
    pre=collections.Counter()
    for t in T:
        for k in (1,2):
            if len(t)-k>=2 and t[k:] in T: pre[t[:k]]+=1
    print('\nadditions in front:',pre.most_common(25))
    sub=collections.defaultdict(set)
    for t in T:
        if len(t)>=3: sub[t[:-1]].add(t[-1])
    s=collections.Counter()
    for st,e in sub.items():
        if len(e)>1:
            for a in e:
                for b in e:
                    if a<b: s[a,b]+=1
    print('\nfinal signs that replace each other after the same stem (>=2 signs):',s.most_common(30))
