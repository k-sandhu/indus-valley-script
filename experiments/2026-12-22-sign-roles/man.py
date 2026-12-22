"""The man sign 090 as an outer mark: what must stand before it, and does its bare name exist?"""
import collections
from scipy.stats import fisher_exact
from endings import med
from comb import clean
S=set();B=set()
for r in clean:
    m=med(r['object_type']); t=tuple(r['signs_reading_rtl'])
    if r['length']>=2 and m in('seal','sealing'): S.add(t)
    if r['length']>=2 and m in('mould','incised'): B.add(t)
print('\n@@'); A=S|B
for e in('090','400','679','001'):
    h=collections.Counter(t[-2] for t in A if t[-1]==e); n=sum(h.values()); print(e,'final',n,'after jar %.2f'%(h['740']/n),h.most_common(6))
# expected share after jar if a final mark followed any closing sign in proportion to how often signs close texts
c=collections.Counter(t[-1] for t in A if t[-1] not in('090','400')); print('jar share of closings %.2f'%(c['740']/sum(c.values())))
opn=lambda t:len(t)>2 and t[1] in('002','060')
for lab,T in(('seal',S),('tablet',B)):
    for e in('090','400','740'):
        x=[t for t in T if t[-1]==e]; print(lab,e,'with opener %d/%d %.2f'%(sum(map(opn,x)),len(x),sum(map(opn,x))/max(1,len(x))),'mean length %.1f'%(sum(map(len,x))/max(1,len(x))))
for t in sorted(S,key=len):
    if t[-2:]==('740','090') and t[:-1] in A: print('  man form and bare form both exist:',' '.join(t))
