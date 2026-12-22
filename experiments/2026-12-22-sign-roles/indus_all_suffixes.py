"""The same search over every Indus sign, so that 400 competes with all rivals, plus a shuffled reference."""
import collections, numpy as np
from scipy.stats import fisher_exact
from comb import clean, group
T=collections.defaultdict(set)
for x in clean:
    g=group(x)
    if g and x['length']>=2: T[tuple(x['signs_reading_rtl'])].add(g)
c=collections.defaultdict(lambda:[0,0,0])
for t in T:
    s=t[:-1]
    if len(s)>=2 and s in T:
        a,b='seal' in T[s],'seal' in T[t]; c[t[-1]][0 if a and not b else 1 if b and not a else 2]+=1
print('\n\nALL SIGNS as additions: bare on seals only / extended on seals only / neither')
for e,v in sorted(c.items(),key=lambda x:-sum(x[1]))[:12]:
    st=sum(t[-1]==e for t in T); print(e,v,'share of its final uses whose stem also stands alone %.2f'%(sum(v)/st), 'of',st)
# Reference: permute the medium labels of texts within length, keep which texts exist
rng=np.random.default_rng(1); texts=list(T); L=np.array([len(t) for t in texts]); seal=np.array(['seal' in T[t] for t in texts])
ix={t:i for i,t in enumerate(texts)}
P=np.array([(ix[t[:-1]],ix[t]) for t in texts if t[-1]=='400' and len(t)>2 and t[:-1] in ix])
obs=(seal[P[:,0]]&~seal[P[:,1]]).sum()-(~seal[P[:,0]]&seal[P[:,1]]).sum()
null=[]
for _ in range(20000):
    z=seal.copy()
    for k in np.unique(L):
        m=np.flatnonzero(L==k); z[m]=z[rng.permutation(m)]
    null.append((z[P[:,0]]&~z[P[:,1]]).sum()-(~z[P[:,0]]&z[P[:,1]]).sum())
null=np.array(null); print('net seal-to-tablet stems for 400: observed',obs,'shuffled mean %.2f sd %.2f'%(null.mean(),null.std()),'p',(1+(null>=obs).sum())/20001)
