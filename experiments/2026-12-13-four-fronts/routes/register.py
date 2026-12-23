"""Find Dholavira accession candidates from two tables in Bisht 2015, ignoring sign strings."""
import re,fitz
from collections import Counter,defaultdict
from decimal import Decimal
from dholavira import REPORT,URL
from analyse import ROOT,HERE,RAW,REGIONS,load,sign,dump,digest,ok,write

REVIEW={'4247.1':'50395','2180.1':'22198','4182.1':'4341','4229.1':'24820'}
FOLLOW={'4161.1':(12,'southwest corner of the built-up area, no grid'),
        '4177.1':(47,'East Reservoir depth -740 cm distinguishes two rows'),
        '4191.1':(72,'10.079 printed vs 10.07, 18.0 and 7.98 agree'),
        '4175.1':(118,'24x24 printed vs 24.24, 24.86 and 6.65 agree'),
        '4265.1':(191,'first two extents reversed, 4.23 and depth agree')}


def grid(s):
    return re.sub(r'\s+','',s).rstrip('-').lower().replace('×','x')


def sizes(s):
    return [Decimal(v) for v in re.findall(r'\d+(?:\.\d+)?',s)]


def entries(p,stage):
    words=[w for w in p.get_text('words') if not (
        w[4]==str(p.number+1-17) and w[1]>p.rect.height-60 and abs(w[0]-p.rect.width/2)<20)]
    anchors=[w for w in words if w[0]<(60 if stage else 90) and re.fullmatch(r'\d+\.',w[4])]
    for x,nxt in zip(anchors,anchors[1:]+[None]):
        row=[w for w in words if x[1]-2<=w[1]<(nxt[1]-2 if nxt else p.rect.height-26)]
        def col(a,b):return ' '.join(w[4] for w in row if a<=w[0]<b)
        acc=col(60,116) if stage else col(90,141)
        nums=re.findall(r'\d+',acc)
        item=dict(page=p.number+1,entry=int(x[4][:-1]),acc=nums[0] if len(nums)==1 else '')
        if stage:
            item.update(grid=grid(col(116,202)),dims=sizes(col(342,458)),stage=col(685,730))
        yield item


def extract():
    with fitz.open(REPORT) as pdf:
        stage=[x for j in range(263,275) for x in entries(pdf[j],True)]
        photos=[x for j in range(276,324) for x in entries(pdf[j],False)]
    return stage,photos


def main():
    stage,photos=extract()
    for entries_ in (stage,photos):
        assert len(entries_)==225
        assert {x['entry'] for x in entries_}==set(range(1,226))
    count=Counter(x['acc'] for x in stage)
    desc=defaultdict(list)
    for x in photos:
        if x['acc']:desc[x['acc']].append(x)
    assert len(count)==len(desc)==225 and set(desc)==set(count)
    rows=load()
    selected=[x for x in rows if x['site']=='Dholavira' and x['object_type'].startswith('SEAL')]
    def normalized(t):return t.replace('.','x').replace('xx','x')
    cases=[]
    for r in selected:
        key=r['record_id']
        md=r['metadata']
        g=grid(md['block-house'])
        h,v=sizes(md['h']),sizes(md['v'])
        dim=[h[0],v[0]] if h and v else []
        if key=='4247.1':dim=[Decimal('21.27'),Decimal('6.27')]
        match=[a for a in stage if g and a['grid']==g]
        hits=[a for a in match if dim and dim==a['dims'][:2]]
        alt=[a for a in stage if dim and dim==a['dims'][:2] and
             (normalized(g)==normalized(a['grid']) or (not g and a['grid']=='surface'))]
        named=md['excavation-idno']
        choice=None
        if named!='-':
            method='existing identifier'
            if named.startswith('DHR'):
                anchors=[a for a in stage if a['acc']==re.sub(r'\D','',named)]
                if len(anchors)==1:choice=anchors[0]
        elif len(hits)==1:
            method='grid and two measures'
            choice=hits[0]
        elif len(alt)==1 and sizes(md['th']) and alt[0]['dims'][2:3]==sizes(md['th'])[:1]:
            method='surface and three measures' if not g else 'normalized grid and three measures'
            choice=alt[0]
        elif key in FOLLOW:
            method='context lead'
            choice,=[a for a in stage if a['entry']==FOLLOW[key][0]]
        elif len(match)==1 and not dim:
            method='grid only'
            choice=match[0]
        else:method='unresolved'
        if key in REVIEW:
            choice,=[a for a in match if a['acc']==REVIEW[key]]
            assert (not dim or not choice['dims'] or choice in hits)
            method='plate reviewed'
        item=dict(id=key,method=method,grid_candidates=[x['entry'] for x in match],
                  dimension_matches=[x['entry'] for x in hits])
        if key in FOLLOW:item['basis']=FOLLOW[key][1]
        if choice and choice['acc'] and count[choice['acc']]==1 and len(desc[choice['acc']])==1:
            source,=desc[choice['acc']]
            item.update(accession=choice['acc'],stage_list_pdf=choice['page'],stage_row=choice['entry'],
                details_pdf=source['page'],details_entry=source['entry'])
        elif named=='-':item['method']='unresolved'
        cases.append(item)
    collisions=Counter(x['accession'] for x in cases if 'accession' in x)
    for x in cases:
        if collisions[x.get('accession')]>1:x['method']='collision'
    counts=Counter(x['method'] for x in cases)
    codes={c['accession']:c for c in cases if 'accession' in c and c['method']!='collision'}
    table=['accession,stage_pdf,stage_row,details_pdf,details_entry,lipi_face,link_basis']
    for x in stage:
        a=x['acc']
        other,=desc[a]
        c=codes.get(a,{})
        table.append(','.join(map(str,[a,x['page'],x['entry'],other['page'],other['entry'],
                                         c.get('id',''),c.get('method','')])))
    write(HERE/'dholavira-index-v1.csv','\n'.join(table)+'\n')
    ending=('590','390','740')
    core=[r for r in rows if r['region'] in REGIONS and ok(r) and r['object_type'].startswith('SEAL')]
    details={'scope':'exposed Dholavira SEAL* faces only, candidate catalogue links',
        'reference':URL,'face_counts':dict(counts),'stage_rows':len(stage),'details_rows':len(photos),
        'stage_unread': [x['entry'] for x in stage if not x['acc']],
        'details_unread': [x['entry'] for x in photos if not x['acc']],
        'unique_links_between_tables':sum(n==1 and len(desc[a])==1 for a,n in count.items() if a),
        'cases':cases,'suffix':{'end':' '.join(ending),'full_pool':[r['record_id'] for r in rows if sign(r)[-3:]==ending],
         'reference_texts':len({sign(r) for r in core if sign(r)[-3:]==ending}),
         'eight_sign_references':len({sign(r) for r in core if len(sign(r))==8}),
         'eight_with_ending':[r['record_id'] for r in core if len(sign(r))==8 and sign(r)[-3:]==ending]},
        'hashes':{f.relative_to(ROOT).as_posix():digest(f) for f in
            [REPORT,HERE/'register.py',RAW/'kenoyer1997.pdf',RAW/'kenoyer1997.acq.json']}}
    dump(HERE/'register-v1.json',details)
    print(counts,details['unique_links_between_tables'],details['stage_unread'],details['details_unread'])
    print({k:v for k,v in details['suffix'].items() if k!='full_pool'})


if __name__=='__main__':main()
