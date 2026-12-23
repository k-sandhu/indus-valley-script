"""Second power run for Q-0023, still before the protocol: animals permuted among
non-unicorn seals only, and the five sites other than Mohenjo-daro. Uses the animal
totals and the non-unicorn total per site only after a worst-case scan over simulated
site totals, so no animal-by-site cell is read."""
import json
import numpy as np
from common import *
from stats import *

rng = np.random.default_rng(2026122223)
p = json.loads((PKG / "power-Q23.json").read_text())
sites, ns = p["sites"], np.array(p["site_totals"])
pi = ns / ns.sum()
names = [a for a in p["animals"] if a != "unicorn"]
na = np.array([p["animals"][a] for a in names])
rare = [i for i, a in enumerate(names) if a in p["rare_tested"]]
out = {"note": "non-unicorn seals per site drawn from site totals in each simulated world"}
for scope in ("all_six_sites", "without_Mohenjo-daro"):
    for home, hp in (("home_by_site_size", pi), ("home_uniform", np.full(6, 1 / 6))):
        for f in (0, .1, .2, .3, .5):
            hits = {}
            S = 300
            for _ in range(S):
                X = np.array([rng.multinomial(n - k, pi) + np.eye(6, dtype=int)[rng.choice(6, p=hp)] * k
                              for n in na for k in [rng.binomial(n, f)]])
                if scope != "all_six_sites":
                    X = X[:, :5]
                keep = [i for i in rare if X[i].sum() >= (5 if scope == "all_six_sites" else 3)]
                lab = np.repeat(np.arange(len(names)), X.sum(1))
                sc = np.concatenate([np.repeat(np.arange(X.shape[1]), r) for r in X])
                tot = X.sum(0) / X.sum()
                ref = rare_stats(permuted_tables(lab, sc, len(names), X.shape[1], 499, rng), keep, tot)
                ob = rare_stats(X[None], keep, tot)
                for k in ob:
                    hits[k] = hits.get(k, 0) + (pval(ob[k][0], ref[k]) < .05)
            out[f"{scope}|{home}|fraction_{f}"] = {k: v / S for k, v in hits.items()}
(PKG / "power-Q23-conditional.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
