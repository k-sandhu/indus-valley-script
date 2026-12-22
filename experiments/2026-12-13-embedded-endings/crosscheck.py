"""Independent tally-score reconstruction and direct checks of the reported examples."""
import hashlib
import json
from collections import Counter,defaultdict
from pathlib import Path
import math
import numpy as np

HERE = Path(__file__).resolve().parent
RAW = Path("data/raw")/HERE.name


def groups(half):
    records = json.loads((RAW/(half+".json")).read_text(encoding="utf8"))
    found = {}
    for r in sorted(records,key=lambda x:x["id"],reverse=True):
        if r["typ"]=="SEAL:S":
            found[r["group"]]=r
    return {r["id"]:r["text"] for r in sorted(found.values(),key=lambda x:x["id"])}


def check(training, test):
    by_num = defaultdict(Counter)
    by_symbol = Counter()
    keys = {"003":3,"004":4,"005":5,"006":6,"007":7,"013":3,"014":4,
            "015":5,"016":6,"017":7,"018":8,"019":9,"020":10}
    for t in training.values():
        if "002" in t:
            continue
        for j in range(1,len(t)):
            if t[j-1] in keys:
                by_num[keys[t[j-1]]][t[j]]+=1
                by_symbol[t[j]]+=1
    def bits(n,y):
        c=by_num[n]
        mass=4*(1+by_symbol[y])/(by_symbol.total()+len(by_symbol)+1)
        return math.log2(c[y]+mass)-math.log2(c.total()+4)
    data=defaultdict(list)
    for t in test.values():
        if t.count("002")==1 and t[0]!="002":
            tail=t[t.index("002")+1:]
            if len(tail)>=2 and 3<=keys.get(tail[0],0)<=8:
                data[len(tail)>2].append((keys[tail[0]],tail[1]))
    rng=np.random.default_rng(12132026)
    output=np.zeros(49999)
    observed=0.
    for key in [False,True]:
        block=data[key]
        # Permute the followers by drawing the row permutations in order.
        shuffled = np.array([rng.permutation(len(block)) for _ in range(49999)])
        for i,(num,y) in enumerate(block):
            delta=np.array([bits(num,a)-bits(num+2,a) for _,a in block])
            observed+=delta[i]
            output+=delta[shuffled[:,i]]
    return dict(bits=float(observed),n=sum(map(len,data.values())),
                p=(1+int((output>=observed-1e-10).sum()))/50000)


if __name__=="__main__":
    d,c=groups("discovery"),groups("confirmation")
    result=json.loads((HERE/"result.json").read_text())
    report={}
    for key,rows,ref in [("full",d,result),("omission",{k:v for k,v in d.items() if k!="1489.1"},result["exclude_H512"])]:
        alt=check(rows,c)
        assert all(abs(ref["P4"][k]-v)<1e-10 for k,v in alt.items())
        report[key]=alt
    all_rows=d|c
    assert [(x,y) for x,y in zip(all_rows["3152.1"],all_rows["3505.1"],strict=True) if x!=y]==[("575","585")]
    matches=sorted((i,j) for i,t in c.items() for j,u in d.items() if "002" not in u and t.count("002")==1
                   and t[0]!="002" and t[t.index("002")+1:]==u)
    assert [list(m) for m in matches]==result["witnesses"]["after"]
    assert d["1064.1"][-3:]==d["3505.1"][-3:]==d["2324.1"]
    assert c["1459.1"][0]==d["3505.1"][0] and c["1459.1"][-2:]==d["3505.1"][-2:]
    for f,h in json.loads((HERE/"substitution.json").read_text())["sources"].items():
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    report.update(exact_match_ids=matches, comparisons_checked=True)
    with (HERE/"tally-checks.json").open("x",encoding="utf8") as f:
        json.dump(report,f,indent=2)
        f.write("\n")
