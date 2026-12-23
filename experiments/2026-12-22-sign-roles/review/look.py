from load import *
f=[r for r in ALL if ok(r)]
def show(r): return (r['source_cisi'],r['site'][:6],r['object_type'],r['metadata']['excavation-idno'],r['metadata']['area-section'],r['metadata']['block-house'],r['metadata']['room-grid'],r['metadata']['time'],r['metadata']['shape'],r['metadata']['symbol'],' '.join(S(r)))
print('SEALS final 400'); 
for r in f:
    if med(r)=='seal' and S(r)[-1]=='400': print(show(r),'| other faces:',[ ' '.join(S(x)) for x in fam[r['object_family_id']] if x is not r], r['metadata']['material'],r['metadata']['boss'])
print('OTHER/pot final 400')
for r in f:
    if med(r) in('other','pot','tag','copper') and S(r)[-1]=='400': print(show(r))
print('TABLETS 740 400')
seen=collections.defaultdict(list)
for r in f:
    if tab(r) and S(r)[-1]=='400': seen[S(r)].append(r)
print(len(seen))
for t,rs in sorted(seen.items(),key=lambda x:-len(x[1])): print(' '.join(t),len(rs),collections.Counter((r['object_type'],r['site'][:4],r['metadata']['excavation-idno'],r['metadata']['time']) for r in rs).most_common(3))
