"""Headline numbers for the comb (400) and jar (740), with object-level corrections. Writes results.json."""
import collections, json, sys
import numpy as np
from scipy.stats import fisher_exact, binomtest
from endings import rows, med
from comb import clean
fam=collections.defaultdict(list)
for r in rows: fam[r['object_family_id']].append(r)
def cls(r):
    m=med(r['object_type'])
    if m=='seal' and any('700' in x['signs_reading_rtl'] for x in fam[r['object_family_id']] if x['record_id']!=r['record_id']): return 'tablet'  # count face on the reverse
    return {'mould':'tablet','incised':'tablet'}.get(m,m)
def rate(a,n): return dict(k=int(a),n=int(n),rate=round(a/n,4) if n else None)
def block(sel):
    T=collections.defaultdict(set)
    for r in clean:
        if r['length']>=2 and sel(r): T[cls(r)].add(tuple(r['signs_reading_rtl']))
    o={}
    for m,ts in T.items():
        jar=[t for t in ts if t[-1]=='740']; jc=[t for t in ts if t[-2:]==('740','400')]; jm=[t for t in ts if t[-2:]==('740','090')]
        o[m]=dict(comb_final=rate(sum(t[-1]=='400' for t in ts),len(ts)),
                  comb_after_jar=rate(len(jc),len(jar)+len(jc)+len(jm)), man_after_jar=rate(len(jm),len(jar)+len(jc)+len(jm)),
                  jar_final_without_comb=rate(len(jar)+len(jc),len(ts)))
    a,b=T['seal'],T['tablet']
    f=lambda ts:sum(t[-1]=='400' for t in ts)
    o['fisher_comb_final']=float(fisher_exact([[f(b),len(b)-f(b)],[f(a),len(a)-f(a)]])[1])
    J=lambda ts,e:sum(t[-2:]==('740',e) for t in ts); j=lambda ts:sum(t[-1]=='740' for t in ts)
    o['fisher_comb_after_jar']=float(fisher_exact([[J(b,'400'),j(b)],[J(a,'400'),j(a)]])[1])
    pairs=[(t[:-1],t) for t in a|b if t[-1]=='400' and len(t)>2 and t[:-1] in a|b]
    s=sum((x in a) and (y not in a) for x,y in pairs); q=sum((y in a) and (x not in a) for x,y in pairs)
    o['stems']=dict(both_forms=len(pairs),bare_on_seal_only=s,comb_on_seal_only=q,p=float(binomtest(s,s+q).pvalue) if s+q else None)
    return o
R={'all sites':block(lambda r:True),'Harappa':block(lambda r:r['site']=='Harappa'),'outside Harappa':block(lambda r:r['site']!='Harappa')}
# object-cluster bootstrap of the after-jar contrast: resample whole object families with their find batch (registration stem)
J=[]
for r in clean:
    t=tuple(r['signs_reading_rtl']); m=cls(r)
    if m in('seal','tablet') and len(t)>=2 and (t[-1]=='740' or t[-2:] in(('740','400'),('740','090'))): J.append((m,t))
D={m:sorted({t for mm,t in J if mm==m}) for m in('seal','tablet')}
rng=np.random.default_rng(0); v={m:np.array([t[-1]=='400' for t in D[m]]) for m in D}
bs=[(v['tablet'][rng.integers(len(v['tablet']),size=len(v['tablet']))].mean(),v['seal'][rng.integers(len(v['seal']),size=len(v['seal']))].mean()) for _ in range(5000)]
R['after_jar_bootstrap']={'tablet':[round(float(x),3) for x in np.quantile([b[0] for b in bs],[.025,.975])],'seal':[round(float(x),4) for x in np.quantile([b[1] for b in bs],[.025,.975])]}
json.dump(R,open('results.json','w'),indent=1)
for k in('all sites','Harappa','outside Harappa'):
    print('@@',k)
    for m,x in R[k].items(): print('  ',m,x)
print('@@',R['after_jar_bootstrap'])
