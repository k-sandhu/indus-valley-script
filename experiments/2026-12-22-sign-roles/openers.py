"""Mirror test: which additions at the FRONT appear on seals and drop off on tablets?"""
import collections
from scipy.stats import fisher_exact
from comb import clean, group
for lab,sel in(('all',lambda r:True),('Harappa',lambda r:r['site']=='Harappa')):
    T=collections.defaultdict(set)
    for x in clean:
        g=group(x)
        if g and sel(x) and x['length']>=2: T[tuple(x['signs_reading_rtl'])].add(g)
    S=[t for t in T if 'seal' in T[t]]; B=[t for t in T if 'tablet' in T[t]]
    print('\n##',lab,len(S),'seal texts',len(B),'tablet texts')
    def rate(f,name):
        a=sum(map(f,S)); b=sum(map(f,B)); p=fisher_exact([[a,len(S)-a],[b,len(B)-b]])[1]
        c=[0,0,0]
        print(f'{name}: seals {a} ({a/len(S):.3f}) tablets {b} ({b/len(B):.3f}) p={p:.2g}')
    for o in('817','861','820','920','798','692','550','803'):
        rate(lambda t:len(t)>1 and t[0]==o and t[1] in('002','060'),f'opener {o}+002/060')
    rate(lambda t:len(t)>1 and t[0] in('817','861','820') and t[1]=='002','any of 817/861/820 + 002')
    rate(lambda t:t[-1]=='740','final 740'); rate(lambda t:'740' in t[-2:] ,'740 last or before last'); rate(lambda t:t[-1]=='520','final 520'); rate(lambda t:t[-1]=='400','final 400')
    c=collections.Counter()
    for t in T:
        for k in(1,2):
            if len(t)-k>=2 and t[k:] in T and (k==1 or t[1] in('002','060')):
                a,b='seal' in T[t],'seal' in T[t[k:]]
                c['full on seals only' if a and not b else 'bare on seals only' if b and not a else 'neither',' '.join(t[:k]) if t[0] in('817','861','820') and k==2 else 'fish' if t[0][:2] in('22','23','24') else 'other']+=1
    print('front additions by medium',sorted(c.items()))
