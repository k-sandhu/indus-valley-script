"""C1. Independent recount; reclassification; seal shape; rods; find batches; matched period; stem test under proper nulls."""
from load import *
import numpy as np, re
from scipy.stats import fisher_exact, binomtest
rng=np.random.default_rng(11); out={}
F=[r for r in ALL if ok(r)]
def cnt700(r): return any('700' in S(x) for x in fam[r['object_family_id']] if x['record_id']!=r['record_id'])
def m_raw(r): m=med(r); return 'tablet' if m in('mould','incised') else m
def m_re(r): m=m_raw(r); return 'tablet' if m=='seal' and cnt700(r) else m
def jar(t): return t[-1]=='740' or t[-2:] in(('740','400'),('740','090'))
def rates(rows,cl):
    T=collections.defaultdict(set)
    for r in rows: T[cl(r)].add(S(r))
    o={}
    for m in('seal','tablet','other'):
        ts=T[m]; J=[t for t in ts if jar(t)]; NJ=[t for t in ts if not jar(t) and not (t[-1] in('400','090') and len(t)>1 and t[-2]=='740')]
        c=sum(t[-1]=='400' for t in J); h=sum(t[-1]=='090' for t in J); nj=[t for t in NJ if len(t)>1]
        o[m]=dict(texts=len(ts),jar=len(J),comb=c,comb_rate=round(c/max(1,len(J)),4),man=h,man_rate=round(h/max(1,len(J)),4),jar_when_stripped=round(sum((t[:-1] if t[-1]=='400' else t)[-1]=='740' for t in ts)/max(1,len(ts)),4),
                  comb_any=sum(t[-1]=='400' for t in ts),comb_any_rate=round(sum(t[-1]=='400' for t in ts)/max(1,len(ts)),4),
                  comb_after_nonjar=sum(t[-1]=='400' for t in nj),nonjar=len(nj),comb_after_nonjar_rate=round(sum(t[-1]=='400' for t in nj)/max(1,len(nj)),4))
    return o
out['raw_class_all']=rates(F,m_raw); out['reclassified_all']=rates(F,m_re)
out['raw_class_Harappa']=rates([r for r in F if r['site']=='Harappa'],m_raw); out['reclassified_Harappa']=rates([r for r in F if r['site']=='Harappa'],m_re)
out['raw_outside']=rates([r for r in F if r['site']!='Harappa'],m_raw)
moved=[r for r in F if m_raw(r)=='seal' and m_re(r)=='tablet']; out['seals_moved_to_tablet_by_their_rule']=[(r['source_cisi'],r['object_type'],r['metadata']['shape'],' '.join(S(r))) for r in moved]
# seal shape and animal
for lab,sel in(('SEAL:S',lambda r:r['object_type']=='SEAL:S'),('SEAL:R',lambda r:r['object_type']=='SEAL:R'),('seal with animal',lambda r:med(r)=='seal' and r['symbol'] not in('None','-','?')),('seal no animal',lambda r:med(r)=='seal' and r['symbol'] in('None','-','?')),('ROD',lambda r:r['object_type']=='ROD')):
    ts={S(r) for r in F if sel(r)}; J=[t for t in ts if jar(t)]; out['shape '+lab]=[sum(t[-1]=='400' for t in J),sum(t[-1]=='090' for t in J),len(J)]
a,b=out['shape SEAL:R'],out['shape SEAL:S']; out['fisher rect v square seals']=float(fisher_exact([[a[0],a[2]-a[0]],[b[0],b[2]-b[0]]])[1])
# find batches: grid square or trench room; HARP year + hundreds; else own object
def batch(r):
    x=r['metadata']; g=x['room-grid'].strip('- ')
    if g: return (r['site'],x['area-section'],x['block-house'],g)
    m=re.match(r'H(\d\d|\d{4})-(\d+)',x['excavation-idno'])
    if m: return (r['site'],'HARP',m[1],int(m[2])//100)
    return (r['site'],'obj',r['object_family_id'])
J=[(m_raw(r),batch(r),S(r)) for r in F if jar(S(r)) and m_raw(r) in('seal','tablet')]
def batch_rate(rows):
    B=collections.defaultdict(set)
    for m,b,t in rows: B[m,b].add(t)
    # each batch counts once
    v=collections.defaultdict(list)
    for (m,b),ts in B.items(): v[m].append(np.mean([t[-1]=='400' for t in ts]))
    return {m:(round(float(np.mean(x)),4),len(x)) for m,x in v.items()}, v
r1,v=batch_rate(J); out['batch_once_all']=r1; r2,v2=batch_rate([j for j in J if j[1][0]=='Harappa']); out['batch_once_Harappa']=r2
bs=[(np.mean(rng.choice(v2['tablet'],len(v2['tablet'])))-np.mean(rng.choice(v2['seal'],len(v2['seal'])))) for _ in range(4000)]; out['batch_bootstrap_diff_Harappa_95']=[round(float(x),3) for x in np.quantile(bs,[.025,.975])]
# same grid square carries both media: within-square contrast (controls place)
sq=collections.defaultdict(lambda:collections.defaultdict(set))
for m,b,t in J:
    if b[1] not in('HARP','obj'): sq[b][m].add(t)
both={b:d for b,d in sq.items() if d['seal'] and d['tablet']}
P=[(np.mean([t[-1]=='400' for t in d['tablet']]),np.mean([t[-1]=='400' for t in d['seal']])) for d in both.values()]
out['squares_with_both_media']=dict(n=len(P),tablet=round(float(np.mean([p[0] for p in P])),3),seal=round(float(np.mean([p[1] for p in P])),3),tablet_higher=sum(p[0]>p[1] for p in P),seal_higher=sum(p[1]>p[0] for p in P))
# one vote per host sign (sign before the jar)
H=collections.defaultdict(set)
for m,b,t in J: H[m,t[-1]=='400'].add(t[:-1][-1] if t[-1]=='740' else (t[-3] if len(t)>2 else '^'))
out['hosts']={f'{m} comb={c}':len(x) for (m,c),x in H.items()}
hv=collections.defaultdict(lambda:collections.defaultdict(list))
for m,t in {(m,t) for m,b,t in J}: hv[m][t[-2] if t[-1]=='740' and len(t)>1 else (t[-3] if len(t)>2 else '^')].append(t[-1]=='400')
out['host_once']={m:(round(float(np.mean([np.mean(x) for x in d.values()])),3),len(d)) for m,d in hv.items()}
# hosts seen on both media: comb rate per medium, matched
sh=set(hv['seal'])&set(hv['tablet']); out['shared_hosts']=dict(n=len(sh),tablet=round(float(np.mean([np.mean(hv['tablet'][h]) for h in sh])),3),seal=round(float(np.mean([np.mean(hv['seal'][h]) for h in sh])),3))
# Harappa, same time phase
for r in F:
    r['_t']=r['metadata']['time'].replace('Period ','')
def phase(t): return '3B' if t.startswith('3B') and t!='3B/C' else '3C' if t.startswith('3C') else t
rows=collections.defaultdict(lambda:collections.defaultdict(set))
for r in F:
    if r['site']=='Harappa' and jar(S(r)) and m_raw(r) in('seal','tablet'): rows[phase(r['_t'])][m_raw(r)].add(S(r))
out['Harappa_by_phase']={k:{m:(sum(t[-1]=='400' for t in ts),len(ts)) for m,ts in d.items()} for k,d in rows.items()}
# technique and length within Harappa
for ty in('TAB:B','TAB:I'):
    ts={S(r) for r in F if r['object_type']==ty and r['site']=='Harappa' and jar(S(r))}; out['Harappa '+ty]=(sum(t[-1]=='400' for t in ts),len(ts))
L=collections.defaultdict(lambda:[[0,0],[0,0]])
for m,t in {(m,t) for m,b,t in J}:
    n=len(t)-(t[-1]!='740'); n=min(n,6); L[n][m=='tablet'][0]+=t[-1]=='400'; L[n][m=='tablet'][1]+=1
out['by_stem_length (seal k/n, tablet k/n)']={k:L[k] for k in sorted(L)}
num=den=0
for k,(s,t) in L.items():
    a,b,c,d=t[0],t[1]-t[0],s[0],s[1]-s[0]; n=a+b+c+d; num+=a*d/n; den+=b*c/n
out['MH_odds_ratio_length']=round(num/den,2)
# ----- stem test
def stems(cl,end='400',rows=F,minstem=2):
    T=collections.defaultdict(set)
    for r in rows:
        if cl(r) in('seal','tablet'): T[S(r)].add(cl(r))
    P=[(t[:-1],t) for t in T if t[-1]==end and len(t)-1>=minstem and t[:-1] in T]
    a=[(s,l) for s,l in P if 'seal' in T[s] and 'seal' not in T[l]]; b=[(s,l) for s,l in P if 'seal' in T[l] and 'seal' not in T[s]]
    return T,P,a,b
for lab,cl in(('raw',m_raw),('reclass',m_re)):
    T,P,a,b=stems(cl); out['stems '+lab]=dict(pairs=len(P),bare_seal_only=len(a),comb_seal_only=len(b),bare_tablet_only=sum(T[s]=={'tablet'} and 'tablet' not in T[l] for s,l in P),same=len(P)-len(a)-len(b),bare_on_seal_and_comb_on_tablet=sum('seal' in T[s] and 'tablet' in T[l] for s,l in P),both_on_tablets=sum('tablet' in T[s] and 'tablet' in T[l] for s,l in P))
T,P,a,b=stems(m_re); out['stem_pairs']=[(' '.join(s),sorted(T[s]),sorted(T[l])) for s,l in P]
# Null 1: a comb text is on a seal at the seal/tablet ratio of comb texts; given bare on seal, how often is comb text off seals by chance?
comb=[t for t in T if t[-1]=='400' and len(t)>2]; p_off=np.mean(['seal' not in T[t] for t in comb]); bare=[t for t in T if len(t)>1 and t[-1]!='400']; p_on=np.mean(['seal' in T[t] for t in bare])
out['expected_under_marginals']=dict(p_comb_text_off_seals=round(float(p_off),3),p_other_text_on_seal=round(float(p_on),3),expected_bare_only=round(len(P)*p_off*p_on,1),expected_comb_only=round(len(P)*(1-p_off)*(1-p_on),1))
# Null 2: shuffle medium labels over the objects (faces) of the stem pairs, inside each stem; and over batches
G=[]
for s,l in P:
    x=[(0,m_re(r)=='seal',batch(r)) for r in F if S(r)==s and m_re(r) in('seal','tablet')]+[(1,m_re(r)=='seal',batch(r)) for r in F if S(r)==l and m_re(r) in('seal','tablet')]
    x=list({(f,m,b) for f,m,b in x})  # one per form, medium and batch
    f=np.array([q[0] for q in x]); m=np.array([q[1] for q in x]); 
    if 0<m.sum()<len(m): G.append((f,m))
obs=sum((m&(f==0)).sum() for f,m in G); nul=np.array([sum((rng.permutation(m)&(f==0)).sum() for f,m in G) for _ in range(20000)])
out['within_stem_permutation']=dict(informative_stems=len(G),seal_copies_bare_observed=int(obs),null_mean=round(float(nul.mean()),2),p=float((1+(nul>=obs).sum())/20001))
# Harappa only
HF=[r for r in F if r['site']=='Harappa']; T,P,a,b=stems(m_re,rows=HF); out['stems Harappa']=(len(P),len(a),len(b)); T,P,a,b=stems(m_raw,rows=HF); out['stems Harappa raw']=(len(P),len(a),len(b))
for e in('090','740','520','390','151'): T,P,a,b=stems(m_re,end=e); out['stems '+e]=(len(P),len(a),len(b))
json.dump(out,open('c1.json','w'),indent=1,default=str)
for k,v in out.items(): print(k,v)
