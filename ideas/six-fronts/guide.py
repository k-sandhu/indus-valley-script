"""Build a private plate reader. All image snippets stay on the data drive."""
from pathlib import Path
from hashlib import sha256
from html import escape
import json, re
import fitz

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/'data/raw'
OUT=RAW/'2026-12-13-six-fronts'
TN=RAW/'2026-10-02-connections-and-priority/south-india'
SRC=dict(c1=ROOT/'research/literature/sources/joshi_parpola_1987_cisi1.pdf',
         c2=RAW/'2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/cisi2-archive.pdf',
         ma=RAW/'2026-10-21-town-axes/plan-A/downloads/marshall1931v3/48270.pdf',
         he=ROOT/'research/corpus/primary/koskenniemi_parpola1979.pdf',
         om=RAW/'2026-12-13-six-oman/oman-2019.pdf',
         no=RAW/'2026-12-13-six-north/francfort.pdf',
         v1=TN/'inscribed-potsherds-vol1-2026.pdf',v2=TN/'inscribed-potsherds-vol2-2026.pdf')

# PDF page and point coordinates. A clockwise turn puts the long rod horizontally.
CROPS={
    'offer':('c1',151,[19,46,245,128],0,'M-478 A · Mohenjo-daro. Look at the right edge, then the four cuts beside a second V.'),
    'rod':('ma',206,[329,615,408,772],90,'VS 875 · Marshall 532. The rod and a rolled impression, turned 90° together.'),
    'person':('c1',266,[142,46,238,249],0,'H-346 · Harappa. The figure touches the V.'),
    'kneel':('c2',375,[213,318,290,424],0,'H-940 · Harappa. The figure bends its legs.'),
    'kish':('he',78,[134,726,285,747],0,'Kish · Helsinki 9101. The five marks on the left recur below.'),
    'short':('he',46,[451,252,550,273],0,'M-94 · Helsinki 2594. The complete shorter text.'),
    'oman':('om',2,[228,274,551,529],0,'Ra’s al-Junayz · Frenez, fig. 35.2b. The proposed DA 10115 match.'),
    'north':('no',157,[387,531,543,692],0,'Shortughai · Francfort, pl. VIII C. A rhinoceros under two signs.'),
    'bull':('ma',194,[452,710,537,800],0,'M-1774 · Marshall 257. Unicorn, worn at right.'),
    'ele':('ma',200,[337,75,406,158],0,'M-1915 · Marshall 366. Elephant.'),
    'lothal':('c1',280,[39,239,193,435],0,'L-22 · Lothal. Impression of the unicorn seal.'),
    'backs':('c2',374,[201,336,351,425],0,'H-924 and H-925 · Harappa. Each written group has a count on the reverse.'),
    'sticks':('ma',206,[26,565,192,786],0,'M-2107 and M-2108 · Marshall 529 and 530. Two rods with their rolled impressions.'),
    'south':('v1',605,[293,496,520,626],0,'Korkai and Thulukarpatti · the proposed two uprights and V.'),
    'adc':('v1',607,[405,93,521,224],0,'Adichanallur · the proposed marks are faint.'),
    'seal':('v2',406,[74,78,520,288],0,'Anaikottai · a single bronze seal and its impression.'),
    'ports':('v2',702,[78,95,515,760],0,'Appendix plate 101 · Egypt, Oman and Thailand.'),
}


def main():
    assert OUT.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    font=ROOT/'data/lipi/src/assets/fonts/indus-font.woff2'
    assert font.is_file()
    x=json.loads((HERE/'crossings.json').read_bytes())
    assert len(x['rods']['matches']['both'])==1 and len(x['rods']['matches']['exact'])==0
    data=dict(font=font.as_uri(),notes=(HERE/'README.md').as_uri(),
              match=json.dumps({k:len(v) for k,v in x['rods']['matches'].items()}))
    manifest={}
    for key,path in SRC.items():
        manifest[key]=dict(path=str(path.resolve()),sha256=sha256(path.read_bytes()).hexdigest(),images={})
        with fitz.open(path) as doc:
            for slug,(src,p,bb,rotation,caption) in CROPS.items():
                if src!=key:continue
                rect=fitz.Rect(bb)
                scale=min(6,1080/(rect.height if rotation else rect.width))
                image=OUT/('plate-'+slug+'.png')
                pix=doc[p-1].get_pixmap(clip=rect,matrix=fitz.Matrix(scale,scale).prerotate(rotation))
                pix.save(str(image))
                manifest[key]['images'][slug]=dict(page=p,box=bb,rotation=rotation)
                data[slug]=(f'<figure class="{slug}"><a href="{escape(path.resolve().as_uri())}#page={p}" '
                            f'target="_blank" rel="noopener"><img src="{image.name}" alt="{escape(caption)}" '
                            f'width="{pix.width}" height="{pix.height}"></a><figcaption>{escape(caption)} '
                            f'<small>PDF {p} ↗</small></figcaption></figure>')
    page=re.sub(r'@@([a-z]+)@@',lambda m:data[m[1]],(HERE/'guide.html.in').read_text(encoding='utf8'))
    assert '@@' not in page
    (OUT/'plates.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    (OUT/'read.html').write_text(page,encoding='utf8',newline='\n')
    print((OUT/'read.html').resolve())


if __name__=='__main__':
    main()
