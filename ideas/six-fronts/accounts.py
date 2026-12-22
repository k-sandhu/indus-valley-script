"""Compare the seal-count field with quantities and names in the local CDLI ATF.
Exact patterns in this release. New captures and other editions can differ.
"""
from pathlib import Path
from collections import Counter, defaultdict
import json, csv, sys, re
from hashlib import sha256
from statistics import median

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SRC=ROOT/'data/raw/2026-10-21-head-direction-corpora/src-cdli-data-atf-v1/cdliatf_unblocked.atf'
REG=ROOT/'experiments/2026-11-22-external-contact-register/meluhha-commodities-titles-v1.csv'
LOCAL=ROOT/'data/raw/2026-12-13-six-fronts'
UNIT={"gesz'u":600*300,"gesz2":60*300,"u":10*300,"asz":300,"barig":60,"ban2":10,"disz":1}
Q=re.compile(r"(\d+)\((gesz'u|gesz2|u|asz|barig|ban2|disz)\)")
NAMES=['ur-dam','ur-{d}lamma','gu3-de2-a']


def save(f,obj):
    s=json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+'\n'
    if '--check' in sys.argv:
        assert f.read_text(encoding='utf8')==s, f
    else:
        with f.open('x',encoding='utf8',newline='\n') as out:
            out.write(s)


def amount(text):
    # Accept an editorially supplied unit, never a restored numeral.
    text=text.replace('<sila3>', 'sila3')
    if not re.fullmatch(r"(?:\d+\((?:gesz'u|gesz2|u|asz|barig|ban2|disz)\) )+(?:sila3 )?(?:sze )?gur(?: lugal)?",text):
        return None
    parts=Q.findall(text)
    if ('sila3' in text) != ('disz' in text):
        return None
    scale=[UNIT[t] for n,t in parts]
    if any(a<=b for a,b in zip(scale,scale[1:])):
        return None
    return sum(int(n)*UNIT[t] for n,t in parts)


def numbers(a):
    return dict(rows=len(a),range_sila=[min(a),max(a)],median_sila=median(a)) if a else None


def main():
    assert LOCAL.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    register={r['cdli_or_bdtn_id']:r for r in csv.DictReader(REG.open(encoding='utf8'))}
    admin={k for k,v in register.items() if v['genre']=='Administrative' and v['date_period'].startswith('Ur III')}
    docs=SRC.read_bytes().split(b'\n&')
    names={}
    workshop={}
    cases=[]
    appearances=defaultdict(list)
    context={}
    sources=Counter()
    accounts={}
    for b in docs:
        b=b.lstrip(b'&')
        if not re.match(rb'P\d{6} ',b): continue
        pid=b[:7].decode()
        if not any(t in b for t in [b'kiszib3',b'dingir-su-ra-bi2',b'me-luh']) and pid not in admin:continue
        header, *raw=b.decode().splitlines()
        lines=[]
        side,col='',''
        for l in raw:
            if l.startswith(('@reverse','@obverse')):side,col=l.strip()[1:4],''
            if l.startswith('@column '):col=l.split()[-1]
            if re.match(r"^\d+'?\. ",l):
                num,t=l.split('. ',1)
                lines.append((f'{side}.{col}.{num}',t.strip()))
        txt=[t for i,t in lines]
        if pid in admin:
            sources['Ur_III_admin_in_file']+=1
            if 'me-luh-ha' in ' '.join(txt):
                sources['Ur_III_admin_exact_substring']+=1
                for token in ['i3-dub','dumu','e2-duru5','dar','uruda','ab-ba','zu2 am-si','ma2','kiszib3','{d}nansze']:
                    same=[loc for loc,t in lines if 'me-luh-ha' in t and re.search(r'(?<![a-z0-9-])'+re.escape(token)+r'(?![a-z0-9])',t)]
                    if same:appearances[token].append([pid,same])
                both=' '.join(txt).replace('[','').replace(']','')
                if 'ur-{d}lamma dumu me-luh-ha' in both:
                    names[pid]=register[pid]['museum_accession']
        group=[n for n in NAMES if ('kiszib3 '+n) in txt or any(t.startswith('kiszib3 '+n+' ') for t in txt)]
        if len(group)>=2:
            accounts[pid]=dict(names=group,meluhha='me-luh-ha' in ' '.join(txt))
        if b'dingir-su-ra-bi2' in b and b'a-hu-wa-qar' in b:
            workshop[pid]=dict(ivory=b'zu2 am-si' in b, bird=bool(re.search(rb'dar(?:\{muszen\})? me-luh-ha',b)))
        if b'kiszib3-bi ' not in b:continue
        sources['literal_seal_field_anywhere']+=1
        for j,(loc,t) in enumerate(lines):
            m=re.fullmatch(r'([k]iszib3-bi) ([1-9])\(disz\)(?:-am3)?',t)
            if not m or j==0 or j+1==len(lines) or not txt[j+1].startswith('kiszib3 '):continue
            i=int(m[2])
            name=txt[j+1].split(' ',1)[1]
            if j+2<len(lines) and txt[j+2].startswith('dumu '):name+=' '+txt[j+2]
            s=amount(txt[j-1])
            adj=lines[j-1:j+3]
            cases.append(dict(pid=pid,loc=loc,count=i,quantity_sila=s,name=name,context=adj))
    keep=[r for r in cases if r['quantity_sila'] is not None]
    by=defaultdict(list)
    for r in keep: by[r['name']].append(r)
    repeat={k:v for k,v in by.items() if len(v)>1 and 'dumu ' in k}
    ur=[r for r in cases if r['pid'] in ('P123177','P202783')]
    for r in ur:
        if r['name'].startswith(NAMES[1]):assert (r['count'],r['quantity_sila'])==(3,79615)
    assert sum(r['name'].startswith(NAMES[1]) for r in ur)==2
    save(LOCAL/'cdli-neighbours.json',dict(cases=cases,workshop=workshop,same_line=appearances))
    out=dict(hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in [SRC,REG,LOCAL/'cdli-neighbours.json']},
        register_ur_iii_admin=len(admin),scope=sources,
        tokens_same_line_with_literal_meluhha={k:len(appearances[k]) for k in ['i3-dub','dumu','e2-duru5','dar','uruda','ab-ba','zu2 am-si','ma2','kiszib3','{d}nansze']},
        ur_lamma=names, two_of_three=accounts,
        exact_count_then_name=dict(rows=len(cases),documents=len(set(r['pid'] for r in cases)),
            counts=Counter(r['count'] for r in cases)),
        plain_quantity_count_name=dict(rows=len(keep),documents=len(set(r['pid'] for r in keep)),
            quantities={i:numbers([r['quantity_sila'] for r in keep if r['count']==i]) for i in range(1,10)},
            repeated_name_with_dumu=len(repeat),
            changing_count_with_dumu=sum(len({r['count'] for r in a})>1 for a in repeat.values())),
        focal_records=[{k:r[k] for k in ['pid','loc','count','quantity_sila']} for r in ur],
        named_pair_workshop=dict(both=len(workshop),ivory=sum(v['ivory'] for v in workshop.values()),
            birds={k:v['ivory'] for k,v in workshop.items() if v['bird']}))
    save(HERE/'accounts.json',out)
    print('Accounts',len(keep),len(names),len(workshop))


if __name__=='__main__':
    main()
