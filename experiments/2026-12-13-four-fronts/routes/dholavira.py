"""Post-outcome geography check, within-town contrast and two Dholavira accession joins."""
import fitz
from collections import Counter,defaultdict
from analyse import ROOT,HERE,RAW,FIG,REGIONS,SQUARE,ROUND,sign,load,ok,digest,dump
from witnesses import edges,read

REPORT=ROOT/'data/raw/2026-10-21-town-orientations-verification/dating/dholavira2015.pdf'
OCR=ROOT/'data/raw/2026-10-06-evidence-census/sites-deep/b-gujarat-kutch-maharashtra/DHOLAVIRA2015.txt'
URL='https://archive.org/download/dholavirareportpreliminaryjan2015_860_K/Dholavira%20Report%20%28preliminary%2C%20Jan%202015%29.pdf'


def audit():
    index={r['record_id']:r for r in load()}
    matrix=defaultdict(Counter)
    closure=read(RAW/'closure.json')
    for group in read(RAW/'objects.json'):
        rs=[index[k] for k in closure[group['component']]]
        core={r['region'] in REGIONS for r in rs}
        location='mixed' if len(core)>1 else ('home' if True in core else 'outside')
        shape='round' if group['properties']['round'] else 'square'
        s=matrix[location+'_'+shape]
        s['groups']+=1
        s['with_figure']+=int(bool(set(group['signs'])&FIG))
    assert digest(REPORT)=='f1c23210b95c17ea68650522ca2b7f7ecd7503078d9dede6fbfec6bfe4fad374'
    study={}
    with fitz.open(REPORT) as pdf:
        for code,acc,grid,p1,p2,ref in [
                ('4247.1','50395','35x13x4',272,315,3861),
                ('2180.1','22198','58x51x1',264,301,1039)]:
            r=index[code]
            assert r['site']=='Dholavira' and r['metadata']['excavation-idno']=='-'
            assert grid==r['metadata']['block-house'].replace(' ','').rstrip('-')
            assert [v['record_id'] for v in index.values() if v['site']==r['site'] and
                    v['metadata']['block-house']==r['metadata']['block-house']]==[code]
            tab=pdf[p1-1]
            y=tab.search_for(acc)[0].y0
            row=' '.join(tab.get_text(clip=(24,y-2,755,y+26)).split())
            assert acc in row and grid in row and (('21.27' in row and 'Lower Town' in row and '6.27' in row)
                 if acc=='50395' else 'Unicorn' in row)
            photo=pdf[p2-1]
            pos=photo.search_for(acc)[0]
            assert any(pos.y0<=box.y1 and pos.y1>=box.y0 for box in photo.get_image_rects(ref))
            other=[q for q in index.values() if q['region'] in REGIONS and q['site']!='Dholavira'
                   and ok(q) and q['object_type'].startswith('SEAL')]
            result={'accession':acc,'grid':grid,'table_pdf':p1,'photo_pdf':p2,'xref':ref,
                    'outside_town':{' '.join(e):[s['record_id'] for s in other if e in edges(s)] for e in edges(r)}}
            if acc=='50395':
                assert pdf[252].get_image_rects(ref) and '8.15' in pdf[252].get_text()
                result.update(reused_photo_pdf=253,stage='V',stratum=1,area='Lower Town',
                    diameter_mm=21.27,thickness_mm=[6.27,7.70],report_positions=5,catalogue_positions=len(sign(r)))
            else:result.update(stage=None,context='section cutting',motif='unicorn')
            study[code]=result
    return dict(geography=dict(matrix),joins=study,source=URL,hashes={p.relative_to(ROOT).as_posix():digest(p)
                for p in [REPORT,OCR,HERE/'dholavira.py',RAW/'closure.json',RAW/'objects.json']})


if __name__=='__main__':
    data=audit()
    dump(HERE/'dholavira-v1.json',data)
    print(data['geography'],data['joins'])
