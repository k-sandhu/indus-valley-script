"""Draw the audit sample and build blind photo packets and the sign chart.

Frame: seals of type SEAL:S or SEAL:R with one recorded face, whose text is in the
clean single-line right-to-left set used by the sequence models, and for which the
13 October image index links an impression or a photograph of the inscribed side.
The script prints counts only. The key joining labels to seals, and the recorded
texts, go to a separate directory that readers are told not to open.

Usage: python -P prepare.py chart | pilot | sample
"""
import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/2026-12-22-seal-transcription-audit"
FACES = ROOT / "data/normalized/lipi_observed_faces.jsonl"
LINKS = ROOT / "experiments/2026-10-13-image-index-and-units/run-2026-10-13/images/face-image-links.csv"
CROPS = ROOT / "data/lipi/public/seal_images"
FONT = ROOT / "data/lipi/src/assets/fonts/indus-font.woff2"
# The same font unpacked on 9 October; its index records the woff2 hash it came from.
UNPACKED = ROOT / "data/raw/2026-10-08-bonta-extension/source-2026-10-09/lipi-font-local.ttf"
SEED = "2026-12-22-seal-transcription-audit"
EXTRA_CUT = json.loads((Path(__file__).parent / "caption-cuts.json").read_text(encoding="utf-8"))
N_SAMPLE, N_PILOT, HEIGHT = 200, 12, 640
LABEL_FONT = "C:/Windows/Fonts/segoeui.ttf"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def frame():
    rows = [json.loads(x) for x in FACES.open(encoding="utf-8")]
    faces = Counter(r["object_family_id"] for r in rows)
    photos = defaultdict(lambda: defaultdict(list))
    for x in csv.DictReader(LINKS.open(encoding="utf-8")):
        if x["relation"] == "face-side" and not x["photo_part"] and not x["part"] and x["kind"] in ("impression", "object"):
            photos[x["record_id"]][x["kind"]].append((x["extra_photo"], x["file"]))
    out = []
    for r in rows:
        if (r["object_type"] in ("SEAL:S", "SEAL:R") and r["clean_rtl_singleline"]
                and faces[r["object_family_id"]] == 1 and r["record_id"] in photos):
            views = {k: sorted(v)[0][1] for k, v in photos[r["record_id"]].items()}
            out.append((r, views))
    return sorted(out, key=lambda t: t[0]["record_id"])


def draw():
    """Pilot and sample are disjoint: one seeded shuffle of the frame, sample first."""
    f = frame()
    order = list(range(len(f)))
    random.Random(SEED).shuffle(order)
    return f, [f[i] for i in order[:N_SAMPLE]], [f[i] for i in order[N_SAMPLE:N_SAMPLE + N_PILOT]]


def strip_caption(im, fill=0.45):
    """Row-fill rule of the 13 October plate checks: cut below the lowest mostly inked row."""
    a = np.asarray(im)
    rows = np.flatnonzero((a < 215).mean(1) >= fill)
    if rows.size:
        cut = min(im.height, int(rows[-1]) + 2)
        if 0.65 * im.height <= cut < im.height:
            return im.crop((0, 0, im.width, cut)), cut
    return im, None


def packet(job):
    label, views, outdir = job
    parts, info = [], []
    for kind in ("impression", "object"):
        if kind not in views:
            continue
        im, cut = strip_caption(Image.open(CROPS / views[kind]).convert("L"))
        if views[kind] in EXTRA_CUT:  # Amendment 1: captions the rule missed, cut by eye
            e = EXTRA_CUT[views[kind]]  # a bottom edge, or top and bottom where one crop shows several seals
            top, bottom = e if isinstance(e, list) else (0, e)
            im = im.crop((0, round(im.height * top), im.width, round(im.height * bottom)))
            cut = im.height
        if kind == "object":
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        k = min(HEIGHT / im.height, 1100 / im.width)
        size = (max(1, round(im.width * k)), max(1, round(im.height * k)))
        parts.append(("impression" if kind == "impression" else "seal, flipped", im.resize(size, Image.LANCZOS)))
        info.append({"kind": kind, "file": views[kind], "sha256": sha(CROPS / views[kind]), "caption_cut_row": cut})
    font = ImageFont.truetype(LABEL_FONT, 22)
    stack = any(p.width > 1.5 * p.height for _, p in parts)  # long seals: one view above the other
    if stack:
        canvas = Image.new("L", (max(p.width for _, p in parts) + 40, sum(p.height + 60 for _, p in parts)), 255)
    else:
        canvas = Image.new("L", (sum(p.width + 20 for _, p in parts) + 20, max(p.height for _, p in parts) + 60), 255)
    d, x, y = ImageDraw.Draw(canvas), 20, 12
    for name, p in parts:
        d.text((x, y), f"{label}  {name}", fill=0, font=font)
        canvas.paste(p, (x, y + 36))
        x, y = (x, y + p.height + 60) if stack else (x + p.width + 20, y)
    out = outdir / f"{label}.png"
    canvas.save(out)
    return label, info, sha(out)


def build(name, items, prefix):
    outdir, keydir = RAW / f"{name}-packets-v4", RAW / f"{name}-key-v4"
    outdir.mkdir(parents=True, exist_ok=False)
    keydir.mkdir(parents=True, exist_ok=False)
    labels = [f"{prefix}{i:03d}" for i in range(1, len(items) + 1)]
    jobs = [(lab, v, outdir) for lab, (_, v) in zip(labels, items)]
    with ThreadPoolExecutor(6) as ex:
        done = {lab: (info, h) for lab, info, h in ex.map(packet, jobs)}
    key = [{"label": lab, "record_id": r["record_id"], "cisi": r["source_cisi"], "site": r["site"],
            "type": r["object_type"], "signs_visual_ltr": r["signs_visual_ltr"],
            "views": done[lab][0], "packet_sha256": done[lab][1]} for lab, (r, _) in zip(labels, items)]
    (keydir / "KEY.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print({"set": name, "seals": len(key), "both_views": sum(len(k["views"]) == 2 for k in key),
           "uncut_captions": sum(v["caption_cut_row"] is None for k in key for v in k["views"]),
           "key_sha256": sha(keydir / "KEY.json")})


def glyph_font(size):
    ttf = RAW / "chart/indus-font.ttf"
    if not ttf.exists():
        ttf.parent.mkdir(parents=True, exist_ok=True)
        ttf.write_bytes(UNPACKED.read_bytes())
    return ImageFont.truetype(str(ttf), size)


def glyph(code, box=96, size=56):
    im = Image.new("L", (box, box), 255)
    d, f, ch = ImageDraw.Draw(im), glyph_font(size), chr(0xE000 + int(code))
    b = d.textbbox((0, 0), ch, font=f)
    if b[2] - b[0] > box - 6:
        f = glyph_font(int(size * (box - 6) / (b[2] - b[0])))
        b = d.textbbox((0, 0), ch, font=f)
    d.text(((box - b[2] + b[0]) / 2 - b[0], (box - b[3] + b[1]) / 2 - b[1]), ch, font=f, fill=0)
    return im


def chart(cols=14, rows=9, box=96, head=24):
    glyph_font(20)
    cmap = TTFont(RAW / "chart/indus-font.ttf").getBestCmap()
    codes = sorted({c for x in FACES.open(encoding="utf-8") for c in json.loads(x)["signs_visual_ltr"]
                    if c.isdigit() and int(c) > 0})
    drawn = [c for c in codes if 0xE000 + int(c) in cmap]
    font, per = ImageFont.truetype(LABEL_FONT, 18), cols * rows
    for s in range(0, len(drawn), per):
        sheet = Image.new("L", (cols * box, rows * (box + head)), 255)
        d = ImageDraw.Draw(sheet)
        for k, c in enumerate(drawn[s:s + per]):
            x, y = k % cols * box, k // cols * (box + head)
            sheet.paste(glyph(c, box), (x, y + head))
            d.text((x + 4, y + 1), c, fill=0, font=font)
            d.rectangle((x, y, x + box - 1, y + box + head - 1), outline=200)
        sheet.save(RAW / f"chart/chart-{s // per + 1}.png")
    print({"codes": len(codes), "drawn": len(drawn), "sheets": -(-len(drawn) // per),
           "no_drawing": [c for c in codes if c not in drawn], "font_sha256": sha(FONT)})


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "chart":
        chart()
    else:
        f, sample, pilot = draw()
        print({"frame": len(f), "faces_sha256": sha(FACES), "links_sha256": sha(LINKS)})
        build(what, sample if what == "sample" else pilot, "S" if what == "sample" else "P")
