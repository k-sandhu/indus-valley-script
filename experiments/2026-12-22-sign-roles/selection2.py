"""Loophole check. If Indus legends close in a two-sign title, the third sign from the end should select the
closing PAIR no more than a Sumerian name selects the title after it. Also: does the opener select the ending?"""
import collections, json, sys
import numpy as np
import roles as r
from selection_core import measure
sys.stdout.reconfigure(encoding='utf8')
C=r.cached(); ind=list(r.load_indus()); strip=lambda t:t[:-1] if t[-1]=='400' and len(t)>2 else t
ind=list(dict.fromkeys(strip(t) for t in ind))
def body(t): return t[2:] if len(t)>2 and t[1] in('002','060') else t
S={}
S['Indus: 3rd-last sign > closing pair (any)']=[(t[-3],t[-2]+' '+t[-1]) for t in ind if len(t)>=4]
S['Indus: 3rd-last > closing pair, only pairs ending in 740']=[(t[-3],t[-2]+' '+t[-1]) for t in ind if len(t)>=4 and t[-1]=='740']
S['Indus: 2nd-last sign > final sign']=[(t[-2],t[-1]) for t in ind if len(t)>=3]
S['Indus: 3rd-last sign > final sign']=[(t[-3],t[-1]) for t in ind if len(t)>=4]
S['Indus: opener > final sign']=[(t[0],t[-1]) for t in ind if len(t)>=5 and t[1] in('002','060')]
S['Indus: opener > first sign after 002/060']=[(t[2],t[0]) for t in ind if len(t)>=4 and t[1] in('002','060')]
S['Indus: opener > closing pair']=[(t[0],t[-2]+' '+t[-1]) for t in ind if len(t)>=5 and t[1] in('002','060')]
# Sumerian comparisons cut the same way, blind to words: single-person legends, name then title
two=[t for t in C['ur3'] if len(t)>=2 and t[0][0][1]=='NAME' and t[1][0][1]=='TITLE']
flat=list(dict.fromkeys(tuple(s for w in t[:2] for s,_ in w) for t in two))
S['Ur III name+title: 2nd-last sign > final sign']=[(t[-2],t[-1]) for t in flat if len(t)>=3]
S['Ur III name+title: 3rd-last > closing pair']=[(t[-3],t[-2]+' '+t[-1]) for t in flat if len(t)>=4]
nm=list(dict.fromkeys(tuple(s for s,_ in w) for t in C['ur3'] for w in t if w[0][1]=='NAME'))
S['Ur III names only: 2nd-last > final']=[(t[-2],t[-1]) for t in nm if len(t)>=3]
S['Ur III names only: 3rd-last > closing pair']=[(t[-3],t[-2]+' '+t[-1]) for t in nm if len(t)>=4]
eg=list(dict.fromkeys(tuple(s for w in t for s,_ in w)[::-1] for t in C['egypt'] if len(t)==2 and t[0][0][1]=='TITLE' and t[1][0][1]=='NAME'))
S['Egyptian title+name, read from the title edge: 2nd > outer']=[(t[-2],t[-1]) for t in eg if len(t)>=3]
S['Egyptian title+name: 3rd > outer pair']=[(t[-3],t[-2]+' '+t[-1]) for t in eg if len(t)>=4]
bn=list(dict.fromkeys(tuple(s for w in t for s,_ in w) for t in C['brahmi']))
S['Brahmi legends: 2nd-last > final']=[(t[-2],t[-1]) for t in bn if len(t)>=3]
S['Brahmi legends: 3rd-last > closing pair']=[(t[-3],t[-2]+' '+t[-1]) for t in bn if len(t)>=4]
out={k:measure(v,int(sys.argv[1]),seed=5) for k,v in S.items()}
for k,v in out.items(): print(f'{k:62s}',v)
json.dump(out,open(f'val/selection2-{sys.argv[1]}.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
