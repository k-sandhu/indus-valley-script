"""On two-text tablets, does the comb face go with a count face?"""
import collections
from scipy.stats import fisher_exact
from endings import rows, med
F=collections.defaultdict(list)
for r in rows:
    if med(r['object_type']) in('mould','incised') and r['record_id'] not in('3898.1','6000.1'): F[r['object_family_id']].append(r)
def cnt(t): # stroke group + 700 anywhere
    return any(t[i+1]=='700' and t[i][:2] in('03','00','01') for i in range(len(t)-1)) or any(t[i]=='700' and i+1<len(t) and t[i+1][:2] in('03','00','01') for i in range(len(t)))
bt=collections.defaultdict(set)
tab=collections.Counter(); ex=collections.defaultdict(set)
for f,rs in F.items():
    ok=[r for r in rs if r['complete_observed'] and not r['has_unknown_sign'] and r['single_line']]
    names=[tuple(r['signs_reading_rtl']) for r in ok if not cnt(tuple(r['signs_reading_rtl'])) and r['length']>=2]
    counts=[tuple(r['signs_reading_rtl']) for r in ok if cnt(tuple(r['signs_reading_rtl']))]
    for n in set(names):
        bt[n].add(bool(counts))
        e='400' if n[-1]=='400' else '740' if n[-1]=='740' else 'other'
        ex[e,med(rs[0]['object_type'])].add((n,bool(counts)))
print('distinct name texts by ending: with a count face on the same tablet / without')
for k,v in sorted(ex.items()):
    a=sum(1 for n,c in v if c); b=sum(1 for n,c in v if not c); print(k,a,b,round(a/(a+b),2))
for m in('mould','incised',None):
    g=lambda e:[c for (x,mm),v in ex.items() if (m is None or mm==m) and (x=='400')==e for n,c in v]
    A,B=g(True),g(False); t=[[sum(A),len(A)-sum(A)],[sum(B),len(B)-sum(B)]]; print(m or 'both',t,fisher_exact(t))
