"""Why another study finds the jar closing 9% of incised tablets at Harappa and we find about 40%: how each count treats copies, faces and the comb."""
import json, collections
from comb import clean
out={}
print('\n@@')
for lab,ty in(('incised','TAB:I'),('moulded','TAB:B'),('square seals','SEAL:S')):
    R=[r for r in clean if r['object_type']==ty and str(r['site']).startswith('Harappa') and r['length']>=2]
    f=lambda T:[sum(t[-1]=='740' for t in T),len(T),round(sum(t[-1]=='740' for t in T)/len(T),3)]
    st=lambda t:t[:-1] if len(t)>2 and t[-1] in('400','090') else t
    st2=lambda t:st(st(t))
    a=[tuple(r['signs_reading_rtl']) for r in R]; d=sorted(set(a)); w=[t for t in d if t[-1]!='700']
    out[lab]=dict(every_face=f(a),distinct_texts=f(d),distinct_comb_and_man_removed=f([st2(t) for t in d]),same_without_count_texts=f([st2(t) for t in w])); print(lab,out[lab])
json.dump(out,open('jar_count.json','w'),indent=1)
