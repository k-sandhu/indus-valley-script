"""Align blind readings with the recorded transcription and count disagreements.

Usage: python -P score.py KEY.json OUT.json READER=readings.jsonl [READER=readings.jsonl ...]

Both sequences run left to right on the impression. The alignment is global, with cost 0
for the same first number, 0.3 when the recorded number is among the reader's other
candidates, 0.5 for the same graphic base, 1 for a different sign and 0.8 for a sign
present on one side only. Each recorded sign gets one class:
exact, candidate, same-base, different, unread, missing (the reader has no sign there).
Signs only the reader has are counted as extra.
"""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASES = ROOT / "experiments/2026-10-12-structure-first/step1-signs/sign_components_v1.tsv"
BASE = {r["code"]: r["base"] for r in csv.DictReader(BASES.open(encoding="utf-8"), delimiter="\t")}
GAP = 0.8


def compare(rec, codes):
    if not codes or codes[0] == "?":
        return "unread", 0.6
    if codes[0] == rec:
        return "exact", 0.0
    if rec in codes[1:]:
        return "candidate", 0.3
    if BASE.get(rec) and BASE.get(rec) == BASE.get(codes[0]):
        return "same-base", 0.5
    return "different", 1.0


def align(rec, read):
    n, m = len(rec), len(read)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if i or j:
                D[i][j] = min(
                    D[i - 1][j - 1] + compare(rec[i - 1], read[j - 1]["codes"])[1] if i and j else 9e9,
                    D[i - 1][j] + GAP if i else 9e9, D[i][j - 1] + GAP if j else 9e9)
    out, i, j = [], n, m
    while i or j:
        if i and j and abs(D[i][j] - D[i - 1][j - 1] - compare(rec[i - 1], read[j - 1]["codes"])[1]) < 1e-9:
            i, j = i - 1, j - 1
            out.append((i, j, compare(rec[i], read[j]["codes"])[0]))
        elif i and abs(D[i][j] - D[i - 1][j] - GAP) < 1e-9:
            i -= 1
            out.append((i, None, "missing"))
        else:
            j -= 1
            out.append((None, j, "extra"))
    return out[::-1]


def main():
    key = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = {"key_sha256": hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(), "readers": {}}
    for arg in sys.argv[3:]:
        name, path = arg.split("=", 1)
        read = {}
        for p in path.split(","):
            for line in Path(p).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    if r["label"] in read:
                        raise ValueError("label read twice: " + r["label"])
                    read[r["label"]] = r
        rows, signs = [], Counter()
        for k in key:
            r = read.get(k["label"])
            if r is None:
                rows.append({"label": k["label"], "read": False})
                continue
            al = align(k["signs_visual_ltr"], r["signs"])
            signs.update(c for _, _, c in al)
            rows.append({"label": k["label"], "read": True, "same_count": len(r["signs"]) == len(k["signs_visual_ltr"]),
                         "all_exact": all(c == "exact" for _, _, c in al), "align": al})
        done = [x for x in rows if x["read"]]
        total = sum(len(k["signs_visual_ltr"]) for k in key if k["label"] in read)
        out["readers"][name] = {"seals": len(done), "recorded_signs": total, "classes": dict(signs),
                                "same_count": sum(x["same_count"] for x in done),
                                "all_exact": sum(x["all_exact"] for x in done), "rows": rows}
        print(name, {k: v for k, v in out["readers"][name].items() if k != "rows"})
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
