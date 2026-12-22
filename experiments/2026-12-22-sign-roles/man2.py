"""Does each outer mark demand the jar, or follow whatever closes the phrase? By medium and site, one count per distinct text."""
import collections, json
from scipy.stats import fisher_exact, binomtest
from endings import med
from comb import clean
T=collections.defaultdict(set)
for r in clean:
    if r['length']<2: continue
    m=med(r['object_type']); m='seal' if m in('seal','sealing') else 'tablet' if m in('mould','incised') else None
    if not m: continue
    t=tuple(r['signs_reading_rtl']); s='Harappa' if str(r.get('site','')).startswith('Harappa') else 'other'
    for k in((m,'all'),(m,s),('both','all')): T[k].add(t)
print('\n@@')
out={}
for k in sorted(T):
    X=T[k]; base=collections.Counter(t[-1] for t in X if t[-1] not in('090','400')); p=base['740']/sum(base.values())
    row={'base':round(p,3)}
    for e in('090','400'):
        h=[t[-2] for t in X if t[-1]==e and len(t)>2]; a=sum(x=='740' for x in h)
        row[e]=(a,len(h),round(a/max(1,len(h)),3),binomtest(a,len(h),p).pvalue if h else None)
    a,b=row['090'][:2]; c,d=row['400'][:2]; row['fisher']=fisher_exact([[a,b-a],[c,d-c]])[1]
    out[' '.join(k)]=row; print(k,row)
# do the two outer marks ever stack, and in which order?
X=T[('both','all')]
print('man then comb',[' '.join(t) for t in X if t[-2:]==('090','400')])
print('comb then man',[' '.join(t) for t in X if t[-2:]==('400','090')])
json.dump(out,open('man2.json','w'),indent=1)
