"""C3 second half. Does 'share closed, hosts per 80, top host' separate a genitive from a free title, a determinative or a compound element?"""
from corp import *; import numpy as np, sys; sys.stdout.reconfigure(encoding='utf8'); rng=np.random.default_rng(4); out={}
def pr(ts,end,lab,host=None):
    k=len(end); ts=[t for t in ts if len(t)>k]; h=[t[-k-1] for t in ts if t[-k:]==end]
    d=[len({h[i] for i in rng.permutation(len(h))[:80]}) for _ in range(300)] if len(h)>=80 else [np.nan]
    c=collections.Counter(h); out[lab]=dict(texts=len(ts),uses=len(h),share=round(len(h)/len(ts),3),hosts_per_80=round(float(np.mean(d)),1),top_host=round(c.most_common(1)[0][1]/len(h),3) if h else None)
u3=legends('sux-ur3.adapted.jsonl'); br=legends('brahmi.jsonl'); eg=egypt(); flat=lambda ws:tuple(s for w in ws for s in w[0])
pr([t for t in IND if len(t)>=3],('740',),'INDUS 740 closing seal texts'); pr([t for t in IND if len(t)>=3],('520',),'INDUS 520')
nt=list({(l[0][0],l[1][0]) for l in u3 if len(l)>1 and l[0][1]=='NAME' and l[1][1]=='TITLE'})
n1=list({(l[0][0],l[1][0] if len(l)>1 and l[1][1]=='TITLE' else ()) for l in u3 if l and l[0][1]=='NAME'})
pr([a+b for a,b in nt],('dub','sar'),'FREE TITLE: Ur III dub sar after a name, among name+title')
pr([a+b for a,b in n1],('dub','sar'),'FREE TITLE: dub sar, among all owner lines with or without title')
# cut to the Indus number of texts
i=rng.permutation(len(n1))[:1167]; pr([n1[j][0]+n1[j][1] for j in i],('dub','sar'),'FREE TITLE: dub sar, cut to 1167 owner texts')
wh=list({flat(l) for l in br}); pr([t for t in wh if len(t)>=3],('sya',),'GENITIVE: Brahmi -sya, whole legends')
pr([w for w in {w[0] for l in br for w in l} if len(w)>=3],('sya',),'GENITIVE: Brahmi -sya, all words')
pr([w for w in {w[0] for l in br for w in l if set(w[2])<={'NAME'}} if len(w)>=3],('sya',),'GENITIVE: Brahmi -sya, words tagged NAME only')
en={w[0] for l in eg for w in l if w[1]=='NAME' and len(w[0])>=3}; c=collections.Counter(t[-1] for t in en)
for e,_ in c.most_common(4): pr(en,(e,),'Egyptian name-final '+e+' U+%X'%ord(e))
et=[flat(l)[::-1] for l in eg if len(l)>=2 and l[0][1]=='TITLE']; c=collections.Counter(t[-1] for t in et)
for e,_ in c.most_common(2): pr(et,(e,),'Egyptian title edge '+e+' U+%X'%ord(e))
sn={w[0] for l in u3 for w in l if w[1]=='NAME' and len(w[0])>=3}; c=collections.Counter(t[-1] for t in sn)
for e,_ in c.most_common(4): pr(sn,(e,),'COMPOUND PART: Ur III name-final '+e)
pr([t[::-1] for t in sn],('ur',),'COMPOUND HEAD: Ur III name-initial ur, read from the front'); pr([t[::-1] for t in sn],('lu₂',),'COMPOUND HEAD: Ur III name-initial lu₂, read from the front')
pl={w[0] for l in u3 for w in l if w[1]=='PLACE' and len(w[0])>=2}; pr(pl,('ki',),'DETERMINATIVE: ki after place names')
json.dump(out,open('c3b.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,v)
