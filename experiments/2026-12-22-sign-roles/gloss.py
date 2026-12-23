"""Print whole objects (all sides) that show each slot of the proposed text plan, for hand glossing."""
import collections
from endings import med
from comb import clean
O=collections.defaultdict(list)
for r in clean: O[r['object_family_id']].append(r)
k=[x for x in clean[0].keys()]
print('\n@@',k)
def show(f):
    rs=O[f]; print(rs[0].get('cisi_id') or rs[0].get('object_id') or f,'|',rs[0]['object_type'],'|',rs[0].get('site'),'|',' // '.join(' '.join(r['signs_reading_rtl']) for r in rs))
S=lambda r:tuple(r['signs_reading_rtl'])
num=lambda t:len(t)==2 and t[1]=='700'
seen=set()
def pick(name,cond,n=7):
    print('##',name); c=0
    for f,rs in O.items():
        key=tuple(sorted(set(map(S,rs))))
        if key in seen: continue
        if cond(rs): seen.add(key); show(f); c+=1
        if c>=n: break
tab=lambda rs:med(rs[0]['object_type']) in('mould','incised')
pick('name+jar+comb with count face',lambda rs:tab(rs) and any(S(r)[-2:]==('740','400') for r in rs) and any(num(S(r)) for r in rs),10)
pick('name+jar+man+comb',lambda rs:any(S(r)[-3:]==('740','090','400') for r in rs))
pick('one line: name comb count',lambda rs:any('400' in S(r)[:-2] and S(r)[-1]=='700' for r in rs))
pick('sheaf goods',lambda rs:tab(rs) and any(S(r)[-1] in('390','405','407') for r in rs),10)
pick('opener + name + jar + man',lambda rs:any(S(r)[-2:]==('740','090') and len(S(r))>4 and S(r)[1] in('002','060') for r in rs),8)
