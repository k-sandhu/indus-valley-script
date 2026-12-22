"""Is the jar's profile that of an inflection? Compare the commonest closing element of each readable script:
share of texts closed, distinct hosts per 100 uses, and how evenly the hosts are spread."""
import collections, sys, math
import numpy as np
import roles as r
sys.stdout.reconfigure(encoding='utf8')
C=r.cached(); strip=lambda t:t[:-1] if t[-1]=='400' and len(t)>2 else t
S={'Indus seals':list(dict.fromkeys(strip(t) for t in r.load_indus() ))}
for k in('ur3','egypt','brahmi'):
    S[k+' names']=list(dict.fromkeys(tuple(s for s,_ in w) for t in C[k] for w in t if w[0][1]=='NAME'))
    S[k+' titles']=list(dict.fromkeys(tuple(s for s,_ in w) for t in C[k] for w in t if w[0][1]=='TITLE'))
rng=np.random.default_rng(0)
print('corpus | texts | closing sign | share | uses | distinct hosts in 80 uses (mean of 200 draws) | top host share')
for n,ts in S.items():
    ts=[t for t in ts if len(t)>=3]; c=collections.Counter(t[-1] for t in ts)
    for e,k in c.most_common(3):
        h=[t[-2] for t in ts if t[-1]==e]
        d=np.mean([len({h[i] for i in rng.permutation(len(h))[:80]}) for _ in range(200)]) if len(h)>=80 else float('nan')
        print(f'{n:14s} {len(ts):5d}  {e:8s} {k/len(ts):.3f} {k:5d}  {d:5.1f}   {collections.Counter(h).most_common(1)[0][1]/len(h):.2f}')
