"""Explore sign order around 705/706 and check readings in the earlier swap test."""
from collections import Counter,defaultdict
from itertools import permutations
from study import digest,load,label,sign,save,ok,SOURCE

FISH={'220','231','233','235','240'}
V={'705','706'}
SEVEN=('017','585')


def local(texts,fish=FISH):
    counts=Counter()
    strata=defaultdict(Counter)
    both=Counter()
    runs={'fish':Counter(),'other':Counter()}
    closed=0
    for t in texts:
        for i in range(1,len(t)):
            if t[i] not in V:
                continue
            prev=t[i-1] in fish
            if i==len(t)-1:
                closed+=int(prev)
                continue
            # Remove boundaries between adjacent tall strokes, e.g. 033 032.
            n=0
            for item in t[i+1:]:
                if not item.startswith('03'):
                    break
                n+=int(item[-1])
            runs['fish' if prev else 'other'][n]+=1
            k=('fish' if prev else 'other')+('_three' if t[i+1]=='033' else '_different')
            counts[k]+=1
            strata[t[i],i,len(t)][k]+=1
            if t[i+1]=='033' and i>=2 and len(t)>=i+4:
                both['contexts']+=1
                for s,j in [('before',i-1),('after',i+2)]:
                    both['fish_'+s]+=int(t[j] in fish)
                    both['235_'+s]+=int(t[j]=='235')
                both['seven_before']+=int(t[i-2:i]==SEVEN)
                both['seven_after']+=int(t[i+2:i+4]==SEVEN)
    matched=Counter()
    for c in strata.values():
        if any(k.startswith('fish') for k in c) and any(k.startswith('other') for k in c):
            matched.update(c)
    return dict(distinct=len(texts),all=counts,merged_tall_runs=runs,fish_then_v_at_line_end=closed,matched_position=matched,
                two_signs_available_each_side=both)


def swaps(texts):
    options=defaultdict(list)
    for t in texts:
        for i in range(len(t)-1):
            if t[i:i+2]!=SEVEN or len(t)<=2:
                continue
            for u in texts:
                if len(u)==len(t)-1 and t[:i]==u[:i] and t[i+2:]==u[i+1:]:
                    options[u[i]].append([' '.join(t[:i]),' '.join(t[i+2:])])
    return dict(options=len(options), leaders={k:len(v) for k,v in options.items() if len(v)>=2},
                contexts={k:sorted(options[k]) for k in ['220','233','235','240']})


def fish_order(texts):
    adjacent=Counter((a,b) for t in texts for a,b in zip(t,t[1:]) if a in FISH and b in FISH and a!=b)
    scores=[(sum(v for (x,y),v in adjacent.items() if order.index(x)>order.index(y)),order)
            for order in permutations(sorted(FISH))]
    return dict(pairs=sum(adjacent.values()), best_inversions=min(scores)[0],
                tried_orders=len(scores), directed_counts={' '.join(k):v for k,v in adjacent.items()})


def main():
    data=load()
    clean=[r for r in data if r['clean_rtl_singleline']]
    texts={sign(r) for r in clean}
    def panel(predicate):
        return local({sign(r) for r in clean if predicate(r)})
    panels={'main':local(texts), 'fish_220_to_249':local(texts,{str(i) for i in range(220,250)}),
            'seals':panel(lambda r:r['object_type'].startswith('SEAL:')),
            'good':panel(lambda r:r['metadata']['condition'] in ('Good','Fine')),
            'both_directions':local({sign(r) for r in data if ok(r)}),
            'square_unicorn':panel(lambda r:r['object_type']=='SEAL:S' and r['symbol'].startswith('Bull1'))}
    variants={}
    for name,changes in [('Lipi',{}),('if_4086',{'3925.1':(2,'235','233')}),
                          ('omit_H1048',{'3925.1':None}),
                          ('if_4086_and_2774',{'3925.1':(2,'235','233'),'2938.1':(2,'220','240')})]:
        changed=set()
        for r in clean:
            t=sign(r)
            if r['record_id'] in changes:
                change=changes[r['record_id']]
                if not change:
                    continue
                i,old,new=change
                assert t[i]==old
                t=t[:i]+(new,)+t[i+1:]
            changed.add(t)
        variants[name]=swaps(changed)
    witness=[]
    next_signs=Counter()
    for t in {sign(r) for r in data}:
        for i in range(1,len(t)):
            if t[i] in V and t[i-1] in FISH:
                next_signs[t[i+1] if i+1<len(t) else 'end']+=1
    for r in data:
        t=sign(r)
        if len(t)>1 and t[-2] in FISH and t[-1] in V:
            witness.append(dict(record=r['record_id'],object=label(r),complete=r['complete_observed'],
                                edge=r['text_code_visual_ltr'][0],direction=r['direction']))
    assert all(not r['complete'] for r in witness)
    assert not panels['main']['all'].get('fish_different',0) and panels['main']['all']['fish_three']==53
    assert variants['Lipi']['leaders']['235']==3 and variants['if_4086']['leaders']['235']==2
    assert panels['main']['merged_tall_runs']['fish']=={3:49,4:1,5:3}
    save('fish.json',dict(input_sha256=digest(SOURCE),panels=panels, substitutions=variants,
         all_readable_and_damaged=next_signs, end_witnesses=witness, fish_order=fish_order(texts)))


if __name__=='__main__':
    main()
