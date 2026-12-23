"""After inspecting the main results, check lexical numbers, changing goods and repeated verse."""
from compare import HERE, ORACC, DCS, read, save, marks
import json
import re
from collections import defaultdict
from hashlib import sha256

def ledger():
    rows = defaultdict(dict)
    for r in sorted((r for r in map(json.loads, read(ORACC).splitlines()) if
                     r["corpus"]=="sumerian" and r["kind"] in ("seal","whole_tablet")
                     and "composite" not in r["id"].lower()),key=lambda r:r["id"]):
        rows[r["document"]].setdefault(r["kind"],r)
    pairs = [(v["seal"],v["whole_tablet"]) for d,v in sorted(rows.items()) if len(v)==2]
    assert len(pairs)==json.loads(read(HERE/"tablets.json"))["paired"]["pairs"]
    families = defaultdict(list)
    for s,t in pairs:
        families[tuple(s["words"])].append(t)
    title = "lugal an ub da limmu₂ ba".split()
    identified = {tuple(s["words"]) for s,t in pairs if any(
        s["units"][i:i+len(title)]==title for i in range(len(s["units"])))}
    changes = []
    for legend,ts in families.items():
        if len(ts)<2:
            continue
        by_word = defaultdict(dict)
        for t in ts:
            i = next((j for j,b in enumerate(marks(t)) if not b),len(t["words"]))
            if not 0<i<len(t["words"]):
                continue
            lines = {x.rsplit(".",1)[0] for x in t["source_word_refs"][:i+1]}
            if len(lines)==1:
                by_word[t["words"][i]][t["document"]] = tuple(t["words"][:i])
        repeated = [d for d in by_word.values() if len(d)>1]
        varying = [d for d in repeated if len(set(d.values()))>1]
        strict = []
        for d in varying:
            units = defaultdict(dict)
            for doc, seq in d.items():
                m = re.fullmatch(r"([1-9])\(([^()]+)\)",seq[0])
                if len(seq)==1 and m:
                    units[m[2]][doc] = int(m[1])
            strict.extend(v for v in units.values() if len(set(v.values()))>1)
        changes.append(dict(group=ts[0]["document"], all_documents=[t["document"] for t in ts],
                         title=legend in identified, matched_openings=[sorted(d) for d in repeated],
                         changed=[sorted(d) for d in varying], strict=strict))
    def totals(sel):
        return dict(repeats=len(sel), matched=sum(bool(d["matched_openings"]) for d in sel),
                    changed=sum(bool(d["changed"]) for d in sel), strict=sum(bool(d["strict"]) for d in sel))
    witnesses = []
    for s,t in pairs:
        if t["document"] in ("P126135","P126136","P134957"):
            i=next(j for j,b in enumerate(marks(t)) if not b)
            assert t["words"][i]=="udu" and tuple(s["words"]) in identified
            v = {"1(diš)":1,"4(diš)":4,"1(u)":10,"5(diš)":5}
            witnesses.append(dict(document=t["document"], url=t["source_url"],site=t["site"],
                     count=sum(v[w] for w in t["words"][:i]),opening=t["source_word_refs"][:i+1],
                     legend_sha256=sha256(json.dumps(s["words"]).encode()).hexdigest()))
    assert len(witnesses)==3 and len({r["legend_sha256"] for r in witnesses})==1
    return dict(pairs_with_formula=sum(tuple(s["words"]) in identified for s,t in pairs),
                distinct_legends_with_formula=len(identified),all_repeated=totals(changes),
                repeated_with_formula=totals([d for d in changes if d["title"]]),
                groups=changes,sheep=witnesses)

def verses():
    data=json.loads(read(HERE/"locators.json"))
    out={}
    for key in ["saptan+sindhu","saptan+pur","navan+pur","saptan+dvār"]:
        n,noun=key.split("+")
        rows=[]
        for chapter,cid,sid,dist in data[key]:
            path,=list((DCS/"Ṛgveda").glob("*-"+cid+".conllu"))
            raw=read(path).replace("\r","")
            block,=[b for b in raw.split("\n\n") if "# sent_id = "+sid.strip()+"\n" in b+"\n"]
            lines=[l.split("\t") for l in block.splitlines() if re.match(r"^\d+\t",l)]
            words=[x[2] for x in lines]
            d,i,j=min((abs(i-j),i,j) for i,v in enumerate(words) for j,w in enumerate(words)
                       if v==n and w==noun)
            assert d==dist
            lo,hi=sorted((i,j))
            frame=words[max(0,lo-2):hi+1]
            rows.append(dict(chapter=chapter.strip(),sentence=sid.strip(),distance=d,
                        added=int(chapter.split(",")[1]) not in (1,6,7,8),
                        frame=sha256(json.dumps(frame).encode()).hexdigest()[:16],
                        also_ninety="navati" in words))
        def score(rs):
            return dict(sentences=len(rs), hymns=len({r["chapter"] for r in rs}),
                        frames=len({r["frame"] for r in rs}), ninety=sum(r["also_ninety"] for r in rs))
        out[key]=dict(rows=rows,within_three=score([r for r in rows if r["distance"]<=3]),
                      adjacent=score([r for r in rows if r["distance"]==1]),
                      additional_adjacent=score([r for r in rows if r["distance"]==1 and r["added"]]))
    return out

if __name__=="__main__":
    save("followup",dict(account=ledger(),vedic=verses()))
