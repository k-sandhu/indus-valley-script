"""Select and verify mutually exclusive identity readings on CISI 2 pp. 437–439 right."""

import argparse
from collections import Counter
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "data/raw"
BLOCKS = ("cisi2-p437R", "cisi2-p438R", "cisi2-p439R")
PRIOR = RAW / "2026-10-13-cisi-basic-data-full/assembled"
INPUTS = {block: PRIOR / "adjudication" / f"{block}.adjudication.json" for block in BLOCKS}
ROWS = PRIOR / "cisi2-basic-data.jsonl"
LOCAL = RAW / HERE.name


def readings(value):
    if value is None or "?" in value:
        return set()
    parts = re.split(r"(\[[^\[\]]*\])", value)
    alternatives = [
        part[1:-1].split("/") if part.startswith("[") else [part]
        for part in parts
    ]
    return {re.sub(r"[^A-Z0-9]", "", "".join(parts).upper())
            for parts in product(*alternatives)}


def select():
    return [dict(cell, block=block)
            for block, path in INPUTS.items()
            for cell in json.loads(path.read_text(encoding="utf-8-sig"))
            if cell.get("auto")
            and cell["column"] in {"col2", "col3", "col4"}
            and (first := readings(cell["pass1"]))
            and (second := readings(cell["pass2"]))
            and first.isdisjoint(second)]


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()



CISI2 = RAW / "2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/cisi2-archive.pdf"
MACKAY = RAW / "2026-10-13-mackay-marshall-tables/mackay1938/mackay1938_vol1_dli70071.pdf"
MARSHALL = RAW / "2026-10-06-evidence-census/collections-and-datasets/focused-pass-2026-10-07/marshall-alt-pdf.body"
FLAGS = ROOT / "experiments/2026-10-13-cisi-basic-data-full/object-flags.csv"
OLDER = ROOT / "experiments/2026-10-13-mackay-marshall-tables/run-2026-10-13/row-dispositions.csv"
PAGE_COLUMNS = {"col2": "fc", "col3": "excavation", "col4": "museum"}
COVERAGE_FIELDS = {"fc": "fc_number", "excavation": "excavation", "museum": "museum_number"}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_new(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def summarize(queue):
    decisions_file = LOCAL / "page-readings-v1.csv"
    witness_file = LOCAL / "printed-witness-v1.csv"
    crops_file = LOCAL / "crop-locators-v1.txt"
    decisions = read_csv(decisions_file)
    witness_rows = read_csv(witness_file)
    flags = {r["cisi"]: r for r in read_csv(FLAGS) if r["volume"] == "cisi2"}
    older = {(r["source"], r["catalogue_no"]): r for r in read_csv(OLDER)}

    def key(row):
        return row["cisi"], row["column"]

    selected = {key(r): r for r in queue}
    observed = {key(r): r for r in decisions}
    if len(selected) != len(queue) or len(observed) != len(decisions) or set(selected) != set(observed):
        raise ValueError("Each selected cell needs one decision")
    locators = {}
    for line in crops_file.read_text(encoding="utf-8").splitlines():
        page, *coords = line.split()
        for coord in coords:
            number, y = coord.split(":")
            locators[f"M-{number}"] = (int(page), round(int(y) / 0.7))
    objects = {r["cisi"] for r in queue}
    if set(locators) != objects or any(not r["note"] for r in decisions):
        raise ValueError("Each decision needs a locator and a visual note")

    counts = {name: Counter() for name in PAGE_COLUMNS.values()}
    with_reading = set()
    lipi_with_reading = set()
    gains = set()
    local_assertions = []
    for record in queue:
        cisi, column = key(record)
        decision = observed[cisi, column]
        value = decision["reading"]
        field = PAGE_COLUMNS[column]
        page, y = locators[cisi]
        if page - 35 != int(record["block"][7:10]):
            raise ValueError("Crop locator is on the wrong page")
        counts[field]["selected"] += 1
        if value:
            if not (choices := readings(value)) or len(choices) != 1:
                raise ValueError("Committed values must be unbracketed")
            with_reading.add(cisi)
            if flags[cisi]["join"] == "one-family":
                lipi_with_reading.add(cisi)
                counts[field]["definite_for_lipi_family"] += 1
                before = f"before_unbracketed_{COVERAGE_FIELDS[field]}"
                if flags[cisi][before] == "0":
                    gains.add(cisi)
                    counts[field]["first_definite_for_lipi_family"] += 1
            counts[field]["first_reader" if choices <= readings(record["pass1"])
                          else "second_reader" if choices <= readings(record["pass2"])
                          else "neither_reader"] += 1
        else:
            counts[field]["unresolved"] += 1
        local_assertions.append({
            **record, "reading": value or None, "note": decision["note"],
            "relation": "printed-assertion" if value else "unresolved-print",
            "pdf_page": page, "printed_page": page - 35, "crop_y": y,
        })

    witness_counts = Counter()
    for row in witness_rows:
        cisi, state = row["cisi"], row["status"]
        if cisi not in objects or not row["notes"] or not row["printed_page"].isdigit():
            raise ValueError("Malformed excavation-witness decision")
        previous = older[row["witness"], row["number"]]
        witness_counts[state] += 1
        if state == "same-object":
            offset = {"mackay1938": 2_000, "marshall1931": 1_000}[row["witness"]]
            if int(row["fc"]) != offset + int(row["number"]):
                raise ValueError("Reported FC and catalogue number disagree")
            registration = row["cisi_registration"]
            if row["witness"] == "marshall1931" and registration.startswith("DK-C "):
                registration = registration.removeprefix("DK-")
            if readings(registration) != readings(row["field"]):
                raise ValueError("Reported registration and excavation field disagree")
        if state in {"same-object", "possible-match"}:
            if previous["disposition"] == "unmatched" and flags[cisi]["join"] == "no-lipi-family":
                witness_counts[f"{state}_outside_lipi"] += 1
    if len({r["cisi"] for r in witness_rows}) != len(witness_rows):
        raise ValueError("Excavation witness output must contain one row per audited entry")

    sources = [*INPUTS.values(), CISI2, MACKAY, MARSHALL, FLAGS, OLDER, ROWS,
               PRIOR / "cisi1-basic-data.jsonl"]
    aggregate = {
        "blocks": BLOCKS,
        "catalogue_rows_reviewed": len(objects),
        "cells_reviewed": len(queue),
        "objects_with_definite_page_reading": len(with_reading),
        "lipi_families_with_definite_page_reading": len(lipi_with_reading),
        "lipi_families_with_first_definite_field": len(gains),
        "by_field": {name: dict(sorted(count.items())) for name, count in counts.items()},
        "excavation_witness_counts": dict(sorted(witness_counts.items())),
        "museum_accessions_with_distinct_witness": 0,
        "source_hashes": {p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
        "local_evidence_hashes": {
            p.name: digest(p) for p in (decisions_file, witness_file, crops_file)
        },
    }
    return aggregate, {"cisi_cells": local_assertions, "excavation_witnesses": witness_rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["select", "verify", "freeze"])
    args = parser.parse_args()
    queue = select()
    if args.action == "select":
        LOCAL.mkdir(exist_ok=True)
        write_new(LOCAL / "queue-v1.json", queue)
        return
    for name in ("PROTOCOL", "AMENDMENT-1"):
        if digest(HERE / f"{name}.md") != (HERE / f"{name}.sha256").read_text().split()[0]:
            raise ValueError(f"Changed protocol file {name}")
    if queue != json.loads((LOCAL / "queue-v1.json").read_text(encoding="utf-8")):
        raise ValueError("Frozen selection differs from replay")
    aggregate, detail = summarize(queue)
    summary = HERE / "summary-v1.json"
    local = LOCAL / "assertions-v1.json"
    if args.action == "freeze":
        if summary.exists() or local.exists():
            raise ValueError("Use a new version for revised evidence")
        write_new(summary, aggregate)
        write_new(local, detail)
    else:
        for path, value in ((summary, aggregate), (local, detail)):
            # JSON round-trip normalizes tuples to lists.
            if json.loads(path.read_text(encoding="utf-8")) != json.loads(json.dumps(value)):
                raise ValueError(f"Replay differs from {path.name}")
        print(f"Verified {len(queue)} decisions, {len(detail['excavation_witnesses'])} witness decisions and source hashes.")


if __name__ == "__main__":
    main()

