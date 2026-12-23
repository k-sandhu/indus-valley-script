"""Where are the joints? Selection across each gap of a legend, counted from the end and from the front.
A joint between independent parts (title | name) shows as a drop toward zero."""
import sys, json, collections
import roles as r
from selection_core import measure
sys.stdout.reconfigure(encoding='utf8')
C=r.cached(); strip=lambda t:t[:-1] if t[-1]=='400' and len(t)>2 else t
ind=list(dict.fromkeys(strip(t) for t in r.load_indus()))
N=400
def prof(texts,name,maxgap=5):
    row=[]
    for g in range(1,maxgap+1):
        p=[(t[-g-1],t[-g]) for t in texts if len(t)>g]
        m=measure(p,N,seed=2,reps=16,perms=50); row.append((m['selection'],m.get('z')))
    fr=[]
    for g in range(0,maxgap):
        p=[(t[g+1],t[g]) for t in texts if len(t)>g+1]
        m=measure(p,N,seed=2,reps=16,perms=50); fr.append((m['selection'],m.get('z')))
    print(f'{name:44s} n={len(texts):5d} from end:',row,'| from front:',fr); return dict(n=len(texts),end=row,front=fr)
out={}
no=[t for t in ind if not(len(t)>2 and t[1] in('002','060')) and len(t)>=4]
op=[t for t in ind if len(t)>=5 and t[1] in('002','060')]
out['Indus, no opener']=prof(no,'Indus seals, no opener, 4+ signs'); out['Indus, opener']=prof(op,'Indus seals with opener, 5+ signs')
out['Indus 740']=prof([t for t in no if t[-1]=='740'],'Indus, no opener, ends 740')
two=list(dict.fromkeys(tuple(s for w in t[:2] for s,_ in w) for t in C['ur3'] if len(t)>=2 and t[0][0][1]=='NAME' and t[1][0][1]=='TITLE' and len(t[1])==2))
out['Ur III name + 2-sign title']=prof(two,'Ur III name + two-sign title')
nm=[t for t in dict.fromkeys(tuple(s for s,_ in w) for t in C['ur3'] for w in t if w[0][1]=='NAME') if len(t)>=4]
out['Ur III names']=prof(nm,'Ur III names alone, 4+ signs')
json.dump(out,open('val/profile.json','w'),indent=1)
# host range and mid-text use of the closing signs
f=collections.Counter(t[-1] for t in ind); hosts=collections.defaultdict(set); inside=collections.Counter(); foll=collections.defaultdict(collections.Counter)
for t in ind:
    if len(t)>1: hosts[t[-1]].add(t[-2])
    for a,b in zip(t,t[1:]): foll[a][b]+=1; inside[a]+=1
print('\nclosing sign | closes | distinct signs before it | used before the end | what follows then')
for s,n in f.most_common(10): print(s,n,len(hosts[s]),inside[s],foll[s].most_common(6))
nf=collections.Counter(t[-1] for t in nm); print('largest closing share: Indus %.2f'%(f.most_common(1)[0][1]/len(ind)),' Ur III names %.2f %s'%(nf.most_common(1)[0][1]/len(nm),nf.most_common(1)[0][0]))
for k in('egypt','brahmi'):
    q=[t for t in dict.fromkeys(tuple(s for s,_ in w) for t in C[k] for w in t if w[0][1]=='NAME') if len(t)>=3]; c=collections.Counter(t[-1] for t in q); print(k,'names',len(q),c.most_common(3))
# which members of the closing set does the preceding sign admit?
adm=collections.defaultdict(collections.Counter)
for t in ind:
    if len(t)>=3: adm[t[-2]][t[-1]]+=1
print('\nsign before the end -> closing signs (15+ uses)'); 
for h,c in sorted(adm.items(),key=lambda x:-sum(x[1].values()))[:22]:
    n=sum(c.values()); print(h,n,[(a,round(b/n,2)) for a,b in c.most_common(4)])
