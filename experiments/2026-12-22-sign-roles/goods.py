"""Which closing signs refuse the comb on tablets, and are those the signs that numbers stand before?"""
import collections, json
import numpy as np
from scipy.stats import fisher_exact, spearmanr
from endings import med
from comb import clean
SH={'390','405','407'}
def num(s): return s[:2] in('00','01','03') and s not in('013','010','030')
T={'tablet':set(),'seal':set(),'pot':set()}
for r in clean:
    m={'mould':'tablet','incised':'tablet'}.get(med(r['object_type']),med(r['object_type']))
    if m in T and r['length']>=2: T[m].add(tuple(r['signs_reading_rtl']))
print('\n@@ closing signs with 4+ tablet texts: comb rate, and share of uses (seals+tablets) with a stroke group right before')
A=T['tablet']|T['seal']; row=[]
def core(t): return t[:-1] if t[-1]=='400' and len(t)>2 else t
cl=collections.defaultdict(list)
for t in T['tablet']: cl[core(t)[-1]].append(t[-1]=='400' and len(t)>2)
for c,v in sorted(cl.items(),key=lambda x:-len(x[1])):
    if len(v)<4 or c in('700','400'): continue
    h=[core(t)[-2] for t in A if len(core(t))>1 and core(t)[-1]==c]; row.append((c,len(v),np.mean(v),len(h),np.mean([num(x) for x in h]))); print(c,'n=%d comb %.2f | hosts %d stroke-group share %.2f'%row[-1][1:])
a=sum(sum(cl[c]) for c in SH); b=sum(len(cl[c]) for c in SH); c0=sum(sum(v) for c,v in cl.items() if c not in SH|{'700','400'} and not num(c)); d=sum(len(v) for c,v in cl.items() if c not in SH|{'700','400'} and not num(c))
print('@@ sheaf signs take the comb %d/%d; all other non-number closings %d/%d; p=%.2g'%(a,b,c0,d,fisher_exact([[a,b-a],[c0,d-c0]])[1]))
hs=[num(core(t)[-2]) for t in A if len(core(t))>1 and core(t)[-1] in SH]; ho=[num(core(t)[-2]) for t in A if len(core(t))>1 and core(t)[-1] not in SH|{'700'}]
print('@@ stroke group directly before: sheaf %d/%d %.2f, other closings %d/%d %.2f, p=%.2g'%(sum(hs),len(hs),np.mean(hs),sum(ho),len(ho),np.mean(ho),fisher_exact([[sum(hs),len(hs)-sum(hs)],[sum(ho),len(ho)-sum(ho)]])[1]))
x=[r for r in row]; print('@@ across closings, comb rate v stroke-group share: Spearman',spearmanr([r[2] for r in x],[r[4] for r in x]))
print('@@ stroke values before each sheaf sign'); 
for s in sorted(SH): print(s,collections.Counter(core(t)[-2] for t in A if len(core(t))>1 and core(t)[-1]==s).most_common(8))
# does a sheaf stand before the jar?  (a jar name built on a sheaf: 'of the sheaf')
j=[t for t in A if core(t)[-1]=='740' and len(core(t))>1]; js=[t for t in j if core(t)[-2] in SH]; print('@@ sheaf + jar: %d of %d jar names; on tablets comb rate %s'%(len(js),len(j),(sum(t[-1]=='400' for t in js if t in T['tablet']),sum(t in T['tablet'] for t in js))))
