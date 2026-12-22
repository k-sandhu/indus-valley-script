"""Local research viewer. The shareable repository contains no plate images."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
import fitz
from audit import FILES, HERE, ROOT, RAW

OUT = ROOT / RAW / 'read.html'
sources = json.loads((HERE / 'sources.json').read_text(encoding='utf8'))


def plate(name, page, box, scale, caption, *, angle=0, guides=None):
    path = ROOT / FILES[name]
    assert sha256(path.read_bytes()).hexdigest() == sources[name]['sha256']
    with fitz.open(path) as pdf:
        p = pdf[page-1]
        pix = p.get_pixmap(matrix=fitz.Matrix(scale, scale).prerotate(angle), clip=fitz.Rect(*box))
        png = b64encode(pix.tobytes('png')).decode('ascii')
        lines = ''
        if guides:
            # In a clockwise view source y runs from right to left.
            assert angle == 90
            xref, _, width, height, *_ = p.get_images()[0]
            rect, = p.get_image_rects(xref)
            for n, centre in enumerate(guides):
                px = rect.y0 + (centre+.5)*rect.height/height
                x = 100*(box[3]-px)/(box[3]-box[1])
                assert 0 < x < 100
                lines += (f'<i style="left:{x:.3f}%" class="{"arm" if n>=4 else "tick"}">'
                          f'<b>{n+1 if n < 4 else "V"}</b></i>')
    return (f'<figure><div class="image"><img src="data:image/png;base64,{png}" '
            f'width="{pix.width}" height="{pix.height}" alt="{escape(caption)}">{lines}</div>'
            f'<figcaption>{escape(caption)}<small>{escape(name)} · PDF {page}</small></figcaption></figure>')


def row(*cards):
    return '<div class="row">' + ''.join(cards) + '</div>'


def main():
    doc = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Counting the cuts · Marshall 532</title><style>
*{box-sizing:border-box}body{margin:0 auto;padding:32px 20px 60px;background:#f3f0e9;color:#202a29;
font:17px/1.5 system-ui,sans-serif;max-width:1190px}p{max-width:78ch}h1,h2{font-family:Georgia,serif;
font-weight:normal;line-height:1.16}h1{font-size:clamp(32px,5vw,60px);margin:14px 0}h2{font-size:30px;
border-top:1px solid #b2b5a9;padding-top:22px;margin:42px 0 18px}
.row{display:flex;gap:16px;margin:18px 0;align-items:stretch}
figure{margin:0;min-width:0;flex:1;background:white;padding:14px;border-radius:7px}
figcaption{font-size:15px;margin:14px 4px 2px}.image{position:relative;width:fit-content;
max-width:100%;margin:0 auto}img{display:block;max-width:100%;height:auto}small{display:block;
color:#586965;font-size:13px;letter-spacing:.03em;margin-top:6px}
i{position:absolute;top:51%;height:41%;font-style:normal;border-left:2px dashed #c73516;
color:#c73516}i.arm{color:#135cc8;border-color:#135cc8}
b{position:absolute;font-size:12px;line-height:15px;top:-15px;left:-7px;text-align:center;
background:#fff;border-radius:3px;width:12px}label{display:inline-block;font-weight:600}
#traces{width:20px;height:20px;vertical-align:middle}#traces:not(:checked)~div i{display:none}
@media(max-width:790px){.row{flex-direction:column}body{padding:24px 12px}}
</style><body><small>INDUS SCRIPT · LOCAL PLATE READER · 13 DECEMBER 2026</small>
<h1>Are there three marks or four?</h1>
<p>Start with the rolled impression below the rod. Find the angle and follow both of its arms.
Count only the free marks to its right. The two scans reproduce the same plate, turned clockwise here.
The numbered lines run from the right edge toward the angle.</p>
<input type="checkbox" id="traces"><label for="traces">Show four positions in red and two arms in blue</label>
"""
    doc += row(plate('Marshall III DLI', 206, [339,633,416,780], 5,
                     'Plate CXIV, 532. The deeply shadowed band on the rod makes the roll below it easier to count.',
                     angle=90, guides=[2832,2851,2870,2887,2911,2937]),
               plate('Marshall III IGNCA', 206, [329,616,405,772], 5,
                     'Same plate, colour scan. Compare the four bars in the open field with the two sloping sides to their left.',
                     angle=90, guides=[939,945,952,957,965,975]))
    doc += '<h2>Where the editions diverge</h2>'
    doc += row(plate('Mahadevan 1977',65,[421,332,490,358],6,'Text 1532. Four strokes.'),
               plate('Helsinki 1979',37,[182,150,290,170],5,'FC 1532. Three strokes.'),
               plate('Parpola 2020',3,[325,276,478,298],4,'Fig. 1, no. 12. Three strokes again.'))
    doc += '<h2>Two V shapes on the same surface</h2>'
    doc += row(plate('CISI I',151,[19,46,245,128],4.5,
                     'M-478 A. Start at the right with the bent person. Follow the four bars to a second V, then the person between lines.'),
               plate('CISI II',228,[8,26,366,92],3.5,
                     'M-1425 A and a. The second view reverses the first. Compare the textile-like pattern at opposite ends.'))
    doc += '<h2>A triangle with a different inscription</h2>'
    doc += row(plate('HARP 1990',70,[137,415,550,637],2.1,
                     'Fig. 13.46g, lower left. H-1916 is the control, distinct from H-1917. Compare the spacing of the V and four strokes with the three rectangles i, j and k at right.'))
    doc += '<h2>The figure beside the vessel</h2>'
    doc += row(plate('CISI I',266,[142,46,236,240],2.1,
                     'H-346. Circular. The lower image shows an extended arm.'),
               plate('CISI II',375,[214,320,286,423],4,
                     'H-940. Rectangular. Follow the bent legs and the line between the torso and V.'),
               plate('CISI I',262,[35,213,139,378],2.5,
                     'H-319. Oval. Four strokes and a V on the lower face.'))
    doc += row(plate('Helsinki 1979',56,[184,292,306,314],5,
                     'FC 3412, H-346. Person and vessel at left.'),
               plate('Helsinki 1979',56,[449,391,555,415],5,
                     'FC 3453, H-940. The postures become the same in this edition.'))
    doc += '<small>Research copy for local inspection. The original publishers retain their respective rights. Enlargements are at different scales. The marker positions come from the native image coordinates in traces.json.</small></body></html>'
    content = doc.encode('utf8')
    if '--check' in sys.argv:
        assert OUT.read_bytes() == content, OUT
    else:
        with OUT.open('xb') as stream:
            stream.write(content)
    print(OUT, len(content), sha256(content).hexdigest())


if __name__ == '__main__':
    main()
