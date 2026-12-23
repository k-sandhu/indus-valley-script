"""Local reconstruction of the printed concordance and Tamil-script appendix.
Run from the checkout root. We store complete rows only on the data drive.
"""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import json, re, sys
import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT/'data/raw'
LOCAL = RAW/'2026-12-13-six-fronts'
DIR = RAW/'2026-10-02-connections-and-priority/south-india'
TN1, TN2 = [DIR/f'inscribed-potsherds-vol{n}-2026.pdf' for n in (1,2)]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, text):
    if '--check' in sys.argv:
        assert path.read_text(encoding='utf8')==text, path
    else:
        with path.open('x',encoding='utf8',newline='\n') as f:
            f.write(text)


def local(name, seq):
    write(LOCAL/name, ''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in seq))
    return digest(LOCAL/name)


def read_graffiti(doc):
    for pg in range(32,387):
        p=doc[pg-1]
        raw=p.get_text('words')
        header=re.search(r'No\.\s*(\d+)\s*-\s*Concordance', ' '.join(p.get_text().split()))
        table=int(header[1]) if header else None
        marks=[(y,w) for x,y,z,h,w,*_ in raw if 56<x<78 and 129<y<777 and w.isdigit()]
        if not marks or not table:
            raise ValueError((pg,table))
        for order,(y,serial) in enumerate(marks):
            cells=[[] for _ in range(10)]
            for x,a,z,b,w,*_ in raw:
                if not (y-32<a<y+31 and x>=78 and a>=132):
                    continue
                pos=(x+z)/2
                i=0 if pos<108 else 8 if 449<pos<499 else 9 if pos>=499 else 4+round((pos-277)/49)
                cells[i].append(w)
            values=[''.join(col) for col in cells]
            yield (pg,table,int(serial),values[0],tuple(values[1:8]),values[8],values[9])


def read_script(words):
    for pg in range(554,593):
        raw=words[str(pg)]
        # Two serial numbers span two adjacent rows in the PDF word boxes.
        raw=[(x+12.1,746,z,761,w,*rest) if (pg,w) in [(562,'270'),(563,'332')] and b>700 and y<200 else (x,y,z,b,w,*rest)
             for x,y,z,b,w,*rest in raw]
        serials=[(x,w) for x,y,z,h,w,*a in raw if 96<x<549 and 737<y<767 and w.isdigit()]
        for j,(x,key) in enumerate(serials):
            low=(x+serials[j-1][0])/2 if j else 96
            high=(x+serials[j+1][0])/2 if j+1<len(serials) else 540
            groups=[[] for _ in range(10)]
            for u,y,z,b,w,*_ in raw:
                if not (low<=u<high and 62<y<765):
                    continue
                field=sum((y+b)/2<t for t in [738,659,609,494,437,352,302,240,171])
                groups[field].append(w)
            yield pg, key, [' '.join(g) for g in groups]


def candidate_id(name):
    return name.replace('–','-')


def run():
    assert LOCAL.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    LOCAL.mkdir(exist_ok=True)
    with fitz.open(TN2) as doc:
        assert len(doc)==712
        g=list(read_graffiti(doc))
        a=list(read_script({str(p):doc[p-1].get_text('words') for p in range(554,593)}))
    assert [int(k) for p,k,row in a]==list(range(1,1199))
    assert all(row[0]==k and 'Plate-' in row[2] and '_' in row[3] for p,k,row in a)
    assert len(set(r[3] for _,_,r in a))==1198
    total=Counter(r[1] for r in g)
    assert set(total)==set(range(1,43))
    for idx,n in total.items():
        assert [r[2] for r in g if r[1]==idx]==list(range(1,n+1))
    group=defaultdict(list)
    concordance=[]
    for p,i,n,cid,slots,code,comment in g:
        row=dict(pdf=p,printed=p+675,table=i,serial=n,as_printed=cid,key=candidate_id(cid),
                 slots=slots,code=code,remarks=comment,
                 stem_check=slots[3].split('.')[0]==str(i))
        group[row['key']].append(row)
        concordance.append(row)
    scripts=[]
    for p,k,r in a:
        fields='serial site plate catalogue year trench_or_grave depth pottery reading tamil'.split()
        scripts.append(dict(pdf=p,printed=p+675,**dict(zip(fields,r,strict=True))))
    full=[]
    tests=defaultdict(set)
    examples=defaultdict(list)
    for name,items in sorted(group.items()):
        alternatives=sorted({tuple(filter(None,r['slots'])) for r in items})
        stable=len(alternatives)==1 and all(r['stem_check'] and not r['remarks'] and
            all(re.fullmatch(r'\d+\.\d+',v) for v in r['slots'] if v) for r in items)
        full.append(dict(key=name,rows=[[r['pdf'],r['table'],r['serial']] for r in items],
                         alternatives=alternatives,clean=stable))
        for seq in alternatives:
            flags=[]
            if '2.1' in seq:
                flags.append('contains_V')
            if any(k.startswith('14.') for k in seq):
                flags.append('contains_fish_class')
            for n,code in enumerate(('39.0','39.2','39.4','39.6','39.8','39.9'),1):
                for form,title in [('2.1','V'),('2.0','inverted_V')]:
                    if form not in seq:
                        continue
                    if code in seq:
                        flags.append(f'contains_{n}_{title}')
                    for way,block in [('group',(code,)),('singles',('39.0',)*n)]:
                        if (form,)+block==seq or block+(form,)==seq:
                            flags.append(f'exact_{n}_{title}_{way}')
            if '2.0' in seq and any(k.startswith('14.') for k in seq) and '39.2' in seq:
                flags.append('double_fish_inverted')
            for flag in set(flags):
                tests[flag].add(name)
                if stable:
                    tests['clean_'+flag].add(name)
                if flag.startswith(('exact','double')):
                    examples[flag].append([name,seq,sorted(set(x['pdf'] for x in items)),stable])
    paired={}
    for n in range(2,7):
        key=f'exact_{n}_V'
        both=tests[key+'_group'] | tests[key+'_singles']
        clean=tests['clean_'+key+'_group'] | tests['clean_'+key+'_singles']
        paired[n]=[len(both),len(clean)]
    # Source number 1191 starts the eight overseas entries in Appendix I.
    overseas={r['reading'] for r in scripts[1190:]}
    exact=[(r['serial'],r['catalogue'],r['reading'],r['pdf']) for r in scripts[:1190] if r['reading'] in overseas]
    summary=dict(sources={f.name:digest(f) for f in [TN1,TN2]},pymupdf=fitz.VersionBind,
        raw_hashes={name:local(name,rows) for name,rows in [
        ('concordance.jsonl',concordance),('candidate-keys.jsonl',full),('appendix.jsonl',scripts)]},
        rows=len(g),by_table=dict(total),original_keys=len({r[3] for r in g}),candidate_keys=len(group),
        rows_no_code=sum(not r['code'] for r in concordance),
        stem_mismatches=sum(not r['stem_check'] for r in concordance),
        variable_component_lists=sum(len(r['alternatives'])>1 for r in full),
        clean_keys=sum(r['clean'] for r in full), table_tests={k:len(v) for k,v in sorted(tests.items())},
        direct_V_matches_all_clean=paired,selected_examples=examples,
        appendix_entries=len(a),appendix_site_counts=dict(Counter(r['site'] for r in scripts)),
        appendix_with_trench_depth_pottery=sum(all(r[k] for k in ['trench_or_grave','depth','pottery']) for r in scripts),
        overseas_exact_in_earlier_rows=exact,overseas_distinct_readings=len(overseas))
    write(HERE/'south.json',json.dumps(summary,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print('South India',len(g),len(full),len(scripts),paired,len(exact))


if __name__=='__main__':
    run()
