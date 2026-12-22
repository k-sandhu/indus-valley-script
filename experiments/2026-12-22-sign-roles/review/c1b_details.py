"""C1 follow-ups: order of 090 and 400, direction, code variants, Mohenjo-daro alone, length-matched jar share, looser filters."""
from load import *; import numpy as np
from scipy.stats import fisher_exact
out={}; F=[r for r in ALL if ok(r)]; M=lambda r:'tablet' if tab(r) else med(r)
def dt(rows,m): return {S(r) for r in rows if M(r)==m}
def two(a,n,b,m): return dict(tablet=(a,n,round(a/max(n,1),3)),seal=(b,m,round(b/max(m,1),4)),p=float(fisher_exact([[a,n-a],[b,m-b]])[1]))
A,B=dt(F,'tablet'),dt(F,'seal')
seq=lambda ts,s:[' '.join(t) for t in ts if any(t[i:i+len(s)]==s for i in range(len(t)))]
out['740 090 400 on tablets']=seq(A,('740','090','400')); out['740 090 400 on seals']=seq(B,('740','090','400')); out['740 400 090 anywhere']=seq(A|B,('740','400','090'))
f=lambda ts:(sum(t[-3:]==('740','090','400') for t in ts),sum(t[-2:]==('740','090') or t[-3:]==('740','090','400') for t in ts)); a,b=f(A),f(B); out['comb after 740 090']=two(*a,*b)
J=lambda ts,j=('740',),c=('400',),m=('090',):(sum(len(t)>1 and t[-2] in j and t[-1] in c for t in ts),sum(t[-1] in j or (len(t)>1 and t[-2] in j and t[-1] in c+m) for t in ts))
JV=('740','741','742','745','752'); CV=('400','401','402'); MV=('090','091','095')
out['base']=two(*J(A),*J(B)); out['jar, comb and man variants merged']=two(*J(A,JV,CV,MV),*J(B,JV,CV,MV)); out['variant jars only 741 742 745 752']=two(*J(A,JV[1:],CV,MV),*J(B,JV[1:],CV,MV))
RL=[r for r in F if r['direction']=='R/L']; out['R/L faces only']=two(*J(dt(RL,'tablet')),*J(dt(RL,'seal'))); 
out['400 at the first position, by medium and direction']=str(collections.Counter((M(r),r['direction']) for r in F if S(r)[0]=='400')); out['tablet comb-final faces by direction']=str(collections.Counter(r['direction'] for r in F if tab(r) and S(r)[-1]=='400')); out['tablet jar-final faces by direction']=str(collections.Counter(r['direction'] for r in F if tab(r) and S(r)[-1]=='740'))
MD=[r for r in F if r['site']=='Mohenjo-daro']; out['Mohenjo-daro only']=two(*J(dt(MD,'tablet')),*J(dt(MD,'seal'))); H=[r for r in F if r['site']=='Harappa']; out['Harappa only']=two(*J(dt(H,'tablet')),*J(dt(H,'seal')))
O=[r for r in F if r['site'] not in('Harappa','Mohenjo-daro')]; out['other sites']=two(*J(dt(O,'tablet')),*J(dt(O,'seal')))
R={S(r) for r in F if r['object_type']=='ROD'}; out['rods']=(J(R),len(R)); rm={S(r) for r in F if r['object_type']=='ROD' and r['site']=='Mohenjo-daro'}; out['rods v seals at Mohenjo-daro']=two(*J(rm),*J(dt(MD,'seal')))
loose=[r for r in ALL if r['record_id'] not in BAD and r['length']>=2 and S(r)[-1]!='000' and S(r)[-2]!='000']; out['no completeness filter, last two signs legible']=two(*J(dt(loose,'tablet')),*J(dt(loose,'seal')))
out['objects rather than texts']=two(*J([S(r) for r in F if tab(r)]),*J([S(r) for r in F if med(r)=='seal']))
st=lambda t:t[:-1] if t[-1]=='400' else t
out['jar closes stripped text, by stem length (tablet, seal)']={L:tuple((sum(st(t)[-1]=='740' for t in q),len(q),round(sum(st(t)[-1]=='740' for t in q)/max(1,len(q)),2)) for q in([t for t in A if min(len(st(t)),6)==L],[t for t in B if min(len(st(t)),6)==L])) for L in range(2,7)}
nq=[t for t in A if '700' not in t]; out['jar closes stripped text, tablets without count signs']=round(sum(st(t)[-1]=='740' for t in nq)/len(nq),3)
cl=collections.Counter; tA=cl(st(t)[-1] for t in A if t[-1]=='400'); nA=cl(t[-1] for t in A if t[-1]!='400'); tB=cl(st(t)[-1] for t in B if t[-1]=='400'); nB=cl(t[-1] for t in B if t[-1]!='400')
for s in('740','520','390','151','158','154','156','892','236','226','525'): out[f'comb after {s}']=dict(tablet=(tA[s],tA[s]+nA[s]),seal=(tB[s],tB[s]+nB[s]))
out['rank of 400 among closing signs on seals']=[x[0] for x in cl(t[-1] for t in B).most_common(8)]
# leave one group out for the headline contrast (site, technique)
json.dump(out,open('c1b.json','w'),indent=1,default=str)
for k,v in out.items(): print(k,v)
