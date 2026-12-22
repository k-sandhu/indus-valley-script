"""List objects with photographs for each stem that seals carry bare and tablets carry with the comb."""
import csv, collections
from pathlib import Path
from comb import clean, group
R=Path(__file__).resolve().parents[2]
links=collections.defaultdict(list)
for x in csv.DictReader(open(R/'experiments/2026-10-13-image-index-and-units/run-2026-10-13/images/face-image-links.csv',encoding='utf8')): links[x['record_id']].append(x)
T=collections.defaultdict(lambda:collections.defaultdict(list))
for r in clean:
    g=group(r)
    if g: T[tuple(r['signs_reading_rtl'])][g].append(r)
print('\n@@PLATES')
for t in sorted(T,key=lambda t:(-len(t),t)):
    s=t[:-1]
    if t[-1]!='400' or s not in T or len(s)<2: continue
    if 'seal' in T[s] and 'tablet' in T[t]:
        A=[(r['source_cisi'],r['record_id'],r['site'][:4],len(links[r['record_id']])) for r in T[s]['seal']]
        B=[(r['source_cisi'],r['record_id'],r['site'][:4],len(links[r['record_id']])) for r in T[t]['tablet']]
        print(' '.join(s),'| bare on seals',A[:5],'| +400 on tablets',B[:6],'| +400 on seals',[(r['source_cisi'],len(links[r['record_id']])) for r in T[t].get('seal',[])][:3])
