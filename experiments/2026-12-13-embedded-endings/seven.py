"""Exploratory scan on the local extracts from the logged round."""
import json
import hashlib
from collections import Counter, defaultdict
import numpy as np
from sample import HERE, RAW, one_per_group, save

BASE = {f"{i:03}":i for i in range(1,8)} | {f"{10+i:03}":i for i in range(2,11)}
VAR = {f"{20+i:03}":i for i in range(5,10)}
TALL = {f"{30+i:03}":i for i in [1,2,3,4,5,6,7,9]}
EXCLUDE = set(BASE)|set(VAR)|set(TALL)
TARGET = ("575","585")


def cache(half):
    path = RAW/(half+".json")
    meta = json.loads((HERE/("discovery-log.json" if half=="discovery" else "result.json")).read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta.get("access",meta)["local_sha256"]
    return json.loads(path.read_text(encoding="utf8"))


def inventory(rows):
    counts = {f:Counter() for f in TARGET}
    ids = {f:[] for f in TARGET}
    other = Counter()
    for r in rows:
        t = r["text"]
        for i,x in enumerate(t):
            if x in counts:
                counts[x][t[i-1] if i else "initial"] += 1
                if i and t[i-1]=="017":
                    ids[x].append(r["id"])
            if x=="017" and i+1<len(t) and t[i+1] not in TARGET:
                other[t[i+1]]+=1
    return dict(preceding_sign=counts,seven_before=ids,other_followers_of_017=other)


def scan(rows,first=False,final=False,variants=False,cut=1,tall=False,draws=19999):
    values = dict(BASE)
    if variants:
        values.update(VAR)
    if tall:
        values.update({x:n+10 for x,n in TALL.items()})
    slots = []
    for r in rows:
        t = r["text"]
        options = [(i,values[x],y) for i,(x,y) in enumerate(zip(t,t[1:]))
                   if x in values and values[x]>=cut and y not in EXCLUDE]
        if options:
            i,k,y = options[0 if first else -1]
            slots.append(((len(t),i,t[-1] if final else ""),k,y))
    groups = defaultdict(list)
    for i,(g,k,y) in enumerate(slots):
        groups[g].append(i)
    ks = np.array([k for g,k,y in slots])
    types = sorted({y for g,k,y in slots})
    pos = np.array([types.index(y) for g,k,y in slots])
    count = np.bincount(pos)
    tab = {y:Counter(str(k) for _,k,f in slots if y==f) for y in TARGET}
    target = min(u["7"] if len(u)==1 else 0 for u in tab.values())
    rng = np.random.default_rng(13122026)
    def maxima(data):
        idx = np.argsort(pos)
        starts = np.r_[0,count.cumsum()[:-1]]
        lo = np.minimum.reduceat(data[:,idx],starts,axis=1)
        hi = np.maximum.reduceat(data[:,idx],starts,axis=1)
        best = np.zeros(len(data),dtype=int)
        for k in np.unique(ks):
            v = np.where((lo==k)&(hi==k),count,0)
            best = np.maximum(best,np.partition(v,-2,axis=1)[:,-2])
        return best
    observed = int(maxima(ks[None,:])[0])
    pure = defaultdict(list)
    for y in types:
        vals = ks[pos==types.index(y)]
        if min(vals)==max(vals):
            pure[int(vals[0])].append(len(vals))
    assert observed == max([0]+[sorted(v)[-2] for v in pure.values() if len(v)>=2])
    perm = []
    variable = [inds for inds in groups.values() if len(set(ks[inds]))>1]
    for offset in range(0,draws,500):
        data = np.broadcast_to(ks,(min(draws-offset,500),len(ks))).copy()
        for inds in variable:
            data[:,inds] = rng.permuted(data[:,inds],axis=1)
        perm.extend(maxima(data).tolist())
    extreme = sum(x>=target for x in perm)
    return dict(components=len(slots),followers=len(types),strata=len(groups),movable=sum(map(len,variable)),
                target_counts=tab,target=target,max_observed=observed,draws=draws,
                shuffled_maximum=Counter(perm),at_least_target=extreme,p=(extreme+1)/(draws+1))


if __name__=="__main__":
    d,c = cache("discovery"),cache("confirmation")
    u,v = one_per_group(d),one_per_group(c)
    rows = u+v
    assert len(set(r["group"] for r in rows))==len(rows)
    a = {tuple(r["text"]):r["id"] for r in rows if "575" in r["text"]}
    b = {tuple("575" if x=="585" else x for x in r["text"]):r["id"] for r in rows if "585" in r["text"]}
    out = dict(status="post-outcome exploration", square_components=len(rows), all_square=inventory(rows),
               all_retained_type_texts=inventory(d+c), minimal_pairs=[[a[t],b[t]] for t in sorted(a.keys()&b.keys())],
               discovery=inventory(u), confirmation=inventory(v), seed=13122026,
               tests={name:scan(rows,**kw) for name,kw in
                      [("last",{}),("first",dict(first=True)),("same_final",dict(final=True)),
                       ("variants",dict(variants=True)),("three_up",dict(cut=3)),("include_tall",dict(tall=True))]},
               per_half={"discovery":scan(u),"confirmation":scan(v)})
    save(HERE/"seven-exploratory.json",out)
