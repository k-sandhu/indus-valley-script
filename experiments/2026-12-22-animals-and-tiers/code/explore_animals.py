"""Exploratory scans of animals against site, city quarter, period, seal size and object type."""
import collections
import json
import re
import sys
import numpy as np
from common import *
from stats import pval

part = sys.argv[1]
rng = np.random.default_rng(2026122240 + int(part))
C = collections.Counter
fam = load_families()
B = 19999


def bh(ps):
    ps = np.asarray(ps); o = np.argsort(ps); q = np.empty(len(ps)); m = 1
    for r in range(len(ps) - 1, -1, -1):
        m = min(m, ps[o[r]] * len(ps) / (r + 1)); q[o[r]] = m
    return q


def cells(rows, col, strat=lambda r: 0, min_n=5, min_col=8):
    """Every animal-by-column cell against shuffles of the animal inside a stratum; two-sided, BH over cells."""
    rows = [r for r in rows if r["animal"] and r[col] is not None]
    keep = {c for c, n in C(r[col] for r in rows).items() if n >= min_col}
    rows = [r for r in rows if r[col] in keep]
    an = [a for a, n in C(r["animal"] for r in rows).most_common() if n >= min_n]
    cols = sorted(keep, key=str)
    allan = sorted({r["animal"] for r in rows}); A = np.array([allan.index(r["animal"]) for r in rows]); K = np.array([cols.index(r[col]) for r in rows])
    st = np.array([str(strat(r)) for r in rows]); n = len(rows)
    T0 = np.zeros((len(allan), len(cols))); np.add.at(T0, (A, K), 1)
    ref = np.zeros((B, len(allan), len(cols)), np.int16)
    for i in range(0, B, 1000):
        k = min(1000, B - i); L = np.empty((k, n), int)
        for s in np.unique(st):
            j = np.flatnonzero(st == s); L[:, j] = rng.permuted(np.broadcast_to(A[j], (k, len(j))), axis=1)
        flat = (np.arange(k)[:, None] * len(allan) + L) * len(cols) + K
        ref[i:i + k] = np.bincount(flat.ravel(), minlength=k * len(allan) * len(cols)).reshape(k, len(allan), len(cols))
    out = []
    for a in an:
        for c in cols:
            i, j = allan.index(a), cols.index(c); o = T0[i, j]; r = ref[:, i, j]
            p = min(1, 2 * min((1 + (r >= o).sum()) / (B + 1), (1 + (r <= o).sum()) / (B + 1)))
            out.append({"animal": a, "column": c, "observed": int(o), "expected": round(float(r.mean()), 1), "of": int(T0[i].sum()), "p": p})
    for x, q in zip(out, bh([x["p"] for x in out])):
        x["q"] = round(float(q), 4)
    return {"objects": n, "columns": {str(c): int((K == j).sum()) for j, c in enumerate(cols)}, "cells_tested": len(out), "lowest": sorted(out, key=lambda x: x["p"])[:14]}


def quarter(s):
    a = s["meta"]["area-section"].strip("-")
    if s["site"] == "Mohenjo-daro":
        m = re.match(r"(DK|HR|VS|SD|L|DM|MN|UPM|REM)", a); return m.group(1) if m else None
    if s["site"] == "Harappa":
        return "ET" if a.startswith(("ETT", "ET-")) or a == "ET" else "AB" if a.startswith("AB") else a[:1] if a[:1] in tuple("EFDGHJ") else None


sq = seals(fam); allseal = seals(fam, None)
SA = [s for s in allseal if s["site"] != "Unknown" and s["meta"]["region"] not in ("Other", "Central Asia", "Persian Gulf", "Mesopotamia")]
SQ = [s for s in sq if s in SA] if len(sq) < 0 else [s for s in SA if s["type"] == "SEAL:S"]
res = {}
if part == "1":
    res["square_seals_by_site"] = cells(SQ, "site")
    t = collections.defaultdict(C)
    for s in SQ:
        if s["animal"]:
            t[s["site"]][s["animal"]] += 1
    res["animals_at_sites_with_five_or_more"] = {k: dict(v.most_common()) for k, v in sorted(t.items(), key=lambda x: -sum(x[1].values())) if sum(v.values()) >= 5}
    for s in SQ:
        s["quarter"] = f"{s['site']}|{quarter(s)}" if quarter(s) else None
    res["square_seals_by_quarter_within_city"] = cells([s for s in SQ if s["site"] in ("Mohenjo-daro", "Harappa")], "quarter", strat=lambda r: r["site"])
    ea = {"Banawali", "Kalibangan", "Rakhigarhi", "Farmana", "Bhirrana", "Rupar"}
    for s in SQ:
        s["ghaggar"] = "Ghaggar towns" if s["site"] in ea else "elsewhere"
    res["ghaggar_towns"] = cells(SQ, "ghaggar", min_n=3)
if part == "2":
    har = [s for s in SQ if s["site"] == "Harappa"]
    for s in har:
        s["period"] = period(s["meta"]["time"]) if period(s["meta"]["time"]) in ("3B", "3B/C", "3C") else None
        s["uni"] = s["animal"]
    res["harappa_square_seals_by_period"] = cells(har, "period")
    md = [s for s in SQ if s["site"] == "Mohenjo-daro"]
    for s in md:
        v = s["meta"]["time"]; p = s["meta"]["period"]; s["level"] = next((x for x in (v, p) if x not in ("-", "", " ")), None)
        s["quarter"] = quarter(s)
    res["mohenjo_daro_levels"] = cells(md, "level", strat=lambda r: r["quarter"])
if part == "3":
    def size(s):
        h, v = (float(s["meta"][k] or 0) for k in ("horizontal(mm)", "vertical(mm)"))
        return (h * v) ** .5 if h >= 8 and v >= 8 and s["meta"]["preservation"] == "complete" else None
    pop = [dict(s, size=size(s)) for s in SQ if s["animal"]]
    pop = [s for s in pop if s["size"]]
    st = np.array([s["site"] for s in pop]); y = np.log([s["size"] for s in pop]); a = np.array([s["animal"] for s in pop])
    out = []
    for x in [k for k, n in C(a).most_common() if n >= 5]:
        m = a == x
        if x == "unicorn":
            use = np.ones(len(a), bool)
        else:
            use = m | (a == "unicorn")
        yy, mm, ss = y[use], m[use], st[use]
        # animal against the others (unicorn row) or against unicorns, shuffled within site
        yc = yy.copy()
        for s in np.unique(ss):
            yc[ss == s] -= yc[ss == s].mean()
        o = yc[mm].mean() - yc[~mm].mean(); r = np.empty(B)
        for i in range(0, B, 1000):
            k = min(1000, B - i); z = np.empty((k, len(yc)))
            for s in np.unique(ss):
                j = np.flatnonzero(ss == s); z[:, j] = rng.permuted(np.broadcast_to(yc[j], (k, len(j))), axis=1)
            r[i:i + k] = z[:, mm].mean(1) - z[:, ~mm].mean(1)
        out.append({"animal": x, "seals": int(m.sum()), "median_mm": round(float(np.exp(np.median(y[m]))), 1),
                    "size_ratio": round(float(np.exp(o)), 3), "against": "all others" if x == "unicorn" else "unicorn", "p": pval(abs(o), abs(r))})
    for x, q in zip(out, bh([x["p"] for x in out])):
        x["q"] = round(float(q), 4)
    res["complete_square_seal_size"] = {"seals": len(pop), "unicorn_median_mm": round(float(np.exp(np.median(y[a == "unicorn"]))), 1), "rows": out}
if part == "4":
    seen, rows = set(), []
    for f, rs in fam.items():
        site = rs[0]["site"]; ot = rs[0]["object_type"]
        kind = "seal" if ot.startswith("SEAL") else "sealing or tag" if ot.startswith("TAG") else "moulded tablet" if ot == "TAB:B" else "incised tablet" if ot == "TAB:I" else "copper tablet" if ot == "TAB:C" else None
        an = {animal(r["symbol"]) for r in rs} - {None}
        if not kind or len(an) != 1 or site == "Unknown" or rs[0]["region"] in ("Other", "Central Asia", "Persian Gulf", "Mesopotamia"):
            continue
        a = an.pop(); k = (kind, site, a, tuple(sorted(text(r) for r in rs)))
        if kind != "seal" and k in seen:
            continue
        seen.add(k); rows.append({"animal": a, "kind": kind, "site": site})
    res["animals_by_object_type_copies_collapsed"] = cells(rows, "kind", strat=lambda r: r["site"], min_n=5)
    t = collections.defaultdict(C)
    for r in rows:
        t[r["kind"]][r["animal"]] += 1
    res["counts"] = {k: dict(v.most_common(14)) for k, v in t.items()}
(PKG / f"explore-animals-{part}.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res))
