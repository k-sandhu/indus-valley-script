from load import *
f=[r for r in ALL if ok(r)]
T=collections.defaultdict(set)
for r in f: T[med(r)].add(S(r))
allc=collections.Counter(s for r in ALL for s in S(r))
for lo,hi in((385,410),(725,765),(80,100),(515,530)): print([(c,allc[c]) for c in sorted(allc) if lo<=int(c)<=hi])
for m in('seal','mould','incised','copper','tag','pot','other'):
    n=len(T[m]); c=collections.Counter(t[-1] for t in T[m]); print(m,n,[(a,b,round(b/n,3)) for a,b in c.most_common(12)])
g=collections.Counter(r['object_type'] for r in f if S(r)[-1]=='400'); print(g)
print('types: after-jar',{k:(sum(t[-2:]==('740','400') for t in ts),sum(t[-2:]==('740','090') for t in ts),sum(t[-1]=='740' for t in ts)) for k,ts in ((k,{S(r) for r in f if r['object_type']==k}) for k in ('SEAL:S','SEAL:R','SEAL:C','SEAL','SEAL:CY','ROD','TAB:B','TAB:I','TAB:C','TAG','MISC','BNGL','POT:T:g','IMPL'))})
print('400 position tablets', collections.Counter(('final' if i==len(S(r))-1 else 'pre' if i==len(S(r))-2 else 'inside') for r in f if tab(r) for i,s in enumerate(S(r)) if s=='400'),'seals',collections.Counter(('final' if i==len(S(r))-1 else 'pre' if i==len(S(r))-2 else 'inside') for r in f if med(r)=='seal' for i,s in enumerate(S(r)) if s=='400'))
print('after 740 follow, seals', collections.Counter(t[i+1] for t in T['seal'] for i in range(len(t)-1) if t[i]=='740').most_common(12))
print('after 740 follow, tabs', collections.Counter(t[i+1] for t in T['mould']|T['incised'] for i in range(len(t)-1) if t[i]=='740').most_common(12))
