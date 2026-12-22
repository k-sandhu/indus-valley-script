"""Power simulations run before the protocol was hashed. No outcome table is read:
Q-0021 uses period and text-group structure with simulated tiers, Q-0022 uses find
units with simulated tiers, Q-0023 uses site and animal totals with simulated sites,
Q-0024 uses text-group sizes with simulated sites."""
import collections
import itertools
import json
import sys
import numpy as np
from common import *
from stats import *

which = sys.argv[1]
rng = np.random.default_rng(20261222 + int(which[-2:]))
fam = load_families()
out = {}

if which == "Q21":
    tab = tablets(fam)
    base = np.array([91, 120, 110]) / 321
    B, SIMS = 999, 600
    designs = {"three_periods": (PERIODS, lambda t: t["period"], [0, .5, 1]),
               "mound_F_strata": ([0, 1, 2, 3, 4, 5, 6],
                                  lambda t: t["stratum"] if t["period"] in PERIODS else None, [0, 1, 2, 3, 4, 5, 6])}
    for dn, (cols, key, sc) in designs.items():
        _, N, _ = group_matrix(tab, cols, key)
        s01 = np.array(sc, float) / max(sc)
        out[dn] = {"objects": int(N.sum()), "text_groups": len(N), "objects_by_column": N.sum(0).tolist()}
        for weight, M in (("objects", N), ("distinct_texts", (N > 0).astype(float))):
            score = (N @ s01) / N.sum(1)
            for delta in (0, .1, .2, .3, .4):
                hits = np.zeros(2)
                for _ in range(SIMS):
                    a, b = rng.choice(3, 2, replace=False)
                    p = np.tile(base, (len(N), 1))
                    p[:, b] += delta * (score - .5)
                    p[:, a] -= delta * (score - .5)
                    p = np.clip(p, 0.01, None); p /= p.sum(1, keepdims=True)
                    t = (rng.random(len(N))[:, None] > p.cumsum(1)).sum(1).clip(0, 2)
                    T0 = tables(t, M); TB = tables(permute_tiers(t, np.zeros(len(t)), B, rng), M)
                    hits += [pval(chi2(T0)[0], chi2(TB)) < .05, pval(trend(T0, s01)[0], trend(TB, s01)) < .05]
                out[dn][f"{weight}|shift_{delta}"] = {"omnibus": hits[0] / SIMS, "trend": hits[1] / SIMS}

if which == "Q22":
    tab = [t for t in tablets(fam) if t["tier"]]
    tog = lambda a, b: (a["square"] != "--" and (a["area"], a["square"]) == (b["area"], b["square"])
                        and a["depth"] is not None and b["depth"] is not None and abs(a["depth"] - b["depth"]) <= 1)
    cl = collections.defaultdict(list)
    for t in tab:
        if t["descriptor"] and t["square"] != "--" and t["depth"] is not None:
            cl[t["descriptor"]].append(t)
    B, SIMS = 999, 1000

    def simulate(items, q, base_by):
        I, J, W = pair_arrays(items, tog)
        parent = list(range(len(items)))
        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for i, j, w in zip(I, J, W):
            if w:
                parent[find(i)] = find(j)
        unit = np.array([find(i) for i in range(len(items))])
        cls = np.array([c for c, _ in items])
        hit = 0
        for _ in range(SIMS):
            t = np.array([rng.choice(3, p=base_by[c]) for c in cls])
            for u in np.unique(unit):
                m = unit == u
                if m.sum() > 1 and rng.random() < q:
                    t[m] = t[m][0]
            ref = np.empty((B, len(t)), int)
            for c in np.unique(cls):
                idx = np.flatnonzero(cls == c)
                ref[:, idx] = rng.permuted(np.broadcast_to(t[idx], (B, len(idx))), axis=1)
            hit += pval(together_diff(t, I, J, W)[0], together_diff(ref, I, J, W)) < .05
        return hit / SIMS, int(W.sum()), len(W)

    # descriptor classes; tier shares of each class known only as class margins
    items, base_by = [], {}
    k = 0
    for d, v in cl.items():
        c = collections.Counter(t["tier"] for t in v)
        if len(v) > 1 and len(c) > 1:
            items += [(k, t) for t in v]
            base_by[k] = np.array([c[2], c[3], c[4]]) / len(v)
            k += 1
    out["same_descriptor"] = {"classes_with_located_variable_tiers": k, "objects": len(items)}
    for q in (0, .25, .5, .75, 1):
        p, w, n = simulate(items, q, base_by)
        out["same_descriptor"].update({"pairs": n, "pairs_found_together": w, f"power_batch_share_{q}": p})
    # broader: one object per text group and find unit, any descriptor
    seen, items2 = set(), []
    for t in tab:
        if t["square"] != "--" and t["depth"] is not None:
            key = (t["text_group"], t["area"], t["square"], round(t["depth"]))
            if key not in seen:
                seen.add(key); items2.append((0, t))
    base2 = {0: np.array([91, 120, 110]) / 321}
    SIMS = 400
    out["any_descriptor_copies_collapsed"] = {"objects": len(items2)}
    for q in (0, .1, .25, .5):
        p, w, n = simulate(items2, q, base2)
        out["any_descriptor_copies_collapsed"].update({"pairs": n, "pairs_found_together": w, f"power_batch_share_{q}": p})

if which == "Q23":
    sq = seals(fam)
    n_site = collections.Counter(s["site"] for s in sq)
    sites = sorted(s for s, n in n_site.items() if n >= 30 and s != "Unknown")
    known = [s for s in sq if s["site"] in sites and s["animal"]]
    animals = [a for a, _ in collections.Counter(s["animal"] for s in known).most_common()]
    na = np.array([sum(s["animal"] == a for s in known) for a in animals])
    ns = np.array([sum(s["site"] == x for s in known) for x in sites])
    rare = [i for i, a in enumerate(animals) if a != "unicorn" and na[i] >= 5]
    site_codes = np.repeat(np.arange(len(sites)), ns)
    labels = np.repeat(np.arange(len(animals)), na)
    pi = ns / ns.sum()
    T = permuted_tables(labels, site_codes, len(animals), len(sites), 20000, rng)
    ref = rare_stats(T, rare, pi)
    crit = {k: np.quantile(v, .95) for k, v in ref.items()}
    noM = [i for i, x in enumerate(sites) if x != "Mohenjo-daro"]
    uni = hhi(T[:, 0, :].astype(float))
    out.update(sites=sites, site_totals=ns.tolist(), animals={a: int(n) for a, n in zip(animals, na)},
               rare_tested=[animals[i] for i in rare], critical_95=crit,
               unicorn_hhi_central_95=np.quantile(uni, [.025, .975]).tolist())
    for home, hp in (("home_by_site_size", pi), ("home_uniform", np.full(len(sites), 1 / len(sites)))):
        for f in (0, .1, .2, .3, .5):
            hits = collections.Counter()
            for _ in range(2000):
                X = np.zeros((1, len(animals), len(sites)))
                for i in rare:
                    h = rng.choice(len(sites), p=hp)
                    k = rng.binomial(na[i], f)
                    X[0, i, h] += k
                    X[0, i] += rng.multinomial(na[i] - k, pi)
                st = rare_stats(X, rare, pi)
                for k in st:
                    hits[k] += st[k][0] > crit[k]
            out[f"{home}|fraction_{f}"] = {k: hits[k] / 2000 for k in ref}
    # unicorn half: probability of leaving the central 95% when unicorn share differs at one site group
    lo, hi = np.quantile(uni, [.025, .975])
    M = sites.index("Mohenjo-daro")
    for d in (0, .02, .04, .06, .1):
        hit = 0
        for _ in range(4000):
            base = na[0] / na.sum()
            p = np.full(len(sites), base + d * pi[M]); p[M] = base - d * (1 - pi[M])
            u = rng.binomial(ns, np.clip(p, 0, 1)).astype(float)
            h = hhi(u[None])[0]
            hit += h < lo or h > hi
        out[f"unicorn_share_lower_at_Mohenjo-daro_by_{d}"] = hit / 4000

if which == "Q24":
    ext = {"Other", "Central Asia", "Persian Gulf", "Mesopotamia"}
    pop = [s for s in seals(fam, None) if s["text"] and s["length"] >= 2 and s["animal"]
           and s["site"] != "Unknown" and s["meta"]["region"] not in ext]
    T = collections.defaultdict(list)
    for i, s in enumerate(pop):
        T[s["text"]].append(i)
    diff, same, same_other = [], [], []
    for v in T.values():
        for a, b in itertools.combinations(v, 2):
            A, B_ = pop[a]["animal"], pop[b]["animal"]
            if A == B_:
                same.append((a, b))
                if A != "unicorn":
                    same_other.append((a, b))
            elif "unicorn" not in (A, B_):
                diff.append((a, b))
    texts = {pop[a]["text"] for a, _ in diff}
    out.update(seals=len(pop), different_non_unicorn_pairs=len(diff), different_non_unicorn_texts=len(texts),
               same_animal_pairs=len(same), same_animal_texts=len({pop[a]["text"] for a, _ in same}),
               same_non_unicorn_animal_pairs=len(same_other))
    # sites shuffled among seals: reference and best attainable p
    codes = {x: i for i, x in enumerate(sorted({s["site"] for s in pop}))}
    site = np.array([codes[s["site"]] for s in pop])
    ref = rng.permuted(np.broadcast_to(site, (20000, len(site))), axis=1)
    d, s_ = np.array(diff), np.array(same)
    cross = lambda x, p: (x[:, p[:, 0]] != x[:, p[:, 1]]).mean(1)
    rd, rs = cross(ref, d), cross(ref, s_)
    D = rd - rs
    out["chance_cross_site_share"] = {"different": float(rd.mean()), "same": float(rs.mean())}
    out["p_if_every_different_animal_pair_crossed"] = pval(1 - rs.mean(), D)
    shares = np.bincount(site) / len(site)
    members = [sorted({i for p in diff if pop[p[0]]["text"] == t for i in p}) for t in texts]
    crit = np.quantile(D, .95)
    for r in (0, .25, .5, .75, 1):
        hit = 0
        for _ in range(2000):
            x = site[rng.permutation(len(site))].copy()
            for m in members:
                if rng.random() < r:
                    x[m] = rng.choice(len(shares), len(m), replace=False, p=shares)
            hit += (cross(x[None], d) - cross(x[None], s_))[0] > crit
        out[f"power_if_texts_forced_to_distinct_sites_{r}"] = hit / 2000

(PKG / f"power-{which}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(which, json.dumps(out, indent=1))
