"""Reviewer's selection statistics. adj = (MI - shuffled mean)/(H - shuffled mean), as in the claims. loo = held-out gain in
bits over the marginal divided by H: each pair predicted from the other pairs, so rare hosts cannot inflate it."""
import numpy as np, collections
def enc(x): d={}; return np.array([d.setdefault(v,len(d)) for v in x])
def mi_h(a,b,na,nb):
    j=np.bincount(a*nb+b,minlength=na*nb).reshape(na,nb).astype(float); n=j.sum(); r=j.sum(1); c=j.sum(0)
    f=lambda x:(x[x>0]*np.log2(x[x>0])).sum()
    return (f(j)-f(r)-f(c))/n+np.log2(n), np.log2(n)-f(c)/n
def stat(p,rng,N=600,mine=5,perms=100,kappa=2.):
    p=[p[i] for i in rng.permutation(len(p))[:N]]; c=collections.Counter(b for _,b in p); p=[x for x in p if c[x[1]]>=mine]
    if len(p)<30 or len({b for _,b in p})<2: return None
    a=enc([x for x,_ in p]); b=enc([x for _,x in p]); na,nb=a.max()+1,b.max()+1; m,h=mi_h(a,b,na,nb)
    z=np.array([mi_h(a,b[rng.permutation(len(b))],na,nb)[0] for _ in range(perms)])
    j=np.bincount(a*nb+b,minlength=na*nb).reshape(na,nb).astype(float); r=j.sum(1); q=j.sum(0); n=len(a)
    qq=q[b]/n; pr=(j[a,b]-1+kappa*qq)/(r[a]-1+kappa); loo=np.log2(np.maximum(pr,1e-12)/qq).mean()/h
    return dict(adj=round(float((m-z.mean())/max(h-z.mean(),1e-9)),3),loo=round(float(loo),3),z=round(float((m-z.mean())/max(z.std(),1e-9)),1),p=float((1+(z>=m-1e-12).sum())/(perms+1)),used=n,kinds=int(nb),H=round(float(h),2),top=round(float(q.max()/n),2))
def medstat(p_list,rng,**k):
    v=[stat(p,rng,**k) for p in p_list]; v=[x for x in v if x]
    return {q:round(float(np.median([x[q] for x in v])),3) for q in('adj','loo','z','p','used','kinds','H','top')}|dict(reps=len(v)) if v else None
med=medstat  # importable by name (jar_kind.py, comb_kind.py), kept out of * so it cannot shadow the medium classifier in load.py
__all__=['np','collections','enc','mi_h','stat','medstat']
