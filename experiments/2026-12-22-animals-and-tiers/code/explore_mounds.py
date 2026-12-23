"""Exploratory: do the tiers differ between Harappa's mounds, whatever the period?"""
import collections
import json
import numpy as np
from common import *
from stats import *

rng = np.random.default_rng(2026122233)
B = 99999
C = collections.Counter
fam = load_families()
used = {t["family"]: t for t in tablets(fam) if t["tier"]}
merged = {m for t in used.values() for m in t.get("merged", [])}


def near700(r):
    s = r["signs_reading_rtl"]
    return next((TIER_SIGNS[x] for x, y in zip(s, s[1:]) if y == "700" and x in TIER_SIGNS),
                next((TIER_SIGNS[y] for x, y in zip(s, s[1:]) if x == "700" and y in TIER_SIGNS), None))


def mound(a):
    if a.startswith(("ETTrench", "ET-", "E-ET")):
        return "ET"
    if a.startswith("E"):
        return "E"
    return a[0] if a[0] in "FDGHJ" else "AB" if a.startswith("AB") else None


rows = []
for f, rs in fam.items():
    m = rs[0]["metadata"]
    if rs[0]["site"] != "Harappa" or not rs[0]["object_type"].startswith("TAB") or f in merged:
        continue
    v = {near700(r) for r in rs} - {None}
    if len(v) == 1 and mound(m["area-section"]):
        rows.append({"tier": v.pop(), "mound": mound(m["area-section"]), "area": m["area-section"], "period": period(m["time"]),
                     "stratum": m["phase"], "type": rs[0]["object_type"], "sample": "primary" if f in used else "held out",
                     "text": (rs[0]["object_type"], tuple(sorted(text(r) for r in rs)))})


def compare(rs, strat):
    """Share of fours on Mound E minus Mound F, one unit per text x mound, tiers permuted among texts in a stratum."""
    u = sorted({(str(r["text"]), r["mound"], strat(r), r["tier"]) for r in rs if r["mound"] in ("E", "F")})
    four = np.array([x[3] == 4 for x in u]); E = np.array([x[1] == "E" for x in u]); st = np.array([str(x[2]) for x in u])
    def diff(z):
        n = d = 0
        for s in np.unique(st):
            a, b = E & (st == s), ~E & (st == s)
            if a.any() and b.any():
                w = a.sum() * b.sum() / (a.sum() + b.sum())
                n = n + w * (z[:, a].mean(1) - z[:, b].mean(1)); d += w
        return n / d
    out = np.empty(B)
    for i in range(0, B, 5000):
        k = min(5000, B - i); z = np.empty((k, len(four)), bool)
        for s in np.unique(st):
            j = np.flatnonzero(st == s); z[:, j] = rng.permuted(np.broadcast_to(four[j], (k, len(j))), axis=1)
        out[i:i + k] = diff(z)
    o = diff(four[None])[0]
    return {"E": f"{four[E].sum()}/{E.sum()}", "F": f"{four[~E].sum()}/{(~E).sum()}", "difference": round(float(o), 3), "p_two_sided": pval(abs(o), abs(out))}


none = lambda r: 0
P = [r for r in rows if r["sample"] == "primary"]; H = [r for r in rows if r["sample"] == "held out"]
res = {"tiers_by_mound_distinct_texts": {}}
for name, rs in (("primary", P), ("held_out", H)):
    t = C((r_[1], r_[2]) for r_ in {(str(r["text"]), r["mound"], r["tier"]) for r in rs})
    res["tiers_by_mound_distinct_texts"][name] = {m: [t[(m, k)] for k in (2, 3, 4)] for m in sorted({r["mound"] for r in rs})}
res["primary"] = compare(P, none); res["held_out"] = compare(H, none)
res["primary_within_period"] = compare([r for r in P if r["period"] in PERIODS], lambda r: r["period"])
res["primary_within_object_type"] = compare(P, lambda r: r["type"])
res["both_within_period_and_type"] = compare([r for r in rows if r["period"] in PERIODS], lambda r: (r["period"], r["type"]))
res["without_22_tablet_deposit_series_and_176_series"] = compare([r for r in P if "176-740-400" not in str(r["text"]) and "032-700" not in str(r["text"][1][1:])], none)
# trenches as units
A = collections.defaultdict(lambda: [0, 0])
for tx, a, m, k in {(str(r["text"]), r["area"], r["mound"], r["tier"]) for r in P if r["mound"] in "EF"}:
    A[(m, a)][int(k == 4)] += 1
big = {k: v for k, v in A.items() if sum(v) >= 5}
res["four_share_by_trench_with_five_texts"] = {f"{m}|{a}": f"{v[1]}/{sum(v)}" for (m, a), v in sorted(big.items())}
s = np.array([v[1] / sum(v) for v in big.values()]); e = np.array([m == "E" for m, _ in big])
import itertools
o = s[e].mean() - s[~e].mean()
al = [s[list(c)].mean() - np.delete(s, list(c)).mean() for c in itertools.combinations(range(len(s)), int(e.sum()))]
res["trench_level_exact_p_two_sided"] = float(np.mean(np.abs(al) >= abs(o) - 1e-12)); res["trenches"] = [int(e.sum()), int((~e).sum())]
(PKG / "explore-mounds.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
