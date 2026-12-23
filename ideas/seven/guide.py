"""Build the private photo guide using the catalogues held on this machine."""
import hashlib
import html
import json
import os
from pathlib import Path
import subprocess
from urllib.parse import quote
from compare import ROOT,LOCAL,HERE,save
import fitz

PHOTOS=ROOT/'data/lipi/public/seal_images'
JARS=LOCAL/'halim-vidale-1984.pdf'
ROPAR=LOCAL/'ropar-copy.pdf'
SURVEY=LOCAL/'survey.pdf'
VATS=ROOT/'research/literature/sources/vats_1940_govscan_9842.pdf'
HELSINKI=ROOT/'research/corpus/primary/koskenniemi_parpola1979.pdf'
MK=ROOT/'data/raw/2026-10-13-mackay-marshall-tables/mackay1938/mackay1938_vol1_dli70071.pdf'
PLATES=ROOT/'data/raw/2026-10-21-town-axes/plan-B/downloads/mackay1938_vol2.pdf'
BOOK3=ROOT/'data/raw/2026-10-21-town-axes/plan-B/downloads/marshall1931_vol3.pdf'
OLD=ROOT/'data/raw/2026-12-13-embedded-endings/platecheck/mackay-214.png'
used=set()
urls={JARS:'https://ignca.gov.in/Asi_data/74331.pdf',
      ROPAR:'https://ncertbooks.solutions/wp-content/uploads/2020/01/lehs101.pdf',
      SURVEY:'https://ignca.gov.in/Asi_data/86221.pdf'}


def url(path):
    used.add(path)
    try:
        return quote(os.path.relpath(path.resolve(),LOCAL.resolve()).replace('\\','/'),safe='/-.')
    except ValueError:  # Windows volumes need an absolute file URL.
        return path.resolve().as_uri()


def page(src,n,label):
    return f'<a href="{url(src)}#page={n}" target="_blank">{html.escape(label)}</a>'


def img(path,caption,cls=''):
    return f'<figure class="{cls}"><a href="{url(path)}" target="_blank"><img alt="{html.escape(caption)}" src="{url(path)}"></a><figcaption>{html.escape(caption)}</figcaption></figure>'


def crop(file,pg,coords,slug,width):
    used.add(file)
    dest=LOCAL/(slug+'.png')
    if not dest.exists():
        with fitz.open(file) as doc:
            bb=fitz.Rect(coords)
            doc[pg-1].get_pixmap(matrix=fitz.Matrix(width/bb.width,width/bb.width),clip=bb).save(str(dest))
    return dest


def poppler(file,n,width,clip=None,stem=None):
    used.add(file)
    stem=stem or file.stem+'-'+str(n)
    dest=LOCAL/(stem+'.png')
    if not dest.exists():
        box=[] if clip is None else [value for k,v in zip(['-x','-y','-W','-H'],clip) for value in (k,str(v))]
        subprocess.run(['pdftoppm','-png','-singlefile','-f',str(n),'-l',str(n),'-scale-to-x',str(width),
                        '-scale-to-y','-1',*box,str(file),str(LOCAL/stem)],check=True)
    return dest


def main():
    rop=poppler(ROPAR,15,3150,[1960,1500,860,650],'ropar-fig1-22')
    faces=crop(BOOK3,202,[418,235,528,367],'seal435-440',545)
    kp1=crop(HELSINKI,116,[45,325,290,415],'kp-2214',500)
    kp2=crop(HELSINKI,119,[45,582,290,678],'kp-8202b',500)
    v119=crop(VATS,186,[78,270,161,363],'vats119',360)
    v457=crop(VATS,200,[392,392,459,480],'vats457',310)
    v086=crop(VATS,184,[426,450,502,555],'vats086',372)
    m608=crop(PLATES,210,[317,279,376,349],'mackay608',300)
    field=[crop(MK,pg,coords,name,w) for pg,coords,name,w in (
        (393,[138,205,605,311],'m12c',958),(399,[20,288,667,332],'m214',980),(405,[15,246,620,292],'m406',980))]
    images={k:poppler(JARS,k,770) for k in (78,81,89,90,91)}
    info=json.loads((HERE/'observations.json').read_text(encoding='utf8'))['figure59']
    rings=''.join(f'<circle cx="{x}" cy="{y}" r="10"/><text x="{x}" y="{y+4}">{i}</text>'
                  for i,(x,y) in enumerate(info['centres'],1))
    src=(HERE/'guide.html.in').read_text(encoding='utf8')
    inserts={
        'R':url(rop),'SOURCES':page(SURVEY,57,'Sharma, p. 41')+' · '+page(ROPAR,15,'NCERT, fig. 1.22'),
        'COLLATION':img(kp1,'Helsinki 1979, p. 115. Compare lines 2214 and 8202A.')+
                   img(kp2,'Helsinki 1979, p. 118. The four signs in line 8202B.'),
        'A':img(OLD,'M-1777 · Mackay 214. Three signs above the animal.')+
            img(PHOTOS/'M-98_imp_a.jpg','M-98 · The same ending with a curved sign in front.'),
        'B':img(PHOTOS/'M-56_imp_a.jpg','M-56 · The four signs at the left end of an eight-sign impression.')+
            img(PHOTOS/'M-217_imp_a.jpg','M-217 · Compare the last three signs. The opening fish differs.'),
        'LOCATIONS':''.join(img(f,label) for f,label in zip(field,['Mackay, p. 370, no. 12 · M-98',
                     'Mackay, p. 376, no. 214 · M-1777','Mackay, p. 382, no. 406 · M-56'])),
        'SHORT':img(PHOTOS/'M-578_A.jpg','M-578 · A tablet with seven strokes by the frame.')+
                img(m608,'M-1817 · Mackay 608. Compare the forked central sign.'),
        'LONG':img(PHOTOS/'M-776_imp_a.jpg','M-776 · Seven strokes in two rows beside the frame.')+
               img(v086,'Vats 86 · This is H-57. Our first guide mistakenly proposed it for H-1048.')+
               img(PHOTOS/'M-1152_imp_a.jpg','M-1152 · A clear fish, but the first sign at right differs.'),
        'COMPARE':page(VATS,184,'Vats, plate LXXXVIII')+' · '+page(PLATES,210,'Mackay, plate XCVIII'),
        'FISH':img(PHOTOS/'H-9_imp_a.jpg','H-9 · Seven strokes beside fish 220. Compare the fins.')+
               img(PHOTOS/'M-453_A.jpg','M-453 · A faience tablet with fish 220 in the position of 235 on M-1152.'),
        'MARSHALL':img(faces,'A 148 · Marshall 435 above and 440 below. The right side of 440 is blank.')+
                   page(BOOK3,202,'Marshall, plate CXIII'),
        'TWINS':img(PHOTOS/'M-728_imp_a.jpg','M-728 · Open outline. Compare the group of four over three.')+
                img(PHOTOS/'M-1138_imp_a.jpg','M-1138 · Inner angle with side strokes.'),
        'H':img(v119,'H-1051 · Vats 119, plate LXXXIX. The small strokes are hard to separate.')+
            img(v457,'H-296 · Vats 457, plate XCVI. Two faces.')+
            img(PHOTOS/'H-296_imp_a.jpg','H-296 · Worn long face. The catalogue supplies the segmentation.')+
            img(PHOTOS/'H-296_imp_b.jpg','H-296 · Three tall strokes and the V on the short face.'),
        'JAR':img(PHOTOS/'M-1383_A_2_.jpg','M-1383 · The impressed clay on jar E. Compare the broken upper edge on plate 6.'),
        'JARLINKS':' · '.join(page(JARS,n,label) for n,label in ((121,'Identification'),(124,'MN 82a'),(132,'Plate 6'),(89,'Seal drawing'))),
        'DEPOSIT':img(images[78],'Jar G · Last paragraph at right, printed p. 75.')+
                  img(images[81],'Jar E · Middle of right column, p. 78.'),
        'RINGS':rings,'DRAW':url(images[91]),'BASE':page(JARS,90,'Method on p. 87')+' · '+page(JARS,91,'Figures 59–61'),
    }
    for k,v in inserts.items():
        assert '{{'+k+'}}' in src,k
        src=src.replace('{{'+k+'}}',v)
    assert '{{' not in src
    dest=LOCAL/'read.html'
    if not dest.exists():
        with dest.open('x',encoding='utf8',newline='\n') as f:
            f.write(src)
    assert dest.read_text(encoding='utf8')==src
    records=[dict(logical=x.relative_to(ROOT).as_posix(),physical=str(x.resolve()),url=urls[x],
                  sha256=hashlib.sha256(x.read_bytes()).hexdigest(),bytes=x.stat().st_size) for x in urls]
    save(HERE/'sources.json',dict(acquired=records,local_guide=dest.relative_to(ROOT).as_posix(),
         hashes_of_held_sources={x.relative_to(ROOT).as_posix():hashlib.sha256(x.read_bytes()).hexdigest()
           for x in sorted(used) if x not in urls and x.parent!=LOCAL}))


if __name__=='__main__':
    main()
