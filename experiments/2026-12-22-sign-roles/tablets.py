"""What does the tablet add up to? Join name faces to count faces; compare names with and without the comb."""
import collections, json
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu
from endings import rows, med
F=collections.defaultdict(list)
for r in rows:
    if med(r['object_type']) in('mould','incised') and r['record_id'] not in('3898.1','6000.1') and r['complete_observed'] and not r['has_unknown_sign'] and r['single_line']: F[r['object_family_id']].append(tuple(r['signs_reading_rtl']))
def count(t):
    for i in range(len(t)):
        if t[i]=='700':
            for j in(i-1,i+1):
                if 0<=j<len(t) and t[j] in('031','032','033','034','035','001','002','003','004','005'): return int(t[j][-1])
    return None
P=collections.defaultdict(set)
for f,ts in F.items():
    for i,t in enumerate(ts):
        if count(t) is None and len(t)>=2:
            for j,u in enumerate(ts):
                if i!=j and count(u) is not None and len(u)==2: P[t].add(count(u))
print('\n@@ distinct name texts paired with a pure count face:',len(P))
for lab,f in(('comb',lambda t:t[-1]=='400'),('jar, no comb',lambda t:t[-1]=='740'),('other',lambda t:t[-1] not in('400','740'))):
    c=collections.Counter(x for t,v in P.items() if f(t) for x in v); n=sum(c.values()); print(lab,n,{k:round(v/n,2) for k,v in sorted(c.items())},'names with >1 count:',sum(len(v)>1 for t,v in P.items() if f(t)),'of',sum(1 for t in P if f(t)))
# same line: count + 700 followed or preceded by a name
print('@@ one-face texts holding both a count and a name')
A=collections.Counter()
for r in rows:
    t=tuple(r['signs_reading_rtl'])
    if r['complete_observed'] and not r['has_unknown_sign'] and count(t) is not None and len(t)>2:
        i=t.index('700'); A[(med(r['object_type']),'count first' if i<=1 else 'count last' if i>=len(t)-2 else 'count inside','comb' if '400' in t else 'no comb',' '.join(t))]+=1
G=collections.Counter((a,b,c) for (a,b,c,d) in A); print(sorted(G.items(),key=lambda x:-x[1])[:14])
for (a,b,c,d),n in A.most_common(400):
    if c=='comb': print('  ',a,b,d,'x',n)
# is a comb name likelier to be known from a seal?
S={tuple(r['signs_reading_rtl']) for r in rows if r['object_type'].startswith('SEAL') and r['complete_observed']}
sub=collections.defaultdict(int)
for s in S:
    for i in range(len(s)):
        for j in range(i+2,len(s)+1): sub[s[i:j]]+=1
T={t for ts in F.values() for t in ts if count(t) is None and len(t)>=2}
for L in(2,3,4,5):
    a=[t[:-1] for t in T if t[-1]=='400' and len(t)-1==L]; b=[t for t in T if t[-1]!='400' and len(t)==L]
    if a and b: print('name length',L,'known from seals: comb names %d/%d %.2f'%(sum(sub[t]>0 for t in a),len(a),sum(sub[t]>0 for t in a)/len(a)),' other names %d/%d %.2f'%(sum(sub[t]>0 for t in b),len(b),sum(sub[t]>0 for t in b)/len(b)))
