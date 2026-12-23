"""Reviewer's parsers for the readable legends and Indus seal texts."""
from load import *
P=ROOT/'data/raw/2026-10-21-head-direction-corpora/normalized'
def legends(f):
    """distinct legends as [(word signs, tag)]; words with mixed members are kept with tag MIX and their member tags."""
    out={}
    for l in open(P/f,encoding='utf8'):
        r=json.loads(l)
        if r['completeness'] not in('complete','restored') or not r.get('units'): continue
        out.setdefault(tuple(r['units']),[(tuple(u),t[0] if len(set(t))==1 else 'MIX',tuple(t)) for u,t in zip(r['word_units'],r['tags']) if u])
    return list(out.values())
def egypt():
    import re
    KIN=re.compile(r'^(zꜣ|zꜣ,t|sn|sn,t|ḥm,t|mw,t|jt|jt\(j\)|ms)'); out={}
    for l in open(ROOT/'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl',encoding='utf8'):
        if '"glyph_sentence"' not in l: continue
        r=json.loads(l)
        if r['corpus']!='egyptian' or not r['units'] or not all(r['word_units']): continue
        out.setdefault(tuple(r['units']),[(tuple(u),'NAME' if g=='NAME' else 'KIN' if KIN.match(w) else 'TITLE' if g=='UNKNOWN' else 'OTHER',()) for u,w,g in zip(r['word_units'],r['words'],r['gold'])])
    return list(out.values())
strip=lambda t:t[:-1] if t[-1]=='400' and len(t)>2 else t
IND=list(dict.fromkeys(strip(S(r)) for r in ALL if ok(r) and med(r)=='seal'))
