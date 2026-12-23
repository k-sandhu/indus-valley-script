"""Do Harappa tablets with the comb come from other places than tablets without it? Distinct text x mound; labels shuffled within a stratum."""
import re, json, collections
import numpy as np
from scipy.stats import fisher_exact
from endings import med
from comb import clean
def mound(a):  # same rule as 2026-12-22-animals-and-tiers/code/explore_mounds.py
    a=str(a or '')
    if a.startswith(('ETTrench','ET-','E-ET')): return 'ET'
    if a.startswith('E'): return 'E'
    return a[0] if a[:1] and a[0] in 'FDGHJ' else 'AB' if a.startswith('AB') else None
rows=[]
for r in clean:
    if med(r['object_type']) not in('mould','incised') or r['length']<2 or not str(r['site']).startswith('Harappa'): continue
    t=tuple(r['signs_reading_rtl'])
    if t[-1]=='700': continue
    a=r['metadata'].get('area-section'); rows.append(dict(t=t,c=t[-1]=='400',jar=(t[:-1] if t[-1]=='400' else t)[-1]=='740',m=mound(a),a=a,p=r['metadata'].get('time'),k=med(r['object_type']),n=len(t)))
print('\n@@',len(rows),collections.Counter(x['m'] for x in rows).most_common(),collections.Counter(x['a'] for x in rows).most_common(12))
rng=np.random.default_rng(3); out={}
def test(rs,strat,lab):
    u=sorted({(x['t'],x['m'],x['c'],strat(x)) for x in rs if x['m'] in('E','F')},key=str); c=np.array([x[2] for x in u],int); e=np.array([x[1]=='E' for x in u]); s=np.array([str(x[3]) for x in u])
    d=lambda c:c[e].mean()-c[~e].mean(); o=d(c); ix=[np.flatnonzero(s==v) for v in sorted(set(s))]; nul=[]
    for _ in range(4000):
        q=c.copy()
        for i in ix: q[i]=q[rng.permutation(i)]
        nul.append(d(q))
    nul=np.array(nul); p=(1+(abs(nul-nul.mean())>=abs(o-nul.mean())-1e-12).sum())/4001
    out[lab]=dict(E=[int(c[e].sum()),int(e.sum())],F=[int(c[~e].sum()),int((~e).sum())],p=float(p)); print(lab,out[lab])
test(rows,lambda x:0,'all'); test([x for x in rows if x['jar']],lambda x:0,'jar names'); test(rows,lambda x:x['k'],'within make'); test(rows,lambda x:(x['k'],x['p']),'within make and period'); test(rows,lambda x:(x['k'],min(x['n']-x['c'],5)),'within make and name length')
for key in('a','m'):
    c=collections.defaultdict(lambda:[set(),set()])
    for x in rows: c[x[key]][x['c']].add(x['t'])
    print(key,sorted(((k,len(v[1]),len(v[1])+len(v[0]),round(len(v[1])/(len(v[1])+len(v[0])),2)) for k,v in c.items() if len(v[1])+len(v[0])>=8),key=lambda z:-z[2]))
json.dump(out,open('places.json','w'),indent=1)
