"""Enumerate comparable local pairs after noticing the shared block. No significance test."""
import csv
import itertools
from collections import Counter,defaultdict
from compare import INPUT,ROOT,HERE,EXCLUDE,save,signs
import hashlib
import json
import re

TABLE=ROOT/'experiments/2026-10-13-mackay-marshall-tables/run-2026-10-13/join-table.csv'


def address(row):
    block=re.match(r'^Block ([0-9]+[A-Z]?)(?:,|$)',row['locus'])
    if not block:
        return None
    house=re.match(r'^Block [0-9]+[A-Z]?, House ([IVXL]+)(?:,|$)',row['locus'])
    return block[1], house[1] if house else None


def panel(a,b):
    pairs=[(x,y) for x,y in itertools.product(a,b) if x['record_id']!=y['record_id']]
    block=[(x,y) for x,y in pairs if x['block']==y['block']]
    known=[(x,y) for x,y in pairs if x['house'] and y['house']]
    house=[(x,y) for x,y in known if (x['block'],x['house'])==(y['block'],y['house'])]
    # Cross-check block counts from marginals.
    c,d=Counter(x['block'] for x in a),Counter(y['block'] for y in b)
    same_ids={x['record_id'] for x in a}&{y['record_id'] for y in b}
    assert len(block)==sum(c[k]*d[k] for k in c)-len(same_ids)
    return dict(left_pool=len(a),right_pool=len(b),ordered_pairs=len(pairs),
                same_block=len(block),both_houses_known=len(known),same_block_and_house=len(house))


def main():
    base={r['record_id']:r for r in map(json.loads,INPUT.read_bytes().splitlines()) if r['record_id'] not in EXCLUDE}
    with TABLE.open(encoding='utf-8-sig',newline='') as src:
        rows=list(csv.DictReader(src))
    keep={}
    duplicates=[]
    for row in rows:
        if (row['source'],row['area'],row['disposition'])!=('mackay1938','DK','exact'):
            continue
        k=row['lipi_family_id']+'.1'
        r=base.get(k)
        if not r or not r['clean_rtl_singleline'] or not r['object_type'].startswith('SEAL:'):
            continue
        loc=address(row)
        if loc is None:
            continue
        if k in keep:
            assert loc==(keep[k]['block'],keep[k]['house'])
            duplicates.append(k)
            continue
        keep[k]=dict(r,block=loc[0],house=loc[1],locus=row['locus'],level=row['level_ft'],
                     field=row['field_no'],printed_page=row['printed_page'],number=row['catalogue_no'])
    pool=list(keep.values())
    matched={}
    for k,q in [('A',signs(base['3872.2'])),('B',signs(base['3872.1'])),('last3_B',signs(base['3872.1'])[-3:])]:
        matched[k]=[{f:r[f] for f in ['record_id','source_cisi','field','printed_page','number','locus','level','length']}
                    for r in pool if signs(r)[-len(q):]==q]
    conditions={}
    for label,flt in [('all',lambda r:True),('square',lambda r:r['object_type']=='SEAL:S'),
                      ('square_unicorn',lambda r:r['object_type']=='SEAL:S' and r['symbol'].startswith('Bull1'))]:
        basic=[r for r in pool if flt(r) and signs(r)[-1]=='740']
        lengths={i:[r for r in basic if len(signs(r))==i] for i in (3,4,5,8)}
        conditions[label]={'any_length':panel(basic,basic),'3_vs_8':panel(lengths[3],lengths[8]),
            '4_vs_8':panel(lengths[4],lengths[8]),
            'given_M56':panel(lengths[3],[keep['2584.1']]),
            'all_A_lengths_vs_8':panel(lengths[3]+lengths[4]+lengths[5],lengths[8])}
    tags=defaultdict(list)
    for r in base.values():
        if r['clean_rtl_singleline'] and r['length']>=3 and r['object_type'].startswith('TAG'):
            tags[r['object_family_id']].append(signs(r))
    out=dict(table_sha256=hashlib.sha256(TABLE.read_bytes()).hexdigest(),unique_first_faces=len(pool),
             duplicate_joins=duplicates,block_counts=Counter(r['block'] for r in pool),
             match_lists=matched,controls=conditions,tag_families=len(tags),
             multi_tag_families={k:len(set(v)) for k,v in tags.items() if len(v)>1})
    assert len(matched['B'])==1 and set(t['source_cisi'] for t in matched['A'])=={'M-98','M-1777','M-1708'}
    assert len({keep[x]['block'] for x in ('2584.1','2324.1','2625.1')})==1
    save(HERE/'findspots.json',out)


if __name__=='__main__':
    main()
