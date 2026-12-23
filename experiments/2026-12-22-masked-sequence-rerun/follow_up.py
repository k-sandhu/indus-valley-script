"""Checks made after the outcome, to explain three results. Usage: python follow_up.py families|reuse|folds SAVE.json"""
import collections
import json
import math
import sys

import numpy as np

import findings as F
import inputs


def families():
    """How much of the change in F-0010 and F-0013 comes from the mixing weight chosen inside each fold?"""
    out = {}
    for population in ("full", "checked"):
        f = F.Families(population)

        def at(mask, weights=None):
            ev = f.evaluator(mask)
            chosen = ev.evaluate(f.cls, f.ncls)[1]
            weights = weights or chosen
            gain, new, n, k = 0., [], 0, 0
            for s, w in zip(ev.splits, weights):
                pc = F.analyze_step1.class_probs(s["pt"], s["ct"], s["pe"], s["ce"], f.cls, f.ncls)
                d = np.log2(w * s["kn"] + (1 - w) * pc) - np.log2(s["kn"])
                gain += d.sum()
                n += len(d)
                new.append(d[np.bincount(s["ct"], minlength=f.data.V)[s["ce"]] == 0])
            return {"weights": weights, "gain": gain / n, "new_sign_gain": float(np.concatenate(new).mean())}

        base = at({})
        doubt = inputs.mask("doubtful")
        rand = [at(inputs.mask("uniform", k), base["weights"]) for k in range(100)]
        own = [at(inputs.mask("uniform", k)) for k in range(100)]
        fixed = at(doubt, base["weights"])
        out[population] = {"nothing_masked": base, "doubtful_own_weights": at(doubt), "doubtful_original_weights": fixed,
                           "random_original_weights": {
                               m: {"median": float(np.median([r[m] for r in rand])),
                                   "p2_5": float(np.quantile([r[m] for r in rand], .025)),
                                   "p97_5": float(np.quantile([r[m] for r in rand], .975)),
                                   "share_below_doubtful": float(np.mean([r[m] < fixed[m] for r in rand]))}
                               for m in ("gain", "new_sign_gain")},
                           "random_masks_that_keep_the_original_weights": sum(r["weights"] == base["weights"] for r in own),
                           "mean_weight_random": float(np.mean([r["weights"] for r in own]))}
    return out


def reuse():
    """Which seals carry the repeated texts of four or more signs, and what does one model expect of each group?"""
    f = F.Repeats()
    checked = {r["rid"] for r in inputs._table("base")[0]}
    s, T, e = f.bigram({})
    model = F.identity.coincidence_by_length(s, T, e, 13)
    p2 = {L: b / a ** 2 for L, (a, b) in model.items()}
    n = {k: collections.Counter(len(t) for t, _, r in f.seals if (r in checked) == k) for k in (True, False)}
    groups = collections.defaultdict(list)
    for t, site, r in f.seals:
        if len(t) >= 4:
            groups[t].append((r, site))
    seen, texts = collections.Counter(), collections.defaultdict(set)
    for t, g in groups.items():
        for i, (a, _) in enumerate(g):
            for b, _ in g[i + 1:]:
                kind = ("both unchecked", "one checked", "both checked")[(a in checked) + (b in checked)]
                seen[kind] += 1
                texts[kind].add(t)
    expected = {"both checked": sum(math.comb(n[True][L], 2) * p2[L] for L in n[True] if L >= 4),
                "one checked": sum(n[True][L] * n[False][L] * p2[L] for L in n[True] if L >= 4),
                "both unchecked": sum(math.comb(n[False][L], 2) * p2[L] for L in n[False] if L >= 4)}
    return {"seals_of_four_or_more": {"checked": sum(v for L, v in n[True].items() if L >= 4),
                                      "unchecked": sum(v for L, v in n[False].items() if L >= 4)},
            "pairs": {k: {"observed": seen[k], "expected_by_full_model": expected[k], "ratio": seen[k] / expected[k],
                          "different_texts": len(texts[k])} for k in expected},
            "largest_group": max(map(len, groups.values())),
            "repeated_texts": sum(len(g) > 1 for g in groups.values()),
            "pairs_same_site": sum(a[1] == b[1] for g in groups.values() for i, a in enumerate(g) for b in g[i + 1:])}


def folds():
    """How far does the two-sign advantage move when only the division into folds changes?"""
    out = {}
    for population in ("full", "checked"):
        f = F.TwoSigns(population)
        f.alphas = [20] * 5
        rows = []
        for seed in range(20261006, 20261018):
            a, _ = F.cs.make_folds(f.rows, f.groups, 5, seed)
            f.fold = [a[i] for i in range(len(f.rows))]
            s = f.stat({})
            rows.append([s["top1_difference"], s["loss_difference"]])
        r = np.array(rows)
        out[population] = {"divisions": len(r), "smoothing": 20,
                           **{k: {"mean": float(r[:, i].mean()), "lowest": float(r[:, i].min()), "highest": float(r[:, i].max())}
                              for i, k in enumerate(("top1_difference", "loss_difference"))}}
    return out


result = {"families": families, "reuse": reuse, "folds": folds}[sys.argv[1]]()
with open(sys.argv[2], "x", encoding="utf-8", newline="\n") as h:
    h.write(json.dumps(result, indent=1) + "\n")
print(json.dumps(result, indent=1))
