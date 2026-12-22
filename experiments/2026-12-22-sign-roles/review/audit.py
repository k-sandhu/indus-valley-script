from load import *
c=collections.Counter(r['object_type'] for r in ALL); print(c.most_common(60))
print('BAD',[(r['record_id'],r['object_type'],r['length'],' '.join(S(r))[:80]) for r in ALL if r['record_id'] in BAD])
f=[r for r in ALL if ok(r)]
print(len(ALL),len(f), collections.Counter(med(r) for r in f))
print('direction',collections.Counter(r['direction'] for r in ALL if tab(r)), collections.Counter(r['direction'] for r in ALL if med(r)=='seal'))
print('basis',collections.Counter(r['orientation_basis'] for r in ALL))
print('tab sites',collections.Counter(r['site'] for r in ALL if tab(r)).most_common(8))
for k in('period','time','phase','material','shape','symbol','condition','complete','sides'):
    print(k,'TAB',collections.Counter(r['metadata'][k] for r in f if tab(r)).most_common(12)); print(k,'SEAL',collections.Counter(r['metadata'][k] for r in f if med(r)=='seal').most_common(12))
print([ (r['source_cisi'],r['metadata']['excavation-idno'],r['metadata']['area-section'],r['metadata']['period'],r['object_type'],' '.join(S(r))) for r in ALL if tab(r)][:40])
# final 400
for m in('seal','mould','incised'):
    q=[r for r in f if med(r)==m]; print(m,len(q),len({S(r) for r in q}),sum(S(r)[-1]=='400' for r in q))
print('rev check stored: visual reversed==reading?',collections.Counter((r['direction'],tuple(r['signs_visual_ltr'])[::-1]==S(r)) for r in ALL))
