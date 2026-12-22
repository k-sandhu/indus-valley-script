"""Post-outcome: the tier trend with tiers permuted inside excavation programme and inside mound.

The first checks showed that nearly every Period 3B text comes from HARP's trenches while
most 3C texts come from Vats, and that HARP texts carry four strokes more often.
"""
import collections
import json
import sys
import numpy as np
from common import *
from stats import *

sys.argv = ["holdout.py", "import"]
import importlib.util
src = (PKG / "code/holdout.py").read_text(encoding="utf-8").split('four, S = units(hold)')[0]
ns = {"__name__": "x", "__file__": str(PKG / "code/holdout.py")}
exec(compile(src, "holdout_defs", "exec"), ns)
hold = ns["hold"]
rng = np.random.default_rng(2026122232)
B = 99999
fam = load_families()
main = [t for t in tablets(fam) if t["tier"] and t["period"] in PERIODS]
harp = lambda reg: re.match(r"H(8|9|20)\d*-", reg) is not None


def mound(area):
    a = area.lstrip("-")
    return "ET" if a.startswith("ET") and not a.startswith("ETrench") else a[:1] if a[:1] in "EFDGHJ" else a[:2] if a.startswith("AB") else "?"


for t in main:
    t["programme"] = "HARP" if harp(t["registration"]) else "Vats and earlier"
    t["mound"] = mound(t["area"])
meta = {}
for f, rs in fam.items():
    meta[(rs[0]["object_type"], tuple(sorted(text(r) for r in rs)))] = rs[0]["metadata"]
for t in hold:
    m = meta[t["text_group"]]
    t["programme"] = "HARP" if harp(m["excavation-idno"]) else "Vats and earlier"
    t["mound"] = mound(m["area-section"])
SC = {"3B": 0, "3B/C": .5, "3C": 1}


def stratified(tabs, by):
    """One unit per text group x stratum x period; tiers permuted among text groups inside a stratum."""
    u = sorted({(str(t["text_group"]), t[by], t["period"], t["tier"]) for t in tabs})
    grp = sorted({(g, s) for g, s, _, _ in u}); gi = {g: i for i, g in enumerate(grp)}
    tier = np.zeros(len(grp), int); N = np.zeros((len(grp), 3))
    for g, s, p, k in u:
        tier[gi[(g, s)]] = k - 2; N[gi[(g, s)], PERIODS.index(p)] += 1
    st = np.array([s for _, s in grp])
    sc = np.array([0, .5, 1])
    def stats_(T_):
        """sum over strata of between-tier variance of period score; and four-minus-others score, pooled by weight."""
        q = 0; num = 0; den = 0
        for s in np.unique(st):
            m = st == s
            T = tables(T_[:, m], N[m]).astype(float)
            q = q + trend(T, sc) if T[0].sum() > 0 else q
            n4, no = T[:, 2].sum(1), T[:, :2].sum((1, 2))
            d = (T[:, 2] @ sc) / np.maximum(n4, 1) - (T[:, :2].sum(1) @ sc) / np.maximum(no, 1)
            w = n4 * no / np.maximum(n4 + no, 1)
            num, den = num + w * d, den + w
        return q, num / np.maximum(den, 1e-9)
    q0, d0 = stats_(tier[None])
    Q, D = [], []
    for i in range(0, B, 5000):
        q, d = stats_(permute_tiers(tier, st, min(5000, B - i), rng)); Q.append(q); D.append(d)
    tab = {s: {p: {k: 0 for k in (2, 3, 4)} for p in PERIODS} for s in np.unique(st)}
    for g, s, p, k in u:
        tab[s][p][k] += 1
    # share of fours, period effect standardised to the strata (weights: harmonic size of the two periods compared)
    def change(a, b, test):
        n = d = 0
        for s in tab:
            x, y = tab[s][a], tab[s][b]; nx, ny = sum(x.values()), sum(y.values())
            if nx and ny:
                w = nx * ny / (nx + ny); n += w * (y[test] / ny - x[test] / nx); d += w
        return round(n / d, 3) if d else None
    return {"distinct_texts": len(u), "tiers_by_stratum_and_period": tab, "tier_trend_p_two_df": pval(q0[0], np.concatenate(Q)),
            "four_minus_others_score": float(d0[0]), "four_earlier_p_one_sided": float((1 + np.sum(np.concatenate(D) <= d0[0] + 1e-9)) / (B + 1)),
            "standardised_change_3B_to_3C": {k: change("3B", "3C", k) for k in (2, 3, 4)},
            "standardised_change_3BC_to_3C": {k: change("3B/C", "3C", k) for k in (2, 3, 4)}}


out = {"primary_within_programme": stratified(main, "programme"), "primary_within_mound": stratified(main, "mound"),
       "held_out_within_programme": stratified(hold, "programme"),
       "both_within_programme": stratified(main + hold, "programme")}
# mound difference inside one period label
u = {(str(t["text_group"]), t["programme"], t["tier"]) for t in main if t["period"] == "3B/C"}
x = np.array([k == 4 for _, _, k in u]); y = np.array([p == "HARP" for _, p, _ in u])
r = rng.permuted(np.broadcast_to(x, (B, len(x))), axis=1)
d = lambda z: z[:, y].mean(1) - z[:, ~y].mean(1)
o = d(x[None])[0]
out["four_share_in_3BC_HARP_minus_Vats"] = {"HARP": f"{x[y].sum()}/{y.sum()}", "Vats": f"{x[~y].sum()}/{(~y).sum()}", "difference": float(o),
                                           "p_two_sided": pval(abs(o), abs(d(r)))}
(PKG / "followup.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
