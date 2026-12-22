"""C6 (4) sharpened: an invariant ending on names, against texts that ALSO open with a name but close in another word (title, noun).
Also whole stems as hosts, and the first-sign test without the commonest Sumerian name openings."""
import c6a_match as A
from c6a_match import *
from scipy.stats import fisher_exact
rng=np.random.default_rng(35); A.rng=rng; out={}
cut=lambda t,e:t[:-1] if t[-1]==e and len(t)>1 else t
loc=set(); goods=set()
for l in open(ROOT/'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl',encoding='utf8'):
    if '"natural_line"' not in l or '"sumerian"' not in l: continue
    r=json.loads(l)
    if r['corpus']!='sumerian' or r['kind']!='natural_line' or r.get('genre')!='Administrative' or not r['word_units']: continue
    w=[(tuple(u),g) for u,g in zip(r['word_units'],r['gold']) if g!='NUMBER']; f=tuple(s for u,_ in w for s in u)
    if len(w)>1 and w[0][1]=='NAME' and w[-1][1]=='NOMINAL' and f[-1]!='ta': loc.add(f)
    if w and all(g!='NAME' for _,g in w) and len(f)>1 and f[-1]!='ta': goods.add(f)
leg=set()
for l in legends('sux-ur3.adapted.jsonl'):
    if len(l)>1 and l[0][1]=='NAME' and l[1][1]=='TITLE' and l[1][0]!=('dub','sar'): leg.add(l[0][0]+l[1][0])
yes=[t for t in nm if t[-1]=='ta' and len(t)>2]; pick=lambda L,q:[L[i] for i in rng.permutation(len(L))[:q]]
def far(ts,e,k): return [(cut(t,e)[-k],t[-1]==e) for t in ts if len(cut(t,e))>=max(k,3)]
fs=lambda ts,e:[(t[0],t[-1]==e) for t in ts if len(cut(t,e))>=2]
def row(L,no,k=490,m=680):
    X=[pick(yes,k)+pick(no,m) for _ in range(8)]; q=lambda g:round(float(np.median([icc(g(x)) for x in X])),2)
    out[L]=dict(n=len(X[0]),pool=len(no),last1=q(lambda x:last(x,'ta',1)),last2=q(lambda x:last(x,'ta',2)),back2=q(lambda x:far(x,'ta',2)),back3=q(lambda x:far(x,'ta',3)),first=q(lambda x:fs(x,'ta')),adj=medstat([last(x,'ta',1) for x in X],rng,N=5000,perms=40)['adj'])
row('name+ta v account lines that open with a name and close in a noun or title',list(loc)); row('name+ta v seal legends name+title (dub sar left out)',list(leg)); row('name+ta v lines with no name',list(goods))
c=collections.Counter(t[0] for t in yes); big={s for s,_ in c.most_common(5)}; y0=yes; yes=[t for t in y0 if t[0] not in big]; row('as above, five commonest name openings removed',list(goods),k=min(490,len(yes)),m=round(min(490,len(yes))*1.38)); yes=y0
half=pick(list(loc),340)+pick([t for t in nm if t[-1] not in('ta','še₃','ra','ke₄') and len(t)>2],340); row('name+ta v half name-first lines, half bare names',half)
no_op=[t for t in SL if not(len(t)>1 and t[1] in('002','060'))]
for lab,ts in(('INDUS jar, seals',SL),('INDUS jar, seals without opener',no_op),('INDUS jar, tablets',TB)): out[lab]=dict(n=len(ts),last1=round(icc(last(ts,'740',1)),2),last2=round(icc(last(ts,'740',2)),2),back2=round(icc(far(ts,'740',2)),2),back3=round(icc(far(ts,'740',3)),2),first=round(icc(fs(ts,'740')),2))
# whole stems: how many element-bearing stems also stand bare
def st(ts,e): s=set(ts); q=[t for t in s if t[-1]==e and len(t)>2]; return sum(t[:-1] in s for t in q),len(q)
j=st(SL,'740'); s=st(br,'sya'); out['whole stem also bare: jar, -sya, Fisher p']=(j,s,float(fisher_exact([[j[0],j[1]-j[0]],[s[0],s[1]-s[0]]])[1]))
no=[t for t in nm if t[-1] not in('ta','še₃','ra','ke₄')]; v=[(lambda q:q[0]/q[1])(st(pick(yes,490)+pick(no,680),'ta')) for _ in range(20)]; out['whole stem also bare: Sumerian ta at Indus size']=round(float(np.mean(v)),3)
json.dump(out,open('c6c.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=float)
print('=====C'); [print(k,v) for k,v in out.items()]
