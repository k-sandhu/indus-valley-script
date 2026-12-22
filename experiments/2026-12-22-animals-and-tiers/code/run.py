"""Frozen tests. Usage: run.py Q21|Q22|Q23|Q24 [--rehearse]

--rehearse shuffles the outcome labels first (tiers among text groups, animals among
seals, sites among seals), so the code can be checked without seeing a real result.
"""
import collections
import itertools
import json
import sys
import numpy as np
from common import *
from stats import *

which = sys.argv[1]
REH = "--rehearse" in sys.argv
rng = np.random.default_rng(int("20261222" + which[-2:]) + (999 if REH else 0))
B = 1999 if REH else 99999
CHUNK = 5000
fam = load_families()
C = collections.Counter


def expected_protocol():
    rec = {}
    for line in (PKG / "PROTOCOL.sha256").read_text().splitlines():
        h, name = line.split()
        rec[name.lstrip("*")] = h
    for name, h in rec.items():
        if sha256(PKG / name) != h:
            raise SystemExit(f"{name} changed after freezing")
    return rec


if not REH:
    frozen = expected_protocol()
    target = PKG / f"result-{which}.json"
    if target.exists():
        raise SystemExit("this question has already been run")
out = {"question": which, "rehearsal": REH, "permutations": B}


def shuffled_tiers(tabs):
    if not REH:
        return tabs
    groups = sorted({t["text_group"] for t in tabs}, key=str)
    first = {}
    for t in tabs:
        first.setdefault(t["text_group"], t["tier"])
    vals = dict(zip(groups, rng.permutation([first[g] for g in groups])))
    return [dict(t, tier=int(vals[t["text_group"]])) for t in tabs]


# ---------------------------------------------------------------- Q-0021
if which == "Q21":
    tab = shuffled_tiers([t for t in tablets(fam) if t["tier"]])
    BLOCK = {f"H-{i}" for i in range(2218, 2240)}

    def test(tabs, cols, key, scores, strat=None, distinct=True):
        t, N, s = group_matrix(tabs, cols, key, strat)
        M = (N > 0).astype(float) if distinct else N
        T0 = tables(t, M)
        ref_o, ref_t = [], []
        for i in range(0, B, CHUNK):
            T = tables(permute_tiers(t, s, min(CHUNK, B - i), rng), M)
            ref_o.append(chi2(T)); ref_t.append(trend(T, scores))
        return {"units": int(M.sum()), "text_groups": len(t),
                "counts_by_tier_2_3_4_and_column": T0[0].astype(int).tolist(),
                "tier_shares_by_column": np.round(T0[0] / T0[0].sum(0), 3).tolist(),
                "omnibus_p": pval(chi2(T0)[0], np.concatenate(ref_o)),
                "trend_p": pval(trend(T0, scores)[0], np.concatenate(ref_t)),
                "mean_score_by_tier": np.round(((T0[0] @ np.array(scores)) / T0[0].sum(1)), 3).tolist()}

    per = lambda t: t["period"]
    main = test(tab, PERIODS, per, [0, .5, 1])
    t, N, _ = group_matrix(tab, PERIODS, per)
    boot = {}
    for name, M in (("distinct_texts", (N > 0).astype(float)), ("objects", N)):
        one = np.eye(3)[t]
        d = []
        for _ in range(500 if REH else 20000):
            w = np.bincount(rng.integers(0, len(t), len(t)), minlength=len(t))
            T = (one * w[:, None]).T @ M
            S = T / np.maximum(T.sum(0), 1)
            d.append(S[:, 2] - S[:, 0])
        T = one.T @ M
        S = T / T.sum(0)
        boot[name] = {"share_change_3C_minus_3B_tiers_2_3_4": np.round(S[:, 2] - S[:, 0], 3).tolist(),
                      "ci90": np.round(np.quantile(d, [.05, .95], axis=0).T, 3).tolist()}
    out["primary_distinct_texts"] = main
    out["change"] = boot
    early = lambda t: "3C" if t["period"] == "3C" else "early" if t["period"] in ("3B", "3B/C") else None
    src = lambda t: "3B" if t["cisi"] in BLOCK else t["period"]
    big = C(t["descriptor"] for t in tab if t["descriptor"]).most_common(1)[0][0]
    sens = {
        "every_object": test(tab, PERIODS, per, [0, .5, 1], distinct=False),
        "within_object_type": test(tab, PERIODS, per, [0, .5, 1], strat=lambda t: t["type"] == "TAB:B"),
        "incised_only": test([t for t in tab if t["type"] == "TAB:I"], PERIODS, per, [0, .5, 1]),
        "moulded_only": test([t for t in tab if t["type"] == "TAB:B"], PERIODS, per, [0, .5, 1]),
        "22_tablet_deposit_dated_3B_from_source": test(tab, PERIODS, src, [0, .5, 1]),
        "early_against_3C": test(tab, ["early", "3C"], early, [0, 1]),
        "3B_against_3C_only": test(tab, ["3B", "3C"], per, [0, 1]),
        "without_largest_descriptor_series": test([t for t in tab if t["descriptor"] != big], PERIODS, per, [0, .5, 1]),
        "mound_F_strata_VII_to_I": test(tab, list(range(7)), lambda t: t["stratum"] if t["period"] in PERIODS else None,
                                        list(range(7))),
    }
    out["sensitivities"] = sens
    no_change = main["omnibus_p"] >= .05 and main["trend_p"] >= .05
    ci = boot["distinct_texts"]["ci90"]
    bounded = all(lo > -.30 and hi < .30 for lo, hi in ci)
    strong = main["trend_p"] < .05 and max(abs(x) for x in boot["distinct_texts"]["share_change_3C_minus_3B_tiers_2_3_4"]) >= .20
    out["decision"] = {"card_rule_no_significant_change": no_change, "change_bounded_within_0.30": bounded,
                       "strong_trend": strong,
                       "verdict": "strong trend" if strong else "pass" if no_change and bounded else
                       "card rule met, stability undecided" if no_change else "significant change, not a strong trend"}

# ---------------------------------------------------------------- Q-0022
if which == "Q22":
    tab = shuffled_tiers([t for t in tablets(fam) if t["tier"]])
    sq = lambda a, b: a["square"] != "--" and (a["area"], a["square"]) == (b["area"], b["square"])
    units = {"square_and_depth_within_1ft": lambda a, b: sq(a, b) and None not in (a["depth"], b["depth"]) and abs(a["depth"] - b["depth"]) <= 1,
             "square_and_same_depth": lambda a, b: sq(a, b) and a["depth"] is not None and a["depth"] == b["depth"],
             "square": sq}
    cl = collections.defaultdict(list)
    for t in tab:
        if t["descriptor"] and t["square"] != "--" and t["depth"] is not None:
            cl[t["descriptor"]].append(t)
    items, k = [], 0
    for d, v in sorted(cl.items(), key=lambda x: (-len(x[1]), x[0])):
        if len(v) > 1 and len({t["tier"] for t in v}) > 1:
            items += [(k, t) for t in v]; k += 1

    def test(items, fn, groups=None, strata=None, B=B):
        I, J, W = pair_arrays(items, fn)
        t = np.array([x["tier"] - 2 for _, x in items])
        st = np.array([str(s) for s in (strata or [c for c, _ in items])])
        gid = np.arange(len(items)) if groups is None else np.unique(np.array([str(g) for g in groups]), return_inverse=True)[1]
        first = np.array([np.flatnonzero(gid == g)[0] for g in range(gid.max() + 1)])
        ref = []
        for i in range(0, B, 2000):
            p = permute_tiers(t[first], st[first], min(2000, B - i), rng)
            ref.append(together_diff(p[:, gid], I, J, W))
        same = t[I] == t[J]
        return {"objects": len(items), "same_tier_pairs": int(same.sum()), "same_tier_together": int(W[same].sum()),
                "different_tier_pairs": int((~same).sum()), "different_tier_together": int(W[~same].sum()),
                "difference": float(together_diff(t, I, J, W)[0]), "p": pval(together_diff(t, I, J, W)[0], np.concatenate(ref))}

    fn = units["square_and_depth_within_1ft"]
    out["same_descriptor"] = {n: test(items, f) for n, f in units.items()}
    out["same_descriptor"]["tiers_permuted_within_prism_or_other_body"] = test(
        items, fn, strata=[f"{c}|{x['cross_section'] == 'triangular'}" for c, x in items])
    I, J, W = pair_arrays(items, fn)
    out["same_descriptor"]["classes_contributing_pairs_found_together"] = len({items[i][0] for i, w in zip(I, W) if w})
    big = [x for c, x in items if c == 0]
    out["largest_series_find_units"] = [{"square": s, "tablets": [[x["cisi"], x["tier"], x["depth"], x["cross_section"]] for x in sorted(big, key=lambda x: x["depth"]) if x["square"] == s]}
                                        for s in sorted({x["square"] for x in big})]
    out["largest_series_tier_margin"] = dict(C(x["tier"] for x in big))
    # the 22-tablet deposit: excavation units from the published captions
    led = json.loads(LEDGER.read_text(encoding="utf-8"))["registrations"]
    unit = {r["literal"].split("/")[0]: r["literal"].split("/")[1].split("-")[0] for r in led}
    dep = []
    for x in tab:
        m = re.match(r"H\d+-\d+", x["registration"])
        if x["cisi"] and re.match(r"H-22(1[89]|2\d|3\d)$", x["cisi"]) and m and m.group(0) in unit:
            dep.append((unit[m.group(0)], x["tier"]))
    out["deposit_of_22"] = {"unit_tier_counts": {f"{u}|{t}": n for (u, t), n in C(dep).items()}}
    # any descriptor: one object per text group and find unit
    seen, it2 = set(), []
    for t in tab:
        if t["square"] != "--" and t["depth"] is not None:
            key = (t["text_group"], t["area"], t["square"], round(t["depth"]))
            if key not in seen:
                seen.add(key); it2.append((0, t))
    g = [x["text_group"] for _, x in it2]
    out["any_descriptor_copies_collapsed"] = {
        "all": test(it2, fn, groups=g),
        "within_object_type": test(it2, fn, groups=g, strata=[x["type"] for _, x in it2]),
        "square_only": test(it2, units["square"], groups=g),
        "different_descriptors_only": test(it2, lambda a, b: fn(a, b) and (a["descriptor"] is None or a["descriptor"] != b["descriptor"]), groups=g)}
    out["decision"] = {"verdict": "stopped: one descriptor series supplies every pair found together"
                       if out["same_descriptor"]["classes_contributing_pairs_found_together"] < 2 else "rule applies"}

# ---------------------------------------------------------------- Q-0023
if which == "Q23":
    sq = seals(fam)
    n_site = C(s["site"] for s in sq)
    sites = sorted(s for s, n in n_site.items() if n >= 30 and s != "Unknown")
    known = [s for s in sq if s["site"] in sites and s["animal"]]
    if REH:
        for s, a in zip(known, rng.permutation([s["animal"] for s in known])):
            s["animal"] = str(a)

    def test(pop, sites, min_n=5, code=lambda a: a, only_rare=False, drop=None, B=B):
        pop = [dict(s, animal=code(s["animal"])) for s in pop if s["site"] in sites]
        if only_rare:
            pop = [s for s in pop if s["animal"] != "unicorn"]
        if drop:
            pop = [s for s in pop if s["animal"] != drop]
        names = [a for a, _ in C(s["animal"] for s in pop).most_common()]
        lab = np.array([names.index(s["animal"]) for s in pop]); sc = np.array([sites.index(s["site"]) for s in pop])
        T0 = animal_tables(lab[None], sc, len(names), len(sites))
        rare = [i for i, a in enumerate(names) if a != "unicorn" and T0[0, i].sum() >= min_n]
        pi = T0[0].sum(0) / T0[0].sum()
        ob = rare_stats(T0, rare, pi)
        ref, uni, per_an = collections.defaultdict(list), [], []
        for i in range(0, B, CHUNK):
            T = permuted_tables(lab, sc, len(names), len(sites), min(CHUNK, B - i), rng, batch=1000)
            for k, v in rare_stats(T, rare, pi).items():
                ref[k].append(v)
            per_an.append(hhi(T.astype(float))[:, rare])
            if "unicorn" in names:
                uni.append(hhi(T[:, names.index("unicorn"), :].astype(float)))
        res = {"seals": len(pop), "animals_tested": [names[i] for i in rare], "rare_seals_tested": int(T0[0, rare].sum())}
        for k in ob:
            v = np.concatenate(ref[k])
            res[k] = {"observed": float(ob[k][0]), "chance_mean": float(v.mean()), "chance_95th": float(np.quantile(v, .95)),
                      "p_upper": pval(ob[k][0], v), "z": float((ob[k][0] - v.mean()) / v.std())}
        if uni:
            u = np.concatenate(uni); o = hhi(T0[0, names.index("unicorn")][None].astype(float))[0]
            res["unicorn_hhi"] = {"observed": float(o), "chance_mean": float(u.mean()), "central_95": np.quantile(u, [.025, .975]).tolist(),
                                  "p_lower": pval(-o, -u), "p_upper": pval(o, u)}
        P = np.concatenate(per_an); h = hhi(T0[0].astype(float))
        res["by_animal"] = [{"animal": names[i], "seals": int(T0[0, i].sum()), "by_site": dict(zip(sites, T0[0, i].tolist())),
                             "hhi": round(float(h[i]), 3), "chance_hhi": round(float(P[:, j].mean()), 3),
                             "p_upper": pval(h[i], P[:, j])} for j, i in enumerate(rare)]
        return res

    noM = [s for s in sites if s != "Mohenjo-daro"]
    out["card_rule"] = test(known, sites)
    out["non_unicorn_seals_only"] = test(known, sites, only_rare=True)
    out["without_Mohenjo-daro"] = test(known, noM, min_n=3)
    out["non_unicorn_seals_without_Mohenjo-daro"] = test(known, noM, min_n=3, only_rare=True)
    seen, coll = set(), []
    for s in known:
        k = (s["text"], s["site"], s["animal"]) if s["text"] else s["family"]
        if k not in seen:
            seen.add(k); coll.append(s)
    small = 1999 if REH else 19999
    out["same_text_site_animal_collapsed"] = test(coll, sites, B=small)
    out["short_horned_bulls_merged"] = test(known, sites, B=small, code=lambda a: "Bull+Gaur" if a in ("Bull", "Bull2", "Bull3", "Gaur") else a)
    out["leave_one_animal_out"] = {}
    for a in out["card_rule"]["animals_tested"]:
        r, q = test(known, sites, drop=a, B=small), test(known, sites, drop=a, only_rare=True, B=small)
        out["leave_one_animal_out"][a] = {"card_p": r["hhi_mean_by_seal"]["p_upper"], "chi2_p": r["chi2_site_totals"]["p_upper"],
                                          "non_unicorn_only_hhi_p": q["hhi_mean_by_seal"]["p_upper"], "non_unicorn_only_chi2_p": q["chi2_site_totals"]["p_upper"]}
    c = out["card_rule"]
    ra = c["hhi_mean_by_seal"]["observed"] > c["hhi_mean_by_seal"]["chance_95th"]
    un = c["unicorn_hhi"]["central_95"][0] <= c["unicorn_hhi"]["observed"] <= c["unicorn_hhi"]["central_95"][1]
    out["decision"] = {"rare_part_met": bool(ra), "unicorn_part_met": bool(un),
                       "verdict": "pass" if ra and un else "kill condition" if not ra and not un else "prediction not met, kill condition not met"}

# ---------------------------------------------------------------- Q-0024
if which == "Q24":
    ext = {"Other", "Central Asia", "Persian Gulf", "Mesopotamia"}
    cw = json.loads((ROOT / "data/normalized/mayig_wells_class_crosswalk.json").read_text(encoding="utf-8"))["by_wells_id"]
    merge = {w: v[0] for w, v in cw.items() if len(v) == 1}
    pop = [s for s in seals(fam, None) if s["text"] and s["length"] >= 2 and s["animal"]
           and s["site"] != "Unknown" and s["meta"]["region"] not in ext]
    if REH:
        for s, x in zip(pop, rng.permutation([s["site"] for s in pop])):
            s["site"] = str(x)
    for label, key in (("exact_text", lambda s: s["text"]), ("variant_merged_text", lambda s: "-".join(merge.get(x, x) for x in s["text"].split("-")))):
        T = collections.defaultdict(list)
        for i, s in enumerate(pop):
            T[key(s)].append(i)
        P = collections.defaultdict(list)
        for v in T.values():
            for a, b in itertools.combinations(v, 2):
                A, D = pop[a]["animal"], pop[b]["animal"]
                P["same_unicorn" if A == D == "unicorn" else "same_other" if A == D else
                  "unicorn_vs_other" if "unicorn" in (A, D) else "different_non_unicorn"].append((a, b))
        code = {x: i for i, x in enumerate(sorted({s["site"] for s in pop}))}
        site = np.array([code[s["site"]] for s in pop])
        cross = lambda x, p: (x[:, np.array(p)[:, 0]] != x[:, np.array(p)[:, 1]]).mean(1)
        same = P["same_unicorn"] + P["same_other"]
        res = {"seals": len(pop), "pairs": {k: {"pairs": len(v), "texts": len({key(pop[a]) for a, _ in v}),
                                               "cross_site": sum(site[a] != site[b] for a, b in v).item() if v else 0} for k, v in P.items()}}
        ref_d, ref_u = [], []
        for i in range(0, B, CHUNK):
            x = rng.permuted(np.broadcast_to(site, (min(CHUNK, B - i), len(site))), axis=1)
            ref_d.append(cross(x, P["different_non_unicorn"]) - cross(x, same))
            ref_u.append(cross(x, P["unicorn_vs_other"]) - cross(x, same))
        d = (cross(site[None], P["different_non_unicorn"]) - cross(site[None], same))[0]
        u = (cross(site[None], P["unicorn_vs_other"]) - cross(site[None], same))[0]
        res["different_minus_same_cross_site_share"] = float(d)
        res["p_descriptive"] = pval(d, np.concatenate(ref_d))
        res["unicorn_vs_other_minus_same"] = float(u)
        res["p_unicorn_vs_other_descriptive"] = pval(u, np.concatenate(ref_u))
        res["every_different_animal_pair"] = [[[pop[i]["cisi"], pop[i]["animal"], pop[i]["site"]] for i in p] + [pop[p[0]]["length"]]
                                              for p in P["different_non_unicorn"] + P["same_other"]]
        out[label] = res
    out["decision"] = {"verdict": "stopped: no supported same-animal comparison outside the unicorn, and two texts on the different-animal side"}

name = (f"rehearsal-{which}.json" if REH else f"result-{which}.json")
if not REH:
    out["frozen_sha256"] = frozen
dest = (Path(sys.argv[3]) if REH else PKG) / name
dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
print(which, json.dumps(out["decision"]))
