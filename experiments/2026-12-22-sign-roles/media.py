"""Final 400 by medium, period and carving technique, and final 740 after stripping 400."""
import collections, json
from scipy.stats import fisher_exact, beta
from endings import med
from comb import clean
def ci(k,n): return (round(float(beta.ppf(.025,k,n-k+1)) if k else 0,3), round(float(beta.ppf(.975,k+1,n-k)) if k<n else 1,3))
def table(key,sel=lambda r:True,minlen=2):
    T=collections.defaultdict(set)
    for r in clean:
        if r['length']>=minlen and sel(r): T[key(r)].add(tuple(r['signs_reading_rtl']))
    for k,ts in sorted(T.items(),key=lambda x:-len(x[1])):
        n=len(ts)
        if n<15: continue
        a=sum(t[-1]=='400' for t in ts); j=sum((t[:-1] if t[-1]=='400' else t)[-1:]==('740',) for t in ts)
        print(f'  {str(k):45s} texts {n:5d}  comb-final {a:4d} {a/n:.3f} {ci(a,n)}   jar-final once comb removed {j/n:.3f} {ci(j,n)}')
print('\n@@ medium'); table(lambda r:med(r['object_type']))
print('@@ medium, Harappa'); table(lambda r:med(r['object_type']),lambda r:r['site']=='Harappa')
print('@@ medium, outside Harappa'); table(lambda r:med(r['object_type']),lambda r:r['site']!='Harappa')
print('@@ Harappa medium x period'); table(lambda r:('tablet' if med(r['object_type']) in('mould','incised') else med(r['object_type']),r['metadata']['time']),lambda r:r['site']=='Harappa')
print('@@ length-matched, seals vs tablets')
S=collections.defaultdict(lambda:[set(),set()])
for r in clean:
    m=med(r['object_type'])
    if m=='seal': S[r['length']][0].add(tuple(r['signs_reading_rtl']))
    if m in('mould','incised'): S[r['length']][1].add(tuple(r['signs_reading_rtl']))
for L in range(2,9):
    a,b=S[L]; print('  length',L,'seals %d/%d %.3f'%(sum(t[-1]=='400' for t in a),len(a),sum(t[-1]=='400' for t in a)/max(1,len(a))),'tablets %d/%d %.3f'%(sum(t[-1]=='400' for t in b),len(b),sum(t[-1]=='400' for t in b)/max(1,len(b))))
