"""Distinct Sumerian names as written in account lines, with whatever ending they carry. For jar_kind.py."""
import json, collections, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]; C=ROOT/'data/raw/2026-12-22-sign-roles/sumer_names.json'
if not C.exists():
    d=dict()
    for l in open(ROOT/'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl',encoding='utf8'):
        if '"natural_line"' not in l or '"sumerian"' not in l: continue
        r=json.loads(l)
        if r['corpus']!='sumerian' or r['kind']!='natural_line' or r.get('genre')!='Administrative' or not r['word_units']: continue
        for u,g in zip(r['word_units'],r['gold']):
            if g=='NAME' and len(u)>1: d[tuple(u)]=d.get(tuple(u),0)+1
    json.dump([[list(k),v] for k,v in d.items()],open(C,'w',encoding='utf8'),ensure_ascii=False)
names=[(tuple(k),v) for k,v in json.load(open(C,encoding='utf8'))]
sumer=[k for k,v in names]; places=sumer
if __name__=='__main__':
    print(len(sumer),collections.Counter(k[-1] for k in sumer).most_common(25))
