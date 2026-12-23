"""Post-outcome Basarh comparison. Distinct catalogue categories at fixed sample size."""
from math import comb
from compare import HERE, HEAD, read, save, sha256
import json
import re

def categories(counts):
    n = sum(counts)
    return sum(1 - comb(n - c,10)/comb(n,10) for c in counts)

def compare():
    digest = sha256((HERE/"PARTNERS.md").read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    assert digest==(HERE/"partners.sha256").read_text().strip()
    data=[r for r in map(json.loads, read(HEAD/"normalized/brahmi.jsonl").splitlines())
          if r["source"]=="asi-ar-1903-04" and r["site"]=="Basarh"]
    results, failed = {}, []
    for r in data:
        tags={t for ts in r["tags"] for t in ts}
        k=r["entry"]
        if k!="29" and ("NAME" not in tags or tags.intersection({"TITLE","KIN"})):
            continue
        count=r.get("impressions")
        s=r.get("combinations_as_printed") or ""
        values=list(map(int,re.findall(r"\((\d+)\)",s)))
        if not values and re.search(r"\bon (\d+)\.?\s*$",s):
            values=[int(re.search(r"\bon (\d+)\.?\s*$",s)[1])]
        n=sum(values)
        if n!=count and (n or (count or 0)>=10):
            failed.append(dict(entry=k,count=count,listed=n))
        if n>=10:
            results[k]=dict(count=count,listed=n,main=n==count,printed_page=r["page_printed"],
                            categories=len(values),expected_in_ten=categories(values))
    ranks={}
    for label in ("main","sensitivity"):
        ranks[label]=sorted([k for k in results if results[k]["main"] or label=="sensitivity"],
                             key=lambda k:-results[k]["expected_in_ten"])
    return dict(entries=len(data),panels=ranks,results=results,mismatches_with_list_or_ten=failed)

if __name__=="__main__":
    assert categories([10])==1 and categories([1]*10)==10
    save("partners",compare())
