"""DA 10115 source audit. Run from the repository root with --check.
Dependencies for pixel checks are PyMuPDF and Pillow.
"""
import argparse
import cmath
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import median

import fitz
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "data/raw/2026-12-13-six-oman"
RAW = ROOT / "data/raw/2026-12-13-four-oman"
CAPTURES = ("nm.html", "qalat.html", "vidale.pdf")
WITNESSES = (OLD / "rj-457.jpg", OLD / "rj-458.jpg", OLD / "oman-2019.pdf",
             ROOT / "data/raw/2026-10-20-h912-tablet-series/sources-v1/parpola-fish-chapter.pdf",
             ROOT / "data/lipi/src/assets/data/inscriptions.csv",
             ROOT / "data/lipi/src/assets/fonts/indus-font.woff2")

# Columns are label, drawing X,Y (4x crop), photograph X,Y (native crop).
# The coordinates below are the investigator's hand measurements, not glyph vectors.
# First quick comparison. One low-contrast point on the centre was replaced by
# the better defined upper corner on closer inspection. See second table.
PILOT = [
    ("L upper",204,136,290,249), ("L lower",207,390,215,391),
    ("C faint extension",318,452,265,474), ("C top",400,184,405,343),
    ("C base",417,470,307,547), ("C crossing",341,373,295,443),
    ("R top",580,95,561,331), ("R lower join",541,464,396,577),
    ("R tail",558,615,376,625),
]
REFINED = [
    ("L upper crossing",204,164,289,253), ("L lower join",208,390,214,391),
    ("L outer endpoint",296,237,320,326), ("L inner endpoint",285,272,302,352),
    ("C apex",398,184,406,340), ("C left corner",318,345,294,409),
    ("C crossing",341,370,295,443), ("C base",414,470,305,547),
    ("R apex",580,95,561,331), ("R lower join",538,466,396,577),
    ("R tail",557,612,376,625),
]
# The 1994 detail's scale is separate from the 20 cm bar under the complete profile.
DRAW_BAR = 105  # y435 to y540 at x493..498 in the original inset
PHOTO_BAR = 295  # x190 to x485, five major intervals in the photo crop
PX_PER_MM = PHOTO_BAR / 50  # assumes 10 mm between successive long ticks


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest():
    out = {}
    for p in [*WITNESSES, *(RAW / f for f in CAPTURES)]:
        key = p.relative_to(ROOT).as_posix()
        entry = {"sha256": digest(p), "bytes": p.stat().st_size}
        receipt = p.with_name(p.name + ".acq.json")
        if receipt.is_file():
            meta = json.loads(receipt.read_text(encoding="utf8"))
            assert entry["sha256"] == meta["sha256"]
            entry["url"] = meta["requested"]
        out[key] = entry
    return out


def photograph():
    with fitz.open(OLD / "oman-2019.pdf") as pdf:
        page = pdf[1]
        assert any(im[0] == 4 and im[2:4] == (2126, 1063) for im in page.get_images())
        data = pdf.extract_image(4)["image"]
    photo = Image.open(io.BytesIO(data)).convert("RGB").crop((760,122,1460,996))
    plate = Image.open(OLD / "rj-457.jpg").convert("L")
    assert plate.width == 710
    black = [y for y in range(430,549) if min(plate.getpixel((x,y)) for x in range(493,499)) < 100]
    assert max(black)-min(black) == DRAW_BAR
    ticks = [x for x in range(100,600) if min(photo.getpixel((x,800))) > 140]
    assert ticks == [190,249,308,366,367,425,426,484,485]
    assert ticks[-1] - ticks[0] == PHOTO_BAR
    return photo


def fit(points, groups="LCR"):
    # Least-squares direct similarity, with no reflection, shear or anisotropic scale.
    pairs = [(complex(x,y)/4, complex(u,v)) for k,x,y,u,v in points if k[0] in groups]
    z0 = sum(z for z,w in pairs)/len(pairs)
    w0 = sum(w for z,w in pairs)/len(pairs)
    a = sum((z-z0).conjugate()*(w-w0) for z,w in pairs)/sum(abs(z-z0)**2 for z,w in pairs)
    return a, w0-a*z0


def describe(points, groups="LCR"):
    a,b = fit(points,groups)
    res = [(k,abs(a*complex(x,y)/4+b-complex(u,v))) for k,x,y,u,v in points]
    train = [e for k,e in res if k[0] in groups]
    test = [e for k,e in res if k[0] not in groups]
    return {
        "n": len(train), "scale": round(abs(a),5),
        "angle_clockwise_degrees": round(math.degrees(cmath.phase(a)),3),
        "offset_px": [round(b.real,3),round(b.imag,3)],
        "scale_difference_from_bars_percent": round(100*(abs(a)*DRAW_BAR/PHOTO_BAR-1),2),
        "fit_median_mm": round(median(train)/PX_PER_MM,2),
        "fit_rms_mm": round(math.sqrt(sum(e*e for e in train)/len(train))/PX_PER_MM,2),
        "fit_max_mm": round(max(train)/PX_PER_MM,2),
        "omitted_group_median_mm": round(median(test)/PX_PER_MM,2) if test else None,
        "residuals_mm": {k:round(e/PX_PER_MM,2) for k,e in res},
    }


def edge(photo, transform, row, threshold):
    # Scan from empty black background into the sherd. x<25 in the photographic
    # crop is excluded to keep the separate illustration (35.2a) out of the mask.
    a,b = transform
    for quarter_px in range(-350,228):
        p = a*complex(quarter_px/4,row)+b
        if 25 <= p.real < 699 and 0 <= p.imag < 873:
            if max(photo.getpixel((round(p.real),round(p.imag)))) >= threshold:
                return quarter_px/4
    raise ValueError(("No edge found", row))


def visibility(photo):
    base = fit(REFINED)
    # Centers are approximations using upper/lower landmarks, excluding R's tail.
    # No continuation is supplied to the fitting procedure.
    centers = [(204+208)/8,(398+414)/8,(580+538)/8]
    projected = sorted(centers[0] - (r-l) for l,r in zip(centers,centers[1:]))
    rows = {}
    for y in (42,60,80,100):
        x = edge(photo,base,y,20)
        variants = [edge(photo,fit(REFINED,g),y,t) for g in ("LCR","LC","CR","LR")
                    for t in (15,25,40)]
        rows[str(y)] = {
            "left_boundary_x": x, "sensitivity_min_x": min(variants),
            "sensitivity_max_x": max(variants),
            "nearest_projected_center_outside_edge_mm": round((x-max(projected))*abs(base[0])/PX_PER_MM,2),
            "distance_left_axis_to_edge_mm": round((centers[0]-x)*abs(base[0])/PX_PER_MM,2),
        }
    # Independent checks. Positive x offset lies inside the photographed sherd.
    breaks = {}
    for label,x,y in [("lower_part_of_dashed_line",80,290), ("branch_hits_break",133,228),
                      ("upper_part_of_dashed_line",204,136), ("dashed_line_at_frame",280,68)]:
        offset = x/4 - edge(photo,base,y/4,20)
        breaks[label] = round(offset*abs(base[0])/PX_PER_MM,2)
    return {"center_x": centers, "projected_x": projected, "rows": rows,
            "drawing_break_offset_along_row_mm": breaks}


def chart(vis):
    # Diagram of measured boundaries and hypothetical center positions, no source image.
    sx = lambda x: 118+5*x
    sy = lambda y: 121+3*(int(y)-42)
    vertices = " ".join(f'{sx(row["left_boundary_x"])},{sy(y)}' for y,row in vis["rows"].items())
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="420" viewBox="0 0 920 420">',
           '<title>Where a fourth group centre would fall on the photographed sherd</title>',
           '<desc>Both extrapolated centres are left of the measured sherd boundary at four heights. The margins are estimates.</desc>',
           '<rect width="920" height="420" fill="#fffdf6"/>',
           '<g font-family="Arial, sans-serif" fill="#183744">',
           '<text x="22" y="34" font-size="22" font-weight="bold">How far does the surviving surface extend?</text>',
           '<text x="22" y="61" font-size="15">Schematic in drawing coordinates. Neither dots nor lines trace any ancient signs.</text>',
           f'<polygon points="{vertices} 884,295 884,121" fill="#d8e8de"/>',
           f'<polyline points="{vertices}" fill="none" stroke="#15615c" stroke-width="3"/>']
    for x,label in zip(vis["center_x"],("Left group","Centre group","Right group")):
        svg.append(f'<path d="M{sx(x)} 121V295" stroke="#165251" stroke-width="2"/>')
        svg.append(f'<text x="{sx(x)}" y="105" font-size="15" text-anchor="middle">{label}</text>')
    for x in vis["projected_x"]:
        svg.append(f'<path d="M{sx(x)} 121V295" stroke="#ab4a24" stroke-width="2.5" stroke-dasharray="6 5"/>')
    for y,row in vis["rows"].items():
        svg.append(f'<circle cx="{sx(row["left_boundary_x"])}" cy="{sy(y)}" r="4" fill="#15615c"/>')
        svg.append(f'<text x="22" y="{sy(y)+5}" font-size="13">y = {y}</text>')
    svg.extend(['<text x="148" y="105" font-size="15" text-anchor="middle" fill="#ab4a24">Projected centres</text>',
                '<text x="103" y="326" font-size="14" fill="#ab4a24">Missing surface</text>',
                '<text x="430" y="326" font-size="14" fill="#165251">Surviving sherd</text>',
                '<text x="22" y="368" font-size="15">The two observed spacings give different projected positions. Both fall outside the photographed edge.</text>',
                '<text x="22" y="393" font-size="15">Only a wider stroke or tighter spacing might leave a trace. No fourth group can be identified here.</text>',
                '</g></svg>'])
    return "\n".join(svg)+"\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    photo = photograph()
    vis = visibility(photo)
    results = {"source_files":manifest(), "protocol_sha256":digest(HERE/"PROTOCOL.md"),
               "nominal_scale_ratio":round(PHOTO_BAR/DRAW_BAR,5), "pilot":describe(PILOT),
               "refined":describe(REFINED),
               "omit_each_group":{g:describe(REFINED,"LCR".replace(g,"")) for g in "LCR"},
               "visibility":vis}
    for name,content in [("measurements.json",json.dumps(results,sort_keys=True,indent=2)+"\n"),
                         ("edge.svg",chart(vis))]:
        p = HERE / name
        if args.check:
            assert p.read_text(encoding="utf8") == content, name
        else:
            with p.open("x", encoding="utf8",newline="\n") as f:
                f.write(content)
        print("Checked" if args.check else "Wrote",name)


if __name__=="__main__":
    main()
