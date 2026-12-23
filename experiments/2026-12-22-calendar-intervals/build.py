"""Count, validate and summarise the label-to-calendar table in labels.csv.

    python experiments/2026-12-22-calendar-intervals/build.py          write counts and coverage.json
    python experiments/2026-12-22-calendar-intervals/build.py --check  compare with the files, change nothing

The intervals, citations and notes in labels.csv are written by hand. This script fills the
object and face counts, checks the table and writes coverage.json. It reads metadata fields
only; the sign fields of the export are never touched.
"""
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "data" / "normalized" / "lipi_observed_faces.jsonl"
LABELS = HERE / "labels.csv"
COVERAGE = HERE / "coverage.json"
KEY = ("site", "time_raw", "period_raw", "phase_raw")
COLUMNS = KEY + (
    "objects", "faces", "area_scope", "label_kind", "start_bce", "end_bce", "resolution", "basis",
    "confidence", "analogy", "citation", "alt_start_bce", "alt_end_bce", "alt_source", "note")
BASES = {"radiocarbon-modelled", "radiocarbon-uncalibrated-legacy", "comparative-ceramic",
         "excavator-estimate", "database-normalisation-only"}
RESOLUTIONS = ("label", "envelope", "database-only", "none")
THRESHOLD = 5

# Calendar meaning of the database's period codes, from Kenoyer and Meadow 2010 p. xlv Table 1.
# The codes with a numbered sub-phase (3B-1, 3C-2 ...) take the parent's range: no dates are
# published for them. Period 5 ends after 1300 BC.
CODES = {"1": (3700, 2800), "2": (2800, 2600), "3": (2600, 1900), "3A": (2600, 2450),
         "3B": (2450, 2200), "3C": (2200, 1900), "3B/C": (2450, 1900), "4": (1900, 1800),
         "5": (1800, 1300)}

# Lower limit, in feet relative to datum, of each phase in Mackay 1938 vol. I pp. xiv-xv.
MACKAY = (("Late IA", -3.2), ("Late IB", -5.0), ("Late II", -7.0), ("Late III", -9.9),
          ("Intermediate I", -13.0), ("Intermediate II", -15.9), ("Intermediate III", -20.4),
          ("Early I", float("-inf")))


def clean(value):
    return (value or "").strip() or "-"


def load_objects():
    """One record per object: the metadata of its first face, its label key and its face count."""
    objects = {}
    with SOURCE.open(encoding="utf8") as handle:
        for line in handle:
            row = json.loads(line)
            meta = row["metadata"]
            key = tuple(clean(meta[f]) for f in ("site", "time", "period", "phase"))
            entry = objects.setdefault(row["object_family_id"], {"meta": meta, "key": key, "faces": 0})
            if entry["key"] != key:
                sys.exit(f"object {row['object_family_id']} has two labels")
            entry["faces"] += 1
    return objects


def code_range(code):
    match = re.fullmatch(r"Period (3B/C|\d[A-C]?)(?:-\d)?", code)
    if not match:
        return None
    return CODES.get(match[1]) or CODES[match[1][0]]


def feet(text):
    match = re.match(r"(-?\d+(?:\.\d+)?) ft", text.strip())
    return float(match[1]) if match else None


def compare(code, interval):
    """Relation of the database code's range to a site interval, both as (start, end) BCE."""
    overlap = min(code[0], interval[0]) - max(code[1], interval[1])
    if overlap <= 0:
        return "disjoint"
    if code == interval:
        return "same"
    if overlap == code[0] - code[1]:
        return "code inside interval"
    if overlap == interval[0] - interval[1]:
        return "interval inside code"
    return "partial overlap"


def pair(row, prefix=""):
    start, end = row[prefix + "start_bce"], row[prefix + "end_bce"]
    return (int(start), int(end)) if start and end else None


def validate(rows, counts):
    errors = []
    seen = set()
    for number, row in enumerate(rows, 2):
        key = tuple(row[c] for c in KEY)
        where = f"line {number} {key}"
        if key in seen:
            errors.append(f"{where}: duplicate label")
        seen.add(key)
        if key not in counts:
            errors.append(f"{where}: not in the export")
        if row["resolution"] not in RESOLUTIONS:
            errors.append(f"{where}: resolution {row['resolution']}")
        if row["analogy"] not in ("yes", "no"):
            errors.append(f"{where}: analogy {row['analogy']}")
        if not row["note"]:
            errors.append(f"{where}: no note")
        try:
            main, alt = pair(row), pair(row, "alt_")
        except ValueError:
            errors.append(f"{where}: interval is not a pair of integers")
            continue
        for value in (main, alt):
            if value and not 4000 >= value[0] > value[1] >= 500:
                errors.append(f"{where}: interval {value}")
        if bool(row["alt_start_bce"]) != bool(row["alt_end_bce"]) or bool(alt) != bool(row["alt_source"]):
            errors.append(f"{where}: incomplete alternative")
        if row["resolution"] == "none":
            if main or row["basis"] != "none" or row["confidence"] != "none":
                errors.append(f"{where}: unmapped label carries an interval, basis or confidence")
            continue
        if not main:
            errors.append(f"{where}: no interval")
            continue
        if row["basis"] not in BASES or row["confidence"] not in ("high", "medium", "low"):
            errors.append(f"{where}: basis {row['basis']} or confidence {row['confidence']}")
        if not re.search(r"\bpp?\. ?[\dxl]", row["citation"]):
            errors.append(f"{where}: citation has no page")
        database_only = row["basis"] == "database-normalisation-only"
        if database_only != (row["resolution"] == "database-only"):
            errors.append(f"{where}: database basis and resolution disagree")
        if database_only and code_range(key[1]) != main:
            errors.append(f"{where}: interval differs from the database code's range")
    errors += [f"label missing from labels.csv: {key}" for key in counts if key not in seen]
    return errors


def tally(objects, table, group):
    result = {}
    for entry in objects:
        name = group(entry)
        line = result.setdefault(name, {"objects": 0, "before": 0, "any_label": 0}
                                 | {r: 0 for r in RESOLUTIONS[:3]})
        line["objects"] += 1
        row = table.get(entry["key"])
        line["any_label"] += row is not None
        if row and row["resolution"] != "none":
            line[row["resolution"]] += 1
    for line in result.values():
        line["with_interval"] = sum(line[r] for r in RESOLUTIONS[:3])
        line["percent"] = round(100 * line["with_interval"] / line["objects"], 1)
    return dict(sorted(result.items(), key=lambda item: (-item[1]["objects"], item[0])))


def checks(objects):
    """Tests of what the export's label fields are, reported in REPORT.md."""
    codes = defaultdict(set)
    depth = Counter()
    line12 = defaultdict(lambda: [0, 0])
    for entry in objects:
        meta, (site, code, period, phase) = entry["meta"], entry["key"]
        area = clean(meta["area-section"])
        codes[site, area, period, phase].add(code)
        level = feet(meta["depth"])
        if site == "Mohenjo-daro" and area.startswith("DKG") and period != "-":
            if level is None:
                depth["no depth in feet"] += 1
            else:
                upper = float("inf")
                bands = set()
                for name, lower in MACKAY:
                    if lower <= level <= upper:
                        bands |= {name, "Late I"} if name.startswith("Late I") and name[-1] in "AB" else {name}
                    upper = lower
                depth["agree" if f"{period} {phase}" in bands else "differ"] += 1
        if site == "Harappa" and area.startswith("F") and phase.startswith("Stratum") and level is not None:
            line12[phase][abs(level) > 12] += 1
    several = [k for k, v in codes.items() if len(v) > 1]
    return {
        "database_code_by_site_area_period_phase": {
            "keys": len(codes), "keys_with_two_codes": len(several),
            "keys_with_two_codes_other_than_blank": sum(len(codes[k] - {"-"}) > 1 for k in several)},
        "mohenjo_daro_dkg_label_against_mackay_levels": dict(sorted(depth.items())),
        "harappa_mound_f_depth_against_12_ft": {
            k: {"at_or_above": v[0], "below": v[1]} for k, v in sorted(line12.items())},
    }


def build(objects, rows):
    table = {tuple(r[c] for c in KEY): r for r in rows}
    entries = list(objects.values())
    mapped = [(e, table[e["key"]]) for e in entries if table.get(e["key"], {}).get("resolution", "none") != "none"]
    main_comparison, alt_comparison, conflicts = Counter(), Counter(), Counter()
    for entry, row in mapped:
        code = code_range(entry["key"][1])
        if not code or row["resolution"] == "database-only":
            continue
        site = entry["key"][0]
        relation = compare(code, pair(row))
        main_comparison[site, relation] += 1
        if relation == "disjoint":
            conflicts[entry["key"]] += 1
        if pair(row, "alt_"):
            alt_comparison[site, compare(code, pair(row, "alt_"))] += 1

    def nested(counter):
        result = defaultdict(dict)
        for (site, relation), n in sorted(counter.items()):
            result[site][relation] = n
        return dict(result)

    large = [r for r in rows if int(r["objects"]) >= THRESHOLD]
    width = Counter()
    for _, row in mapped:
        if row["resolution"] != "database-only":
            years = pair(row)[0] - pair(row)[1]
            width["200 years or less" if years <= 200 else "201-400 years" if years <= 400 else "more than 400 years"] += 1
    total = tally(entries, table, lambda e: "all")["all"]
    return {
        "input": {"path": "data/normalized/lipi_observed_faces.jsonl",
                  "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                  "objects": len(entries), "faces": sum(e["faces"] for e in entries)},
        "definitions": {
            "before": "objects with a calendar interval in the export",
            "any_label": "objects with a value in time, period or phase",
            "label": "a source dates this label, or the period it names or was correlated with",
            "envelope": "a source dates only the larger unit that contains the label",
            "database-only": "the only support is the source database's period code"},
        "total": total,
        "objects_whose_label_is_itself_a_rough_date": sum(
            bool(re.search(r"\dBC|millen|mill\.", " ".join(e["key"][2:]), re.I)) for e in entries),
        "labels": {"distinct": len(rows), "with_interval": sum(r["resolution"] != "none" for r in rows),
                   "at_least_5_objects": len(large),
                   "at_least_5_objects_with_interval": sum(r["resolution"] != "none" for r in large),
                   "objects_under_labels_without_interval": sum(int(r["objects"]) for r in rows if r["resolution"] == "none")},
        "by_site": tally(entries, table, lambda e: e["key"][0]),
        "by_object_type": tally(entries, table, lambda e: clean(e["meta"]["type"]).split(":")[0]),
        "by_basis": dict(sorted(Counter(r["basis"] for _, r in mapped).items())),
        "by_confidence": dict(sorted(Counter(r["confidence"] for _, r in mapped).items())),
        "by_resolution_and_confidence": {
            f"{a}, {b}": n for (a, b), n in sorted(Counter((r["resolution"], r["confidence"]) for _, r in mapped).items())},
        "mapped_by_analogy": sum(r["analogy"] == "yes" for _, r in mapped),
        "interval_width": dict(sorted(width.items())),
        "database_code_against_interval": nested(main_comparison),
        "database_code_against_alternative": nested(alt_comparison),
        "disjoint_labels": [{"label": list(k), "objects": n} for k, n in sorted(conflicts.items(), key=lambda x: (-x[1], x[0]))],
        "checks": checks(entries),
    }


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    objects = load_objects()
    counts, faces = Counter(), Counter()
    for entry in objects.values():
        if entry["key"][1:] != ("-", "-", "-"):
            counts[entry["key"]] += 1
            faces[entry["key"]] += entry["faces"]
    text = LABELS.read_text(encoding="utf8")
    reader = csv.DictReader(io.StringIO(text))
    if tuple(reader.fieldnames) != COLUMNS:
        sys.exit("labels.csv: unexpected columns")
    rows = list(reader)
    errors = validate(rows, counts)
    if errors:
        sys.exit("\n".join(errors))
    for row in rows:
        key = tuple(row[c] for c in KEY)
        row["objects"], row["faces"] = str(counts[key]), str(faces[key])
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    coverage = json.dumps(build(objects, rows), indent=2, ensure_ascii=False) + "\n"
    if check:
        stale = [p.name for p, new in ((LABELS, buffer.getvalue()), (COVERAGE, coverage))
                 if not p.exists() or p.read_text(encoding="utf8") != new]
        if stale:
            sys.exit("out of date: " + ", ".join(stale))
        print(f"ok: {len(rows)} labels, {len(objects)} objects")
        return
    LABELS.write_text(buffer.getvalue(), encoding="utf8", newline="\n")
    COVERAGE.write_text(coverage, encoding="utf8", newline="\n")
    print(f"wrote {len(rows)} labels and coverage for {len(objects)} objects")


if __name__ == "__main__":
    main()
