"""Exploration of the Oman leg, using only previously examined Lipi faces.
Local inputs and source references are in ../oman.md.  Run from the repo root.
"""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from itertools import pairwise, product
from math import pi
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RAW = ROOT / "data/raw/2026-12-13-six-oman"
sys.path.insert(0, str(HERE.parents[1] / "two-sides"))
from study import load, sign, families, label, SOURCE

RJ = "Ra's al-Junayz"
FOCAL = "3864.1 3865.1 3866.1 935.1 4173.1 4174.1 5551.1".split()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = {}
    for path in sorted(RAW.glob("*.acq.json")):
        info = json.loads(path.read_text(encoding="utf8"))
        name = path.name.removesuffix(".acq.json")
        assert sha(RAW / name) == info["sha256"]
        files[name] = {"sha256": info["sha256"], "url": info["requested"]}
    return {
        "raw_dir": str(RAW.relative_to(ROOT).as_posix()),
        "raw_dir_physical": "D:/projects/indus_valley_script/data/raw/2026-12-13-six-oman",
        "local_inputs": files,
        "lipi": {"file": SOURCE.relative_to(ROOT).as_posix(), "sha256": sha(SOURCE)},
        "additional_figure_check": {
            str(p.relative_to(ROOT).as_posix()): sha(p)
            for p in [
                ROOT / "data/raw/2026-10-06-evidence-census/sites-deep/d-finds-abroad/salut2016.pdf",
                ROOT / "data/lipi/src/assets/fonts/indus-font.woff2",
            ]
        },
    }


def inventory():
    raw = (RAW / "s4.csv").read_bytes()
    try:
        text = raw.decode("utf8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = list(csv.DictReader(io.StringIO(text)))
    specimens = [r for r in rows if r["Vessel_origin"].strip() == "Indus"]
    assert len({r["Sample_ID"] for r in specimens}) == len(specimens)
    counts, clusters = defaultdict(Counter), defaultdict(list)
    analytes, repeated, unknown = defaultdict(list), set(), 0
    for r in specimens:
        site, part, jar, sample, context = (
            r[k].strip() for k in ("Site_name", "Rim_base_body", "Individual_BSJ", "Sample_ID", "Context_or_ID")
        )
        counts[site][part] += 1
        if site == "Salut ST1" and jar.startswith("BSJ "):
            repeated.add(jar)
            clusters[jar].append(sample)
        else:
            unknown += 1
        category = r["Cumulative interpretation"].lower().strip()
        analytes["all"].append(sample)
        group = "degraded animal fats" if "degraded animal fats" in category else category
        assert group in ("degraded animal fats", "plant oil", "not interpretable")
        analytes[group].append(sample)
        if "plant product?" in category:
            analytes["possible plant, overlapping"].append(sample)
        if "dairy" in category:
            analytes["dairy, overlapping"].append(sample)
        if site == "Kalba 4":
            assert (part != "Rim" and context.replace("/", ".") != "53.161")
    assert len(rows) == 179 and len(specimens) == 32
    terms = "bison|stamp|impress|seal|combat|black residue|bitumen"
    return {
        "S4_rows": len(rows),
        "Indus_origin_rows": len(specimens),
        "counts_by_part": counts,
        "sample_ids_by_interpretation": analytes,
        "all_sites_origin_counts": Counter(r["Vessel_origin"] for r in rows),
        "sites_S4": Counter(r["Site_name"] for r in rows),
        "all_S4_samples_matching_" + terms: [
            r["Sample_ID"] for r in rows if re.search(terms, " ".join(r.values()), re.I)
        ],
        "SLT74_values": {
            k: next(r[k] for r in rows if r["Sample_ID"] == "SLT74")
            for k in ("Context_or_ID", "Lipid_concentration", "d13C16", "d13C18", "bigdelta", "Interpretation")
        },
        "Salut_assigned_groups": clusters,
        "unassigned_rows_all_sites": unknown,
        "max_distinct_if_assignments_hold": len(repeated) + unknown,
    }


def concordance():
    rows = load()
    family = families(rows)
    db = {r["record_id"]: r for r in rows}
    lookup = defaultdict(list)
    for r in rows:
        for p in sorted(set(pairwise(sign(r)))):
            lookup[p].append(r)
    def context(r):
        return {
            "id": r["record_id"], "name": label(r), "site": r["site"],
            "class": r["metadata"]["type"], "normalized": " ".join(sign(r)),
            "complete_observed": r["complete_observed"],
            "other_faces": [" ".join(sign(q)) for q in family[r["object_family_id"]] if q != r],
        }
    focus = [db[k] for k in FOCAL]
    pairs = {p for r in focus for p in pairwise(sign(r)) if "000" not in p}
    pairs.update([("740", "892"), ("405", "004")])
    other = {p: [r for r in v if r["site"] != RJ] for p, v in lookup.items() if "000" not in p}
    def at_seven(end740):
        test = [v for p, v in other.items() if len(v) == 7 and (p[1] == "740" or not end740)]
        return {"pairs": len(test), "Harappa_only": sum(all(r["site"] == "Harappa" for r in v) for v in test),
                "one_site": sum(len({r["site"] for r in v}) == 1 for v in test)}
    full = sign(db["3866.1"])
    twins = [r for r in rows if "091" in sign(r)]
    strings = {sign(r) for r in twins}
    return {
        "faces": len(rows),
        "focal_records": [context(r) for r in focus],
        "sites_by_ordered_pair": {" ".join(p): Counter(r["site"] for r in lookup[p]) for p in sorted(pairs)},
        "matches": {" ".join(p): [context(r) for r in lookup[p]] for p in sorted(pairs)
                    if len(lookup[p]) <= 10},
        "including_517": [context(r) for r in rows if "517" in sign(r)],
        "calibration_objects": [context(r) for r in rows if r["source_cisi"] in
            ("H-1997", "M-1367", "L-100") or r["record_id"] == "160.1"],
        "including_091": {
            "faces": len(twins),
            "distinct_strings": len(strings),
            "strings_starting_091": sum(t[0] == "091" for t in strings),
            "examples": [context(r) for r in twins if r["source_cisi"] in
                         ("M-1370", "H-1861", "H-1862", "H-1863") or r["site"] in
                         ("Karzakan", "Kalba", "Saar", "Luristan")],
        },
        "faces_containing_517_892_740": [r["record_id"] for r in rows if
            any(sign(r)[i:i + 3] == full for i in range(len(sign(r)) - 2))],
        "separate_sign_counts": {s: sum(s in sign(r) for r in rows) for s in full},
        "pairs_on_seven_faces_outside_RJ": {"all": at_seven(False), "ending_740": at_seven(True)},
    }


def tablet_control():
    """Post hoc comparison of distinct tablet strings, preserving side order."""
    rows = load()
    family = families(rows)
    result = {}
    for ends in ("740", "740 400", "892 740"):
        candidates = [
            r for r in rows if r["site"] == "Harappa"
            and r["metadata"]["type"].startswith("TAB:")
            and len(family[r["object_family_id"]]) > 1
            and ends in " ".join(sign(r))
        ]
        for allow_reverse in (True, False):
            counts = defaultdict(set)
            for r in candidates:
                known = counts[sign(r)]
                for q in family[r["object_family_id"]]:
                    t = sign(q)
                    if q == r or len(t) != 2:
                        continue
                    if t[1] == "700" or (allow_reverse and t[0] == "700"):
                        known.update(n for n in t if n.startswith("03") and n[-1] != "0")
            key = ends + (" either order" if allow_reverse else " strokes first")
            result[key] = {
                "candidate_faces": len(candidates),
                "unique_candidate_strings": len(counts),
                "strings_with_any_counts": sum(bool(v) for v in counts.values()),
                "strings_with_multiple_counts": sum(len(v) > 1 for v in counts.values()),
                "focal_counts": sorted(counts.get(("617","892","740","400"), set())),
            }
    return result


def geometry():
    # 710 px wide scan of fig. 4 p. 457. Left (sectioned) half of drawing.
    # Pixels from upper left. First / last black pixel under grey level 128
    # along each row, x in [113,279]. Omit dashed interval y340..360.
    # Sample saved here so reproduction needs only the standard library.
    yy = [y for y in range(180, 571, 10) if not 340 <= y <= 360]
    inner = [225,212,195,183,167,156,148,141,137,134,133,133,134,136,139,143,158,162,167,
             174,179,185,189,197,203,210,217,223,230,235,243,248,252,256,260,263,265]
    outer = [214,197,182,168,156,148,140,135,130,127,126,126,127,129,131,134,150,154,158,
             164,168,174,179,186,193,200,205,212,218,225,232,238,244,250,254,257,260]
    assert len(yy) == len(inner) == len(outer)
    if "--pixels" in sys.argv:
        from PIL import Image
        page = Image.open(RAW / "rj-457.jpg").convert("L")
        assert page.width == 710
        for y, lo, hi in zip(yy, outer, inner):
            xx = [x for x in range(113, 280) if page.getpixel((x,y)) < 128]
            assert (min(xx),max(xx)) == (lo,hi)
    def volume(axis=296, bar=145, offset=0, omit_gap=False):
        # Linear interpolation between rows, revolved as circular frusta.
        points = [(y,axis - x + offset) for y,x in zip(yy,inner)]
        v = 0
        for (a,r), (b,s) in pairwise(points):
            if omit_gap and b-a > 10:
                continue
            v += (b-a) * pi * (r*r + r*s + s*s) / 3
        return round(v * (20 / bar)**3 / 1000, 2)
    stress = [volume(*args) for args in product((295,297), (143,147), (-2,2))]
    return {
        "main_bar_20_cm_px": 145, "axis_x_px": 296, "vertical_px": [180,570],
        "max_outer_diameter_cm": round(2*(296-min(outer))*20/145,1),
        "profile_height_cm": round((570-180)*20/145,1),
        "interior_litres_drawn_body_with_interpolation": volume(),
        "interior_litres_omitting_330_to_370": volume(omit_gap=True),
        "interpolated_litres_under_pixel_perturbation": [min(stress),max(stress)],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--pixels", action="store_true", help="Verify scan coordinates with Pillow")
    parser.add_argument("--tablet-control", action="store_true", help="Run supplemental tablet control only")
    args = parser.parse_args()
    result = tablet_control() if args.tablet_control else dict(
        sources=sources(), residues=inventory(), script=concordance(), DA10115=geometry()
    )
    content = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    out = HERE / ("tablet-control.json" if args.tablet_control else "results.json")
    if args.check:
        assert out.read_text(encoding="utf8") == content
    else:
        with out.open("x", encoding="utf8", newline="\n") as f:
            f.write(content)
    print("Checked" if args.check else "Wrote", out.name)
