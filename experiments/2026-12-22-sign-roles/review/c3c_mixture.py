"""C3 decisive control. Real Ur III owner legends in which a genuinely free title (written as ONE sign) follows some names and not others.
If the selection scores reach the Indus values, they cannot show that the Indus jar is bound."""
from corp import *; from sel import *; import sys; sys.stdout.reconfigure(encoding='utf8'); rng=np.random.default_rng(8); out={}
u3=legends('sux-ur3.adapted.jsonl'); has=collections.defaultdict(set)
for l in u3:
    if l[0][1]=='NAME' and len(l[0][0])>=2: has[l[0][0]].add(l[1][0] if len(l)>1 and l[1][1]=='TITLE' else ())
def one(b): return ('DUBSAR',) if b==('dub','sar') else ('+'.join(b),) if b else ()
full=sorted({n+one(b) for n,v in has.items() for b in v}); bare={n for n,v in has.items() if () in v}
def draw(share,n,only=None):
    A=[t for t in full if t[-1]=='DUBSAR']; B=[t for t in full if '+' not in t[-1] and t[-1]!='DUBSAR'] if only else [t for t in full if t[-1]!='DUBSAR']
    k=min(len(A),int(n*share)); m=min(len(B),int(k*(1-share)/share)); return [A[i] for i in rng.permutation(len(A))[:k]]+[B[i] for i in rng.permutation(len(B))[:m]]
def trio(ts): return ([(t[-3],t[-2:]) for t in ts if len(t)>=4],[(t[-2],t[-1]) for t in ts if len(t)>=3])
def stand(ts,e): s=set(ts); q=[t for t in ts if t[-1]==e and len(t)>2]; return round(sum(t[:-1] in s for t in q)/max(1,len(q)),3),len(q)
for lab,o in(('free one-sign title DUBSAR + untitled names + other titles',None),('free DUBSAR + untitled names only',True)):
    X=[draw(.42,1167,o) for _ in range(12)]; t=[trio(x) for x in X]
    out[lab]=dict(texts=int(np.median([len(x) for x in X])),jar_like_share=round(float(np.mean([np.mean([z[-1]=='DUBSAR' for z in x]) for x in X])),3),closing_pair=medstat([a for a,b in t],rng),final_sign=medstat([b for a,b in t],rng),stem_also_stands_alone=[round(float(np.mean([stand(x,'DUBSAR')[0] for x in X])),3)])
    # closing pairs that contain the free title only
    out[lab]['closing pair, only texts ending in DUBSAR']=medstat([[(z[-3],z[-2:]) for z in x if len(z)>=4 and z[-1]=='DUBSAR'] for x in X],rng)
    out[lab]['host > DUBSAR yes/no']=medstat([[(z[-2],z[-1]=='DUBSAR') for z in x if len(z)>=3] for x in X],rng)
I=[t for t in IND]; out['INDUS']=dict(closing_pair=stat(trio(I)[0],rng),final_sign=stat(trio(I)[1],rng),only740=stat([(z[-3],z[-2:]) for z in I if len(z)>=4 and z[-1]=='740'],rng),host_yesno=stat([(z[-2],z[-1]=='740') for z in I if len(z)>=3],rng))
# stem standing alone: a second, better discriminator. distinct seal texts.
raw=list(dict.fromkeys(S(r) for r in ALL if ok(r) and med(r)=='seal')); alls=list(dict.fromkeys(S(r) for r in ALL if ok(r)))
out['stem stands alone, INDUS seals']={e:stand(raw,e) for e in('740','520','090','400','390','151','527')}; out['stem stands alone, INDUS all media']={e:stand(alls,e) for e in('740','520','090','400','390','151','527')}
nm=sorted({n for n in has}); rs=[ [nm[i] for i in rng.permutation(len(nm))[:1167]] for _ in range(12)]
out['stem stands alone, inside Ur III names (1167 names)']={e:round(float(np.mean([stand(x,e)[0] for x in rs])),3) for e in('mu','a','ni','ga')}
br=legends('brahmi.jsonl'); wh=list({tuple(s for w in l for s in w[0]) for l in br}); wd=list({w[0] for l in br for w in l}); out['stem stands alone, -sya']=(stand(wh,'sya'),stand(wd,'sya'))
# Markov spread for the closing pair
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
v=[stat([(t[-3],t[-2:]) for t in markov(len(IND)) if len(t)>=4],rng,perms=40)['adj'] for _ in range(60)]; out['Markov-1 closing pair range (60 runs)']=[round(float(x),3) for x in np.quantile(v,[0,.05,.5,.95,1])]
v=[stat([(t[-2],t[-1]) for t in markov(len(IND)) if len(t)>=3],rng,perms=40)['adj'] for _ in range(40)]; out['Markov-1 final sign range']=[round(float(x),3) for x in np.quantile(v,[0,.05,.5,.95,1])]
json.dump(out,open('c3c.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=str)
for k,v in out.items(): print(k,v)
