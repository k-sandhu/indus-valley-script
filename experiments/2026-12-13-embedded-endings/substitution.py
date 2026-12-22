"""After the primary outcome, audit an arithmetic premise from Fuls Fig. 17."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from seven import BASE, HERE, cache, one_per_group, save


def compare(rows):
    frames = defaultdict(list)
    phrases = defaultdict(list)
    for r in rows:
        t = tuple(r["text"])
        phrases[t].append(r["id"])
        for i,x in enumerate(t):
            if x in BASE:
                frames[t[:i],t[i+1:]].append((r["id"],BASE[x]))
    pairs = [sorted(block) for block in frames.values() if len(block)>1]
    replacements=[]
    for t, ids in phrases.items():
        for i,sign in enumerate(t):
            if sign!="900" or i==0 or t[i-1] not in BASE:
                continue
            for y,n in BASE.items():
                for prefix in [(),("002",)]:
                    alt=t[:i-1]+prefix+(y,)+t[i+1:]
                    if alt in phrases:
                        replacements.append(dict(original=ids,alternative=phrases[alt],
                           additive_value_if_equal=n+2*len(prefix)-BASE[t[i-1]]))
    return dict(rows=len(rows),distinct_frames=len(frames),alternations=pairs,
                different_counts=sum(len(set(n for _,n in block))>1 for block in pairs),
                stroke_then_900_vs_simple_or_two_then_group=replacements)


if __name__=="__main__":
    rows=one_per_group(cache("discovery"))+one_per_group(cache("confirmation"))
    images=[Path("data/lipi/public/seal_images")/name for name in
            ("H-472_imp_a.jpg","H-472_A.jpg","M-260_imp_a.jpg","H-70_imp_a.jpg","L-20_imp_a.jpg")]
    save(HERE/"substitution.json",dict(status="exploratory after seeing the H-472 comparison",
        all=compare(rows),without_H512=compare([r for r in rows if r["id"]!="1489.1"]),
        sources={p.as_posix():sha256(p.read_bytes()).hexdigest() for p in images}))
