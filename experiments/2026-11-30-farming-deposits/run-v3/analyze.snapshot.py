from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

import docx
import pymupdf

SITES = {
    "Dabli vas Chugta": (606, 614),
    "Burj": (614, 618),
    "Masudpur VII": (618, 626),
    "Masudpur I": (626, 634),
    "Bahola": (634, 642),
}
GROUPS = ("winter cereal", "summer cereal", "winter pulse", "summer pulse")
BAHOLA_TYPES = dict(zip(
    "109 110 111 112 113 115 116 117 120 121 122 123 125 126 127 128 129 131 131g 132 133 134 135 136 137 138 139 140 141 143".split(),
    ("surface", "fill", "fill", "structural", "pit", "surface", "fill", "structural",
     "fill", "fill", "fill", "structural", "fill", "fill", "pit", "pit", "fill",
     "fill", "ashy fill", "ashy fill", "fill", "structural", "pit", "pit", "fill",
     "fill", "pit", "fill", "fill", "pit"), strict=True
))
MVII_TYPES = dict(zip(
    ("406", "407", "410", "409", "414", "415", "418", "419", "422", "422 burn",
     "423", "425", "428", "429", "426", "430", "508", "515", "517", "513", "514",
     "522", "525", "526", "527"),
    ("fill", "fill", "fill", "collapse", "pit", "ashy fill", "collapse", "fill",
     "fill", "ashy fill", "pit", "fill", "pit", "pit", "fill", "fill", "collapse",
     "fill", "fill", "fill", "collapse", "ashy fill", "fill", "fill", "fill"), strict=True
))


def extract_page(page):
    words = page.get_text("words")
    rows = []
    for word in sorted(words, key=lambda w: (w[1], w[0])):
        if not rows or word[1] - rows[-1][0][1] > 4:
            rows.append([])
        rows[-1].append(word)
    for row in rows:
        row.sort()
    start = next(i for i, r in enumerate(rows) if r[0][4] == "Context")
    headers, litres = rows[start:start + 2]
    assert litres[0][4] == "Litres"
    x_positions = [w[0] for w in litres[1:]]
    first_x = x_positions[0]
    contexts = [[] for _ in x_positions]
    for w in headers[1:]:
        contexts[max(i for i, x in enumerate(x_positions) if x <= w[0] + 1)].append(w[4])
    names = [" ".join(parts) for parts in contexts]
    assert len(set(names)) == len(names)
    samples = {name: {"litres": int(volume[4]), "counts": []}
               for name, volume in zip(names, litres[1:], strict=True)}
    for row in rows[start + 2:]:
        if row[0][1] > 520:
            continue
        label = " ".join(w[4] for w in row if w[0] < first_x - 1)
        assert label, (page.number + 1, row)
        for w in row:
            if w[0] < first_x - 1:
                continue
            col = min(range(len(x_positions)), key=lambda i: abs(w[0] - x_positions[i]))
            assert abs(w[0] - x_positions[col]) < 1, (page.number + 1, w, label)
            sample = samples[names[col]]
            if label == "Period":
                sample["phase"] = w[4]
            else:
                assert re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", w[4]), (page.number + 1, label, w)
                sample["counts"].append({"row": label, "count": w[4], "pdf_page": page.number + 1})
    return samples


def extract_bates(path):
    all_sites = {}
    with pymupdf.open(path) as pdf:
        for site, (start, stop) in SITES.items():
            data = {}
            for page_number in range(start, stop):
                for context, column in extract_page(pdf[page_number - 1]).items():
                    record = data.setdefault(context, {
                        "context": context, "counts": [], "litres": column["litres"],
                        "table_pdf_pages": [], "phase": column.get("phase"),
                    })
                    assert record["litres"] == column["litres"]
                    assert record["phase"] == column.get("phase")
                    record["table_pdf_pages"].append(page_number)
                    record["counts"].extend(column["counts"])
            if site in ("Dabli vas Chugta", "Masudpur I"):
                phase, pages = ("EH", [115, 116]) if site == "Dabli vas Chugta" else ("MH", [129, 130])
                for row in data.values():
                    row["phase"] = phase
                    row["phase_source_pdf_pages"] = pages
            if site == "Bahola":
                assert data.keys() == BAHOLA_TYPES.keys()
                for context, row in data.items():
                    row.update(trench="AB1", context_type=BAHOLA_TYPES[context],
                               context_source_pdf_pages=[133])
            if site == "Masudpur VII":
                assert data.keys() == MVII_TYPES.keys()
                for context, row in data.items():
                    row.update(trench="YA2" if context.startswith("4") else "YB1",
                               context_type=MVII_TYPES[context], context_source_pdf_pages=[128, 129])
            all_sites[site] = data
    return all_sites


def classify(label):
    label = label.lower()
    if label.startswith(("hord.", "trit.", "h/t ")):
        return GROUPS[0]
    if label.startswith("oryza ") and not any(
        marker in label for marker in ("wild", "immature", "indet", "silicified")
    ):
        return GROUPS[1]
    if label.startswith(("pisum ", "cicer ", "lens ", "lathyrus ")):
        return GROUPS[2]
    if label.startswith(("macrotyloma ", "vigna radiata", "vigna mungo", "vigna aconitifolia")):
        return GROUPS[3]
    return None


def fraction(number):
    return {"exact": str(number), "decimal": float(number)}


def summarize_phase(samples, merge):
    contexts = defaultdict(list)
    for row in samples:
        contexts[merge.get(row["context"], row["context"])].extend(row["counts"])
    occurrences = {group: sum(any(classify(cell["row"]) == group for cell in cells)
                              for cells in contexts.values()) for group in GROUPS}
    cereal = dict.fromkeys(GROUPS[:2], Fraction(0))
    whole = cereal.copy()
    including_candidates = dict.fromkeys(GROUPS, 0)
    for cells in contexts.values():
        groups = {classify(cell["row"]) for cell in cells}
        labels = [cell["row"].lower() for cell in cells]
        if any(label.startswith(("setaria", "cf. panicum", "indet. m.", "seb")) for label in labels):
            groups.add(GROUPS[1])
        if any(label.startswith(("big fabaceae", "vicia/lathyrus")) for label in labels):
            groups.add(GROUPS[2])
            groups.add(GROUPS[3])
        if any(label.startswith("vigna ") for label in labels):
            groups.add(GROUPS[3])
        for group in GROUPS:
            including_candidates[group] += group in groups
        for cell in cells:
            group = classify(cell["row"])
            label = cell["row"].lower()
            if group not in cereal or any(w in label for w in ("chaff", "rachis", "spikelet", "husk")):
                continue
            cereal[group] += Fraction(cell["count"])
            if "1.0" in label:
                whole[group] += Fraction(cell["count"])
    n = len(contexts)
    return {
        "sample_columns": len(samples),
        "grouped_contexts": n,
        "litres": sum(row["litres"] for row in samples),
        "all_table_cells_blank": sum(not cells for cells in contexts.values()),
        "confirmed_occurrence": occurrences,
        "candidate_inclusive_occurrence_upper": including_candidates,
        "context_occurrence_fractions": {g: fraction(Fraction(k,n)) for g,k in occurrences.items()},
        "unknown_event_partition_occurrence_ranges": {
            g: [str(Fraction(1, 1 + n-k)), "1"] if k else ["0", "0"]
            for g,k in occurrences.items()
        },
        "cereal_grain_and_fragments": {g: str(k) for g,k in cereal.items()},
        "cereal_whole_grain": {g: str(k) for g,k in whole.items()},
        "winter_share_of_confirmed_cereal_items": fraction(cereal[GROUPS[0]] / sum(cereal.values()))
        if sum(cereal.values()) else None,
        "winter_share_of_confirmed_whole_grains": fraction(whole[GROUPS[0]] / sum(whole.values()))
        if sum(whole.values()) else None,
    }


def extract_jognakhera(path):
    doc = docx.Document(path)
    s1, s2, s3 = [[[c.text.strip() for c in row.cells] for row in table.rows][1:] for table in doc.tables]
    assert len(s1) == 8 and len(s2) == 5 and len(s3) == 14
    data = [{"locator": f"S1 data row {i}", "trench": "YA1/IV", "interval_label": r[0].splitlines()[-1],
             "layer_by_stratigraphic_order": i + 4, "horizon": r[1], "reported_taxa": r[2],
             "preservation": r[3], "volume_litres": None, "lab_id": None}
            for i, r in enumerate(s1, 1)]
    dates = [{"locator": f"S2 data row {i}", "site": r[0], "lab_id": r[1],
              "taxon": r[2], "radiocarbon_bp_original": r[3], "cal_bp_original": r[4],
              "cal_bce_original": r[5], "reference": r[6], "context": None}
             for i, r in enumerate(s2, 1)]
    pooled = [{"locator": f"S3 data row {i}", "taxon": r[0], "count": int(r[1]),
               "type": r[2], "family": r[3]} for i,r in enumerate(s3, 1)]
    occurrence = dict(zip(GROUPS, [
        sum("Hordeum" in r[2] or "Triticum" in r[2] for r in s1),
        sum("Oryza" in r[2] for r in s1),
        sum("Lens" in r[2] or "Pisum" in r[2] or "Lathyrus" in r[2] for r in s1),
        sum("Macrotyloma" in r[2] for r in s1),
    ], strict=True))
    return {"reported_contexts": data, "dates": dates, "pooled_counts": pooled}, {
        "all_contexts_assigned_Bara": all(r[1] == "Bara Culture" for r in s1),
        "sampled_contexts": len(data), "reported_phase_pairs": 0,
        "sampled_layers_by_order": [r["layer_by_stratigraphic_order"] for r in data],
        "confirmed_occurrence": occurrence,
        "candidate_summer_pulse_occurrence": sum("Vigna" in r[2] or "Macrotyloma" in r[2] for r in s1),
        "crop_lab_dates": [r for r in dates if r["site"] == "Jognakhera"],
        "sample_volumes_known": 0, "lab_ids_joined_to_layer": 0,
        "pooled_recovered_items": sum(r["count"] for r in pooled),
        "pooled_cereal_crop_items": sum(r["count"] for r in pooled if r["type"] == "Cereal crop"),
        "pooled_legume_crop_items": sum(r["count"] for r in pooled if r["type"] == "Legume crop"),
    }


def write_new(path, obj):
    with path.open("x", encoding="utf8") as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def compare(a, b):
    a_min, a_max = map(Fraction, a["unknown_event_partition_occurrence_ranges"][GROUPS[0]])
    b_min, b_max = map(Fraction, b["unknown_event_partition_occurrence_ranges"][GROUPS[0]])
    start, end = (Fraction(row["context_occurrence_fractions"][GROUPS[0]]["exact"])
                  for row in (a, b))
    return {
        "winter_cereal_context_occurrence_change": fraction(end - start),
        "winter_cereal_event_occurrence_change_bounds": [str(b_min-a_max), str(b_max-a_min)],
        "all_groups_detected_in_two_or_more_contexts_both_phases": all(
            min(row["confirmed_occurrence"].values()) >= 2 for row in (a, b)
        ),
    }


def kanmer():
    # Pokharia et al. (2011), Current Science 100(12), Table 3, columns "Present in samples".
    winter = ([26, 6, 1], [5, 2, 0])  # barley and two wheats
    summer = ([4, 2, 0], [3, 7, 5])  # rice, pearl millet and sorghum
    winter_pulses = ([2, 1], [0, 0])  # field pea and grass pea
    summer_pulses = ([1], [3])  # horse gram. Generic Vigna is a separate candidate.
    output = {}
    for group, (mature, late) in zip(GROUPS, (winter, summer, winter_pulses, summer_pulses), strict=True):
        a_lo, a_hi = max(mature), min(53, sum(mature))
        b_lo, b_hi = max(late), min(25, sum(late))
        changes = []
        for a_missing in range(13):
            for b_missing in range(13 - a_missing):
                changes.append((
                    Fraction(b_lo, 25 + b_missing) - Fraction(a_hi + a_missing, 53 + a_missing),
                    Fraction(b_hi + b_missing, 25 + b_missing) - Fraction(a_lo, 53 + a_missing),
                ))
        output[group] = {
            "Mature_positive_sample_bounds": [a_lo, a_hi],
            "Late_positive_sample_bounds": [b_lo, b_hi],
            "occurrence_change_bounds_analysed_only": [
                str(Fraction(b_lo, 25) - Fraction(a_hi, 53)),
                str(Fraction(b_hi, 25) - Fraction(a_lo, 53)),
            ],
            "occurrence_change_bounds_with_twelve_omitted": [
                str(min(lo for lo, _ in changes)), str(max(hi for _, hi in changes)),
            ],
        }
    return {"sample_counts": {"Early": 13, "Mature": 53, "Late": 25, "omitted": 12},
            "phase_occurrence_bounds": output}


def main():
    parser = ArgumentParser()
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--label", default="run-v1")
    args = parser.parse_args()
    pdf = args.raw / "JBates_corrected_April2016.pdf"
    doc = args.raw / "jognakhera-supplement.docx"
    data = extract_bates(pdf)
    jognakhera_data, jognakhera = extract_jognakhera(doc)
    summary = {}
    merges = {"Bahola": {"131g": "131"}, "Masudpur VII": {"422 burn": "422"}}
    for site, rows in data.items():
        phases = defaultdict(list)
        for sample in rows.values():
            phases[sample["phase"] or "unassigned"].append(sample)
        summary[site] = {phase: summarize_phase(samples, merges.get(site, {}))
                         for phase, samples in phases.items()}
    changes = {}
    sensitivities = {}
    exclusions = {"Bahola": {"109", "120", "121"}, "Masudpur VII": {"410", "513", "514", "515"}}
    for site, earlier, later in (("Bahola", "LH", "PGW"), ("Masudpur VII", "MH", "LH")):
        a, b = (summary[site][phase] for phase in (earlier, later))
        changes[site] = {"phase_order": [earlier, later], **compare(a, b)}
        strict = {
            phase: summarize_phase([row for row in data[site].values()
                                    if row["phase"] == phase and row["context"] not in exclusions[site]],
                                   merges[site])
            for phase in (earlier, later)
        }
        sensitivities[site] = {"excluded_contexts": sorted(exclusions[site]), "phases": strict,
                               **compare(strict[earlier], strict[later])}
    args.output.mkdir()
    write_new(args.raw / f"{args.label}-source-rows.json", {"Bates": data, "Swaroop": jognakhera_data})
    write_new(args.output / "summary.json", {
        "input_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (pdf, doc)},
        "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "bates_columns": sum(len(rows) for rows in data.values()),
        "bates_volumes": sum(row["litres"] for rows in data.values() for row in rows.values()),
        "bates_context_columns": summary, "bates_paired_results": changes,
        "bates_chronology_sensitivity": sensitivities,
        "kanmer_external_aggregate_check": kanmer(),
        "jognakhera": jognakhera,
    })


if __name__ == "__main__":
    main()

