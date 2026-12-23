"""Look up the photograph check for the closing signs behind F-0035. Usage: python closing_signs.py OUT.json"""
import collections
import json
import sys

import inputs

rows = inputs.read_jsonl(inputs.FACES)
name = {r["record_id"]: r["source_cisi"] for r in rows}
table = inputs.sign_table("base")
last = {name[r["rid"]]: r for r in table if r["pos"] == r["len"] - 1}
out = {"three_large_seals": {s: {"closing_sign": last[s]["sign"], "state": last[s]["state"]} if s in last
                             else "not among the 957 checked seals" for s in ("M-6", "M-16", "M-649")},
       "checked_seals_by_closing_sign": {
           s: dict(collections.Counter(r["state"] for r in last.values() if r["sign"] == s))
           for s in ("001", "595", "679", "820")}}
with open(sys.argv[1], "x", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
