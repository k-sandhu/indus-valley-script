"""Selection shared by both halves. Keep detailed witnesses off Git."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
from bench.shots import load_half

HERE = Path(__file__).resolve().parent
RAW = Path("data/raw") / HERE.name


def save(path, data):
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True)
        f.write("\n")


def extract(rows):
    seen = set()
    selected = []
    counts = Counter()
    for r in sorted(rows, key=lambda r: r["record_id"]):
        if r["record_id"] in ("3898.1", "6000.1"):
            counts["ur"] += 1
            continue
        if not r["clean_rtl_singleline"] or r["length"] < 3:
            continue
        assert r["complete_observed"] and not r["has_unknown_sign"]
        t = tuple(r["signs_reading_rtl"])
        assert len(t) == r["length"]
        typ = r["object_type"]
        counts["eligible"] += 1
        if (typ,t) in seen:
            counts["copies_within_type"] += 1
            continue
        seen.add((typ,t))
        selected.append(dict(text=t, typ=typ, group=r["component"], id=r["record_id"], cisi=r["source_cisi"]))
    return selected, dict(counts)


def sample(half):
    rows, event = load_half(HERE / "round.json", half, "embedding" if half == "confirmation" else None,
                            ledger_path=HERE / "ledger.json", allow_spent=True)
    records, counts = extract(rows)
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / (half + ".json")
    save(path, records)
    return records, dict(counts=counts, event=event, local_sha256=sha256(path.read_bytes()).hexdigest())


def one_per_group(records, typ="SEAL:S"):
    table = {}
    for r in records:
        if r["typ"] == typ:
            table.setdefault(r["group"], r)
    return list(table.values())


if __name__ == "__main__":
    records, meta = sample("discovery")
    print(meta)
    save(HERE / "discovery-log.json", meta)
    print(Counter(r["typ"] for r in records), len(one_per_group(records)))
