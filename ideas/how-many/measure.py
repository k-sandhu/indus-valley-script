"""Discovery only. Repeat the calculations from the repository root with Python 3.13."""
from collections import Counter, defaultdict
from itertools import combinations
from math import pi
from pathlib import Path
from statistics import mean, median
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'two-sides'))
from study import SOURCE, digest, families, label, load, sign, tally

RAW = ROOT / 'data/raw'
LOCAL = RAW / '2026-12-13-how-many'
CLUSTER = RAW / '2026-10-24-tablet-use-evidence/objects-v1.json'
SOURCES = {
    'kalibangan': LOCAL / 'asi61.pdf',
    'review': RAW / '2026-10-21-town-axes/dating/kalibangan/iar1966-67.pdf',
    'vats1': ROOT / 'research/literature/sources/vats_1940_govscan_18220.pdf',
    'vats2': ROOT / 'research/literature/sources/vats_1940_govscan_9842.pdf',
    'cisi1': ROOT / 'research/literature/sources/joshi_parpola_1987_cisi1.pdf',
    'cisi2': RAW / '2026-10-06-evidence-census/sites-deep/a-pakistan-afghanistan/common-revision/cisi2-archive.pdf',
    'engravers': CLUSTER.with_name('meadow-kenoyer2000.pdf'),
}
# Approximate landmarks on a 4-pixel/point crop. The endpoints of the
# three bar intervals are much sharper than the outline of the pot.
LANDMARKS = dict(pdf_page=355, clip=[37,44,240,235], pixels_per_point=4,
                 bar_x=[238,353,465,578], bar_y=680, x=[60,756], y=[38,668])


def geometry():
    def bounds(d, h):
        cyl = pi * (d/2)**2 * h / 1000
        return dict(d_cm=d, h_cm=h, cylinder_L=cyl, ellipsoid_L=cyl*2/3)
    mark = LANDMARKS
    spacing = (mark['bar_x'][-1] - mark['bar_x'][0])/3
    width = (mark['x'][1] - mark['x'][0])/spacing
    height = (mark['y'][1] - mark['y'][0])/spacing
    model = bounds(width, height)
    radius = 16.4
    h = 81000 / (pi*radius**2)
    return dict(landmarks=mark, diameter_intervals=width, height_intervals=height,
                stated_radius_cm=radius, target_L=81, two_units_L=2*40.4,
                min_height_cm=h, ellipsoid_height_cm=h*1.5,
                height_as_diameter=bounds(2*radius, 2*radius),
                aspect_from_photo=bounds(2*radius, 2*radius*height/width),
                hypothetical_interval_cm={str(i): bounds(width*i, height*i) for i in [5,8,10]},
                generous_5cm_scenario=bounds(730/110*5,680/110*5),
                interval_cm_for_81L={k:(81/model[k])**(1/3) for k in ['cylinder_L','ellipsoid_L']})


def dims(r):
    m = r['metadata']
    return [mean(map(float, m[k].split(' - '))) for k in ['horizontal(mm)', 'vertical(mm)']]


def sample(fams, strict):
    candidates, usable = [], []
    for f in fams.values():
        r = f[0]
        m = r['metadata']
        if r['site'] != 'Harappa' or not r['object_type'].startswith('TAB:'):
            continue
        if strict and (len(f)!=2 or not all(q['clean_rtl_singleline'] for q in f)):
            continue
        ns = [tally(sign(q)) for q in f if tally(sign(q))]
        if len(set(ns))!=1 or (strict and len(ns)!=1):
            continue
        n = ns[0]
        others = sorted(' '.join(sign(q)) for q in f if not tally(sign(q)))
        candidates.append(n)
        a,b = dims(r)
        if n not in (2,3,4) or m['preservation']!='complete' or min(a,b)<=0:
            continue
        assert all(dims(q)==[a,b] and all(m[k]==q['metadata'][k] for k in
            ['shape','type','preservation']) for q in f)
        usable.append(dict(id=label(r), family=r['object_family_id'], type=m['type'],
            shape=m['shape'], partner=' / '.join(others), n=n, mm=[a,b], area=round(a*b,5)))
    return candidates, usable


def compare(rows, fields, detail=False):
    buckets = defaultdict(lambda:defaultdict(list))
    for row in rows:
        buckets[tuple(row[k] for k in fields)][row['n']].append(row)
    directions, matches, contrasts = Counter(), [], []
    for key, table in sorted(buckets.items()):
        if len(table)<2:
            continue
        def middle(n):
            return median(r['area'] for r in table[n])
        for lo,hi in combinations(sorted(table),2):
            diff = round(middle(hi)-middle(lo),6)
            directions['up' if diff>0 else 'down' if diff<0 else 'tie'] += 1
        contrasts.append(round(middle(max(table))-middle(min(table)),6))
        if detail:
            matches.append(dict(key=key, groups={n:dict(median=middle(n),
                objects=sorted(r['id'] for r in table[n])) for n in sorted(table)}))
    out = dict(strata=len(contrasts), all_pairs=dict(directions),
               extremes_only=dict(Counter('up' if d>0 else 'down' if d<0 else 'tie' for d in contrasts)))
    if detail:
        out['matches'] = matches
    return out


def sizes(fams, strict):
    counts, rows = sample(fams, strict)
    results = {}
    for k in sorted({r['type'] for r in rows}):
        results[k] = {}
        for n in [2,3,4]:
            subset = [r for r in rows if r['type']==k and r['n']==n]
            results[k][n] = dict(objects=len(subset), median_mm2=median(r['area'] for r in subset),
                median_long_mm=median(max(r['mm']) for r in subset),
                median_short_mm=median(min(r['mm']) for r in subset))
    return dict(before_filters=len(counts), before_by_n=dict(Counter(counts)), included=len(rows),
                summary=results, comparisons={'+'.join(k): compare(rows,k,strict and k==['type','partner'])
                for k in [['type'],['type','shape'],['partner'],['type','partner'],['type','partner','shape']]},
                without_176=compare([r for r in rows if r['partner']!='176 740 400'],['type','partner']))


def batch(fams):
    byname = {label(f[0]):f for f in fams.values() if f[0]['site']=='Harappa'}
    groups, assoc = defaultdict(list), defaultdict(list)
    for rec in json.loads(CLUSTER.read_text(encoding='utf8')):
        name = rec['object_id']
        if name not in {f'H-{i}' for i in range(2218,2240)}:
            continue
        f = byname[name]
        ns = [tally(sign(q)) for q in f if tally(sign(q))]
        assert len(ns)==1
        assoc[rec['association']].append([name,ns[0]])
        if rec['association'] == 'clump':
            assert sorted(sign(q) for q in f)==[('003','156'),('003','861'),('034','700')]
            groups[rec['manufacturing_group']].append([name, max(dims(f[0]))])
    assert sum(map(len,groups.values()))==16 and sum(map(len,assoc.values()))==22
    return dict(by_location=assoc, clump_groups={k:dict(members_mm=v,
                mean_mm=mean(a for _,a in v)) for k,v in groups.items()})


def context(rows, fams):
    def hits(seq):
        return [r for r in rows if any(sign(r)[i:i+len(seq)]==seq for i in range(len(sign(r))))]
    def exact(seq):
        return [label(r) for r in rows if sign(r)==seq]
    examples = {'212.1','212.2','1945.1','1945.2','5284.1','1773.1','1773.2','1386.1','1386.2'}
    focus = {'H-296','H-2183','H-1051','H-372','H-371','H-219','H-801','H-322','H-2115','H-1402','H-934'}
    objects = {r['record_id']: [label(r),r['metadata']['excavation-idno'],' '.join(sign(r)),dims(r)]
               for r in rows if r['record_id'] in examples or label(r) in focus}
    counts, _ = sample(fams, True)
    lengths = Counter()
    for f in fams.values():
        if f[0]['site']=='Harappa' and f[0]['object_type'].startswith('TAB:') and len(f)==2 and all(
                q['clean_rtl_singleline'] for q in f) and sum(bool(tally(sign(q))) for q in f)==1:
            n = next(tally(sign(q)) for q in f if tally(sign(q)))
            lengths[n,len(next(sign(q) for q in f if not tally(sign(q))))] += 1
    assert sum(lengths.values())==len(counts)
    local = [label(r) for r in rows if r['site']=='Harappa' and r['metadata']['area-section'].startswith('F')
             and r['metadata']['depth']=='-9.0 ft' and tally(sign(r))]
    return dict(examples=objects, strict_three_V=counts.count(3), strict_three_V_plus_five=lengths[3,5],
                strict_any_V_plus_five=sum(c for (n,l),c in lengths.items() if l==5),
                mound_F_9ft_nV_faces=local,
                short_pair_exact=exact(('798','740')), short_pair_containing=len(hits(('798','740'))),
                K90_body=exact(('700','798','740')), K90_joined_anywhere=len(hits(('032','700','798','740'))),
                part_017_575=[label(r) for r in hits(('017','575','740','400'))],
                part_017_590=[label(r) for r in hits(('017','590','740','400'))])


def main():
    rows = load()
    fams = families(rows)
    result = dict(input_hashes={p.relative_to(ROOT).as_posix():digest(p) for p in
                   [SOURCE, CLUSTER, *SOURCES.values()]}, faces=len(rows), geometry=geometry(),
                   strict=sizes(fams,True), broad=sizes(fams,False), cluster=batch(fams), context=context(rows,fams))
    def clean(o):
        if isinstance(o,float):
            return round(o,6)
        if isinstance(o,dict):
            return {k:clean(v) for k,v in o.items()}
        if isinstance(o,list):
            return [clean(x) for x in o]
        return o
    s = json.dumps(clean(result), indent=2, sort_keys=True,ensure_ascii=False)+'\n'
    output = HERE / 'measurements.json'
    if '--check' in sys.argv:
        assert output.read_text(encoding='utf8')==s
        print('Reproduced all measurements.')
    else:
        with output.open('x',encoding='utf8',newline='\n') as out:
            out.write(s)


if __name__ == '__main__':
    main()
