"""Catalogue numbers for the glossed records, and the comb rate after every ending other than the jar."""
import collections
from scipy.stats import fisher_exact
from endings import med
from comb import clean
print('\n@@')
for r in clean:
    if str(r['object_family_id']) in('265','532','499','578','2543','2398','3342','352'): print(r['object_family_id'],r['source_cisi'],r['object_type'],r['site'],r['symbol'],' '.join(r['signs_reading_rtl']))
T=collections.defaultdict(set)
for r in clean:
    if r['length']>=2: T[med(r['object_type'])].add(tuple(r['signs_reading_rtl']))
tab=T['mould']|T['incised']; seal=T['seal']
def f(X,op): return sum(len(t)>2 and t[0] in op[0] and t[1] in op[1] for t in X),len(X)
for op in((('817','861','820'),('002',)),(('817','861','820','920'),('002','060'))): a,b=f(seal,op),f(tab,op); print(op,'seal',a,'tablet',b,fisher_exact([[a[0],a[1]-a[0]],[b[0],b[1]-b[0]]])[1])
print('nonjar comb',fisher_exact([[63,281-63],[40,793-40]]))
