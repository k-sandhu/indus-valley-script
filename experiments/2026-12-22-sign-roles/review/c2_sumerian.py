"""C2. Same enrichment, own code. Shows every high-enrichment addition, matches sample size, restricts to names attested on seals."""
from load import ROOT, json, collections
import numpy as np, sys
sys.stdout.reconfigure(encoding='utf8'); rng=np.random.default_rng(5); out={}
P=ROOT/'data/raw/2026-10-21-head-direction-corpora/normalized/sux-ur3.adapted.jsonl'
seg=set(); whole=set(); names=set(); nt=collections.Counter(); seen=set(); title_words=collections.Counter()
for l in open(P,encoding='utf8'):
    r=json.loads(l)
    if r['completeness'] not in('complete','restored') or not r['units'] or tuple(r['units']) in seen: continue
    seen.add(tuple(r['units'])); whole.add(tuple(r['units'])); i=0; L=[]
    for ln in r['lines']: L.append([w for w in r['word_units'][i:i+len(ln)]]); i+=len(ln)
    for i in range(len(L)):
        for k in(1,2):
            t=tuple(s for x in L[i:i+k] for w in x for s in w)
            if len(t)>1: seg.add(t)
    tg=[t[0] if len(t)==1 else 'MIX' for t in r['tags']]
    for i,(w,g) in enumerate(zip(r['word_units'],tg)):
        if g=='NAME': names.add(tuple(w))
        if g=='TITLE': title_words[tuple(w)]+=1
        if g=='NAME' and i+1<len(tg): nt[tuple(w),tuple(r['word_units'][i+1]) if tg[i+1]=='TITLE' else '-']+=1
lines={}; ln2=[]
for l in open(ROOT/'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl',encoding='utf8'):
    if '"natural_line"' not in l or '"sumerian"' not in l: continue
    r=json.loads(l)
    if r['corpus']!='sumerian' or r['kind']!='natural_line' or r.get('genre')!='Administrative': continue
    i=0; u=r['units']
    while i<len(u) and str(u[i]).startswith('NUM'): i+=1
    t=tuple(u[i:])
    if len(t)>1: lines[t]=(r['words'][-1],r['gold'][-1],tuple(r['word_units'][-1]) if r['word_units'] else ()); 
    w=[(tuple(a),g) for a,g in zip(r['word_units'],r['gold'])]; w=[x for x in w if not(x[1]=='NUMBER')]; ln2.append(w)
A=set(seg)|set(lines); ext=collections.Counter(t[-1] for t in A if len(t)>2 and t[:-1] in A)
fs=collections.Counter(t[-1] for t in seg); fl=collections.Counter(t[-1] for t in lines); ns,nl=len(seg),len(lines)
out['n']=(ns,nl,len(whole))
enr={e:((fl[e]+.5)/(nl+1))/((fs[e]+.5)/(ns+1)) for e in ext if ext[e]>=8}
gold={e:collections.Counter((lines[t][1],len(lines[t][2])==1) for t in lines if t[-1]==e).most_common(2) for e in enr}
top=sorted(enr,key=lambda e:-enr[e])[:20]; out['ranked additions']=[(e,round(enr[e],1),ext[e],fl[e],fs[e],str(gold[e])) for e in top]
# hand class for the top list by what the sign does, stated before comparison with 400
CL={'gur':'measure','geš':'measure/material','NUM:2(ban₂)':'measure','babbar':'quality','sag₁₀':'quality','min':'number/second','maškim':'office noun (commissioner)','ta':'ending','še₃':'ending','me':'copula','kam':'copula on numerals','am₃':'copula'}
out['classes of additions with enrichment above 6']=[(e,round(enr[e],1),CL.get(e,'?')) for e in top if enr[e]>6]
# Indus values for the same statistic from the raw claim: tablet 133/488 v seal 49/1364 = 7.6; after the jar 33.8 v 1.6 = 21
# single-sign titles: which exceed Indus-like enrichment at Indus sample size (1364 seals, 488 lines)? 
tw={w[0]:c for w,c in title_words.items() if len(w)==1}; seglist=list(seg); linelist=list(lines)
occ=['engar','maškim','sukkal','ugula','šabra','nar','unu₃','šidim','ad₂.KID','ašgab','sipa','muhaldim','sagi','ensi₂','simug','ma₂.lah₅','lunga','šu.ku₆','aga₃.us₂','i₃.du₈','gudu₄','kurušda','šuš₃','nagar','bahar₂','lugal','santana','šandana','dam.gar₃','ra₂.gaba','šagina']
out['office nouns, enrichment (final in lines/final in seals)']={e:(round(((fl[e]+.5)/(nl+1))/((fs[e]+.5)/(ns+1)),2),fl[e],fs[e]) for e in occ if fl[e]+fs[e]>0}
R=collections.defaultdict(list)
fsI=np.array([t[-1] for t in seglist]); flI=np.array([t[-1] for t in linelist])
for _ in range(400):
    a=collections.Counter(fsI[rng.integers(ns,size=1364)]); b=collections.Counter(flI[rng.integers(nl,size=488)])
    for e in ('engar','maškim','sukkal','ugula','ta','še₃','me','šabra'): R[e].append(((b[e]+.5)/489)/((a[e]+.5)/1365))
out['subsampled to Indus size, 10-50-90%']={e:[round(float(x),1) for x in np.quantile(v,[.1,.5,.9])] for e,v in R.items()}
# titles restricted to people attested on seals: name + following word in account lines vs on seals
seal_title=collections.Counter(); seal_none=0; line_title=collections.Counter(); line_none=0; line_other=collections.Counter()
SN={}
for (n,t),c in nt.items(): SN.setdefault(n,collections.Counter())[t]+=c
tset={w for w in title_words}
ls=collections.defaultdict(set)
for w in ln2:
    for i,(a,g) in enumerate(w):
        if g!='NAME': continue
        stem=a; extra=None
        if a not in SN:
            for e in(('ta',),('še₃',),('ra',),('ke₄',),('ka',)):
                if a[-1:]==e and a[:-1] in SN: stem=a[:-1]; extra=e[0]
        if stem in SN:
            nx=w[i+1] if i+1<len(w) else None
            ls[stem].add('ending '+extra if extra else 'line end' if nx is None else 'title '+' '.join(nx[0]) if nx[0] in tset else 'maškim' if nx[0]==('maškim',) else 'other word')
cs=collections.Counter(); 
for n in ls:
    for x in ls[n]: cs[x]+=1
ss=collections.Counter()
for n in ls:
    for t in SN[n]: ss['none' if t=='-' else 'title '+' '.join(t)]+=1
out['same names (types) in lines']=(len(ls),cs.most_common(22)); out['same names on seals']=ss.most_common(16)
nN=len(ls); tl=[t for t in set(cs)|set(ss) if t.startswith('title ') and cs[t]+ss[t]>=8]
out['title share of the same names, lines / seals']=sorted([(t,cs[t],ss[t],round((cs[t]+.5)/(ss[t]+.5),2)) for t in tl],key=lambda x:-x[3])[:12]
out['endings on the same names']={k:v for k,v in cs.items() if k.startswith('ending')}
json.dump(out,open('c2.json','w',encoding='utf8'),ensure_ascii=False,indent=1,default=str)
for k,v in out.items(): print(k,v)
