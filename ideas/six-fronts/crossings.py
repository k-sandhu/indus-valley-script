"""Post-outcome comparisons on the same exposed inscription records as two-sides."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations
import csv,json,sys
from statistics import mean
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'two-sides'))
from study import load,ok,sign,label,families,tally,digest,SOURCE
CAP=ROOT/'research/literature/metrology/source_capacity_table.csv'
HOME={'Inter-Riverine','Lower Indus','Gujarat/Kutch','Eastern Headwaters','Upper Indus'}
REMOTE={'Mesopotamia','Persian Gulf','Central Asia'}
ANIMALS={'Elep','Gaur','Zebu','Bull1','Buff','Rhin','Tigr'}


def motif(r):
    return r['symbol'].split(':')[0]


def card(r):
    return dict(id=r['record_id'],item=label(r),site=r['site'],type=r['object_type'],
                symbol=r['symbol'],text=' '.join(sign(r)),dir=r['direction'],
                condition=r['metadata']['condition'],material=r['metadata']['material'],ok=ok(r))


def has(t,k):
    return any(t[i:i+len(k)]==k for i in range(len(t)-len(k)+1))


def icon(d):
    seals=[r for r in d if r['object_type']=='SEAL:S' and ok(r)]
    ele=[r for r in seals if motif(r)=='Elep']
    ivory=[r for r in d if ok(r) and r['object_type']=='ROD' and r['metadata']['material']=='Ivory']
    bridge={}
    for n in range(1,5):
        def windows(t):
            return {t[i:i+n] for i in range(len(t)-n+1)}
        keys=set().union(*(windows(sign(r)) for r in ivory))
        hits=[r for r in seals if keys & windows(sign(r))]
        shared=keys & set().union(*(windows(sign(r)) for r in hits))
        bridge[n]=dict(rod_groups=len(keys),shared_groups=len(shared),hits=len(hits),
            elephant_hits=sum(motif(r)=='Elep' for r in hits),
            longer_matches={' '.join(k):[label(r) for r in hits if has(sign(r),k)] for k in shared if n>=3})
    by=defaultdict(list)
    for r in seals:
        if motif(r) in ANIMALS and len(sign(r))>=3:by[sign(r)].append(r)
    repeat=[g for g in by.values() if len(families(g))>1]
    cross=[[card(r) for r in g] for g in repeat if len({motif(r) for r in g})>1]
    freq=Counter(z for r in ele for z in set(sign(r)))
    return dict(square=len(seals),elephants=len(ele),elephant_signs=dict(freq),
        ivory_rods=[card(r) for r in ivory],ivory_overlap=bridge,
        elephant_by_site=Counter(r['site'] for r in ele),
        elephant_002_elsewhere=sum('002' in sign(r) for r in seals if motif(r)!='Elep'),
        seven_motifs_min_three=dict(texts=len(by),repeated=len(repeat),cross=cross),
        tail_590_390_740=[card(r) for r in seals if sign(r)[-3:]==('590','390','740')])


def travel(d,rows):
    def bigrams(t):
        return set(zip(t,t[1:]))
    home={sign(r) for r in d if r['object_type'].startswith('SEAL') and ok(r)}
    pool=set().union(*(bigrams(t) for t in home))
    alltypes=set().union(*(bigrams(sign(r)) for r in d if ok(r)))
    def score(t):
        p=bigrams(t)
        return dict(pairs=len(p),known=len(p&pool),reverse=len(bigrams(t[::-1])&pool),
            all_types=len(p&alltypes),unseen=sorted(' '.join(v) for v in p-pool))
    def compare(rs):
        a=[dict(**card(r),**score(sign(r))) for r in rs]
        # Permute positions to preserve the two occurrences of 055 at Janabiyah.
        null=sum(mean(len(bigrams(p)&pool) for p in permutations(sign(r))) for r in rs)
        def total(k):return sum(v[k] for v in a)
        return dict(n=len(a),pairs=total('pairs'),known=total('known'),reverse=total('reverse'),
            mean_known_shuffled=round(null,3),
            all_types=total('all_types'),complete=sum(v['pairs']==v['known'] for v in a),
            figure=sum(any(z in sign(r) for z in ('090','091','093')) for r in rs),details=a)
    far=[r for r in rows if r['region'] in REMOTE or r['site'] in ('Susa','Luristan','Tepe Yahya')]
    use=[r for r in far if ok(r) and len(sign(r))>=2 and r['record_id']!='5228.1']
    def filterby(rs,shape):return [r for r in rs if r['object_type']=='SEAL:'+shape]
    rounds=filterby(use,'C')
    squares=filterby(use,'S')
    # An internal baseline for the tiny number of circular legends in the home group.
    controls=[]
    for r in filterby(d,'C'):
        if ok(r) and len(sign(r))>=2:
            base=set().union(*(bigrams(sign(q)) for q in d if q['object_type'].startswith('SEAL')
                and ok(q) and r['object_family_id']!=q['object_family_id']))
            p=bigrams(sign(r))
            controls.append(dict(**card(r),pairs=len(p),known=len(base&p)))
    return dict(home_seal_types=len(home),remote_square=compare(squares),remote_round=compare(rounds),
        remote_cylinder=compare(filterby(use,'CY')),domestic_round_excluding_self=controls,
        also_excluded_for_pseudo=[card(r) for r in far if r['record_id']=='5228.1'],
        square_len_4_to_7=compare([r for r in squares if 4<=len(sign(r))<=7]),
        round_len_4_to_7=compare([r for r in rounds if 4<=len(sign(r))<=7]))


def tablets(groups):
    pair=defaultdict(list)
    for g in groups.values():
        if len(g)!=2 or not all(r['clean_rtl_singleline'] and r['object_type'] in ('TAB:I','TAB:B') for r in g):continue
        for a,b in permutations(g):
            t=sign(a)
            n=tally(t) or tally(t[::-1])
            if n:pair[sign(b)].append((label(a),n,'nV' if tally(t) else 'Vn'))
    def summarize(q):
        repeated=[v for v in q.values() if len(v)>=2]
        return dict(instances=sum(map(len,q.values())),partners=len(q),repeated=len(repeated),
            variable=sum(len({n for name,n,o in arr})>1 for arr in repeated),
            levels=Counter(n for arr in q.values() for _,n,o in arr),
            all_234=[' '.join(t) for t,v in q.items() if {2,3,4}<={n for _,n,o in v}])
    one={t:[x for x in v if x[2]=='nV'] for t,v in pair.items() if any(x[2]=='nV' for x in v)}
    return dict(count_first=summarize(one),either=summarize(pair),
        order_swaps={' '.join(t):a for t,a in pair.items() if len({x[2] for x in a})>1},
        mini_series={' '.join(t):a for t,a in pair.items() if any(z in {'013','015','016','017','018'} for z in t)})


def rods(groups,rows):
    # Ask how many rods could express both faces of one tablet in either order.
    # Keep the order within each face. Test the two allowances separately too.
    def key(t,comb,short):
        if comb and t[-1:]==('400',):t=t[:-1]
        if short and t[:2]==('004','700'):t=('034',)+t[1:]
        return t
    sticks=[r for r in rows if r['object_type']=='ROD' and ok(r) and len(sign(r))>=4]
    twins=[g for g in groups.values() if len(g)==2 and all(ok(r) and
        r['object_type'] in ('TAB:I','TAB:B') and len(sign(r))>=2 for r in g)]
    result={}
    for short,comb,name in [(0,0,'exact'),(0,1,'omit_final_comb_on_tablet'),
                            (1,0,'normalize_four'),(1,1,'both')]:
        hits=[]
        for a,b in [p for g in twins for p in permutations(g)]:
            x,y=[key(sign(q),comb,short) for q in [a,b]]
            if min(len(x),len(y))<2:continue
            for s in sticks:
                if x+y==sign(s):hits.append([label(s),label(a),' '.join(x),' '.join(y)])
        result[name]=hits
    return dict(sticks=len(sticks),distinct_sticks=len({sign(r) for r in sticks}),
                four_or_three_V_person=[card(r) for r in rows if has(sign(r),('700','097'))],
                tablets=len(twins),matches=result)


def capacity():
    rows=list(csv.DictReader(CAP.open(encoding='utf8')))
    fit=[r for r in rows if r['role']=='fit_case']
    y=[float(r['volume_profile_l']) for r in fit]
    def model(power):
        x=[float(r['n'])**power for r in fit]
        est=[]
        for i in range(len(x)):
            b=sum(v*w for j,(v,w) in enumerate(zip(x,y)) if j!=i)/sum(v*v for j,v in enumerate(x) if j!=i)
            est.append(round(b*x[i],3))
        return dict(refit_predictions_L=est,mean_absolute_error_L=round(mean(abs(p-q) for p,q in zip(est,y)),3))
    return dict(items=[r['object'] for r in fit],n=[int(r['n']) for r in fit],profile_L=y,
        proportional=model(1),fixed=model(0),reciprocal=model(-1))


def main():
    rows=load()
    d=[r for r in rows if r['region'] in HOME]
    groups=families(rows)
    details={}
    for seq in ['013 840 740','415 220 520','097 151','861 002 255 435 690 740','240 838 585 740 400']:
        details[seq]=[[card(r) for r in g] for g in groups.values() if any(has(sign(r),tuple(seq.split())) for r in g)]
    out=dict(input_sha256={p.name:digest(p) for p in [SOURCE,CAP]},
        exposed=len(rows),core=len(d),icons=icon(d),travel=travel(d,rows),
        tablets=tablets(groups),harappa=tablets(families([r for r in rows if r['site']=='Harappa'])),
        rods=rods(groups,rows),jars=capacity(),linked=details)
    file=HERE/'crossings.json'
    s=json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    if '--check' in sys.argv:assert file.read_text(encoding='utf8')==s
    else:
        with file.open('x',encoding='utf8',newline='\n') as f:f.write(s)
    print('Crossings',len(rows),len(d),out['rods']['matches'])


if __name__=='__main__':
    main()
