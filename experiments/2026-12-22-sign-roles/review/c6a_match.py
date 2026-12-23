"""C6 (1),(3): is the jar v case-ending gap made by sample size, base rate, host counts or writing unit? icc = share of the variance in
'element present' that lies between hosts (one-way ANOVA estimator); unlike adj it does not depend on how often hosts repeat."""
from corp import *; from sel import *; import sys; sys.stdout.reconfigure(encoding='utf8'); rng=np.random.default_rng(31); out={}
def icc(p):
    a=enc([x for x,_ in p]); y=np.array([b for _,b in p],float); n=np.bincount(a); s=np.bincount(a,y); N=len(y); k=len(n)
    if k<3 or N-k<5: return np.nan
    q=s/n; B=(n*(q-y.mean())**2).sum()/(k-1); W=(n*q*(1-q)).sum()/(N-k); n0=(N-(n**2).sum()/N)/(k-1); return (B-W)/(B+(n0-1)*W)
def thin(p,n,base):
    P=[x for x in p if x[1]]; Q=[x for x in p if not x[1]]; n=min(n,int(len(P)/base),int(len(Q)/(1-base))); k=round(n*base); return [P[i] for i in rng.permutation(len(P))[:k]]+[Q[i] for i in rng.permutation(len(Q))[:n-k]]
def spectrum(p,spec):
    """draw hosts so that the r-th commonest host keeps at most the count of the r-th commonest Indus host"""
    H=collections.defaultdict(list); [H[a].append((a,b)) for a,b in p]; o=[]
    for (h,v),m in zip(sorted(H.items(),key=lambda z:-len(z[1])),spec): o+=[v[i] for i in rng.permutation(len(v))[:m]]
    return o
def last(ts,e,w): return [((t[-1-w:-1] if t[-1]==e else t[-w:]),t[-1]==e) for t in ts if len(t)>w]
br=list({tuple(s for w in l for s in w[0]) for l in legends('brahmi.jsonl')}); nm=set(); goods=set()
for l in open(ROOT/'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl',encoding='utf8'):
    if '"natural_line"' not in l or '"sumerian"' not in l: continue
    r=json.loads(l)
    if r['corpus']!='sumerian' or r['kind']!='natural_line' or r.get('genre')!='Administrative' or not r['word_units']: continue
    for u,g in zip(r['word_units'],r['gold']):
        if g=='NAME' and len(u)>1: nm.add(tuple(u))
pers={t for t in nm if 'ki' not in t}
TB=list(dict.fromkeys((lambda t:t[:-1] if t[-1] in('400','090') and len(t)>1 else t)(S(r)) for r in ALL if ok(r) and tab(r) and S(r)[-1]!='700')); SL=list(dict.fromkeys(t[:-1] if t[-1]=='090' and len(t)>1 else t for t in IND))
C={'jar, seals':(SL,'740'),'jar, tablets':(TB,'740'),'Sanskrit -sya':(br,'sya'),'Sumerian ta, all names':(nm,'ta'),'Sumerian ta, persons only':(pers,'ta'),'Sumerian še₃':(nm,'še₃'),'Sumerian ki':(nm,'ki')}
J=last(SL,'740',1); 
def boot(p,R=300):
    H=collections.defaultdict(list); [H[a].append((a,b)) for a,b in p]; K=list(H); v=[]
    for _ in range(R): q=[]; [q.extend([((i,h),b) for h,b in H[K[j]]]) for i,j in enumerate(rng.integers(len(K),size=len(K)))]; v.append(icc(q))
    return [round(float(x),2) for x in np.nanquantile(v,[.025,.975])]
for n,(ts,e) in (C.items() if __name__=='__main__' else ()):
    for w in(1,2):
        p=last([t for t in ts if len(t)>w],e,w); k=sum(b for _,b in p)
        if k<15: continue
        c=collections.Counter(a for a,_ in p); o=dict(n=len(p),base=round(k/len(p),3),hosts=len(c),in_repeated_hosts=round(sum(v for v in c.values() if v>1)/len(p),2),icc=round(icc(p),2),icc95=boot(p))
        o['n170 raw adj']=medstat([thin(p,170,k/len(p)) for _ in range(20)],rng)['adj']; Q=[thin(p,170,.42) for _ in range(20)]; m=medstat(Q,rng); o['n170 base .42 adj']=m['adj']; o['used']=m['used']; o['icc at base .42']=round(float(np.nanmedian([icc(thin(p,10**6,.42)) for _ in range(20)])),2)
        spec=sorted(collections.Counter(a for a,_ in thin(J,170,.42)).values(),reverse=True); V=[spectrum(thin(p,10**6,.42),spec) for _ in range(20)]; m=medstat(V,rng); o['host spectrum matched adj, loo, used']=(m['adj'],m['loo'],m['used']) if m else None
        # adj that a KNOWN between-host variance of .5 would give on this host structure
        def plant(p,rho,base):
            a=[x for x,_ in p]; al=base*(1/rho-1); be=(1-base)*(1/rho-1); P={h:rng.beta(al,be) for h in set(a)}; return [(h,bool(rng.random()<P[h])) for h in a]
        o['planted icc .1/.3/.6 -> adj']=[medstat([plant(thin(p,170,.42),r,.42) for _ in range(20)],rng)['adj'] for r in(.1,.3,.6)]
        out[f'{n} | host = last {w} sign(s)']=o
if __name__=='__main__': json.dump(out,open('c6a.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=float)
for k,v in out.items(): print(k,v)
