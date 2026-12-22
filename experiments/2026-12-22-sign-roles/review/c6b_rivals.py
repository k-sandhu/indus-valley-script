"""C6 (2),(4),(5): power for the comb; an invariant case ending in a mixed corpus; jar and comb on the same tablets."""
import c6a_match as A
from c6a_match import *
rng=np.random.default_rng(33); A.rng=rng; out={}
cut=lambda t,e:t[:-1] if t[-1]==e and len(t)>1 else t
T=list(dict.fromkeys(S(r) for r in ALL if ok(r) and tab(r) and S(r)[-1]!='700'))
bare=lambda t:cut(cut(cut(t,'400'),'090'),'740')
comb=[(bare(t)[-1],t[-1]=='400') for t in T]; jarp=[(bare(t)[-1],cut(cut(t,'400'),'090')[-1]=='740' and len(cut(cut(t,'400'),'090'))>1) for t in T]
after=[(cut(t,'400')[-2],t[-1]=='400') for t in T if len(cut(t,'400'))>1 and cut(t,'400')[-1]=='740']
one=lambda p,**k:(lambda s:s and {q:s[q] for q in('adj','loo','z','p','used')})(stat(p,rng,N=5000,**k))
for n,p in(('comb, all tablet texts, last bare sign',comb),('jar, the same texts and hosts',jarp),('comb after the jar',after)): out[n]=dict(n=len(p),k=sum(b for _,b in p),icc=round(icc(p),3),icc95=boot(p),**one(p,perms=300))
# (5) texts with and without the comb
wc=[(h,j) for (h,j),(_,c) in zip(jarp,comb) if c]; nc=[(h,j) for (h,j),(_,c) in zip(jarp,comb) if not c]
out['jar on texts WITH the comb']=dict(n=len(wc),k=sum(b for _,b in wc),icc=round(icc(wc),3),icc95=boot(wc),**one(wc,perms=300)); out['jar on texts WITHOUT the comb']=dict(n=len(nc),k=sum(b for _,b in nc),icc=round(icc(nc),3),icc95=boot(nc),**one(nc,perms=300))
# paired difference, hosts resampled
H=collections.defaultdict(list); [H[h].append((j,c)) for (h,j),(_,c) in zip(jarp,comb)]; K=list(H); d=[]
for _ in range(500):
    x=[];y=[]
    for i,q in enumerate(rng.integers(len(K),size=len(K))):
        for j,c in H[K[q]]: x.append((i,j)); y.append((i,c))
    d.append(icc(x)-icc(y))
out['icc jar minus comb, same texts, 95%']=[round(float(v),2) for v in np.nanquantile(d,[.025,.5,.975])]
# (2) power: give the comb a between-host variance rho on its own host structure
def plant(hosts,rho,base):
    P={h:rng.beta(base*(1/rho-1),(1-base)*(1/rho-1)) for h in set(hosts)}; return [(h,bool(rng.random()<P[h])) for h in hosts]
for lab,p in(('n=%d all tablet texts'%len(comb),comb),('n=%d after the jar'%len(after),after)):
    base=np.mean([b for _,b in p]); obs=stat(p,rng,N=5000)['adj']; o={}
    for rho in(.02,.05,.1,.15,.2,.3,.45,.6):
        s=[stat(plant([h for h,_ in p],rho,base),rng,N=5000,perms=60) for _ in range(60)]; s=[x for x in s if x]; o[rho]=dict(power=round(float(np.mean([x['p']<=.05 for x in s])),2),adj=round(float(np.median([x['adj'] for x in s])),3),at_or_below_observed=round(float(np.mean([x['adj']<=obs for x in s])),2))
    out['planted '+lab]=dict(observed_adj=obs,rho=o)
# (4) an INVARIANT case ending (Sumerian ta on names); the texts without it are bare names or, with share alpha, lines without any name
goods=set()
for l in open(ROOT/'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl',encoding='utf8'):
    if '"natural_line"' not in l or '"sumerian"' not in l: continue
    r=json.loads(l)
    if r['corpus']!='sumerian' or r['kind']!='natural_line' or r.get('genre')!='Administrative' or 'NAME' in r['gold']: continue
    u=[x for x in r['units'] if not str(x).startswith('NUM')]
    if len(u)>1 and u[-1]!='ta': goods.add(tuple(u))
goods=list(goods); yes=[t for t in nm if t[-1]=='ta' and len(t)>2]; no=[t for t in nm if t[-1] not in('ta','še₃','ra','ke₄') and len(t)>1]
def mix(a,n):
    k=round(n*.42); m=n-k; g=round(m*a); pick=lambda L,q:[L[i] for i in rng.permutation(len(L))[:q]]; return pick(yes,k)+pick(goods,g)+pick(no,m-g)
fs=lambda ts,e:[(t[0],t[-1]==e) for t in ts if len(t)-(t[-1]==e)>=2]
for a in(0,.25,.5,.75,1):
    X=[mix(a,1300) for _ in range(6)]; out[f'(4) ta on names; share of ta-less texts that are not names = {a}']=dict(adj=medstat([last(x,'ta',1) for x in X],rng,N=5000,perms=40)['adj'],n170=medstat([last(x,'ta',1) for x in X],rng,N=170)['adj'],icc=round(float(np.median([icc(last(x,'ta',1)) for x in X])),2),first_sign_adj=medstat([fs(x,'ta') for x in X],rng,N=5000,perms=40)['adj'],first_sign_icc=round(float(np.median([icc(fs(x,'ta')) for x in X])),2))
no_op=[t for t in SL if not(len(t)>1 and t[1] in('002','060'))]
out['INDUS seals, no opener: first sign > jar']=dict(icc=round(icc(fs(no_op,'740')),2),icc95=boot(fs(no_op,'740')),**one(fs(no_op,'740')))
out['INDUS same texts: last bare sign > jar']=dict(icc=round(icc(last(no_op,'740',1)),2),**one(last(no_op,'740',1)))
far=lambda ts,k:[((cut(t,'740'))[-k],t[-1]=='740') for t in ts if len(cut(t,'740'))>=max(k,3)]
for k in(1,2,3): out[f'INDUS seals: sign {k} back in the bare text > jar']=dict(icc=round(icc(far(SL,k)),2),**one(far(SL,k)))
farT=lambda ts,k:[(cut(t,'ta')[-k],t[-1]=='ta') for t in ts if len(cut(t,'ta'))>=max(k,3)]; X=mix(1,1300)
for k in(1,2,3): out[f'(4) mixture alpha=1: sign {k} back > ta']=dict(icc=round(icc(farT(X,k)),2),**one(farT(X,k)))
hasop=[(len(t)>1 and t[1] in('002','060'),t[-1]=='740') for t in SL if len(t)>=4]; out['jar share with and without opener (4+ signs)']=[(round(float(np.mean([j for o,j in hasop if o==z])),3),sum(o==z for o,_ in hasop)) for z in(True,False)]
# jar-less texts: do they close in a small stock of their own?
nj=[t for t in SL if t[-1]!='740' and len(t)>2]; c=collections.Counter(t[-1] for t in nj); jh=collections.Counter(t[-2] for t in SL if t[-1]=='740' and len(t)>2)
top=[s for s,_ in c.most_common(12)]; out['jar-less seal texts: top 12 closers cover']=(round(sum(c[s] for s in top)/len(nj),2),{s:(c[s],jh[s]) for s in top})
keep=[t for t in SL if t[-1]=='740' or t[-1] not in top]; out['jar, seals, after removing texts that end in those 12 closers']=dict(n=len(last(keep,'740',1)),icc=round(icc(last(keep,'740',1)),2),icc95=boot(last(keep,'740',1)),**one(last(keep,'740',1)))
json.dump(out,open('c6b.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=float)
print('=====B'); [print(k,v) for k,v in out.items()]
