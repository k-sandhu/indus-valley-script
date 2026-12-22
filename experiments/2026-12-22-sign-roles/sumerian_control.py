"""Run the Indus comb search, unchanged, on readable Ur III seals and account lines.
Which single signs extend a complete text, with the bare form on seals and the extended form on tablets?"""
import json, collections, sys
import roles as r
sys.stdout.reconfigure(encoding='utf8')
seal=collections.Counter(); tab=collections.Counter(); gloss=collections.defaultdict(collections.Counter)
seen=set()
for line in open(r.SEALS/'sux-ur3.adapted.jsonl',encoding='utf8'):
    x=json.loads(line)
    if x['completeness'] not in('complete','restored') or not x['units']: continue
    k=tuple(x['units'])
    if k in seen: continue
    seen.add(k)
    # each physical line and each run of two lines is a legend segment
    w={}; segs=[]
    lines=[]; it=iter(zip(x['words'],x['word_units']))
    for ln in x['lines']:
        u=[]
        for _ in ln:
            try: u+=next(it)[1]
            except StopIteration: break
        lines.append(tuple(u))
    for i in range(len(lines)):
        for m in(1,2):
            s=sum(lines[i:i+m],())
            if len(s)>=2: segs.append(s)
    for s in set(segs): seal[s]+=1
for line in open(r.BRONZE,encoding='utf8'):
    if '"corpus": "sumerian"' not in line or '"natural_line"' not in line: continue
    x=json.loads(line)
    if x.get('genre')!='Administrative': continue
    u=x['units']; g=[]
    for w,un in zip(x['gold'],x['word_units']): g+=[w]*len(un)
    # drop the opening quantity, as the Indus count sits on its own face
    i=0
    while i<len(u) and str(u[i]).startswith('NUM'): i+=1
    t=tuple(u[i:])
    if len(t)>=2:
        tab[t]+=1; gloss[t][x['words'][-1]]+=1
allt=set(seal)|set(tab)
c=collections.defaultdict(lambda:[0,0,0]); ex=collections.defaultdict(list)
for t in allt:
    s=t[:-1]
    if len(s)>=2 and s in allt:
        a,b=(s in seal),(t in seal)
        c[t[-1]][0 if a and not b else 1 if b and not a else 2]+=1
        if a and not b and len(ex[t[-1]])<4: ex[t[-1]].append(' '.join(t))
print('distinct seal segments',len(seal),'distinct account lines',len(tab))
print('sign: bare on seals only / extended on seals only / neither | share of final signs on tablets vs seals')
fs=collections.Counter(t[-1] for t in seal); ft=collections.Counter(t[-1] for t in tab)
for e,v in sorted(c.items(),key=lambda x:-(x[1][0]-x[1][1]))[:16]:
    print(e,v,'%.3f vs %.3f'%(ft[e]/len(tab),fs[e]/len(seal)),ex[e])
print('most reversed:',sorted(((v[1]-v[0],e,v) for e,v in c.items()),reverse=True)[:6])
