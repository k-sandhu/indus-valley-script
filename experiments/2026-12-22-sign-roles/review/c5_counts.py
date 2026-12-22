"""C5. Comb name-face with a count face. One vote per distinct text; strata for technique, sides, site, phase; batches."""
from load import *; import numpy as np, re
from scipy.stats import fisher_exact
rng=np.random.default_rng(12); out={}
def cnt(t): return any({t[i],t[i+1]}&{'700'} and (t[i] if t[i+1]=='700' else t[i+1])[:2]=='03' for i in range(len(t)-1)) and len(t)<=3
rows=[]
for f,rs in fam.items():
    if not tab(rs[0]) or rs[0]['record_id'] in BAD: continue
    good=[r for r in rs if r['complete_observed'] and r['single_line'] and not r['has_unknown_sign']]
    nm=[r for r in good if r['length']>=2 and not cnt(S(r)) and '700' not in S(r)]
    c=any(cnt(S(r)) for r in good); c2=any('700' in S(r) for r in rs)
    others_ok=len(rs)-len(good)==0
    x=rs[0]['metadata']; m=re.match(r'H(\d\d|\d{4})-(\d+)',x['excavation-idno']); g=x['room-grid'].strip('- ')
    b=('g',x['area-section'],g) if g else ('h',m[1],int(m[2])//100) if m else ('o',f)
    for r in {S(r):r for r in nm}.values(): rows.append(dict(t=S(r),comb=S(r)[-1]=='400',jar=S(r)[-1]=='740' or S(r)[-2:]==('740','400'),c=c,c2=c2,ty=rs[0]['object_type'],sides=x['sides'],faces=len(rs),site=rs[0]['site'],phase=x['time'],b=b,clean=others_ok))
def tally(rows,key='c',lab=''):
    # one vote per distinct text: majority share of its copies
    D=collections.defaultdict(list)
    for r in rows: D[r['t'],r['comb']].append(r[key])
    a=[np.mean(v) for (t,c),v in D.items() if c]; b=[np.mean(v) for (t,c),v in D.items() if not c]
    if not a or not b: return None
    x=np.array(a+b); k=len(a); d=np.mean(a)-np.mean(b); nul=np.array([(lambda p:p[:k].mean()-p[k:].mean())(rng.permutation(x)) for _ in range(5000)])
    return dict(comb=(round(float(np.mean(a)),3),len(a)),other=(round(float(np.mean(b)),3),len(b)),diff=round(float(d),3),p=round(float((1+(abs(nul)>=abs(d)-1e-12).sum())/5001),4))
A=rows; out['objects']=len(A); out['all']=tally(A); out['any 700 on the object']=tally(A,'c2')
for ty in('TAB:B','TAB:I'): out[ty]=tally([r for r in A if r['ty']==ty])
out['Harappa']=tally([r for r in A if r['site']=='Harappa'])
for ty in('TAB:B','TAB:I'): out['Harappa '+ty]=tally([r for r in A if r['site']=='Harappa' and r['ty']==ty])
out['two or more inscribed faces recorded, all legible']=tally([r for r in A if r['faces']>=2 and r['clean']])
for ty in('TAB:B','TAB:I'): out['2+ legible faces '+ty]=tally([r for r in A if r['faces']>=2 and r['clean'] and r['ty']==ty])
out['jar names only']=tally([r for r in A if r['jar']])
for ty in('TAB:B','TAB:I'): out['jar names only '+ty]=tally([r for r in A if r['jar'] and r['ty']==ty])
out['jar names only, Harappa']=tally([r for r in A if r['jar'] and r['site']=='Harappa'])
out['faces recorded: comb v other']=(round(float(np.mean([r['faces']>=2 for r in A if r['comb']])),3),round(float(np.mean([r['faces']>=2 for r in A if not r['comb']])),3))
for s in('1','2','3'): out['sides='+s]=tally([r for r in A if r['sides']==s])
# Mantel-Haenszel over technique x stem length x phase, one vote per text and stratum
def mh(rows,keyf):
    D=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in rows: D[keyf(r)][r['t'],r['comb']].append(r['c'])
    num=den=0; o=e=v=0
    for s,d in D.items():
        a=sum(np.mean(x)>=.5 for (t,c),x in d.items() if c); b=sum(np.mean(x)<.5 for (t,c),x in d.items() if c); c_=sum(np.mean(x)>=.5 for (t,c),x in d.items() if not c); dd=sum(np.mean(x)<.5 for (t,c),x in d.items() if not c); n=a+b+c_+dd
        if n<2: continue
        num+=a*dd/n; den+=b*c_/n; o+=a; e+=(a+b)*(a+c_)/n; v+=(a+b)*(c_+dd)*(a+c_)*(b+dd)/(n*n*(n-1))
    from scipy.stats import chi2
    return dict(OR=round(num/den,2) if den else None,p=round(float(chi2.sf((abs(o-e)-.5)**2/v,1)),4) if v else None,strata=len(D))
ln=lambda r:min(len(r['t'])-r['comb'],5); ph=lambda r:r['phase'][:9]
out['MH technique']=mh(A,lambda r:r['ty']); out['MH technique x length']=mh(A,lambda r:(r['ty'],ln(r))); out['MH technique x length x site x phase']=mh(A,lambda r:(r['ty'],ln(r),r['site'],ph(r))); out['MH technique x sides']=mh(A,lambda r:(r['ty'],r['sides'])); out['MH technique x sides x length, Harappa']=mh([r for r in A if r['site']=='Harappa'],lambda r:(r['ty'],r['sides'],ln(r)))
out['MH technique x length, jar names']=mh([r for r in A if r['jar']],lambda r:(r['ty'],ln(r)))
# each find batch once: batch mean for comb and other texts; shuffle within batch
B=collections.defaultdict(lambda:collections.defaultdict(list))
for r in A: B[r['b']][r['comb']].append(r['c'])
q=[(np.mean(d[True]),np.mean(d[False])) for d in B.values() if d[True] and d[False]]; d=np.array([x-y for x,y in q]); sg=np.array([np.mean(d*rng.choice([-1,1],len(d))) for _ in range(5000)])
out['within find batches']=dict(batches=len(d),comb=round(float(np.mean([x for x,y in q])),3),other=round(float(np.mean([y for x,y in q])),3),p=round(float((1+(abs(sg)>=abs(d.mean())).sum())/5001),4))
ub=list(B); est=[]
Bt=collections.defaultdict(list)
for r in A: Bt[r['b']].append(r)
for _ in range(1000):
    D=collections.defaultdict(list)
    for i in rng.integers(len(ub),size=len(ub)):
        for r in Bt[ub[i]]: D[r['t'],r['comb']].append(r['c'])
    a=[np.mean(v) for (t,c),v in D.items() if c]; b=[np.mean(v) for (t,c),v in D.items() if not c]; est.append(np.mean(a)-np.mean(b))
out['batch bootstrap diff 95%']=[round(float(x),3) for x in np.quantile(est,[.025,.975])]
# their tally: distinct (text, bool) pairs
P={(r['t'],r['c2']) for r in A}; f=lambda e:(sum(c for t,c in P if (t[-1]=='400')==e),sum((t[-1]=='400')==e for t,c in P)); out['pairs (text,count) counted as they did']=(f(True),f(False))
json.dump(out,open('c5.json','w'),indent=1,default=str)
for k,v in out.items(): print(k,v)
print('--- extra'); ex={}
ex['non-jar names only']=tally([r for r in A if not r['jar']]); ex['non-jar, Harappa']=tally([r for r in A if not r['jar'] and r['site']=='Harappa'])
ex['two-sided Harappa jar names']=tally([r for r in A if r['jar'] and r['site']=='Harappa' and r['sides']=='2']); ex['two-sided Harappa all']=tally([r for r in A if r['site']=='Harappa' and r['sides']=='2'])
ex['two-sided jar names']=tally([r for r in A if r['jar'] and r['sides']=='2'])
ex['3+ signs besides the comb, two-sided']=tally([r for r in A if len(r['t'])-r['comb']>=3 and r['sides']=='2'])
json.dump(out|ex,open('c5.json','w'),indent=1,default=str)
for k,v in ex.items(): print(k,v)
