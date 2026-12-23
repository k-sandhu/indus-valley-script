"""Compare finite sets of excavated cuboids at the same nominal mass."""

import argparse
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import mean


XML = Path("data/raw/2026-11-30-weight-interchange/weights.xml")
PIN = "3f487e8c6e3abff347977bf8578810bc03f7f3cc7402485055dd1a8b8826ee68"
SOURCES = {
    "Chanhu Daro": "The Cube Weights in Boston",
    "Harappa": "Vats, M.S. 1940.",
    "Lothal": "Rao, S.R. 1985.",
    "Mohenjo Daro": 'Mackay, E.J.H. 1938. Further Excavations',
}
TOLERANCES = (2, 5, 10)
POWERS = range(-2, 3)


def read_xml(path):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != PIN:
        raise ValueError("Source does not match the frozen transcription.")
    return [{child.tag: child.text for child in row}
            for row in ET.fromstring(content).findall("weight")]


def included_table(row):
    site = row["provenance"]
    return (SOURCES[site] in row["biblio"] and
            (site != "Mohenjo Daro" or "Appendix I." in row["biblio"]))


def identifier(row):
    # The transcription prefixes the field number with the site's two-letter code.
    suffix = row["catalog"].partition("_")[2].lower()
    return re.sub(r"[^a-z0-9]", "", suffix)


def denom(mass, anchor):
    # Squared bounds keep exact decimal masses on the declared side of each edge.
    for exponent in POWERS:
        center = anchor * Decimal(2) ** exponent
        if center ** 2 <= 2 * mass ** 2 < 4 * center ** 2:
            return exponent
    return None


def select(rows, anchor, intact):
    id_counts = Counter((r["provenance"], identifier(r)) for r in rows if included_table(r))
    coverage = {s: Counter() for s in SOURCES}
    groups = defaultdict(list)
    selected = defaultdict(list)
    for row in rows:
        site = row["provenance"]
        key = identifier(row)
        condition = (row.get("condition") or "").lower()
        mass = Decimal(row["value"])
        level = denom(mass, anchor)
        if not included_table(row):
            reason = "other_table"
        elif not key or key in {"unk", "unmarked", "unknown", "unnumbered"}:
            reason = "unidentified"
        elif id_counts[site, key] > 1:
            reason = "repeated_id"
        elif row["shape"] != "cuboid":
            reason = "other_shape"
        elif condition in {"doubtfully a weight", "unfinished"}:
            reason = "doubtful_or_unfinished"
        elif not mass.is_finite() or mass <= 0:
            reason = "invalid_mass"
        elif level is None:
            reason = "outside_mass_frame"
        elif intact and condition not in {"perfect", "good", "undamaged"}:
            reason = "without_explicit_good_condition"
        else:
            reason = "included"
            groups[site, level].append(mass)
            selected[site].append(row)
        coverage[site][reason] += 1
    return groups, coverage, selected


def count_pairs(pairs):
    counts = Counter()
    for a, b in pairs:
        counts["total"] += 1
        high, low = max(a, b) * 100, min(a, b)
        for tol in TOLERANCES:
            counts[str(tol)] += high <= low * (100 + tol)
    return dict(counts)


def summarize(cells):
    if not cells:
        return None
    pairs = sorted({tuple(c["towns"]) for c in cells})
    by_pair = []
    for pair in pairs:
        levels = [c for c in cells if tuple(c["towns"]) == pair]
        rates = {}
        for t in map(str, TOLERANCES):
            cross = mean(c["cross"][t] / c["cross"]["total"] for c in levels)
            within = mean(mean(w[t] / w["total"] for w in c["within"]) for c in levels)
            rates[t] = {"cross": cross, "within": within}
        by_pair.append({"towns": pair, "levels": len(levels), "rates": rates})
    overall = {t: {k: mean(p["rates"][t][k] for p in by_pair) for k in ("cross", "within")}
               for t in map(str, TOLERANCES)}
    sites = sorted({site for pair in pairs for site in pair})
    levels = sorted({c["nominal_g"] for c in cells})
    cross, within = overall["5"]["cross"], overall["5"]["within"]
    return {"rates": overall, "by_town_pair": by_pair, "sites": sites, "levels_g": levels,
            "decision_checks": {"four_fifths_match": cross >= .8, "local_gap_within_five_points":
                                within - cross <= .05, "enough_coverage": len(sites) >= 3 and len(levels) >= 3}}


def analyze(rows, anchor_text, intact):
    anchor = Decimal(anchor_text)
    groups, coverage, selected = select(rows, anchor, intact)
    cells = []
    for left, right in combinations(sorted(SOURCES), 2):
        for level in POWERS:
            a, b = groups[left, level], groups[right, level]
            if min(len(a), len(b)) >= 3:
                cells.append({"towns": [left, right], "nominal_g": float(anchor * Decimal(2) ** level),
                              "objects": [len(a), len(b)], "cross": count_pairs(product(a, b)),
                              "within": [count_pairs(combinations(x, 2)) for x in (a, b)]})
    return {"anchor_g": anchor_text, "explicit_good_condition_only": intact,
            "coverage_rows": coverage,
            "included_by_condition": {s: Counter(r.get("condition") or "unstated" for r in selected[s])
                                      for s in SOURCES},
            "objects_per_level": {s: [len(groups[s, k]) for k in POWERS] for s in SOURCES},
            "cells": cells, "summary": summarize(cells),
            "leave_one_town_out": {site: summarize([c for c in cells if site not in c["towns"]])
                                   for site in SOURCES}}


def compute(path):
    rows = read_xml(path)
    null = {}
    for t in TOLERANCES:
        h = math.log1p(t / 100) / math.log(2)
        null[str(t)] = 2 * h - h * h
    return {"source_sha256": PIN, "xml_rows": len(rows), "uniform_log_mass_reference": null,
            "analyses": [analyze(rows, a, clean) for a, clean in
                         [("13.7", False), ("13.7", True), ("13.0", False), ("14.4", False)]]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, default=XML)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = compute(args.xml)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
