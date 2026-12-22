"""Which 'seals' end in the comb? Flag those that look like tablets: another inscribed face, a count face, no animal."""
import collections, csv
from pathlib import Path
from endings import rows
from comb import clean, group
R=Path(__file__).resolve().parents[2]
fam=collections.defaultdict(list)
for r in rows: fam[r['object_family_id']].append(r)
links=collections.Counter(x['record_id'] for x in csv.DictReader(open(R/'experiments/2026-10-13-image-index-and-units/run-2026-10-13/images/face-image-links.csv',encoding='utf8')))
print('\n@@AUDIT'); base=collections.Counter(); k=collections.Counter()
seen=set()
for r in clean:
    if group(r)!='seal' or r['object_type'].startswith('TAG') or r['length']<2: continue
    t=tuple(r['signs_reading_rtl']); others=[x for x in fam[r['object_family_id']] if x['record_id']!=r['record_id']]
    cnt=any('700' in x['signs_reading_rtl'] for x in others)
    animal=r['symbol'] not in('None','-','?','Unknown',None)
    cl='two-sided with count face' if cnt else 'other inscribed face' if others else 'animal' if animal else 'single face, no animal recorded'
    base[cl,r['object_type']]+=1
    if t[-1]=='400':
        k[cl,r['object_type']]+=1
        print(r['source_cisi'],r['record_id'],r['site'][:6],r['object_type'],r['symbol'],r['metadata']['boss'],r['metadata']['material'],'%sx%s'%(r['metadata']['horizontal(mm)'],r['metadata']['vertical(mm)']),' '.join(t),'|',cl,'|',[' '.join(x['signs_reading_rtl']) for x in others],'imgs',links[r['record_id']])
print()
for c in base: print(c,'comb-final',k[c],'of',base[c],'= %.3f'%(k[c]/base[c]))
g=collections.Counter(); n=collections.Counter()
for (c,t),v in base.items(): g[c]+=v; n[c]+=k[c,t]
print({c:(n[c],g[c],round(n[c]/g[c],3)) for c in g})
