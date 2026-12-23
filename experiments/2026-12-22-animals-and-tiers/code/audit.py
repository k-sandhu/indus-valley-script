"""Structural audit before the protocol: population sizes with the outcome left out.

Tier-by-period, tier-by-findspot and animal-by-site tables are not computed here.
"""
import collections
import itertools
import json
from common import *

C = collections.Counter
fam = load_families()
tab = tablets(fam)
out = {"input_sha256": FACES_SHA, "tablets": len(tab),
       "merged_possible_double_catalogued": [(t["cisi"], t["merged"]) for t in tab if t.get("merged")],
       "tier_margin": dict(C(str(t["tier"]) for t in tab)),
       "period": dict(C(t["period"] for t in tab)),
       "period_by_type": {f"{a}|{b}": n for (a, b), n in sorted(C((t["period"], t["type"]) for t in tab).items())},
       "stratum": {str(k): n for k, n in sorted(C(t["stratum"] for t in tab if t["stratum"] is not None).items())},
       "text_groups": len({t["text_group"] for t in tab})}
g = collections.defaultdict(list)
for t in tab:
    g[t["text_group"]].append(t)
out["text_group_sizes"] = dict(C(len(v) for v in g.values()))

# descriptor classes with more than one tier, and how many pairs share a find unit
units = {"square_and_depth_1ft": lambda a, b: a["square"] != "--" and a["square"] == b["square"] and a["area"] == b["area"]
         and a["depth"] is not None and b["depth"] is not None and abs(a["depth"] - b["depth"]) <= 1,
         "square": lambda a, b: a["square"] != "--" and a["square"] == b["square"] and a["area"] == b["area"]}
cl = collections.defaultdict(list)
for t in tab:
    if t["descriptor"] and t["tier"]:
        cl[t["descriptor"]].append(t)
rows = []
for i, (d, v) in enumerate(sorted(cl.items(), key=lambda x: (-len(x[1]), x[0]))):
    if len({t["tier"] for t in v}) < 2:
        continue
    located = [t for t in v if t["square"] != "--" and t["depth"] is not None]
    rows.append({"class": len(rows) + 1, "objects": len(v), "tiers": len({t["tier"] for t in v}),
                 "located_objects": len(located),
                 **{k: sum(fn(a, b) for a, b in itertools.combinations(v, 2)) for k, fn in units.items()}})
out["variable_descriptor_classes"] = rows
out["variable_classes"] = len(rows)
out["all_descriptor_classes_of_two_or_more"] = sum(len(v) > 1 for v in cl.values())

sq = seals(fam)
site_n = C(s["site"] for s in sq)
elig = sorted(s for s, n in site_n.items() if n >= 30 and s != "Unknown")
out["square_seals"] = len(sq)
out["eligible_sites"] = {s: site_n[s] for s in elig}
known = [s for s in sq if s["site"] in elig and s["animal"]]
out["known_animal_at_eligible_sites"] = {s: sum(k["site"] == s for k in known) for s in elig}
out["animal_margin_at_eligible_sites"] = dict(C(s["animal"] for s in known).most_common())
out["excluded_symbols_at_eligible_sites"] = dict(C(s["symbol"] for s in sq if s["site"] in elig and not s["animal"]))
for name, pop in (("square", sq), ("all_seals", seals(fam, None))):
    T = collections.defaultdict(list)
    for s in pop:
        if s["text"] and s["length"] >= 2 and s["animal"]:
            T[s["text"]].append(s)
    k, texts = C(), collections.defaultdict(set)
    for t, v in T.items():
        for a, b in itertools.combinations(v, 2):
            A, B = a["animal"], b["animal"]
            key = ("same_unicorn" if A == "unicorn" else "same_other") if A == B else (
                "unicorn_vs_other" if "unicorn" in (A, B) else "different_non_unicorn")
            k[key] += 1
            texts[key].add(t)
    out[f"identical_text_pairs_{name}"] = {x: {"pairs": k[x], "texts": len(texts[x])} for x in
                                         ("same_unicorn", "same_other", "unicorn_vs_other", "different_non_unicorn")}
(PKG / "audit.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
