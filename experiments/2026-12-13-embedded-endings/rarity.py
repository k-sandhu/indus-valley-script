"""Post-outcome frequency sensitivity to seven.py. No new held-out test."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import comb,prod
from seven import cache, BASE, TARGET, EXCLUDE, one_per_group, HERE, save


def check(rows, first=False, final=False, minimum=1, omit=()):
    cells = defaultdict(Counter)
    chosen = Counter()
    followers = set()
    selected = []
    for r in rows:
        if r["id"] in omit:
            continue
        t = r["text"]
        options = [(i,BASE[x],y) for i,(x,y) in enumerate(zip(t,t[1:]))
                   if x in BASE and BASE[x]>=minimum and y not in EXCLUDE]
        if not options:
            continue
        i,k,y = options[0 if first else -1]
        cell = (len(t), i, t[-1] if final else "")
        cells[cell][k]+=1
        followers.add(y)
        if y in TARGET:
            assert k==7
            chosen[cell]+=1
            selected.append(r["id"])
    table = [[cells[g].total(),cells[g][7],c] for g,c in sorted(chosen.items())]
    exact = prod(Fraction(comb(sevens,m),comb(n,m)) for n,sevens,m in table)
    # Two distinct followers and one of at most 10 stroke counts, fixed before shuffling.
    looks = comb(len(followers),2)*(11-minimum)
    counts = sum(cells.values(),Counter())
    return dict(table_n_sevens_target=table, opportunities=counts.total(), counts=counts,
                target_n=len(selected), records=selected, followers=len(followers), exact=float(exact),
                fraction=str(exact), comparisons=looks, bonferroni=min(1.,float(exact*looks)))


if __name__=="__main__":
    rows = one_per_group(cache("discovery"))+one_per_group(cache("confirmation"))
    primary=check(rows)
    drop = [check(rows,omit=[x])["bonferroni"] for x in primary["records"]]
    save(HERE/"frequency-sensitivity.json",dict(
        status="exploratory after inspecting both maximum scores and count frequencies",
        last=primary,first=check(rows,first=True),same_end=check(rows,final=True),
        three_up=check(rows,minimum=3), max_after_one_deletion=max(drop),
        without_unpictured_or_unclear=check(rows,omit={"2299.1","259.1","1296.1"})))
