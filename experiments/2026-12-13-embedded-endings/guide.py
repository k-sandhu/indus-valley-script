"""Write a private comparison page beside the extracts. Preserve every source photo."""
from pathlib import Path
import hashlib
import json
import os
import fitz
from sample import HERE, RAW, save

MACKAY = Path("data/raw/2026-10-21-town-axes/plan-B/downloads/mackay1938_vol2.pdf")
CISI = Path("data/raw/2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/cisi2-archive.pdf")
HELSINKI = Path("research/corpus/primary/koskenniemi_parpola1979.pdf")
FOLDER = Path("data/lipi/public/seal_images")
OUT = RAW / "read.html"
PHOTO = {
    "M-1138": "M-1138_imp_a.jpg", "M-728":"M-728_imp_a.jpg",
    "H-3":"H-3_imp_a.jpg", "M-1777":"mackay-214.png",
    "M-98":"M-98_imp_a.jpg", "M-1383":"M-1383_A_2_.jpg",
    "Jk-2":"Jk-2_imp_a.jpg", "M-238":"M-238_imp_a.jpg",
    "H-512 A":"H-512_A.jpg", "H-512 a":"H-512_imp_a.jpg",
}


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    crop = RAW/"platecheck/mackay-214.png"
    crop.parent.mkdir(exist_ok=True,parents=True)
    if not crop.exists():
        with fitz.open(MACKAY) as pdf:
            pdf[185].get_pixmap(matrix=fitz.Matrix(5,5),clip=fitz.Rect(308,713,376,798)).save(str(crop))
    photos = {k:(crop if k=="M-1777" else FOLDER/v) for k,v in PHOTO.items()}
    items = list(photos.values())+[MACKAY,CISI,HELSINKI]
    for label in ["H-3","M-1138","M-1368","M-728","M-98","H-268","H-272","H-592","K-13",
                  "M-776","M-50","M-644","M-714","M-792","M-856","L-98","M-650"]:
        for suffix in ("_imp_a.jpg","_A.jpg"):
            src = FOLDER/(label+suffix)
            if src.exists():
                items.append(src)
    links = {k:Path(os.path.relpath(v.resolve(),RAW.resolve())).as_posix() for k,v in photos.items()}
    template = (HERE/"compare.html").read_text(encoding="utf8")
    with OUT.open("x",encoding="utf8",newline="\n") as f:
        f.write(template.replace("/* PHOTOGRAPHS */{}",json.dumps(links)))
    save(HERE/"sources.json",dict(source_sha256={src.as_posix():fingerprint(src) for src in items},
         guide_sha256=fingerprint(OUT), pymupdf=fitz.VersionBind,
         guide=OUT.as_posix(),local_root=str(RAW.resolve())))


if __name__=="__main__":
    main()
