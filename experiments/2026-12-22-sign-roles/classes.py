"""Place 400 among Sumerian signs: for every sign that extends complete texts, how much commoner is it at the
end of account lines than at the end of seal segments? Signs are sorted into classes by the ORACC tag of the
word they close, not by hand: TITLE nouns, case endings/copula (sign closes a word that is longer than the stem),
and other nouns."""
import json, collections, sys, math
import roles as r
sys.stdout.reconfigure(encoding='utf8')
SEALTAG=collections.defaultdict(collections.Counter)
seal=set(); tab={}; seen=set()
for line in open(r.SEALS/'sux-ur3.adapted.jsonl',encoding='utf8'):
    x=json.loads(line)
    if x['completeness'] not in('complete','restored') or not x['units'] or tuple(x['units']) in seen: continue
    seen.add(tuple(x['units'])); it=iter(zip(x['words'],x['word_units'],x['tags'])); lines=[]
    for ln in x['lines']:
        u=[]
        for _ in ln:
            w=next(it,None)
            if w is None: break
            u+=w[1]; SEALTAG[w[1][-1]][(w[2][-1],len(w[1]))]+=1
        lines.append(tuple(u))
    for i in range(len(lines)):
        for m in(1,2):
            s=sum(lines[i:i+m],())
            if len(s)>=2: seal.add(s)
for line in open(r.BRONZE,encoding='utf8'):
    if '"corpus": "sumerian"' not in line or '"natural_line"' not in line: continue
    x=json.loads(line)
    if x.get('genre')!='Administrative': continue
    u=x['units']; i=0
    while i<len(u) and str(u[i]).startswith('NUM'): i+=1
    if len(u)-i>=2: tab[tuple(u[i:])]=(x['words'][-1],x['gold'][-1],len(x['word_units'][-1]))
fs=collections.Counter(t[-1] for t in seal); ft=collections.Counter(t[-1] for t in tab)
allt=seal|set(tab); add=collections.Counter(t[-1] for t in allt if len(t)>2 and t[:-1] in allt)
kind=collections.defaultdict(collections.Counter)
for t,(w,g,n) in tab.items(): kind[t[-1]]['own word '+g if n==1 else 'inside '+g]+=1
rows=[]
for e,n in add.items():
    if n<8: continue
    rr=(ft[e]+.5)/(len(tab)+1)/((fs[e]+.5)/(len(seal)+1)); rows.append((rr,e,n,ft[e],fs[e],kind[e].most_common(2),SEALTAG[e].most_common(1)))
rows.sort(reverse=True)
print('enrichment | sign | stems it extends | final on lines | final on seals | how it is written on lines | commonest seal tag')
for x in rows: print('%.1f'%x[0],*x[1:])
json.dump([dict(sign=x[1],enrichment=round(x[0],3),stems=x[2],line_finals=x[3],seal_finals=x[4],written=x[5]) for x in rows],open('val/sumerian-classes.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
