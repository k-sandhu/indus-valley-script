"""Exploratory screening, exact conditional sensitivity and generated controls."""
from collections import Counter
from itertools import combinations, product
import sys
import numpy as np
from construction import (HERE, M, load_training, evaluate, robustness, pmf, exact, texts,
                          compare, matched, tally_data, save, edge_shuffle)


def screen(ts):
    end = Counter(t[-1] for t in ts)
    rows = []
    for m in sorted({x for t in ts for x in t}):
        occ = [(t,i) for t in ts for i in range(1,len(t)-2) if t[i]==m]
        if not occ:
            continue
        counts = Counter(t[i-1] for t,i in occ)
        heads = {t[:2] for t in ts if m not in t}
        closing = Counter({x:n for x,n in counts.items() if end[x]>=2})
        opening = Counter(t[i+1:i+3] for t,i in occ if t[i+1:i+3] in heads)
        rows.append(dict(sign=m,n=len(occ),hosts=len(counts),frequent_hosts=counts.most_common(3),
                         end_types=len(closing),end_hits=closing.total(),start_types=len(opening),
                         start_hits=opening.total(),both_types_product=len(opening)*len(closing)))
    return sorted(rows,key=lambda r:(-r["both_types_product"],-r["n"],r["sign"]))


def sensitivity(tables):
    """Conditional power of the p criterion alone under common odds ratios."""
    prob = np.array([1.])
    for a,b,c,d in tables:
        prob = np.convolve(prob,pmf(a+b+c+d,a+c,a+b))
    tail = prob[::-1].cumsum()[::-1]
    x = np.arange(len(prob))
    return {str(odds):float((prob*odds**x)[tail<=.05].sum()/(prob*odds**x).sum())
            for odds in [1.,1.5,2.,3.,4.]}


def simulated_tallies(rows):
    data, contrast = tally_data(rows,rows)
    rng = np.random.default_rng(3851)
    q = np.zeros(20000)
    for label in [2,3]:
        sub = [(x,y) for x,y,g in data if g==label]
        n = len(sub)
        a = np.array([[contrast(k,y) for _,y in sub] for k,_ in sub])
        if n:
            q += a[np.arange(n),rng.permuted(np.broadcast_to(np.arange(n),(len(q),n)),axis=1)].sum(1)
    q = q.round(9)
    threshold = np.quantile(q,.95)
    test = q>=threshold if np.mean(q>=threshold)<=.05 else q>threshold
    z = (q-q.mean())/q.std()
    out = {}
    for shift in (0,.5,1.,1.5,2.):
        weights = np.exp(shift*z)
        out[str(shift)] = dict(power=float(weights[test].sum()/weights.sum()),
                               mean_shift_sd=float(np.average(z,weights=weights)))
    return out


def checks():
    tables = [[2,0,1,2],[1,2,1,2]]
    draws = []
    for a,b,c,d in tables:
        labels = [1]*(a+c)+[0]*(b+d)
        draws.append([sum(s) for s in combinations(labels,a+b)])
    vals = [sum(x) for x in product(*draws)]
    assert abs(exact(tables)["p"] - sum(x>=3 for x in vals)/len(vals)) < 1e-12
    assert abs(exact(tables)["expected"] - np.mean(vals)) < 1e-12
    def toy(seq):
        return [dict(text=t,group=str(i)) for i,t in enumerate(seq)]
    rows = toy([("A","B",M,"E","G")]*10+[("A","C","F","E","H")]*10)
    stat = compare(matched(rows, True),{"B"},True)
    assert stat["hits"]==10 and stat["control_hits"]==0 and stat["min_excess_drop_feature"]==0
    hard = compare(edge_shuffle(rows),{("E","G")})
    assert hard["p"] < .00001 and hard["variable_strata"]==1
    fixed = toy([("A","B",M,"E","G")]*10+[("A","C","F","D","H")]*10)
    assert compare(edge_shuffle(fixed),{("E","G")})["p"] == 1
    numbers, effect = tally_data(toy([("A",M,"017","G")]),toy([("A","017","G"),("A","019","F")]))
    assert numbers==[(7,"G",2)] and effect(7,"G")>0 and effect(7,"F")<0
    return dict(enumerated_assignments=len(vals), exact_tail=exact(tables)["p"],
                single_feature_guard=True, switchable_edges=True, fixed_edges=True, tally_contrast=True)


if __name__=="__main__":
    train = load_training()
    main = evaluate(train,train)
    main.pop("credence")
    ts = texts(train)
    freq = Counter(x for t in ts for x in t)
    ends = Counter(t[-1] for t in ts)
    cutoffs = {str(q): compare(matched(train,True),
                 {x for x in ends if ends[x]>=2 and ends[x]/freq[x]>=q},True)
               for q in (0,.05,.1,.2,.4,.5)}
    record = dict(status="exploratory, all training and testing on discovery", checks=checks(),
                  forward=screen(ts), reverse=screen([t[::-1] for t in ts]),
                  exploratory=main, sensitivity=robustness(train,train), end_thresholds=cutoffs,
                  conditional_power_p_gate={k:sensitivity(main[k]["tables"]) for k in ["P1","P2","P3"]},
                  simulated_P4_power_p_gate=simulated_tallies(train),
                  environment={"python":sys.version,"numpy":np.__version__})
    save(HERE/"discovery-summary.json",record)
