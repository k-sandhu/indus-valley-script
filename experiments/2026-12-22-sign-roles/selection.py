"""Does the sign before the closing element predict which closing element follows?
Titles attach to people whatever their names end in; inflections and compound parts depend on their host.
Statistic: mutual information between host sign and closing element, minus its shuffled mean, over the
entropy of the closing element. All samples cut to the same number of host-ending pairs."""
import collections, json, sys
import numpy as np
import roles as r
sys.stdout.reconfigure(encoding='utf8')
N=int(sys.argv[1]) if len(sys.argv)>1 else 250; MINE=5
C=r.cached()
def runs(texts,want,kinds=('NAME',)):
    """(edge sign of NAME run, adjacent element) pairs; element = whole word's sign string."""
    out=[]
    for t in texts:
        lab=[w[0][1] if len({x for _,x in w})==1 else 'MIX' for w in t]
        for i,l in enumerate(lab):
            if l!=want: continue
            e=' '.join(s for s,_ in t[i])
            if i and lab[i-1] in kinds: out.append((t[i-1][-1][0],e))
            elif i+1<len(t) and lab[i+1] in kinds: out.append((t[i+1][0][0],e))
    return out
S={}
S['Ur III: name + title']=runs(C['ur3'],'TITLE')
S['Old Akkadian-period: name + title']=runs(C['sargonic'],'TITLE')
S['Egyptian: title + name']=runs(C['egypt'],'TITLE')
S['Brahmi: title + name']=runs(C['brahmi'],'TITLE')
S['Ur III: father\'s name after dumu']=runs(C['ur3'],'LINK')
# last two signs inside names: host = penultimate, element = final sign of the name (compound part or ending)
S['Ur III: inside names, last two signs']=[(w[-2][0],w[-1][0]) for t in C['ur3'] for w in t if len(w)>2 and w[0][1]=='NAME']
S['Egyptian: inside names, last two signs']=[(w[-2][0],w[-1][0]) for t in C['egypt'] for w in t if len(w)>2 and w[0][1]=='NAME']
S['Brahmi: inside names, last two signs']=[(w[-2][0],w[-1][0]) for t in C['brahmi'] for w in t if len(w)>2 and w[0][1]=='NAME']
ind=list(r.load_indus()); strip=lambda t:t[:-1] if t[-1]=='400' and len(t)>2 else t
S['INDUS seals: last two signs']=[(strip(t)[-2],strip(t)[-1]) for t in ind if len(strip(t))>=3]
S['INDUS seals: opener (817/861/820..) + 002 | next sign']=[(t[2],t[0]) for t in ind if len(t)>=4 and t[1]=='002']
S['INDUS seals: first two signs']=[(t[1],t[0]) for t in ind if len(t)>=4 and t[1]!='002']
def mi(a,b,na,nb):
    j=np.zeros((na,nb)); np.add.at(j,(a,b),1); j/=len(a); pa,pb=j.sum(1),j.sum(0); k=j>0
    return (j[k]*np.log2(j[k]/np.outer(pa,pb)[k])).sum(), -(pb[pb>0]*np.log2(pb[pb>0])).sum()
rng=np.random.default_rng(3); res={}
for name,p in S.items():
    p=list(dict.fromkeys(p)) if False else p
    vals=[]
    for rep in range(40):
        q=[p[i] for i in rng.permutation(len(p))[:N]]
        c=collections.Counter(b for _,b in q); q=[(a,b) for a,b in q if c[b]>=MINE]
        if len(q)<40 or len({b for _,b in q})<2: continue
        A={x:i for i,x in enumerate({a for a,_ in q})}; B={x:i for i,x in enumerate({b for _,b in q})}
        a=np.array([A[x] for x,_ in q]); b=np.array([B[x] for _,x in q]); m,h=mi(a,b,len(A),len(B))
        nul=np.array([mi(a,b[rng.permutation(len(b))],len(A),len(B))[0] for _ in range(60)])
        vals.append(((m-nul.mean())/max(h-nul.mean(),1e-9),(m-nul.mean())/nul.std(),len(q),len(B)))
    if vals:
        v=np.array(vals); res[name]=dict(pairs=len(p),selection=round(float(np.median(v[:,0])),3),lo=round(float(np.quantile(v[:,0],.1)),3),hi=round(float(np.quantile(v[:,0],.9)),3),z=round(float(np.median(v[:,1])),1),used=int(np.median(v[:,2])),endings=int(np.median(v[:,3])))
    else: res[name]=dict(pairs=len(p),selection=None)
    print(name,res[name])
json.dump(res,open(f'val/selection-{N}.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
