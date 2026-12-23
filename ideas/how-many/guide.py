"""Render cited source pages into the private local folder. Requires PyMuPDF."""
import html
import json
import re
from pathlib import Path
import fitz
from measure import HERE, ROOT, LOCAL, SOURCES, LANDMARKS, digest
from counter import EXTRA

CROPS = {
    'oldtoken': ('helsinki79',59,[349,430,542,453],890),
    'oldmatch': ('helsinki79',55,[100,449,310,473],890),
    'double': ('helsinki79',103,[316,727,483,766],660),
    'rings': ('dales',65,[112,406,315,478],740),
    'fragment': ('cisi2',351,[192,402,373,471],720),
    'location': ('vats1',293,[77,135,481,238],910),
    'entry': ('vats1',294,[311,130,623,247],980),
    'list': ('vats1',93,[169,473,612,548],980),
    'token': ('vats2',208,[184,466,250,557],320),
    'nearby': ('cisi2',372,[200,145,370,207],768),
    'comparison': ('cisi1',260,[41,415,305,593],710),
    'split': ('cisi1',268,[123,575,467,785],710),
    'pot': ('cisi1',LANDMARKS['pdf_page'],LANDMARKS['clip'],812),
    'rim': ('cisi1',355,[250,45,553,220],660),
    'shoulder': ('cisi1',355,[55,282,548,560],830),
    'field': ('review',146,[135,133,489,319],792),
    'excavation': ('kalibangan',328,[95,111,500,736],590),
    'copper': ('kalibangan',234,[166,426,433,701],440),
}


def main():
    assert LOCAL.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    data=json.loads((HERE/'measurements.json').read_text(encoding='utf8'))
    sources=SOURCES | EXTRA
    hashes=data['input_hashes'] | json.loads((HERE/'counter.json').read_text(encoding='utf8'))['input_sha256']
    for src in sources.values():
        assert digest(src)==hashes[src.relative_to(ROOT).as_posix()]
    font=ROOT/'data/lipi/src/assets/fonts/indus-font.woff2'
    assert font.is_file()
    params = dict(FONT=font.as_uri(), REPORT=(HERE/'README.md').as_uri(),
                  GEO=json.dumps(data['geometry']), SUMMARY=json.dumps(data['strict']['summary']))
    for key,(source,page,clip,width) in CROPS.items():
        path = sources[source].resolve()
        image=LOCAL/('panel-'+key+'.png')
        rect=fitz.Rect(clip)
        scale=width/rect.width
        with fitz.open(path) as doc:
            doc[page-1].get_pixmap(matrix=fitz.Matrix(scale,scale),clip=rect).save(str(image))
        params[key.upper()]=image.name
        params[key.upper()+'PDF']=html.escape(path.as_uri())+'#page='+str(page)
    page = (HERE/'guide.html.in').read_text(encoding='utf8')
    page = re.sub(r'@@([A-Z]+)@@',lambda m:params[m[1]],page)
    assert '@@' not in page
    (LOCAL/'read.html').write_text(page,encoding='utf8',newline='\n')
    print((LOCAL/'read.html').resolve())


if __name__ == '__main__':
    main()
