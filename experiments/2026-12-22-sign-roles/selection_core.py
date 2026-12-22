"""Excess mutual information between a host and the element it selects, over the element's entropy."""
import collections
import numpy as np
def mi(a,b,na,nb):
    j=np.bincount(a*nb+b,minlength=na*nb).reshape(na,nb)/len(a); pa,pb=j.sum(1),j.sum(0); k=j>0
    return (j[k]*np.log2(j[k]/np.outer(pa,pb)[k])).sum(), -(pb[pb>0]*np.log2(pb[pb>0])).sum()
def measure(p,N,seed=0,mine=5,reps=40,perms=80):
    rng=np.random.default_rng(seed); vals=[]
    for _ in range(reps):
        q=[p[i] for i in rng.permutation(len(p))[:N]]
        c=collections.Counter(b for _,b in q); q=[(a,b) for a,b in q if c[b]>=mine]
        if len(q)<30 or len({b for _,b in q})<2: continue
        A={x:i for i,x in enumerate({a for a,_ in q})}; B={x:i for i,x in enumerate({b for _,b in q})}
        a=np.array([A[x] for x,_ in q]); b=np.array([B[x] for _,x in q]); m,h=mi(a,b,len(A),len(B))
        nul=np.array([mi(a,b[rng.permutation(len(b))],len(A),len(B))[0] for _ in range(perms)])
        vals.append(((m-nul.mean())/max(h-nul.mean(),1e-9),(m-nul.mean())/max(nul.std(),1e-9),len(q),len(B)))
    if not vals: return dict(pairs=len(p),selection=None)
    v=np.array(vals)
    return dict(pairs=len(p),selection=round(float(np.median(v[:,0])),3),lo=round(float(np.quantile(v[:,0],.1)),3),hi=round(float(np.quantile(v[:,0],.9)),3),z=round(float(np.median(v[:,1])),1),used=int(np.median(v[:,2])),kinds=int(np.median(v[:,3])))
