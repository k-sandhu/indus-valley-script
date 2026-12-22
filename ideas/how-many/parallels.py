"""Post-hoc checks on the two proposed readings. No new signs are assigned."""
from collections import Counter
from measure import HERE, families, json, label, load, sign, sys, tally


def main():
    rows = load()
    patterns = {}
    for mid in ('575','585','590'):
        matches = []
        baseline = Counter()
        for r in rows:
            t = sign(r)
            for i,x in enumerate(t):
                if x != mid:
                    continue
                after = t[i+1] if i+1<len(t) else '$'
                if i and t[i-1]=='017':
                    matches.append([label(r),r['record_id'],after])
                else:
                    baseline[after] += 1
        patterns[mid] = dict(after_seven=dict(Counter(x[2] for x in matches)),
                             other_total=baseline.total(),other_740=baseline['740'], instances=matches)

    matches = []
    terminal = []
    for f in families(rows).values():
        if f[0]['site']!='Harappa' or not f[0]['object_type'].startswith('TAB:'):
            continue
        ns = {tally(sign(q)) for q in f if tally(sign(q))}
        if len(ns)!=1:
            continue
        for q in f:
            t = sign(q)
            item = [label(q),q['record_id'],next(iter(ns)), ' '.join(t),q['metadata']['condition']]
            if t and t[0] in ('798','920'):
                matches.append(item)
            if '017' in t and t[-2:]==('740','400'):
                terminal.append(item)
    slots = {r['record_id']:[label(r),r['metadata']['excavation-idno'],' '.join(sign(r))]
             for r in rows if r['site']=='Harappa' and r['metadata']['area-section'].startswith('D')
             and r['metadata']['depth']=='-3.5 ft' and r['metadata']['room-grid']=='-S30/1'}
    # Hand coding of Vats, Table I. Values are rows with explicit mentions.
    urns = {'inscribed_container':[18,35,116],'seal_or_sealing':[54,116,156],
            'tablet_unspecified':[30,88,137],'goblet_impression':[44,64]}
    coded = {k:set(v) for k,v in urns.items()}
    audit = dict(numbered_entries=176, explicit_mentions=urns,
                 overlap=sorted(coded['inscribed_container'] & coded['seal_or_sealing']),
                 any_mention=sorted(set.union(*coded.values())))
    result = dict(immediate_contexts=patterns,starts_798_or_920=matches,
                  contains_017_ends_740_400=terminal, potential_row54_same_location=slots, table_I=audit)
    s = json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n'
    path = HERE/'parallels.json'
    if '--check' in sys.argv:
        assert s==path.read_text(encoding='utf8')
        print('Reproduced all comparisons.')
    else:
        with path.open('x',encoding='utf8',newline='\n') as out:
            out.write(s)


if __name__=='__main__':
    main()
