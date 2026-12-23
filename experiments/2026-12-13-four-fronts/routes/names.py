"""Post-outcome spelling search. Exact forms, near spellings and line context stay separate."""
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from hashlib import file_digest
import re,sys,json,unicodedata
from bs4 import BeautifulSoup
from analyse import HERE,RAW,ROOT,write,dump
ATF=RAW.parent/'2026-10-21-head-direction-corpora/src-cdli-data-atf-v1/cdliatf_unblocked.atf'
ARCHIVES=[RAW.parent/'2026-10-12-bronze-age-comparison/acquisition/sumerian-ur3-v1/response.bin',
          ATF.parents[1]/'src-oracc-oakk-archive-v8/oakk.zip']


def convert(k):
    s=unicodedata.normalize('NFKC',k).lower().split('[')[0]
    return re.sub('[0-9{} .-]','',s).replace('š','sz')


def main():
    assert RAW.resolve().parent==Path('D:/projects/indus_valley_script/data/raw')
    cat={}
    for name in ['hatamti','cdli']:
        source=BeautifulSoup((RAW/(name+'.html')).read_bytes(),'html.parser')
        cat[name]=' '.join(source.stripped_strings)
    assert all(t in cat['hatamti'] for t in ['V Current location','Zaširi','247651','Chlorite','Unknown - Persian Gulf'])
    assert all(t in cat['cdli'] for t in ['LinElam V (P247651)','Tablet','Clay'])
    hits={};details={}
    for path in ARCHIVES:
        with ZipFile(path) as z:
            key=next(k for k in z.namelist() if k.endswith('/index-qpn.json'))
            obj=json.loads(z.read(key))
            forms=[x['key'] for x in obj['keys']]
            m={p:sorted([k for k in forms if convert(k)==p]) for p in
               ['zasziri','szasziri','urninildu','urdninildu','urninildum','urdninildum']}
            hits[obj['project']]=dict(timestamp=obj['UTC-timestamp'],keys=len(forms),matched_key_counts={k:len(v) for k,v in m.items()})
            details[obj['project']]=m
    report=Counter()
    contexts={}
    for b in ATF.read_bytes().split(b'\n&'):
        b=b.lstrip(b'&')
        if not re.match(rb'P\d{6} ',b):continue
        report['p_headers']+=1
        if not any(k in b for k in [b'za-szi-ri',b'nin-ildu',b'nin-ildim',b'nin-il-dum']):continue
        pid=b[:7].decode()
        t=' '.join(' '.join(l.split('. ',1)[1].split()) for l in b.decode().splitlines() if re.match(r"^\d+'?\. ",l))
        search={'substring':r'za-szi-ri','standalone':r'(?<!\S)za-szi-ri2?(?!\S)',
                'other_initial':r'(?<!\S)sza-szi-ri2?(?!\S)',
                'ur_ninildu':r'(?<!\S)ur-(?:\{d\})?nin-(?:ildu|ildim|il-dum)\S*',
                'ur_ninildu_parent':r'(?<!\S)ur-(?:\{d\})?nin-(?:ildu|ildim|il-dum)\S* dumu \S+',
                'both_names':r'(?<!\S)ur-(?:\{d\})?nin-(?:ildu|ildim|il-dum)\S* dumu ur-gi(?:\d+)?(?!\S)'}
        for k,v in search.items():
            found=re.findall(v,t)
            if found:
                report[k]+=1;contexts.setdefault(k,{})[pid]=found
    keys=['p_headers','substring','standalone','other_initial','ur_ninildu','ur_ninildu_parent','both_names']
    dump(RAW/'spelling-contexts.json',dict(ATF=contexts,QPN=details))
    files=[*ARCHIVES,ATF,RAW/'spelling-contexts.json',RAW/'fetch.jsonl',HERE/'names.py',RAW.parent/'2026-12-13-six-oman/laursen.pdf']
    hashes={}
    for f in files:
        with f.open('rb') as src:hashes[f.relative_to(ROOT).as_posix()]=file_digest(src,'sha256').hexdigest()
    dump(HERE/'names-v1.json',dict(archive_counts=hits,atf_record_counts={k:report[k] for k in keys},
        ATF_ids={k:sorted(v) for k,v in contexts.items() if k!='ur_ninildu'},hashes=hashes))
    print(report)


if __name__=='__main__':main()
