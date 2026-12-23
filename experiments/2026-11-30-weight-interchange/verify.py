"""Independently count compatible masses by searching a sorted array of integers."""

import argparse
import hashlib
import json
import math
import platform
import re
import statistics
import xml.etree.ElementTree as ET
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
XML = Path("data/raw/2026-11-30-weight-interchange/weights.xml")
SERIES = ("The Cube Weights in Boston", "Vats, M.S.", "Rao, S.R.", "Hemmy, Appendix I. New Delhi")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def groups_for(entries, anchor, clean, fix_id):
    candidates = []
    for el in entries:
        if not any(k in el.findtext("biblio") for k in SERIES):
            continue
        site = el.findtext("provenance")
        label = el.findtext("catalog")
        if fix_id and label == "HA_8499":
            label = "HA_8409"
        key = re.sub(r"[^a-z0-9]", "", label.split("_", 1)[-1].lower())
        scaled = Decimal(el.findtext("value")) * 10000
        assert scaled == scaled.to_integral_value()
        candidates.append((site, key, el.findtext("shape"), el.findtext("condition"), int(scaled)))
    copies = Counter((s, k) for s, k, *_ in candidates)
    buckets = defaultdict(list)
    for s, k, shape, condition, mass in candidates:
        if k in ("", "unk", "unmarked", "unknown", "unnumbered") or copies[s, k] != 1:
            continue
        if shape != "cuboid" or condition in ("doubtfully a weight", "unfinished") or mass <= 0:
            continue
        if clean and condition not in ("perfect", "good", "undamaged"):
            continue
        band = math.floor(math.log2(mass / (anchor * 10000)) + .5)
        if -2 <= band <= 2:
            buckets[s, band].append(mass)
    return {key: sorted(values) for key, values in buckets.items()}


def compatible(a, b, tolerance, same):
    pairs = 0
    for mass in a:
        lower = (100 * mass + 99 + tolerance) // (100 + tolerance)
        upper = mass * (100 + tolerance) // 100
        pairs += bisect_right(b, upper) - bisect_left(b, lower)
    return (pairs - len(a)) // 2 if same else pairs


def check(root, report):
    checks = 0
    for run in report["analyses"]:
        anchor = float(run["anchor_g"])
        groups = groups_for(root, anchor, run["explicit_good_condition_only"], False)
        assert groups == groups_for(root, anchor, run["explicit_good_condition_only"], True)
        towns = sorted(run["objects_per_level"])
        expected = set()
        for pair in combinations(towns, 2):
            for level in range(-2, 3):
                if min(len(groups.get((s, level), [])) for s in pair) >= 3:
                    expected.add((pair, level))
        observed = set()
        by_pair = defaultdict(list)
        for cell in run["cells"]:
            pair = tuple(cell["towns"])
            level = round(math.log2(cell["nominal_g"] / anchor))
            observed.add((pair, level))
            a, b = (groups[s, level] for s in pair)
            assert [len(a), len(b)] == cell["objects"]
            assert len(a) * len(b) == cell["cross"]["total"]
            for arr, result in zip((a, b), cell["within"]):
                assert math.comb(len(arr), 2) == result["total"]
            for t in (2, 5, 10):
                counts = [compatible(a, b, t, False), compatible(a, a, t, True), compatible(b, b, t, True)]
                assert counts == [c[str(t)] for c in [cell["cross"], *cell["within"]]]
                checks += len(counts)
                by_pair[pair, t].append((counts[0] / (len(a) * len(b)),
                                         (counts[1] / math.comb(len(a), 2) + counts[2] / math.comb(len(b), 2)) / 2))
        assert len(observed) == len(run["cells"]) and observed == expected
        for town, sizes in run["objects_per_level"].items():
            assert sizes == [len(groups.get((town, i), [])) for i in range(-2, 3)]
        summaries = [(None, run["summary"]), *run["leave_one_town_out"].items()]
        for omitted, summary in summaries:
            for t in (2, 5, 10):
                cells = [vals for (pair, tol), vals in by_pair.items() if t == tol and omitted not in pair]
                if not cells:
                    assert summary is None
                    continue
                for col, name in enumerate(("cross", "within")):
                    rate = statistics.mean(statistics.mean(row[col] for row in vals) for vals in cells)
                    assert abs(rate - summary["rates"][str(t)][name]) < 1e-12
    return checks


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    report = json.loads((HERE / "results-v1.json").read_bytes())
    assert digest(XML) == report["source_sha256"]
    assert digest(HERE / "PROTOCOL.md") == (HERE / "PROTOCOL.sha256").read_text().split()[0]
    root = ET.parse(XML).getroot().findall("weight")
    assert len(root) == report["xml_rows"]
    checked = check(root, report)
    # Hold site pairs and levels fixed to those in the explicit-condition sensitivity.
    full, clean = report["analyses"][:2]
    keys = {(tuple(c["towns"]), c["nominal_g"]) for c in clean["cells"]}
    comparable = defaultdict(list)
    for c in full["cells"]:
        pair = tuple(c["towns"])
        if (pair, c["nominal_g"]) in keys:
            comparable[pair].append(c["cross"]["5"] / c["cross"]["total"])
    result = {"status": "pass", "independently_recounted_match_counts": checked,
              "identifier_correction_preserves_all_memberships_and_masses": True,
              "post_outcome_full_condition_rate_in_six_restricted_cells":
                  statistics.mean(statistics.mean(v) for v in comparable.values()),
              "python": platform.python_version(), "hashes": {str(n): digest(HERE / n)
                  for n in ("compare.py", "verify.py", "PROTOCOL.md", "results-v1.json")}}
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
