"""Build a private illustrated reading copy from the four investigators' existing files."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
import re
import sys

import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / 'data/raw'
ROUTES = RAW / '2026-12-13-four-routes'
TARGET = ROUTES / 'read.html'
ROD = RAW / '2026-12-13-four-figures/read.html'
BISHT = RAW / '2026-10-21-town-orientations-verification/dating/dholavira2015.pdf'


def url(p):
    assert p.is_file(), p
    return p.resolve().as_uri()


def encoded(blob, kind):
    return 'data:image/' + kind + ';base64,' + b64encode(blob).decode('ascii')


def picture(key, caption, alt, cls=''):
    return f"""<figure class="{cls}"><button class="photo" type="button" aria-label="Enlarge {escape(alt)}">
    <img src="{images[key]}" alt="{escape(alt)}"><span aria-hidden="true">↗</span></button>
    <figcaption>{caption}</figcaption></figure>"""


def report(key, name):
    return f'<a class="more" href="{url(HERE/key/"REPORT.md")}">{name} <span>↗</span></a>'


def assets():
    files = {
        'g': RAW / '2026-12-13-four-girsu/P123177.jpg',
        'pot': RAW / '2026-12-13-four-oman/photo19.png',
        'line': RAW / '2026-12-13-four-oman/drawing94.png',
        'edge': HERE / 'oman/edge.svg',
        'seal': ROUTES / 'V_4.png', 'read': ROUTES / 'V-22.jpg', 'pen': ROUTES / 'P247651_l.jpg'}
    out = {key: encoded(p.read_bytes(), {'.png': 'png', '.jpg': 'jpeg', '.svg': 'svg+xml'}[p.suffix])
           for key, p in files.items()}
    assert sha256(BISHT.read_bytes()).hexdigest() == 'f1c23210b95c17ea68650522ca2b7f7ecd7503078d9dede6fbfec6bfe4fad374'
    with fitz.open(BISHT) as doc:
        for key, n, ref, acc in [('round', 315, 3861, '50395'), ('square', 301, 1039, '22198')]:
            page = doc[n-1]
            y = page.search_for(acc)[0].y0
            assert any(rect.y0 <= y <= rect.y1 for rect in page.get_image_rects(ref))
            out[key] = encoded(fitz.Pixmap(doc, ref).tobytes('png'), 'png')
    source = ROD.read_text(encoding='utf8')
    assert sha256(source.encode()).hexdigest() == '3bc3f280a115f1948ac3fa2f63f6c01dc2623e4b7223f525dc696cee519a3a24'
    crops = re.findall(r'<img src="(data:image/png;base64,[^"]+)"', source)
    assert len(crops) == 13
    out.update(rod=crops[0], offer=crops[5])
    return out


STYLE = """
:root{--ink:#172c31;--paper:#f6f2e9;--quiet:#455d5d;--rule:#c8c5b8;--accent:#9a3e21;--teal:#14645e;scroll-padding-top:68px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);font:17px/1.56 "Segoe UI",Arial,sans-serif;color:var(--ink)}
main,header,footer,nav div{width:min(1110px,90%);margin:auto}a{color:var(--teal);text-underline-offset:4px}
header{padding:55px 0 34px}.eyebrow,.num,nav a,th,small{font-weight:650;text-transform:uppercase;letter-spacing:.09em;font-size:12px}
.eyebrow,.num{color:var(--accent)}h1,h2,h3{font-family:Georgia,serif;font-weight:400;line-height:1.1}
h1{font-size:clamp(42px,5.7vw,77px);letter-spacing:-.04em;margin:14px 0 21px}
h2{font-size:clamp(34px,4vw,51px);margin:8px 0 19px;letter-spacing:-.025em}
h3{font-size:30px;margin:0 0 12px}p{max-width:74ch;margin:0 0 1em}
header p,.lead{font-size:clamp(18px,2vw,21px);line-height:1.49;color:var(--quiet)}
nav{position:sticky;top:0;background:var(--ink);z-index:9}nav div{display:flex;align-items:stretch;justify-content:space-between}
nav a{color:#f7f0df;text-decoration:none;padding:16px 0 13px;border-bottom:3px solid transparent}
nav a:hover,nav a.hot{border-color:#efb876;color:#ffdaab}nav a span{font-weight:400;color:#c7d7d2;margin-right:10px}
section{padding:48px 0;border-bottom:1px solid var(--rule)}.two,.three,.feature,.seals,.append{display:grid;gap:24px;margin:24px 0;align-items:start}
.two{grid-template-columns:1fr 1fr}.three{grid-template-columns:repeat(3,1fr)}.feature{grid-template-columns:1fr 2.1fr;gap:5%}
.append{grid-template-columns:1fr 1.2fr;align-items:center}.seals{grid-template-columns:1.84fr 1fr}
figure{margin:0;min-width:0}.photo{padding:0;position:relative;display:block;width:100%;background:#fff;border:0;cursor:zoom-in}
.photo:hover,.photo:focus-visible{outline:3px solid var(--teal);outline-offset:3px}
.photo img{width:100%;height:100%;object-fit:contain;display:block}.photo span{position:absolute;right:7px;top:7px;
background:#163035dd;color:white;padding:4px 7px;border-radius:50%;font-size:14px}
.black .photo{background:#000}.feature .photo{height:435px}.two .photo{height:clamp(220px,27vw,330px)}
.three .photo{height:clamp(210px,20vw,255px)}.seals .photo{height:clamp(255px,31vw,360px)}
.pieces .photo{height:clamp(180px,21vw,255px)}figcaption{margin-top:10px;font-size:14px;color:var(--quiet)}
figcaption b{color:var(--ink)}.more{display:inline-block;font-weight:650;margin:6px 23px 0 0}.more span{font-weight:400}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;margin:8px 0 22px}
th,td{border-bottom:1px solid var(--rule);padding:12px 5px;text-align:right}
th{color:var(--quiet)}th:first-child,td:first-child{text-align:left}td:not(:first-child){white-space:nowrap}
.math{background:#e4ede5;padding:15px 20px;margin:12px 0 19px;border-left:4px solid var(--teal);font:clamp(21px,2.6vw,31px)/1.35 Georgia,serif}
.strip{border-top:1px solid var(--rule);padding-top:31px;margin-top:35px}code{white-space:nowrap;font-size:.94em}
footer{padding:29px 0 55px;font-size:14px;color:var(--quiet)}dialog{padding:12px;border:0;background:#fff;color:var(--ink);max-width:96vw;max-height:96vh}
dialog::backdrop{background:#092124dc}dialog img{display:block;max-width:90vw;max-height:76vh;margin:auto;object-fit:contain}
dialog button{background:var(--ink);color:white;padding:10px 14px;border:0;font-size:15px;cursor:pointer}
dialog p{font-size:14px;margin:12px 0 0;max-width:79ch}
@media(max-width:760px){header{padding:31px 0 13px}section{padding:35px 0}nav a{font-size:11px;letter-spacing:.05em}
nav a span{display:none}.two,.three,.feature,.seals,.append{grid-template-columns:1fr;gap:20px}.feature .photo{height:320px}
.seals .photo,.two .photo,.three .photo,.pieces .photo{height:auto}.photo img{max-height:380px}
body{font-size:16px}th{font-size:10px;letter-spacing:.02em}td{font-size:14px}td,th{padding:10px 3px}.more{margin-top:13px}
dialog img{max-width:86vw}}
"""
SCRIPT = """
const modal=document.querySelector("dialog");
for(const b of document.querySelectorAll(".photo")) b.addEventListener("click",()=>{
 const im=b.querySelector("img"), big=modal.querySelector("img");
 big.src=im.src;big.alt=im.alt;big.style.width="min(86vw, "+Math.max(620,im.naturalWidth)+"px)";
 modal.querySelector("p").textContent=b.nextElementSibling.textContent;
 modal.showModal();
});
modal.querySelector("button").addEventListener("click",()=>modal.close());
modal.addEventListener("click",e=>{if(e.target===modal)modal.close()});
const links=[...document.querySelectorAll("nav a")];
function watch(){const s=links.filter(a=>document.querySelector(a.hash).getBoundingClientRect().top<130).pop()||links[0];
 links.forEach(a=>a.classList.toggle("hot",a===s))}
addEventListener("scroll",watch,{passive:true});watch();
"""


def render():
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Four clues to an Indus transaction</title><style>{STYLE}</style></head>
<body id="top"><header><div class="eyebrow">Field notes &nbsp; / &nbsp; 13 December 2026</div>
<h1>Four clues to an Indus transaction</h1>
<p>What could a reader recognize on a seal, a jar or a small tablet? Start with an account we can read.
Then follow a broken edge, a group of strokes and a pair of figures. Select any image to inspect it.</p></header>
<nav aria-label="Four investigations"><div><a href="#grain"><span>01</span>Girsu</a>
<a href="#jar"><span>02</span>Oman</a><a href="#rod"><span>03</span>Figures</a>
<a href="#routes"><span>04</span>Routes</a></div></nav>
<main><section id="grain"><div class="num">01 &nbsp; / &nbsp; Girsu · Šulgi year 40</div>
<h2>One more document?</h2>
<p class="lead">Ur-dam’s count rises from two to three. The additional grain exactly covers a deficit in the other account.</p>
<div class="feature">{picture('g','<b>Columbia CULC 200.</b> Views of one tablet. CDLI P123177.','Girsu clay tablet, obverse, edges and reverse','black')}
<div><p>Read across the two versions of the grain account. Quantities are in sila. The Columbia ration amount follows the revised edition and is inferred from the figures.</p>
<table><thead><tr><th>Entry</th><th>BM 026968</th><th>Columbia</th></tr></thead><tbody>
<tr><td>Ur-dam’s count</td><td>2</td><td>3</td></tr><tr><td>Ration component</td><td>51,210</td><td>57,007</td></tr>
<tr><td>Ur-Lamma’s count</td><td>3</td><td>3</td></tr><tr><td>Ur-Lamma’s grain</td><td>79,615</td><td>79,615</td></tr></tbody></table>
<div class="math">57,007 − 51,210 = 5,797 sila</div>
<p>Ur-Lamma, identified as <i>dumu me-luh-ha</i>, keeps the same quantity and count in both versions.
An additional supporting tablet could explain Ur-dam’s change. The search has yet to identify it.</p>
{report('girsu','Follow the arithmetic and editions')}</div></div></section>
<section id="jar"><div class="num">02 &nbsp; / &nbsp; Ra’s al-Jinz · Southern Compound</div>
<h2>Where the jar breaks</h2>
<p class="lead">Start with the loop on the right, then the angular middle and the branching group cut by the left edge.
Those three shapes tie the photograph to a drawing of DA 10115.</p>
<div class="two">{picture('pot','<b>Photograph.</b> Oman National Museum, reproduced by Frenez, fig. 35.2b. The caption names Building II, room 18.','incised pottery fragment with missing left edge','black')}
{picture('line','<b>Drawing.</b> Cleuziou and colleagues, 1994, fig. 4. The accompanying record identifies Building I, room 12.','published enlargement of incisions on the Omani vessel')}</div>
<div class="append"><div><h3>Could a fourth sign fit?</h3><p>Extend either observed spacing one step to the left. Both projected centres fall beyond the surviving clay.
The break could hide another group. It gives us no reliable shape to restore.</p>
<p>Both buildings belong to the same compound. The room discrepancy remains open.</p>{report('oman','Check the edge measurements')}</div>
{picture('edge','<b>Measured boundary.</b> Positions projected from the two observed gaps. The coloured points are estimates.','diagram of the broken edge and projected group centres')}</div></section>
<section id="rod"><div class="num">03 &nbsp; / &nbsp; Mohenjo-daro and Harappa</div>
<h2>Count the strokes beside the angle</h2>
<p class="lead">The rolled impression of the ivory rod shows four free marks. Follow the two sloping arms to their meeting point before counting the parallel strokes on the right.</p>
<div class="two pieces">{picture('rod','<b>Rod M-2104.</b> Marshall, plate CXIV, no. 532. The rod is above its rolled impression, both turned clockwise.','rod VS 875 and its rolled impression')}
{picture('offer','<b>Tablet M-478 A.</b> CISI I, p. 115. At right a bent figure faces one V-like form. A second V stands beside the four marks.','tablet with a figure and four marks beside a second V')}</div>
<p>Mahadevan printed four strokes in 1977. The Helsinki edition printed three in 1979. The plate favours four.
Connecting the rod with tablet H-1917 still requires treating the short and tall marks as equivalent and omitting a final comb. A photograph of H-1917 remains the missing check.</p>
<a class="more" href="{url(ROD)}">Toggle guides on both scans <span>↗</span></a>{report('figures','Review the competing readings')}</section>
<section id="routes"><div class="num">04 &nbsp; / &nbsp; Dholavira and the Gulf</div>
<h2>Two seals from the same town</h2>
<p class="lead">A paired human form appears in the catalogue for both seals. It is easiest to inspect at the left of the square die.
The circular seal is damaged, and the excavator and the catalogue count its signs differently.</p>
<div class="seals">{picture('round','<b>Likely accession 50395.</b> Face, back and profile of the round seal. Lower Town, grid 35 × 13 × 4. Bisht, p. 298, entry 176.','three views of the round Dholavira seal with a scale','black')}
{picture('square','<b>Likely accession 22198.</b> Square unicorn seal, grid 58 × 51 × 1. Bisht, p. 284, entry 109.','square Dholavira seal with two joined figures above a unicorn')}</div>
<p>On the square seals from Kish and Gonur, six of seven neighbouring sign pairs on each recur in the South Asian seal sample.
The six round seals abroad share only one of 25 pairs. Much of the contrast follows from the signs available on those seals.</p>
{report('routes','Open the route study and excavation register')}
<div class="strip"><h3>Could the mark above the bull be a name?</h3>
<p>These are three views of a single candidate. The proposed Linear Elamite reading <i>Zaširi</i> depends on the direction of reading.
The searches found no exact independent cuneiform spelling.</p>
<div class="three">{picture('seal','<b>Seal photograph.</b> Liège Hatamti, inscription V.','circular bull seal in the Hatamti collection')}
{picture('pen','<b>Catalogue drawing.</b> CDLI P247651. Compare the three shapes above the animal.','CDLI drawing of the same seal')}
{picture('read','<b>Proposed reading.</b> Liège Hatamti. Here V labels an inscription in the edition.','Hatamti sign diagram and proposed name')}</div></div></section></main>
<footer><p>Local research copy. The images retain their respective rights and are shown at different scales.
The object records and calculations are linked in each section. Proposed interpretations remain open.</p>
<a href="#top">Return to the beginning ↑</a></footer>
<dialog aria-label="Enlarged source"><button type="button">Close ×</button><img alt=""><p></p></dialog>
<script>{SCRIPT}</script></body></html>"""


if __name__ == '__main__':
    images = assets()
    content = render().encode('utf8')
    if '--check' in sys.argv:
        assert TARGET.read_bytes() == content, TARGET
    else:
        with TARGET.open('xb') as fp:
            fp.write(content)
    print(TARGET.resolve(), len(content), sha256(content).hexdigest())
