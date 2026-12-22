"""C4. Opener v ending: recount, power by planted effects, what a chain predicts, and what a NAME's first sign does in readable legends."""
from corp import *; from sel import *; import sys; sys.stdout.reconfigure(encoding='utf8'); rng=np.random.default_rng(9); out={}
for lab,L in(('002 or 060',('002','060')),('002 only',('002',))):
    O=[t for t in IND if len(t)>=5 and t[1] in L]; out[lab]=dict(n=len(O),openers=collections.Counter(t[0] for t in O).most_common(8),final=stat([(t[0],t[-1]) for t in O],rng,perms=500),closing_pair=stat([(t[0],t[-2:]) for t in O],rng,perms=500),next=stat([(t[0],t[2]) for t in O],rng,perms=500),second_after=stat([(t[0],t[3]) for t in O],rng,perms=500),third_after=stat([(t[0],t[4]) for t in O if len(t)>5],rng,perms=500),length=stat([(t[0],min(len(t),9)) for t in O],rng,perms=500))
O=[t for t in IND if len(t)>=5 and t[1] in('002','060')]; fin=[t[-1] for t in O]; op=[t[0] for t in O]
# reversed roles as the analysis did for next sign (opener is the element)
out['next sign > opener (their orientation)']=stat([(t[2],t[0]) for t in O],rng,perms=500); out['002 only, next > opener']=stat([(t[2],t[0]) for t in O if t[1]=='002'],rng,perms=500)
# power: with probability lam the ending is the one its opener prefers
kinds=[f for f,_ in collections.Counter(fin).most_common(8)]; w=np.array([fin.count(k) for k in kinds],float); w/=w.sum(); P={}
for lam in(0,.05,.1,.15,.2,.3,.4,.6):
    h=[];a=[]
    for _ in range(60):
        pref={o:kinds[rng.choice(len(kinds),p=w)] for o in set(op)}; f=list(np.array(fin,dtype=object)[rng.permutation(len(fin))]); q=[(o,pref[o] if rng.random()<lam else x) for o,x in zip(op,f)]
        s=stat(q,rng,perms=60); h.append(s['p']<=.05); a.append(s['adj'])
    P[lam]=(round(float(np.mean(h)),2),round(float(np.median(a)),3))
out['power: share of planted effect -> (detected at 5%, median selection)']=P
# first-order chain
TR=collections.defaultdict(list)
for t in IND:
    for a,b in zip(('^',)+t,t+('$',)): TR[a].append(b)
def markov(n):
    s=set()
    while len(s)<n:
        t=[];x='^'
        while len(t)<30:
            x=TR[x][rng.integers(len(TR[x]))]
            if x=='$': break
            t.append(x)
        if len(t)>=2: s.add(tuple(t))
    return list(s)
M=[[t for t in markov(len(IND)) if len(t)>=5 and t[1] in('002','060')] for _ in range(20)]
out['SIM Markov-1: opener > final']=medstat([[(t[0],t[-1]) for t in m] for m in M],rng); out['SIM Markov-1: opener > next']=medstat([[(t[0],t[2]) for t in m] for m in M],rng)
# no-opener texts: does an ordinary first sign influence the ending?
N=[t for t in IND if len(t)>=5 and t[1] not in('002','060')]; out['INDUS without opener: first sign > final']=stat([(t[0],t[-1]) for t in N],rng,perms=500)
out['INDUS inside opener texts: sign 3 > final']=stat([(t[2],t[-1]) for t in O if len(t)>=6],rng,perms=500)
# readable controls
u3=legends('sux-ur3.adapted.jsonl'); eg=egypt(); br=legends('brahmi.jsonl')
nt=[(a,b) for a,b in {(l[0][0],l[1][0]) for l in u3 if len(l)>1 and l[0][1]=='NAME' and l[1][1]=='TITLE'} if len(a)>=3]; samp=lambda q,n=273:[[q[i] for i in rng.permutation(len(q))[:n]] for _ in range(10)]
out['CONTROL Ur III: FIRST SIGN OF THE NAME > whole title']=medstat(samp([(a[0],b) for a,b in nt]),rng); 
nn=[w for w in {w[0] for l in u3 for w in l if w[1]=='NAME'} if len(w)>=4]; out['CONTROL Ur III: first sign of name > last sign of name']=medstat(samp([(a[0],a[-1]) for a in nn]),rng)
et=[(l[0][0],l[1][0]) for l in eg if len(l)==2 and l[0][1]=='TITLE' and l[1][1]=='NAME']; et=list(dict.fromkeys(et)); out['CONTROL Egyptian: title first sign > name last sign']=stat([(a[0],b[-1]) for a,b in et],rng); out['CONTROL Egyptian: whole title > name last sign']=stat([(a,b[-1]) for a,b in et],rng)
out['CONTROL Egyptian: title > name first sign']=stat([(b[0],a) for a,b in et],rng)
wh=list({tuple(s for w in l for s in w[0]) for l in br}); out['CONTROL Brahmi: first sign > last sign']=stat([(t[0],t[-1]) for t in wh if len(t)>=5],rng)
# what else do openers follow: site and animal
R=[(S(r)[0],r['site'],r['symbol'].split(':')[0]) for r in ALL if ok(r,5) and med(r)=='seal' and S(r)[1] in('002','060')]
out['opener > site']=stat([(a,b) for a,b,c in R],rng,perms=500); out['opener > animal']=stat([(a,c) for a,b,c in R],rng,perms=500)
json.dump(out,open('c4.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=str)
for k,v in out.items(): print(k,v)
