"""Populations shared by the audit, power and test scripts of this package.

Tier labels are returned separately from context so the audit and power scripts can
work on find contexts without reading which tier belongs to which object.
"""
from pathlib import Path
import collections
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
PKG = Path(__file__).resolve().parents[1]
FACES = ROOT / "data/normalized/lipi_observed_faces.jsonl"
FACES_SHA = "1220f5591a42abe7c6696ac014aba90e7c49fdce6b0ccba0b85bb45f950c30db"
RESERVED = {"3898.1", "6000.1"}
TIER_SIGNS = {"032": 2, "033": 3, "034": 4}
LEDGER = ROOT / "experiments/2026-10-02-six-hour/harappa-object-frame/figure4-caption-ledger.json"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_families():
    if sha256(FACES) != FACES_SHA:
        raise SystemExit("input hash changed")
    fam = collections.defaultdict(list)
    with open(FACES, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r["record_id"] not in RESERVED:
                fam[r["object_family_id"]].append(r)
    return dict(fam)


def clean(r):
    return r["complete_observed"] and not r["has_unknown_sign"]


def text(r):
    return "-".join(r["signs_reading_rtl"])


def face_tier(r):
    s = r["signs_reading_rtl"]
    return TIER_SIGNS.get(s[0]) if len(s) == 2 and s[1] == "700" else None


# ---------------------------------------------------------------- W700 tablets

def period(time):
    if time.startswith("Period 3B/C"):
        return "3B/C"
    if time.startswith("Period 3B"):
        return "3B"
    if time.startswith("Period 3C"):
        return "3C"
    if time == "Period 3":
        return "3"
    if time in ("Period 4", "Period 5A"):
        return "4-5"
    return "-"


STRATUM = {"Stratum VII": 0, "Stratum VI": 1, "Stratum V": 2, "Stratum IV": 3,
           "Stratum III": 4, "Stratum II": 5, "Stratum I": 6}


def depth_ft(s):
    """Depth in feet; ranges, metres and blanks give None. The export's "15..25" is read as 15.25."""
    m = re.match(r"(\d+(?:\.\d+)?) ft$", s.strip().lstrip("-").replace("..", "."))
    return float(m.group(1)) if m else None


def tablets(fam):
    """Harappa tablets with a face reading exactly [two, three or four tall strokes] 700.

    Two catalogue families that share the whole text, registration, square, depth and
    size are treated as one object (possible double cataloguing).
    """
    out, seen = [], {}
    for f in sorted(fam, key=int):
        rs = fam[f]
        m = rs[0]["metadata"]
        if rs[0]["site"] != "Harappa" or not rs[0]["object_type"].startswith("TAB"):
            continue
        tiers = {face_tier(r) for r in rs} - {None}
        if not tiers:
            continue
        others = [r for r in rs if face_tier(r) is None]
        desc = tuple(sorted(text(r) for r in others)) if others and all(clean(r) for r in others) else None
        whole = (rs[0]["object_type"], tuple(sorted(text(r) for r in rs)))
        rec = {
            "family": f, "cisi": m["cisi"], "type": rs[0]["object_type"],
            "tier": tiers.pop() if len(tiers) == 1 else None,
            "descriptor": desc,
            "text_group": whole if desc is not None and all(clean(r) for r in rs) else ("solo", f),
            "period": period(m["time"]), "stratum": STRATUM.get(m["phase"].strip()),
            "area": m["area-section"], "square": m["room-grid"], "depth": depth_ft(m["depth"]),
            "registration": m["excavation-idno"], "cross_section": m["cross-section"], "shape": m["shape"],
        }
        dup = (whole, m["excavation-idno"], m["room-grid"], m["depth"], m["h"], m["v"])
        if m["excavation-idno"] not in ("-", "") and m["room-grid"] != "--" and dup in seen:
            seen[dup]["merged"] = seen[dup].get("merged", []) + [f]
            continue
        seen[dup] = rec
        out.append(rec)
    return out


# ---------------------------------------------------------------- seals

NOT_ANIMAL = {"None", "-", "?", "Unknown", "Othr", "Misc", "MISC"}
SCENES = {"Scene", "T-A-T", "T-M-T", "Mult", "Cros", "Anth", "Phyt", "Xcrs", "Xhch", "Loop", "Pipal",
          "Maze", "Tri4", "S590", "X", "Crs", "T", "Swas", "Hgls", "Box", "Strokes", "Beye"}
AMBIGUOUS = {"Bull:i", "Bull:i:J", "Bull:i:S"}  # possibly miscoded Bull1 records


def animal(symbol):
    if symbol.lower().startswith("bull1"):
        return "unicorn"
    if symbol in NOT_ANIMAL or symbol in SCENES or symbol in AMBIGUOUS:
        return None
    return symbol.split(":")[0]


def seals(fam, types=("SEAL:S",)):
    """One record per seal family of the given types."""
    out = []
    for f in sorted(fam, key=int):
        rs = [r for r in fam[f] if (r["object_type"] in types if types else r["object_type"].startswith("SEAL"))]
        if not rs:
            continue
        main = max(rs, key=lambda r: (r["length"], r["record_id"]))
        m = main["metadata"]
        out.append({"family": f, "cisi": m["cisi"], "type": main["object_type"], "site": main["site"],
                    "symbol": main["symbol"], "animal": animal(main["symbol"]), "length": main["length"],
                    "text": text(main) if clean(main) else None, "single_line": main["single_line"], "meta": m})
    return out
