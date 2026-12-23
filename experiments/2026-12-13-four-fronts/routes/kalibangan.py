"""Check the published Janabiyah and Kalibangan parallel at two levels of detail."""
from base64 import b64encode
import fitz
from analyse import HERE,ROOT,RAW,REGIONS,load,sign,digest,ok,dump,write
from witnesses import edges

IMG=ROOT/'data/lipi/public/seal_images'
ARTICLE=RAW.parent/'2026-12-13-six-oman/laursen.pdf'


def main():
    rows=load()
    refs=[r for r in rows if r['region'] in REGIONS and ok(r)]
    index={r['record_id']:r for r in rows}
    j=index['5232.1']
    assert sign(j)[-2:]==('099','055')
    cases={}
    for people in ('099','091'):
        for marks in ('055','056'):
            pair=people,marks
            rr=[r for r in refs if pair in edges(r)]
            cases[' '.join(pair)]=dict(faces=[r['source_cisi'] for r in rr],
                ids=[r['record_id'] for r in rr],types=len({sign(r) for r in rr}),
                seal_faces=sum(r['object_type'].startswith('SEAL') for r in rr))
    files=[ARTICLE,IMG/'M-798_A.jpg',*[IMG/f'K-{i}_A.jpg' for i in range(69,76)]]
    assert set(sign(index['2153.1']))&set(sign(index['3212.1']))=={'091','831'}
    with fitz.open(ARTICLE) as pdf:
        assert pdf[2].get_image_rects(10) and 'K-69' in pdf[3].get_text()
        drawing=pdf.extract_image(10)
    def figure(buf,title,kind='jpeg'):
        return '<figure><img alt="'+title+'" src="data:image/'+kind+';base64,'+b64encode(buf).decode()+'"><figcaption>'+title+'</figcaption></figure>'
    gallery="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The pair and the rows</title><style>body{background:#f7f3e9;color:#172f2e;font:18px/1.55 Georgia;margin:5vh auto;padding:0 5vw;max-width:900px}h1{line-height:1.1}figure{margin:10px auto}img{display:block;max-width:100%;margin:auto}figcaption{font:14px/1.5 system-ui;text-align:center;padding:10px 0}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:14px}a{color:#175856}</style>
<a href="read.html">Four clues</a><h1>The pair and the rows</h1>
<p>Look at the upper left of the first circle. On the worn Janabiyah impression the human forms meet rows of marks. Which strokes belong to which group? Compare the figures at the right of the rectangular impressions below.</p>"""
    gallery+=figure(drawing['image'],'Laursen 2010, fig. 1. Janabiyah at left and two Karzakan comparisons.',drawing['ext'])
    gallery+='<p>The readings coincide only if we group two forms of the figures and two forms of the rows. Eight catalogue entries then give one repeated text. K-156 has no image in this set.</p><div>'
    gallery+=''.join(figure(f.read_bytes(),'Kalibangan '+f.stem.split('_')[0]+', CISI I') for f in files[2:])
    gallery+=figure(files[1].read_bytes(),'Mohenjo-daro M-798, CISI II. The figures beside an oval on a square seal.')+'</div><p>Private comparison copy. Image rights remain with the sources. Sizes differ.</p></html>'
    write(RAW/'pair.html',gallery)
    dump(HERE/'pair-v1.json',dict(query='Janabiyah 5232.1 last adjacent position',cases=cases,
        hashes={f.relative_to(ROOT).as_posix():digest(f) for f in [*files,RAW/'pair.html',HERE/'kalibangan.py']}))
    print(cases)


if __name__=='__main__':main()
