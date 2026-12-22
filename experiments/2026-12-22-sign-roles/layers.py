"""Order of the outer marks, and whether the title-like opener and the comb share a text. Distinct texts, full Lipi export."""
import collections, json, random
from scipy.stats import fisher_exact
from endings import med
from comb import clean
T=collections.defaultdict(set)
for r in clean:
    m=med(r['object_type']); m='seal' if m in('seal','sealing') else 'tablet' if m in('mould','incised') else None
    if m and r['length']>=2: T[m].add(tuple(r['signs_reading_rtl']))
opn=lambda t:len(t)>3 and t[1] in('002','060')
print('\n@@'); out={}
for m in('tablet','seal'):
    X=T[m]
    a=[t for t in X if t[-1]=='400' and t[-2]=='740']; b=[t for t in X if t[-1]=='740']
    # compare on the name without its comb so that lengths match
    r=[]
    for L in range(4,8):
        aa=[t for t in a if len(t)-1==L]; bb=[t for t in b if len(t)==L]; r.append((L,sum(map(opn,aa)),len(aa),sum(map(opn,bb)),len(bb)))
    oa,na=sum(x[1] for x in r),sum(x[2] for x in r); ob,nb=sum(x[3] for x in r),sum(x[4] for x in r)
    # exact stratified test by permuting the comb label within length
    rng=random.Random(1); pool={L:[1]*(x+y)+[0]*(n+k-x-y) for L,x,n,y,k in r}; hits=0
    for _ in range(20000):
        s=0
        for L,x,n,y,k in r: s+=sum(rng.sample(pool[L],n))
        hits+=s<=oa
    print(m,'opener with jar+comb %d/%d, with jar only %d/%d'%(oa,na,ob,nb),'Fisher %.2g'%fisher_exact([[oa,na-oa],[ob,nb-ob]])[1],'within length p=%.4f'%((hits+1)/20001),r)
    out[m]={'jar_comb':[oa,na],'jar':[ob,nb],'p_within_length':(hits+1)/20001,'by_length':r}
A=T['seal']|T['tablet']
for x in('740','090','400'):
    for y in('740','090','400'):
        if x!=y: print(x,'immediately before',y,sum((x,y) in zip(t,t[1:]) for t in A))
nx=collections.Counter(t[i+1] if i+1<len(t) else 'END' for t in A for i,s in enumerate(t) if s=='090' and i and t[i-1]=='740'); print('after jar+man',nx.most_common(8))
nx=collections.Counter(t[i+1] if i+1<len(t) else 'END' for t in A for i,s in enumerate(t) if s=='400' and i and t[i-1]=='740'); print('after jar+comb',nx.most_common(8))
nx=collections.Counter(t[i-1] if i else 'START' for t in A for i,s in enumerate(t) if s=='090'); print('before man',nx.most_common(8))
json.dump(out,open('layers.json','w'),indent=1)
