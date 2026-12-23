"""C3. Real Indus v real scripts v simulations (Markov chain; planted free titles of 1-4 signs)."""
from corp import *; from sel import *
import sys; sys.stdout.reconfigure(encoding='utf8'); rng=np.random.default_rng(21); out={}
flat=lambda ws:tuple(s for w in ws for s in w[0])
u3=legends('sux-ur3.adapted.jsonl'); br=legends('brahmi.jsonl'); eg=egypt()
def G(ts,h,k,ml): return [(t[-k-h+1-1],t[-k:]) for t in ts if len(t)>=max(ml,k+h)]
prof=lambda ts:{f'gap{k}':stat([(t[-k-1],t[-k:]) for t in ts if len(t)>=k+2],rng) for k in(1,2,3,4)}
gapsign=lambda ts:{f'sign gap{k}':(lambda s:s and (s['adj'],s['z']))(stat([(t[-k-1],t[-k]) for t in ts if len(t)>=k+2],rng)) for k in(1,2,3,4,5)}
nt=[(w[0],w[1]) for w in u3 if len(w)>1 and w[0][1]=='NAME' and w[1][1]=='TITLE']; nt=list({(a[0],b[0]) for a,b in nt})
out['Ur III title lengths and top titles']=(collections.Counter(len(t) for _,t in nt),collections.Counter(' '.join(t) for _,t in nt).most_common(6),len(nt))
corp={'INDUS seals':IND,'Ur III names':list({w[0] for l in u3 for w in l if w[1]=='NAME'}),
 'Ur III name+title, all':list({a+b for a,b in nt}),'Ur III name+title, title=1 sign':list({a+b for a,b in nt if len(b)==1}),'Ur III name+title, title=2 signs':list({a+b for a,b in nt if len(b)==2}),
 'Ur III name+title, title=2 signs, dub sar thinned to 10%':list({a+b for a,b in nt if len(b)==2 and (b!=('dub','sar') or rng.random()<.1)}),'Ur III name+title, title=3+ signs':list({a+b for a,b in nt if len(b)>2}),
 'Brahmi legends':list({flat(l) for l in br}),'Egyptian title+name read from the title edge':list({flat(l)[::-1] for l in eg if len(l)==2 and l[0][1]=='TITLE' and l[1][1]=='NAME'})}
for n,ts in corp.items():
    ts=[t for t in ts if len(t)>=3]; out['closing pair | '+n]=stat([(t[-3],t[-2:]) for t in ts if len(t)>=4],rng); out['final sign | '+n]=stat([(t[-2],t[-1]) for t in ts],rng); out['profile | '+n]=gapsign(ts)
# whole free titles after names: host = last sign of the name
for lab,q in(('all titles',nt),('1-sign titles',[x for x in nt if len(x[1])==1]),('2-sign titles',[x for x in nt if len(x[1])==2]),('dub sar thinned',[x for x in nt if x[1]!=('dub','sar') or rng.random()<.1])):
    q=[(a[-1],b) for a,b in q]; out['Ur III name-last sign > whole title, '+lab]=medstat([q]*10,rng,N=600)
q=[(l[i-1][0][-1] if True else 0,l[i][0]) for l in br for i in range(1,len(l)) if l[i][1]=='TITLE' and l[i-1][1]=='NAME']; out['Brahmi name>title n']=len(q)
q=[(l[1][0][0],l[0][0]) for l in eg if len(l)>=2 and l[0][1]=='TITLE' and l[1][1]=='NAME']; out['Egyptian name-first sign > whole title']=stat(q,rng)
# --- simulations on Indus
lens=[len(t) for t in IND]; TR=collections.defaultdict(list)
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
M=[markov(len(IND)) for _ in range(12)]
out['SIM Markov-1 on Indus | closing pair']=medstat([[(t[-3],t[-2:]) for t in m if len(t)>=4] for m in M],rng); out['SIM Markov-1 on Indus | final sign']=medstat([[(t[-2],t[-1]) for t in m if len(t)>=3] for m in M],rng)
out['SIM Markov-1 profile']=gapsign(M[0])
base=[t for t in IND if len(t)>=4]
def titles(m,K,share):  # K titles of m signs, Zipf weights, all closing in one shared sign with probability share
    S0=[f'T{i}' for i in range(9)]; o=[]
    for _ in range(K): o.append(tuple(S0[rng.integers(9)] for _ in range(m-1))+(('740',) if rng.random()<share else (S0[rng.integers(9)],)))
    w=1/np.arange(1,K+1); return o,w/w.sum()
for m in(1,2,3,4):
    A=[];B=[];C=[]
    for _ in range(12):
        o,w=titles(m,25,.45); X=list({t[:-2]+o[rng.choice(25,p=w)] for t in base}); A.append([(t[-3],t[-2:]) for t in X if len(t)>=4]); B.append([(t[-2],t[-1]) for t in X if len(t)>=3]); C.append(X)
    out[f'SIM free title of {m} signs | closing pair']=medstat(A,rng); out[f'SIM free title of {m} signs | final sign']=medstat(B,rng); out[f'SIM free title of {m} signs | profile']=gapsign(C[0])
# shuffle test of adjacency only: is the tail more bound than any other place?
out['INDUS middle positions, sign to next sign (len>=6, inner)']=stat([(t[i],t[i+1]) for t in IND if len(t)>=6 for i in range(2,len(t)-3)],rng)
out['INDUS seals, 3-sign tail selected by 4th-last']=stat([(t[-4],t[-3:]) for t in IND if len(t)>=5],rng,mine=3)
out['INDUS, 4th-last > closing pair']=stat([(t[-4],t[-2:]) for t in IND if len(t)>=5],rng); out['INDUS, 3rd-last > final given 2nd-last=common host']=None
# how much of closing-pair selection is just t[-3] > t[-2]?
out['INDUS 3rd-last > 2nd-last']=stat([(t[-3],t[-2]) for t in IND if len(t)>=4],rng)
json.dump(out,open('c3.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=str)
for k,v in out.items(): print(k,v)
