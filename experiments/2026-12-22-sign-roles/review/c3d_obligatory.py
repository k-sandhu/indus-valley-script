"""C3 last control. Every legend is name + title. One title (scribe, written as one sign) is free; the others keep their real spelling, one or more signs."""
import c6a_match as A
from c6a_match import *
rng=np.random.default_rng(36); A.rng=rng; out={}
cut=lambda t,e:t[:-1] if t[-1]==e and len(t)>1 else t
D=set(); O=set()
for l in legends('sux-ur3.adapted.jsonl'):
    if len(l)>1 and l[0][1]=='NAME' and l[1][1]=='TITLE': (D.add(l[0][0]+('DUBSAR',)) if l[1][0]==('dub','sar') else O.add(l[0][0]+l[1][0]))
D=list(D); O=list(O); M=[t for t in O if any(t[-2:]==x for x in(('nu','banda₃'),('aga₃','us₂'),('dam','gar₃'),('lu₂','lunga'),('ma₂','lah₅')))]; pick=lambda L,q:[L[i] for i in rng.permutation(len(L))[:q]]
far=lambda ts,e,k:[(cut(t,e)[-k],t[-1]==e) for t in ts if len(cut(t,e))>=max(k,3)]
def prof(ts,e): return dict(n=len(ts),share=round(float(np.mean([t[-1]==e for t in ts])),2),closing_pair=stat([(t[-3],t[-2:]) for t in ts if len(t)>=4],rng)['adj'],final_sign=stat([(t[-2],t[-1]) for t in ts if len(t)>=3],rng)['adj'],icc_last1=round(icc(last(ts,e,1)),2),icc_last2=round(icc(last(ts,e,2)),2),back2=round(icc(far(ts,e,2)),2),back3=round(icc(far(ts,e,3)),2),first=round(icc([(t[0],t[-1]==e) for t in ts if len(t)>2]),2))
out['free title DUBSAR v names with other titles as spelled']=prof(pick(D,285)+O,'DUBSAR'); out['same, other titles of two signs only']=prof(pick(D,round(len(M)*.72))+M,'DUBSAR'); out['INDUS 740, seals']=prof(SL,'740')
out['titles in the other set']=collections.Counter(t[-1] for t in O).most_common(10)
json.dump(out,open('c3d.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=float); print('=====D'); [print(k,v) for k,v in out.items()]
