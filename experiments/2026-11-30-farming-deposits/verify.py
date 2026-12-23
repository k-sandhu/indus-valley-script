from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import json
from zipfile import ZipFile
from xml.etree import ElementTree

import pdfplumber


def check_pdf(raw, label):
    detailed = json.loads((raw / f"{label}-source-rows.json").read_text(encoding="utf8"))["Bates"]
    expected = defaultdict(Counter)
    sample_and_volume = {}
    for site in detailed.values():
        for sample in site.values():
            for page in sample["table_pdf_pages"]:
                sample_and_volume.setdefault(page, []).append((sample["context"], sample["litres"]))
            for cell in sample["counts"]:
                expected[cell["pdf_page"]][(sample["context"], cell["row"], cell["count"])] += 1

    checks = 0
    with pdfplumber.open(raw / "JBates_corrected_April2016.pdf") as pdf:
        for page_number, sample_columns in sample_and_volume.items():
            # Character columns independently extracted by pdfplumber.
            words = pdf.pages[page_number - 1].extract_words()
            context = next(word for word in words if word["text"] == "Context")
            litres = next(word for word in words if word["text"] == "Litres")
            volume_cells = sorted((w for w in words if abs(w["top"] - litres["top"]) < 1
                                   and w["x0"] > litres["x1"]), key=lambda w: w["x0"])
            anchors = [w["x0"] for w in volume_cells]
            names = [[] for _ in anchors]
            for word in words:
                if abs(word["top"] - context["top"]) < 4 and word["x0"] >= anchors[0] - 1:
                    index = max(i for i, x in enumerate(anchors) if x <= word["x0"] + 1)
                    names[index].append(word["text"])
            names = [" ".join(parts) for parts in names]
            assert dict(zip(names, [int(w["text"]) for w in volume_cells], strict=True)) == dict(sample_columns)
            labels = defaultdict(list)
            for word in words:
                if litres["top"] + 6 < word["top"] < 520 and word["x0"] < anchors[0] - 1:
                    row = next((y for y in labels if abs(word["top"] - y) < 3), word["top"])
                    labels[row].append(word)
            actual = Counter()
            for word in words:
                if litres["top"] + 6 < word["top"] < 520 and word["x0"] >= anchors[0] - 1:
                    y = min(labels, key=lambda label: abs(label - word["top"]))
                    assert abs(y - word["top"]) < 3
                    label = " ".join(w["text"] for w in sorted(labels[y], key=lambda w: w["x0"]))
                    if label == "Period":
                        continue
                    x = min(range(len(anchors)), key=lambda index: abs(anchors[index] - word["x0"]))
                    assert abs(anchors[x] - word["x0"]) < 1
                    actual[(names[x], label, word["text"])] += 1
            assert actual == expected[page_number], (page_number, actual - expected[page_number],
                                                     expected[page_number] - actual)
            checks += sum(actual.values())
    return len(sample_and_volume), checks


def check_docx(raw):
    with ZipFile(raw / "jognakhera-supplement.docx") as source:
        xml = ElementTree.fromstring(source.read("word/document.xml"))
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    tables = xml.findall(".//w:tbl", ns)
    rows = [[[" ".join(n.text for n in cell.findall(".//w:t", ns))
              for cell in row.findall("w:tc", ns)] for row in table.findall("w:tr", ns)]
            for table in tables]
    assert [len(part) for part in rows] == [9, 6, 15]
    assert all(row[1] == "Bara Culture" for row in rows[0][1:])
    assert sum(int(row[1]) for row in rows[2][1:]) == 950
    assert [row[1] for row in rows[1][1:4]] == ["DeA-51409", "DeA-51410", "LZU-17015"]
    return {"presence_rows": 8, "dating_rows": 5, "pooled_taxa": 14}


def main():
    cli = ArgumentParser()
    cli.add_argument("raw", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--label", default="run-v2")
    args = cli.parse_args()
    pages, cells = check_pdf(args.raw, args.label)
    result = {"source": "same-contributor independent extraction", "bates_PDF_pages": pages,
              "bates_numeric_cells_reconciled": cells, "jognakhera_XML_audit": check_docx(args.raw)}
    with args.output.open("x", encoding="utf8") as file:
        json.dump(result, file, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
