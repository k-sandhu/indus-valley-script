"""Amendment 1: does the fall of the four-stroke tier repeat on tablets left out of Q-0021?

holdout.py power   simulated tiers only
holdout.py run     one read, after AMENDMENT-1.sha256 exists
"""
import collections
import json
import sys
import numpy as np
from common import *
from stats import *

rng = np.random.default_rng(2026122231)
fam = load_families()
tab = [t for t in tablets(fam) if t["tier"]]
used = {t["family"] for t in tab} | {m for t in tab for m in t.get("merged", [])}
SCORE = {"3B": 0.0, "3B/C": 0.5, "3C": 1.0}


def stroke_next_to_700(r):
    s = r["signs_reading_rtl"]
    for x, y in zip(s, s[1:]):
        if y == "700" and x in TIER_SIGNS:
            return TIER_SIGNS[x]
    for x, y in zip(s, s[1:]):
        if x == "700" and y in TIER_SIGNS:
            return TIER_SIGNS[y]


hold = []
for f in sorted(fam, key=int):
    rs = fam[f]
    if f in used or rs[0]["site"] != "Harappa" or not rs[0]["object_type"].startswith("TAB"):
        continue
    v = {stroke_next_to_700(r) for r in rs} - {None}
    m = rs[0]["metadata"]
    if len(v) == 1 and period(m["time"]) in SCORE:
        hold.append({"tier": v.pop(), "period": period(m["time"]), "type": rs[0]["object_type"],
                     "text_group": (rs[0]["object_type"], tuple(sorted(text(r) for r in rs)))})


def units(tabs):
    g = {}
    for t in tabs:
        g.setdefault(t["text_group"], (t["tier"], set()))[1].add(SCORE[t["period"]])
    return np.array([x[0] == 4 for x in g.values()]), [np.array(sorted(x[1])) for x in g.values()]


def stat(four, S):
    """Mean period score of four-stroke texts minus that of the others; four is (B, G)."""
    n = np.array([len(s) for s in S]); tot = np.array([s.sum() for s in S])
    f = np.atleast_2d(four).astype(float)
    return (f @ tot) / np.maximum(f @ n, 1) - ((1 - f) @ tot) / np.maximum((1 - f) @ n, 1)


four, S = units(hold)
if sys.argv[1] == "power":
    mid = np.array([s.mean() for s in S])
    out = {"tablets": len(hold), "text_groups": len(S), "by_period": dict(collections.Counter(t["period"] for t in hold))}
    for name, (a, b) in {"no_change": (.34, .34), "half_of_observed_fall": (.45, .22), "observed_fall": (.625, .157)}.items():
        hit = 0
        for _ in range(1000):
            f = rng.random(len(S)) < a + (b - a) * mid
            ref = stat(rng.permuted(np.broadcast_to(f, (999, len(f))), axis=1), S)
            hit += (1 + np.sum(ref <= stat(f, S)[0] + 1e-9)) / 1000 < .05
        out[name] = hit / 1000
    (PKG / "power-holdout.json").write_text(json.dumps(out, indent=1)); print(out)
else:
    for line in (PKG / "AMENDMENT-1.sha256").read_text().splitlines():
        h, n = line.split()
        assert sha256(PKG / n.lstrip("*")) == h, n
    assert not (PKG / "result-holdout.json").exists()
    out = {}

    def test(tabs, B=99999):
        f, S = units(tabs)
        ref = np.concatenate([stat(rng.permuted(np.broadcast_to(f, (5000, len(f))), axis=1), S) for _ in range(B // 5000 + 1)])[:B]
        T = {p: dict(collections.Counter(tier for tier, _, per in {(t["tier"], t["text_group"], t["period"]) for t in tabs} if per == p)) for p in SCORE}
        return {"tablets": len(tabs), "distinct_texts": len(f), "tier_counts_by_period": T,
                "four_share_by_period": {p: round(c.get(4, 0) / max(sum(c.values()), 1), 3) for p, c in T.items()},
                "mean_score_four_minus_others": float(stat(f, S)[0]), "p_one_sided": float((1 + np.sum(ref <= stat(f, S)[0] + 1e-9)) / (B + 1))}
    out["held_out_tablets"] = test(hold)
    main = [t for t in tab if t["period"] in SCORE]
    harp = lambda t: re.match(r"H(8|9|20)\d*-", t["registration"]) is not None
    out["post_outcome_checks_on_primary"] = {
        "HARP_excavations_only": test([t for t in main if harp(t)]),
        "Vats_and_other_early_excavations_only": test([t for t in main if not harp(t)]),
        "without_trench": {a: test([t for t in main if t["area"] != a], 9999) for a, n in collections.Counter(t["area"] for t in main).items() if n >= 8}}
    # trenches as clusters: sign-free bootstrap of the four-stroke share, 3B or 3B/C against 3C
    areas = sorted({t["area"] for t in main}); u = {(t["area"], t["text_group"], t["period"], t["tier"]) for t in main}
    A = np.zeros((len(areas), 3, 2))
    for a, _, p, k in u:
        A[areas.index(a), list(SCORE).index(p), int(k == 4)] += 1
    W = rng.multinomial(len(areas), np.full(len(areas), 1 / len(areas)), size=20000)
    Q = np.einsum("bt,tpk->bpk", W, A); sh = Q[..., 1] / np.maximum(Q.sum(-1), 1)
    ok = (Q.sum(-1) > 0).all(1)
    o = A.sum(0); so = o[:, 1] / o.sum(1)
    out["trench_cluster_bootstrap"] = {"trenches": len(areas), "four_share_3C_minus_3B": float(so[2] - so[0]),
                                       "ci95": np.quantile((sh[:, 2] - sh[:, 0])[ok], [.025, .975]).tolist()}
    (PKG / "result-holdout.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
