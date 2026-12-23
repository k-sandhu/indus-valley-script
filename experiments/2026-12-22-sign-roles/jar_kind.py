"""Case ending or class marker? How far does the sign in front predict whether a closing element is present?
A case ending is chosen by the sentence, so the name in front should predict it weakly. A class marker is chosen by the name itself.
Same sample size for every script; leave-one-out gain cannot be inflated by rare hosts."""
import sys, json, collections, random
sys.path.insert(0,'review')
import numpy as np
from sel import med
import corp
from corp import legends, egypt, IND
import inspect
rng=np.random.default_rng(5); N=170
def run(name,pairs,kind,R=30):
    k=sum(b for _,b in pairs)
    if len(pairs)<60 or k<8: print(name,'too few',len(pairs),k); return
    pairs=sorted(pairs); m=med([pairs]*R,rng,N=N); full=med([pairs]*5,rng,N=5000)
    if not m or not full: print(name,'too few after filtering'); return
    out[name]=dict(kind=kind,n=len(pairs),with_element=k,at_170=m,full=full); print('%-34s %-13s n=%4d with=%4d  adj %.2f loo %.2f | all data adj %.2f loo %.2f'%(name,kind,len(pairs),k,m['adj'],m['loo'],full['adj'],full['loo']))
print('\n@@'); out={}
def ends(texts,e): return [((t[-2] if t[-1]==e else t[-1]),t[-1]==e) for t in texts if len(t)>2]
def closes(texts,e): return [(t[-2],t[-1]==e) for t in texts if len(t)>2]
for e in('740','520'): run('Indus '+e+' v other last sign',closes(IND,e),'?'); 
for e in('740','400','090'): run('Indus '+e+' v nothing after host',ends(IND,e),'?')

T=[tuple(s for w,_,_ in l for s in w) for l in legends('brahmi.jsonl')]
run('Sanskrit -sya v other last',closes(T,'sya'),'case'); run('Sanskrit -sya v nothing',ends(T,'sya'),'case')
from c2_lines import sumer, places
for e in('ta','še₃'):
    run('Sumerian '+e+' v other last',closes(sumer,e),'case'); run('Sumerian '+e+' v nothing',ends(sumer,e),'case')
run('Sumerian ki v other last',closes(places,'ki'),'class'); run('Sumerian ki v nothing',ends(places,'ki'),'class')
E_=egypt(); nm=list(dict.fromkeys(w for l in E_ for w,g,_ in l if g=='NAME')); wd=list(dict.fromkeys(w for l in E_ for w,g,_ in l)); 
for lab,X in(('name',nm),('word',wd)):
    for e in('\U00013296','\U00013000','\U00013050','\U000131CB','\U000133CF'):
        run('Egyptian %s U+%X v other last'%(lab,ord(e)),closes(X,e),'class' if e=='\U00013296' else 'sound'); run('Egyptian %s U+%X v nothing'%(lab,ord(e)),ends(X,e),'class' if e=='\U00013296' else 'sound')
json.dump(out,open('jar_kind.json','w'),indent=1,default=float)
