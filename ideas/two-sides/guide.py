"""Build a local illustrated comparison. All images remain on the data drive."""
from pathlib import Path
import json
import os
from urllib.parse import quote
import html
import fitz
from study import ROOT, HERE, LOCAL, save, digest

LIB=ROOT/'research/literature/sources'
RAW=ROOT/'data/raw'
PHOTOS=ROOT/'data/lipi/public/seal_images'
FONT=ROOT/'data/lipi/src/assets/fonts/indus-font.woff2'
VATS=LIB/'vats_1940_govscan_18220.pdf'
HELSINKI=ROOT/'research/corpus/primary/koskenniemi_parpola1979.pdf'
C1=LIB/'joshi_parpola_1987_cisi1.pdf'
C2=RAW/'2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/cisi2-archive.pdf'
DALES=RAW/'2026-10-21-town-axes/dating/harappa/dales1991summaries.pdf'
MK=RAW/'2026-10-02-source-recovery/physical-views/harappa1997-new-perspectives.pdf'
MUK=LIB/'mukhopadhyay_2023.pdf'
USED=set()


def use(p):
    assert p.is_file(), p
    USED.add(p)
    return quote(os.path.relpath(p.resolve(),LOCAL.resolve()).replace('\\','/'),safe='/-.') 


def link(src,n,caption):
    return f'<a target="_blank" href="{use(src)}#page={n}">{caption}</a>'


def crop(src,page,bbox,width,name):
    use(src)
    out=LOCAL/(name+'.png')
    if not out.exists():
        box=fitz.Rect(bbox)
        with fitz.open(src) as doc:
            doc[page-1].get_pixmap(matrix=fitz.Matrix(width/box.width,width/box.width),clip=box).save(str(out))
    return out


def figure(p,caption):
    u=use(p)
    c=html.escape(caption)
    return f'<figure><a href="{u}" target="_blank"><img src="{u}" alt="{c}"></a><figcaption>{c}</figcaption></figure>'


def photo(stem,caption):
    return figure(PHOTOS/(stem+'.jpg'),caption)


def block(stem, side, label):
    return photo('H-'+str(stem)+'_'+side,label)


def main():
    assert '2026-12-13-two-sides'==LOCAL.name
    assert LOCAL.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    LOCAL.mkdir(exist_ok=True)
    data=json.loads((HERE/'tablets.json').read_text(encoding='utf8'))
    rings=[r for r in data['ring_audit'] if r['rings'] is not None]
    original=crop(DALES,76,[289,418,512,477],1000,'token-1572')
    prior=crop(MUK,19,[270,451,513,591],750,'fig16c')
    f4086=crop(HELSINKI,111,[43,642,228,725],820,'fish4086')
    ropar=crop(HELSINKI,119,[58,520,294,677],720,'fish8202')
    old=RAW/'2026-12-13-seven-jar/vats086.png'
    v86=crop(LIB/'vats_1940_govscan_9842.pdf',184,[426,450,502,555],372,'plate86')
    assert digest(old)==digest(v86)
    short=crop(MK,22,[324,375,487,438],660,'H94-2247')
    long=crop(C1,253,[38,433,149,536],450,'H-248')
    two=crop(VATS,379,[162,514,630,560],980,'Vats-2642')
    four=crop(VATS,381,[113,274,581,338],980,'Vats-2648')
    pages={
        'FONT':use(FONT),
        'ANCHOR':figure(original,'H-1862 · Both sides of H90-1572/3000-1, drawn by the excavation team.'),
        'DALES':link(DALES,76,'Dales and Kenoyer, p. 260, fig. 13.53e'),
        'PRIOR':figure(prior,'Mukhopadhyay’s proposal, figure 16c. The blue labels give her interpretation.'),
        'CITE':link(MUK,19,'Figure 16')+' · '+link(MUK,26,'Argument on p. 26'),
        'MATRIX':''.join('<div class="triple">'+block(n,'A','H-'+str(n)+' · First view')+
             block(n,'B',str(k)+' tall strokes')+block(n,'C',str(m)+' rings')+'</div>'
             for n,k,m in [(353,3,3),(362,2,2),(361,2,3),(982,4,3)]),
        'RINGS':''.join('<div>'+photo(r['id']+'_C',r['id']+' · '+str(r['rings'])+' rings')+
                photo(r['id']+'_B',str(r['strokes'])+' strokes')+'</div>' for r in rings),
        'RINGS2':photo('H-983_C_bis','H-983 · The alternate view helps resolve the third ring.'),
        'PAIR':''.join('<div>'+block(o,'A','H-'+str(o)+' · '+str(f))+block(o,'B',str(n)+' strokes beside the V')+'</div>'
                       for o,f,n in [(962,'2642',2),(353,'1348',3),(313,'2648',4)]),
        'LOCI':figure(two,'Field 2642 · middle row, Vats p. 350.')+figure(four,'Field 2648 · Vats p. 352.'),
        'VATS':link(VATS,379,'Field 2642')+' · '+link(VATS,381,'Field 2648')+' · '+link(C1,407,'H-313')+' · '+link(C2,479,'H-962'),
        'ROUND':figure(short,'H-1922 · Two. Meadow and Kenoyer, fig. 11.12, H94-2247.')+
                  figure(long,'H-248 · Three. CISI I, p. 217, side B.'),
        'ROUNDLINKS':link(MK,22,'H94-2247 drawing')+' · '+link(MK,31,'Published comparison')+' · '+link(C1,253,'Both sides of H-248'),
        'PRISM':''.join(block(355,x,caption) for x,caption in zip('ABC',['H-355 · Main text','Side B · Three and V','Side C · Three and V again'])),
        'OTHER':''.join(photo(k,label) for k,label in [('H-702_A','H-702 · First text'),('H-702_B','H-702 · Stroke group'),('H-706_A','H-706 · Joined text'),('H-787_A','H-787 · Joined group on a single side'),('H-987_A','H-987 · Compare the first text'),('H-987_C','H-987 · Compare the strokes')]),
        'SIGNS':figure(f4086,'Helsinki 4086 above 1369. Compare the fish between the two small strokes and the ovals.')+
                figure(ropar,'Helsinki 2087, 8202B and 2406. Look for a bar through the fish or a cap above it.'),
        'REFERENCE':link(HELSINKI,111,'Helsinki, p. 110')+' · '+link(HELSINKI,119,'Ropar, p. 118')+' · '+link(ROOT/'research/corpus/primary/koskenniemi_parpola1982.pdf',44,'Concordance, no. 4086'),
        'FIX':figure(v86,'Vats 86 · Plate LXXXVIII')+photo('H-57_imp_a','H-57 · Compare the right edge and the animal.'),
        'SEALS':''.join(photo(k+'_imp_a',cap) for k,cap in [('M-50','M-50 · Read from the right. Seven short strokes follow three tall ones.'),('M-714','M-714 · A second example with a different fish.'),('M-355','M-355 · Five tall strokes in a row. The split into three and two is an interpretation.')]),
        'BREAKS':photo('M-39_imp_a','M-39 · The left edge of the impression is broken.')+
                 photo('H-769_A','H-769 · A short fragment. The catalogue marks a break beside 705.'),
    }
    s=(HERE/'guide.html.in').read_text(encoding='utf8')
    for k,v in pages.items():
        assert '{{'+k+'}}' in s,k
        s=s.replace('{{'+k+'}}',v)
    assert '{{' not in s
    dest=LOCAL/'read.html'
    if not dest.exists():
        with dest.open('x',encoding='utf8',newline='\n') as out:
            out.write(s)
    assert dest.read_text(encoding='utf8')==s
    sources=sorted(p for p in USED if p.parent!=LOCAL)
    save('sources.json',dict(local_guide=dest.relative_to(ROOT).as_posix(),physical=str(dest.resolve()),
              local_inputs={p.relative_to(ROOT).as_posix():digest(p) for p in sources},
              additional_renders='data/raw/2026-12-13-paired-harappa/', new_raw_sources=0))


if __name__=='__main__':
    main()
