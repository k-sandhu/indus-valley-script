"""Build the local input files and the masks.

Usage: python inputs.py build

A mask is a set of (record_id, position in reading order). The doubtful mask holds every sign
that both blind judges rejected or left open. Random masks hold the same number of signs drawn
from the same 957 seals. Everything written here holds recorded texts and stays in data/raw.
"""
import collections
import csv
import functools
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "data/raw/2026-12-22-masked-sequence-rerun"
CENSUS = ROOT / "data/raw/2026-12-22-seal-transcription-census/specialist-list"
CLEAN = ROOT / "data/normalized/lipi_clean_rtl_singleline.jsonl"
FACES = ROOT / "data/normalized/lipi_observed_faces.jsonl"
FISH = ROOT / "data/raw/2026-10-20-fish-context/confirmation-v1/confirmation-faces.jsonl"
SEED = 20261222
DOUBT = ("contradicted", "open")
MERGE = {"155": "154"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def merge_row(row):
    """Write signs 154 and 155 as one sign, in every field that holds the text."""
    row = dict(row)
    for k in ("signs_reading_rtl", "signs_visual_ltr"):
        row[k] = [MERGE.get(s, s) for s in row[k]]
    row["text_code_visual_ltr"] = row["text_code_visual_ltr"].replace("155", "154")
    return row


def sign_table(variant):
    """One row per recorded sign on the 957 seals: record, reading position, sign, doubtful or not."""
    with open(CENSUS / "signs.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    size = collections.Counter(r["record_id"] for r in rows)
    same = set()
    if variant == "merged":
        # A 154 that both judges called 155, or the reverse, agrees once the two are one sign.
        with open(CENSUS / "places.csv", encoding="utf-8-sig", newline="") as f:
            for p in csv.DictReader(f):
                if p["recorded"] in ("154", "155") and {p["judge_1"], p["judge_2"]} <= {"154", "155"}:
                    same.add((p["cisi"], p["positions_from_left"]))
    out = []
    for r in rows:
        doubtful = r["state"] in DOUBT and (r["cisi"], r["position_from_left"]) not in same
        sign = r["recorded_sign"].zfill(3)
        out.append({"rid": r["record_id"], "pos": size[r["record_id"]] - int(r["position_from_left"]),
                    "len": size[r["record_id"]], "sign": MERGE.get(sign, sign) if variant == "merged" else sign,
                    "doubtful": doubtful, "state": r["state"]})
    return out


def cells(table):
    """Frequency band (uses on these seals) and place in the text, for the matched random masks."""
    n = collections.Counter(r["sign"] for r in table)
    band = lambda s: "1-2" if n[s] <= 2 else "3-49" if n[s] < 50 else "50+"
    place = lambda r: "first" if r["pos"] == 0 else "last" if r["pos"] == r["len"] - 1 else "inner"
    return [(band(r["sign"]), place(r)) for r in table]


@functools.lru_cache(maxsize=None)
def _table(variant):
    t = sign_table(variant)
    return t, cells(t)


def as_mask(table, chosen):
    out = collections.defaultdict(set)
    for i in chosen:
        out[table[i]["rid"]].add(table[i]["pos"])
    return dict(out)


def mask(kind, k=0, variant="base"):
    """kind: none, doubtful, uniform (any sign equally likely), matched (same band and place)."""
    table, cell = _table(variant)
    doubt = [i for i, r in enumerate(table) if r["doubtful"]]
    if kind == "none":
        return {}
    if kind == "doubtful":
        return as_mask(table, doubt)
    rng = np.random.default_rng([SEED, {"uniform": 1, "matched": 2}[kind], k])
    if kind == "uniform":
        return as_mask(table, rng.choice(len(table), len(doubt), replace=False))
    need = collections.Counter(cell[i] for i in doubt)
    chosen = []
    for c in sorted(need):
        pool = [i for i, x in enumerate(cell) if x == c]
        chosen.extend(rng.choice(pool, need[c], replace=False))
    return as_mask(table, chosen)


def path(kind, population, variant):
    """kind clean or faces; population full or checked; variant base or merged."""
    if population == "full" and variant == "base":
        return {"clean": CLEAN, "faces": FACES}[kind]
    return LOCAL / f"{kind}-{population}-{variant}.jsonl"


def write_jsonl(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def build():
    LOCAL.mkdir(parents=True, exist_ok=True)
    checked = {r["rid"] for r in _table("base")[0]}
    report = {"inputs": {p.relative_to(ROOT).as_posix(): sha256(p) for p in
                         (CLEAN, FACES, FISH, CENSUS / "signs.csv", CENSUS / "places.csv")}, "written": {}}
    for kind, source in (("clean", CLEAN), ("faces", FACES)):
        rows = read_jsonl(source)
        for population in ("full", "checked"):
            for variant in ("base", "merged"):
                if (population, variant) == ("full", "base"):
                    continue
                part = [r for r in rows if population == "full" or r["record_id"] in checked]
                p = path(kind, population, variant)
                write_jsonl(p, [merge_row(r) if variant == "merged" else r for r in part])
                report["written"][p.relative_to(ROOT).as_posix()] = {"rows": len(part), "sha256": sha256(p)}
    for variant in ("base", "merged"):
        table, cell = _table(variant)
        d = [i for i, r in enumerate(table) if r["doubtful"]]
        report[f"mask_{variant}"] = {
            "signs": len(table), "seals": len({r["rid"] for r in table}), "doubtful": len(d),
            "states": dict(collections.Counter(table[i]["state"] for i in d)),
            "seals_with_a_doubtful_sign": len({table[i]["rid"] for i in d})}
    (HERE / "inputs.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    else:
        sys.exit(__doc__)
