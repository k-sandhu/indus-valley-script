"""Audit the frozen record and recompute results with alternative arithmetic."""
import hashlib
import json
from fractions import Fraction
from math import comb, prod
from collections import Counter
from pathlib import Path
from sample import HERE, RAW, save


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def recount(tables):
    # Count placements of hits among fixed cases and controls. The scorer instead
    # chooses case labels among fixed hits and misses.
    counts = Counter({0:1})
    for a,b,c,d in tables:
        nxt = Counter()
        for k,v in counts.items():
            for i in range(max(0,a-d),min(a+b,a+c)+1):
                nxt[k+i] += v*comb(a+b,i)*comb(c+d,a+c-i)
        counts = nxt
    observed = sum(row[0] for row in tables)
    return Fraction(sum(v for k,v in counts.items() if k>=observed),sum(counts.values()))


def check():
    results = read("result.json")
    events = [json.loads(line) for line in (HERE/"round.access.jsonl").read_text().splitlines()]
    freeze = read("frozen.json")["frozen"]
    assert read("shots-synthetic.json")["pass"]
    assert read("inspected.json")["opened"] and read("round.json")["opened"]
    assert len([e for e in events if e["half"]=="confirmation"])==1
    assert events[-1]==results["access"]["event"] and events[-1]["utc"]>freeze["utc"]
    assert freeze["predictions_sha256"]==sha(HERE/"PREDICTIONS.json")==events[-1]["predictions_sha256"]
    for f,digest in freeze["artifacts"].items():
        path = Path(f)
        # Keep the original freeze verifiable after relocation.
        local = HERE/path.name if path.name!="sign_components_v1.tsv" else HERE.parent/"2026-10-12-structure-first/step1-signs"/path.name
        assert sha(local)==digest
    assert not events[-1]["fresh_claim_allowed"]
    assert len(read("ledger.json")["splits"][events[-1]["split_id"]]["reads"])==1
    for f,h in read("sources.json")["source_sha256"].items():
        assert sha(f)==h
    assert sha(RAW/"read.html")==read("sources.json")["guide_sha256"]
    tables = {k:results[k] for k in ["P1","P2","P3"]}
    tables.update(results["sensitivity"])
    tables.update({"no512_"+k:results["exclude_H512"][k] for k in ["P1","P2","P3"]})
    tails = {}
    for k,v in tables.items():
        p = recount(v["tables"])
        assert abs(float(p)-v["p"])<1e-12
        tails[k]=str(p)
    assert not any(results[k]["passed"] for k in ["P1","P2","P3","P4"])
    assert not results["joint_pass"] and results["credence"]==.05
    # Check identifiers independently against the logged extracts.
    rows=[]
    for half,meta in [("discovery",read("discovery-log.json")),("confirmation",results["access"])]:
        path=RAW/(half+".json")
        assert sha(path)==meta["local_sha256"]
        pool=json.loads(path.read_text(encoding="utf8"))
        groups={r["group"] for r in pool if r["typ"]=="SEAL:S"}
        picked=[min((r for r in pool if r["group"]==g and r["typ"]=="SEAL:S"),key=lambda r:r["id"]) for g in groups]
        rows.extend(picked)
    assert len(rows)==len({r["group"] for r in rows})==936
    seven=read("seven-exploratory.json")
    for x in ["575","585"]:
        ids={r["id"] for r in rows if "017 "+x in " ".join(r["text"])}
        assert ids==set(seven["all_square"]["seven_before"][x])
    for t in [*seven["tests"].values(),*seven["per_half"].values()]:
        m=t["shuffled_maximum"]
        assert sum(m.values())==19999
        assert sum(v for k,v in m.items() if int(k)>=t["target"])==t["at_least_target"]
    for k,record in read("frequency-sensitivity.json").items():
        if not isinstance(record,dict):
            continue
        z = prod(Fraction(s-i,n-i) for n,s,t in record["table_n_sevens_target"] for i in range(t))
        assert str(z)==record["fraction"]
        assert abs(float(z*record["comparisons"])-record["bonferroni"])<1e-12
    assert all(k in {r["id"] for r in rows} for pair in results["witnesses"]["after"] for k in pair)
    return dict(verified=True,exact_tails=tails,freeze_and_logs=True,square_components=len(rows),
                source_files=len(read("sources.json")["source_sha256"]),sensitivity_fractions=5,
                permutation_histograms=8,scope="Internal checks. No second load or independent rerun of the Monte Carlo draws.")


if __name__=="__main__":
    save(HERE/"checks.json",check())
