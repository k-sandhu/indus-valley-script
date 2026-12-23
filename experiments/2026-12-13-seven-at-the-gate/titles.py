"""Broaden the Basarh control group to named title holders after the main result."""
from compare import HEAD, read, save
from partners import categories
import json
import re

def titled():
    out={}
    for r in map(json.loads, read(HEAD/"normalized/brahmi.jsonl").splitlines()):
        if r["source"]!="asi-ar-1903-04" or r["site"]!="Basarh":
            continue
        tags={tag for ts in r["tags"] for tag in ts}
        if not {"TITLE","NAME"}.issubset(tags):
            continue
        values=list(map(int,re.findall(r"\((\d+)\)",r.get("combinations_as_printed") or "")))
        if sum(values)>=10 and sum(values)==r["impressions"]:
            out[r["entry"]]=dict(count=sum(values),page=r["page_printed"],
                                  categories=len(values),expected_in_ten=categories(values))
    return out

if __name__=="__main__":
    save("titled-controls",titled())
