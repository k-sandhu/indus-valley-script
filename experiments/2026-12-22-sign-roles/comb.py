"""Is 400 (comb) a mark that tablets add to a text a seal carries bare?
Unit of analysis: the stem S. Compare faces reading S with faces reading S+400."""
import json, collections, sys
import numpy as np
from endings import rows, med
END='400'
fam=collections.defaultdict(list)
clean=[r for r in rows if r['record_id'] not in('3898.1','6000.1') and r['complete_observed'] and r['single_line'] and not r['has_unknown_sign']]
def group(r):
    m=med(r['object_type']); return {'seal':'seal','sealing':'seal','mould':'tablet','incised':'tablet'}.get(m)
def analyse(sel,minlen=2,label=''):
    S=collections.defaultdict(lambda:[set(),set()]) # medium -> distinct texts
    texts=collections.defaultdict(set)
    for r in clean:
        g=group(r)
        if g and sel(r) and r['length']>=minlen: texts[tuple(r['signs_reading_rtl'])].add(g)
    pairs=[(t[:-1],t) for t in texts if t[-1]==END and len(t)-1>=minlen and t[:-1] in texts]
    b=c=both=0
    for s,l in pairs:
        a,d=texts[s],texts[l]
        # discordant: short form reaches seals and long form does not, or the reverse
        if 'seal' in a and 'seal' not in d: b+=1
        elif 'seal' in d and 'seal' not in a: c+=1
        else: both+=1
    from scipy.stats import binomtest
    p=binomtest(b,b+c,.5).pvalue if b+c else None
    print(f'{label}: stems with both forms {len(pairs)}; short form on seals only {b}, long form on seals only {c}, neither/both {both}; sign test p={p}')
    # distinct-text rates of final 400 by medium
    for g in('seal','tablet'):
        ts=[t for t,m in texts.items() if g in m]; k=sum(t[-1]==END for t in ts)
        print(f'    {g}: {k}/{len(ts)} distinct texts end in {END} = {k/max(1,len(ts)):.3f}')
    return texts,pairs
T,P=analyse(lambda r:True,label='all sites')
analyse(lambda r:r['site']=='Harappa',label='Harappa only')
analyse(lambda r:r['site']!='Harappa',label='outside Harappa')
analyse(lambda r:True,minlen=1,label='all sites, stems of one sign allowed')
print('\npairs:')
for s,l in sorted(P,key=lambda x:-len(x[0])): print('  ',' '.join(s),'| short:',sorted(T[s]),'| +400:',sorted(T[l]))
# What precedes 400 on seals and on tablets?
for g in('seal','tablet'):
    c=collections.Counter(t[-2] for t,m in T.items() if g in m and t[-1]==END); d=collections.Counter(t[-1] for t,m in T.items() if g in m and t[-1]!=END)
    n=sum(c.values()); print(g,'before final 400:',[(a,b,round(b/n,2)) for a,b in c.most_common(10)]); print('    other finals:',d.most_common(10))
pos=collections.Counter()
for t in T:
    for i,s in enumerate(t):
        if s==END: pos['final' if i==len(t)-1 else 'initial' if i==0 else 'inside']+=1
print('position of 400:',pos,' followers when inside:',collections.Counter(t[i+1] for t in T for i,s in enumerate(t[:-1]) if s==END).most_common(8))
