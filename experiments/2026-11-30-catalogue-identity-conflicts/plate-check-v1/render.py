"""Recreate the figure-label crops in the local-only plate review directory."""

from hashlib import file_digest
from pathlib import Path

import fitz
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/raw"
LOCAL = RAW / "2026-11-30-catalogue-identity-conflicts/plate-check-v1"
SOURCES = {
    "mackay": (
        RAW / "2026-10-21-town-axes/plan-A/downloads/mackay1938v2/9954.pdf",
        "e4d9e14b1d3e45f6bcda4e441d5f76298d1a46fa8add7c475338290591f0a537",
    ),
    "mackay-b": (
        RAW / "2026-10-21-town-axes/plan-B/downloads/mackay1938_vol2.pdf",
        "d39ff444ba9e5650905455068f86705f3e5245a92267961db37f69013b2b3caf",
    ),
    "cisi": (
        RAW / "2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/cisi2-archive.pdf",
        "5258071b08898ce4bb9e9a5ee675d182fbe4c1eb22ed2822f6838fdbd5f7e54b",
    ),
    "native": (
        LOCAL / "mackay-page185-full.jpg",
        "2c46c0f45cf634c6b3501c5a644b085d043c0e2d184fcba60cfa7ecb4c95f1e7",
    ),
}
MACKAY_CROPS = (
    ("110", 184, (45, 172, 139, 278)),
    ("140", 184, (51, 746, 173, 883)),
    ("210", 186, (167, 943, 260, 1006)),
    ("609", 210, (151, 294, 238, 388)),
    ("649", 212, (168, 140, 236, 224)),
)


def crop_pdf(source, page, box, reference_scale, output):
    with fitz.open(SOURCES[source][0]) as document:
        clip = fitz.Rect(*(value / reference_scale for value in box))
        pixmap = document[page - 1].get_pixmap(matrix=fitz.Matrix(6, 6), clip=clip)
        pixmap.save(output)


def main():
    for source, (path, expected) in SOURCES.items():
        with path.open("rb") as handle:
            if file_digest(handle, "sha256").hexdigest() != expected:
                raise ValueError(f"Source digest differs for {source}")
    out = LOCAL / "render-v1"
    out.mkdir(exist_ok=True)
    for source in ("mackay", "mackay-b"):
        for number, page, box in MACKAY_CROPS:
            crop_pdf(source, page, box, 1.25, out / f"{source}-{number}.png")
    for page, box in ((148, (513, 896, 713, 1027)), (193, (584, 641, 748, 811))):
        crop_pdf("cisi", page, box, 2, out / f"cisi-{page}.png")
    with Image.open(SOURCES["native"][0]) as scan:
        box = (167 * scan.width // 717, 943 * scan.height // 1020,
               260 * scan.width // 717, 1006 * scan.height // 1020)
        scan.crop(box).save(out / "mackay-210-native.png")
    print("Verified 4 source hashes and rendered 13 local crops.")


if __name__ == "__main__":
    main()
