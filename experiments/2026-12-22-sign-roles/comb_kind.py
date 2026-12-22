"""The same question for the comb and the man sign, and for the jar on the same tablets. Distinct texts.
host1 = the sign directly in front; host2 = the last sign of the name once the jar (and man) are taken off."""
import sys, json, collections
sys.path.insert(0,'review')
import numpy as np
from sel import med
from endings import med as cls
from comb import clean
rng=np.random.default_rng(7)
T=collections.defaultdict(set)
for r in clean:
    m=cls(r['object_type']); m='seal' if m=='seal' else 'tablet' if m in('mould','incised') else None
    t=tuple(r['signs_reading_rtl'])
    if m and len(t)>1 and t[-1]!='700': T[m].add(t)
def strip(t,e): return t[:-1] if t[-1]==e and len(t)>1 else t
out={}
def run(n,p):
    p=sorted(p); k=sum(b for _,b in p); a=med([p]*20,rng,N=170); f=med([p]*5,rng,N=5000); out[n]=dict(n=len(p),k=k,at_170=a,full=f)
    print('%-52s n=%4d with=%3d'%(n,len(p),k),*('adj %.2f loo %.2f z %.1f p %.3f |'%(x['adj'],x['loo'],x['z'],x['p']) if x else 'too few |' for x in(a,f)))
print('\n@@')
tb=sorted(T['tablet']); sl=sorted(T['seal'])
run('comb on tablets, sign in front',[(strip(t,'400')[-1],t[-1]=='400') for t in tb])
x=[]
for t in tb:
    s=strip(t,'400'); c=s!=t; s=strip(strip(s,'090'),'740'); x.append((s[-1],c))
run('comb on tablets, last sign of the bare name',x)
x=[]
for t in tb:
    s=strip(t,'400'); c=s!=t
    if s[-1]=='740' and len(s)>1: x.append((s[-2],c))
run('comb on tablets after the jar, sign before the jar',x)
for lab,X in(('tablets',tb),('seals',sl)):
    y=[strip(strip(t,'400'),'090') for t in X]; y=[t for t in dict.fromkeys(y) if len(t)>1]
    run('jar on '+lab+', last sign of the bare name',[(strip(t,'740')[-1],t[-1]=='740') for t in y])
    y=[strip(t,'400') for t in X]; y=[t for t in dict.fromkeys(y) if len(t)>2 and ('740' in(t[-1],t[-2]))]
    run('man on '+lab+' after the jar, sign before the jar',[(t[-3] if t[-1]=='090' else t[-2],t[-1]=='090') for t in y])
json.dump(out,open('comb_kind.json','w'),indent=1,default=float)
