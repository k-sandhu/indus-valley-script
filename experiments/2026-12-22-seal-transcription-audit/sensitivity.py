"""Post hoc checks on the frozen result. Written after the outcome was known.

Usage: python -P sensitivity.py KEY.json ADJUDICATION_DIR FIRST[,..] SECOND[,..] OUT.json
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from adjudicate import interval, load, segments, verdict
from score import BASE, align

key = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
items = {i["query"]: i for i in json.loads((Path(sys.argv[2]) / "key/QUERIES.json").read_text(encoding="utf-8"))}
seen = json.loads((Path(sys.argv[2]) / "key/VERDICTS.json").read_text(encoding="utf-8"))
first, second = load(sys.argv[3]), load(sys.argv[4])
ORDER = {"S069", "S173"}  # same signs as recorded, in another order (seen by the coordinator in the review)
bad = [v for v in seen if v["group"] == "query" and v["verdict"] == "contradicted"]


def rate(keep, seals=key):
    lost = Counter()
    for v in bad:
        if keep(v):
            i = items[v["query"]]
            lost[v["label"]] += verdict(i, v["X"]["pick"], v["Y"]["pick"])[2]
    return interval([lost[k["label"]] for k in seals], [len(k["signs_visual_ltr"]) for k in seals])


low = lambda v: "low" in (v["X"]["confidence"], v["Y"]["confidence"])
out = {
    "as_registered": rate(lambda v: True),
    "without_order_only": rate(lambda v: v["label"] not in ORDER),
    "without_order_only_or_low_confidence": rate(lambda v: v["label"] not in ORDER and not low(v)),
    "variants_ignored": rate(lambda v: v["type"] != "variant"),
    "variants_and_order_ignored": rate(lambda v: v["type"] != "variant" and v["label"] not in ORDER),
    "without_S188": rate(lambda v: True, [k for k in key if k["label"] != "S188"]),
}
rng, w, a = np.random.default_rng(20261222), np.array([len(k["signs_visual_ltr"]) for k in key], float), Counter()
for v in bad:
    a[v["label"]] += verdict(items[v["query"]], v["X"]["pick"], v["Y"]["pick"])[2]
b = np.array([a[k["label"]] for k in key], float)
idx = rng.integers(0, len(b), (10000, len(b)))
s = b[idx].sum(1) / w[idx].sum(1)
out["resamples_over_5_percent"], out["resamples_under_2_percent"] = float((s > .05).mean()), float((s < .02).mean())
pair, base, n, same, agreed = 0, 0, 0, 0, 0
for lab, r2 in second.items():
    c1 = [x["codes"][0] for x in first[lab]["signs"]]
    al = align(c1, r2["signs"])
    n += len(c1)
    for i, j, _ in al:
        if i is not None and j is not None:
            d = r2["signs"][j]["codes"][0]
            pair += c1[i] == d
            base += c1[i] == d or bool(BASE.get(d)) and BASE.get(d) == BASE.get(c1[i])
    same += len(c1) == len(r2["signs"])
    rec = next(k for k in key if k["label"] == lab)["signs_visual_ltr"]
    agreed += len(segments(rec, first[lab]["signs"])[0])
out["readers"] = {"first_reader_signs": n, "same_number": pair, "same_number_or_base": base, "same_sign_count_seals": same,
                  "seals": len(second), "first_reader_agreed_signs": agreed,
                  "hidden": dict(Counter(v["verdict"] for v in seen if v["group"] == "hidden"))}
out["contradicted_places_by_site"] = dict(Counter(next(k for k in key if k["label"] == v["label"])["site"] for v in bad))
out["low_confidence_contradictions"] = sum(low(v) for v in bad)
Path(sys.argv[5]).write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in out.items():
    print(k, f"{v['count']:.0f}/{v['of']:.0f} {100*v['share']:.1f}% [{100*v['ci95'][0]:.1f}, {100*v['ci95'][1]:.1f}]" if isinstance(v, dict) and "ci95" in v else v)
