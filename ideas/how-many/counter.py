"""Second pass after seeing Helsinki 3671. Preserve the earlier prediction."""
from collections import Counter
from measure import ROOT, HERE, RAW, digest, families, label, load, sign, sys, tally, json

EXTRA = {
    'helsinki79': ROOT/'research/corpus/primary/koskenniemi_parpola1979.pdf',
    'helsinki80': ROOT/'research/corpus/primary/koskenniemi_parpola1980.pdf',
    'dales': RAW/'2026-10-21-town-axes/dating/harappa/dales1991summaries.pdf',
}


def main():
    rows = load()
    fams = families(rows)
    pattern = ('255','435')
    hits = []
    five = []
    other = []
    for r in rows:
        t = sign(r)
        if not any(t[i:i+2]==pattern for i in range(len(t))):
            continue
        record = dict(id=label(r),record=r['record_id'],site=r['site'],text=' '.join(t))
        if len(t)==5 and t[1:3]==pattern:
            five.append(record)
        if len(t)==4 and t[:2]==pattern:
            other.append(record)
        if r['site']=='Harappa' and r['object_type'].startswith('TAB:'):
            for f in fams[r['object_family_id']]:
                s=sign(f)
                n=tally(s) or tally(s[::-1])
                if n:
                    hits.append(dict(**record,opposite=' '.join(s),tally=n,
                        type=r['object_type'],material=r['metadata']['material'],
                        field=r['metadata']['excavation-idno'],condition=r['metadata']['condition']))
    # Sensitivity to shifted boundaries and to preserving the sign order on each face.
    windows = {}
    for length in (4,5,6,7):
        for pos in range(length-1):
            matched = [r for r in rows if len(sign(r))==length and sign(r)[pos:pos+2]==pattern]
            windows[f'{length}_positions_{pos+1}_{pos+2}'] = dict(faces=len(matched),
                Harappa=[label(r) for r in matched if r['site']=='Harappa'])
    result=dict(input_sha256={p.relative_to(ROOT).as_posix():digest(p) for p in
                    [*EXTRA.values(), HERE/'prediction.json']},
                five_positions_2_3=five, four_positions_1_2=other,
                Harappa_tablet_with_tally_either_order=hits, placement_sensitivity=windows,
                Harappa_by_order=dict(Counter('V first' if x['opposite'].startswith('700') else 'V last' for x in hits)))
    s=json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n'
    path=HERE/'counter.json'
    if '--check' in sys.argv:
        assert s==path.read_text(encoding='utf8')
        print('Reproduced the alternative reading search.')
    else:
        with path.open('x',encoding='utf8',newline='\n') as out:
            out.write(s)


if __name__=='__main__':
    main()
