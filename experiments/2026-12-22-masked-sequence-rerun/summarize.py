"""Join the parts, apply the rule in PROTOCOL.md and write results.json.

Usage: python summarize.py results.json      python summarize.py test
"""
import collections
import json
import sys

import numpy as np

import inputs
from run import OUT, jobs

# finding, part, statistic, whether larger is stronger, and the test the original result must pass
STATEMENTS = [
    ("F-0022", "edges", "asymmetry", 1, lambda s, t: t["met"]),
    ("F-0001", "previous", "gain", 1, lambda s, t: t["p"] <= .05),
    ("F-0002", "two-signs", "top1_difference", 1, lambda s, t: t["met"]),
    ("F-0003", "two-signs", "loss_difference", 1, lambda s, t: t["loss_rises"]),
    ("F-0010", "families", "gain", 1, lambda s, t: s["gain"] > max(0, t["null_p95"])),
    ("F-0013", "families", "new_sign_gain", 1, lambda s, t: s["new_sign_gain"] > 0),
    ("F-0018", "lines", "net_faces", 1, lambda s, t: t["met"]),
    ("F-0024", "strokes", "mean_values", -1, lambda s, t: t["met"]),
    ("F-0026", "repeats", "share_across_sites", 1, lambda s, t: t["most_cross_sites"]),
    ("reuse", "repeats", "ratio_long", 1, lambda s, t: t["met"]),
    ("F-0027", "repeats", "six_plus_could_match", -1, lambda s, t: t["no_long_repeat"]),
    ("F-0037", "fish", "mean_vote", 1, lambda s, t: t["met"])]
RANK = ["holds", "weakens", "fails"]


def verdict(finding, original_ok, masked_ok, original, masked, random, sign):
    """PROTOCOL.md, "What counts as surviving"."""
    if not original_ok:
        return "cannot be tested here"
    if finding == "F-0027":
        return "holds" if masked_ok else "open"
    if not masked_ok:
        return "fails"
    return "weakens" if sign * masked < np.quantile(sign * np.array(random), .025) else "holds"


def load(name, population, variant, kind):
    parts = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"{name}-{population}-{variant}-{kind}-*.json"))]
    if kind in ("none", "doubtful"):
        out = parts[0]
        out.setdefault("test", {})
        if name in ("previous", "families"):
            null = [v for p in sorted(OUT.glob(f"{name}-{population}-{variant}-null-{kind}-*.json"))
                    for v in json.loads(p.read_text())["null"]]
            out["test"].update(null_runs=len(null), null_mean=float(np.mean(null)), null_max=max(null),
                               null_p95=float(np.quantile(null, .95)),
                               p=(1 + sum(v >= out["stat"]["gain"] for v in null)) / (1 + len(null)))
        return out["stat"], out["test"]
    rows = [s for p in parts for s in p["stats"]]
    return {k: [r[k] for r in rows] for k in rows[0]}


def spread(values, masked):
    v = np.array(values, float)
    return {"masks": len(v), "median": float(np.median(v)), "p2_5": float(np.quantile(v, .025)),
            "p97_5": float(np.quantile(v, .975)), "share_below_doubtful": float((v < masked).mean()),
            "share_equal": float((v == masked).mean())}


def build(path):
    missing = [j for j in jobs() if not (OUT / "{}-{}-{}-{}-{:04d}.json".format(*j.split()[:4], int(j.split()[4]))).exists()]
    if missing:
        sys.exit(f"{len(missing)} parts missing, first: {missing[0]}")
    out = {"protocol_sha256": inputs.sha256(inputs.HERE / "PROTOCOL.md"), "statements": {}, "details": {}}
    cache = {}
    for name in dict.fromkeys(s[1] for s in STATEMENTS):
        for variant in ("base", "merged"):
            for population in ("full", "checked"):
                kinds = ("none", "doubtful", "uniform") + (("matched",) if variant == "base" else ())
                got = {k: load(name, population, variant, k) for k in kinds}
                cache[name, population, variant] = got
                out["details"][f"{name}-{population}-{variant}"] = {
                    **{k: {"stat": got[k][0], "test": got[k][1]} for k in ("none", "doubtful")},
                    **{k: {m: spread(v, got["doubtful"][0][m] or 0) for m, v in got[k].items() if m != "passes"}
                       for k in kinds[2:]}}
    for finding, name, key, sign, test in STATEMENTS:
        row = {}
        for variant in ("base", "merged"):
            for population in ("full", "checked"):
                got = cache[name, population, variant]
                (s0, t0), (s1, t1) = got["none"], got["doubtful"]
                row[f"{population}-{variant}"] = {
                    "statistic": key, "original": s0[key], "original_passes": bool(test(s0, t0)),
                    "doubtful_masked": s1[key], "doubtful_passes": bool(test(s1, t1)),
                    **{k: spread(got[k][key], s1[key]) for k in got if k not in ("none", "doubtful")},
                    "verdict": verdict(finding, test(s0, t0), test(s1, t1), s0[key], s1[key], got["uniform"][key], sign)}
        for variant in ("base", "merged"):
            both = [row[f"{p}-{variant}"]["verdict"] for p in ("full", "checked")]
            ranked = [v for v in both if v in RANK]
            row[f"verdict_{variant}"] = ("open" if "open" in both else
                                         max(ranked, key=RANK.index) if ranked else "cannot be tested here")
        out["statements"][finding] = row
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, indent=1) + "\n")
    for k, r in out["statements"].items():
        print(k, r["verdict_base"], r["verdict_merged"])


def test():
    r = list(range(100))
    cases = [(("x", 1, 1, 50, 60, r, 1), "holds"), (("x", 1, 1, 50, 1, r, 1), "weakens"),
             (("x", 1, 0, 50, 60, r, 1), "fails"), (("x", 0, 0, 50, 1, r, 1), "cannot be tested here"),
             (("x", 1, 1, 50, 99, r, -1), "weakens"), (("x", 1, 1, 50, 1, r, -1), "holds"),
             (("F-0027", 1, 0, 0, 2, r, -1), "open"), (("F-0027", 1, 1, 0, 0, r, -1), "holds")]
    assert all(verdict(*a) == b for a, b in cases)
    print("verdict rule: 8 cases as expected;", dict(collections.Counter(j.split()[3] for j in jobs())))


if __name__ == "__main__":
    test() if sys.argv[1:] == ["test"] else build(sys.argv[1])
