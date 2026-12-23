"""After the outcome: what do the judges' own choices say about the long seal texts that could be the same?

Usage: python long_pairs.py OUT.json. Prints and writes counts and seal numbers, never texts.
"""
import collections
import csv
import json
import sys

import findings
import inputs

f = findings.Repeats()
mask = inputs.mask("doubtful")
name = {r["record_id"]: (r["source_cisi"], r["site"]) for r in inputs.read_jsonl(inputs.FACES)}
checked = {r["rid"] for r in inputs._table("base")[0]}
picks = {}
with open(inputs.CENSUS / "places.csv", encoding="utf-8-sig", newline="") as h:
    for p in csv.DictReader(h):
        for i in p["positions_from_left"].split():
            picks[p["cisi"], int(i)] = (p["positions_from_left"], p["judge_1"], p["judge_2"], p["difference"],
                                        p["likely_cause"])
long = [(t, r) for t, _, r in f.seals if len(t) >= 6]
rows = []
for i, (a, ra) in enumerate(long):
    for b, rb in long[i + 1:]:
        if len(a) != len(b):
            continue
        ma, mb = mask.get(ra, set()), mask.get(rb, set())
        if not all(x == y or k in ma or k in mb for k, (x, y) in enumerate(zip(a, b))):
            continue
        n = len(a)
        places = []
        for k in sorted(ma | mb):
            here = {}
            for r, m, own, other in ((ra, ma, a, b), (rb, mb, b, a)):
                if k in m:
                    span, one, two, kind, cause = picks.get((name[r][0], n - k), ("", "", "", "", ""))
                    single = " " not in span
                    here[name[r][0]] = {
                        "recorded_signs_equal": own[k] == other[k], "difference": kind, "cause": cause,
                        "single_sign": single,
                        "judges_who_chose_the_other_seals_sign": sum(single and v == other[k] for v in (one, two))}
            places.append(here)
        rows.append({"seals": [name[ra][0], name[rb][0]], "sites": [name[ra][1], name[rb][1]], "length": n,
                     "both_checked": ra in checked and rb in checked,
                     "signs_known_on_both": n - len(ma | mb),
                     "places_where_the_records_differ": sum(x != y for x, y in zip(a, b)), "masked_places": places})
with open(sys.argv[1], "x", encoding="utf-8", newline="\n") as h:
    h.write(json.dumps(rows, indent=1) + "\n")
print(json.dumps(rows, indent=1))
