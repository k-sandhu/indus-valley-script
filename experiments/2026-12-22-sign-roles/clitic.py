"""Does the comb attach to every class of name ending, or only to the jar?"""
import collections, json
import numpy as np
from scipy.stats import chi2_contingency
from endings import med
from comb import clean
T={'tablet':set(),'seal':set()}
for r in clean:
    m={'mould':'tablet','incised':'tablet','seal':'seal'}.get(med(r['object_type']))
    if m and r['length']>=2: T[m].add(tuple(r['signs_reading_rtl']))
C=['740','520','390','151','154','156','158','090','407','405','226','236','840','100','176']
print('\n@@ closing sign | tablets: with comb / all | seals: with comb / all')
tab=[]; out={}
for c in C:
    x={m:(sum(len(t)>2 and t[-1]=='400' and t[-2]==c for t in ts),sum(t[-1]==c or (len(t)>2 and t[-1]=='400' and t[-2]==c) for t in ts)) for m,ts in T.items()}
    out[c]=x; print(c,'%d/%d %.2f'%(*x['tablet'],x['tablet'][0]/max(1,x['tablet'][1])),' %d/%d %.3f'%(*x['seal'],x['seal'][0]/max(1,x['seal'][1])))
    if x['tablet'][1]>=5: tab.append((x['tablet'][0],x['tablet'][1]-x['tablet'][0]))
tab=np.array(tab); obs=chi2_contingency(tab)[0]; rng=np.random.default_rng(0); n=tab.sum(1); lab=np.repeat([1,0],tab.sum(0)); idx=np.repeat(np.arange(len(n)),n)
nul=[]
for _ in range(20000):
    z=rng.permutation(lab); k=np.bincount(idx,z,len(n)); nul.append(chi2_contingency(np.c_[k,n-k])[0] if False else (((k-n*z.mean())**2/(n*z.mean())).sum()+((n-k-n*(1-z.mean()))**2/(n*(1-z.mean()))).sum()))
k=tab[:,0]; q=lab.mean(); o=((k-n*q)**2/(n*q)).sum()+((n-k-n*(1-q))**2/(n*(1-q))).sum()
print('@@ closing classes with 5+ tablet texts:',len(n),'heterogeneity of comb rate p=%.3f'%((1+(np.array(nul)>=o-1e-9).sum())/20001))
nj=[(a,b) for c,x in out.items() if c not in('740','090') for a,b in [x['tablet']]]; sj=[(a,b) for c,x in out.items() if c not in('740','090') for a,b in [x['seal']]]
from scipy.stats import fisher_exact
a,b=sum(x for x,_ in nj),sum(y for _,y in nj); c,d=sum(x for x,_ in sj),sum(y for _,y in sj)
print('@@ endings other than jar and man: tablets %d/%d %.3f, seals %d/%d %.3f, p=%.2g'%(a,b,a/b,c,d,c/d,fisher_exact([[a,b-a],[c,d-c]])[1]))
json.dump(dict(classes=out,heterogeneity_p=float((1+(np.array(nul)>=o-1e-9).sum())/20001),other_tablet=[a,b],other_seal=[c,d]),open('val/clitic.json','w'),indent=1)
