"""Independent recount from the export: imports none of the package's modules."""
import collections
import json
import math
import random
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
rows = [json.loads(x) for x in open(PKG.parents[1] / "data/normalized/lipi_observed_faces.jsonl", encoding="utf-8")]
F = {}
for r in rows:
    if r["record_id"] not in ("3898.1", "6000.1"):
        F.setdefault(r["object_family_id"], []).append(r)
C = collections.Counter
random.seed(7)
T = {("032", "700"): 2, ("033", "700"): 3, ("034", "700"): 4}
R = {k: json.loads((PKG / f"result-{k}.json").read_text()) for k in ("Q21", "Q22", "Q23", "Q24")}
checks = {}

# Q-0021: distinct whole texts per period and tier, then a shuffle written from scratch
P = lambda t: 0 if t[:9] == "Period 3B" and t[9:11] != "/C" else 1 if t[:11] == "Period 3B/C" else 2 if t[:9] == "Period 3C" else None
txt = {}
for f, rs in F.items():
    v = {T.get(tuple(r["signs_reading_rtl"])) for r in rs} - {None}
    p = P(rs[0]["metadata"]["time"])
    if v and p is not None and rs[0]["site"] == "Harappa" and rs[0]["object_type"][:3] == "TAB":
        whole = all(r["complete_observed"] and not r["has_unknown_sign"] for r in rs) and len(rs) > len([r for r in rs if tuple(r["signs_reading_rtl"]) in T])
        key = (rs[0]["object_type"],) + tuple(sorted("-".join(r["signs_reading_rtl"]) for r in rs)) if whole else (f,)
        txt.setdefault(key, [v.pop(), set()])[1].add(p)
tab = [[sum(t == k and p in s for t, s in txt.values()) for p in range(3)] for k in (2, 3, 4)]
checks["Q21_table"] = tab == R["Q21"]["primary_distinct_texts"]["counts_by_tier_2_3_4_and_column"]


def kw(tiers, scores):
    a = [x for s in scores for x in s]; g = sum(a) / len(a); q = 0
    for k in (2, 3, 4):
        b = [x for t, s in zip(tiers, scores) if t == k for x in s]
        q += len(b) * (sum(b) / len(b) - g) ** 2
    return q


ti = [t for t, _ in txt.values()]; sc = [sorted(s) for _, s in txt.values()]
o = kw(ti, sc); n = 0
for _ in range(20000):
    random.shuffle(ti); n += kw(ti, sc) >= o - 1e-9
checks["Q21_trend_p_recomputed"] = (n + 1) / 20001

# Q-0023: exact hypergeometric tail for unicorns at Mohenjo-daro and the seal-weighted HHI
bad = {"None", "-", "?", "Unknown", "Othr", "Misc", "MISC", "Scene", "T-A-T", "T-M-T", "Mult", "Cros", "Anth", "Phyt", "Bull:i", "Bull:i:J", "Bull:i:S"}
S = [(rs[0]["site"], "unicorn" if rs[0]["symbol"].lower().startswith("bull1") else rs[0]["symbol"].split(":")[0], rs[0]["symbol"])
     for rs in F.values() if any(r["object_type"] == "SEAL:S" for r in rs)]
six = {"Mohenjo-daro", "Harappa", "Dholavira", "Chanhu-daro", "Kalibangan", "Lothal"}
K = [(s, a) for s, a, y in S if s in six and y not in bad]
N, U, M = len(K), sum(a == "unicorn" for _, a in K), sum(s == "Mohenjo-daro" for s, _ in K)
x = sum(a == "unicorn" and s == "Mohenjo-daro" for s, a in K)
checks["unicorns_at_Mohenjo-daro"] = {"observed": x, "expected": U * M / N,
    "exact_p_as_few": sum(math.comb(M, i) * math.comb(N - M, U - i) for i in range(max(0, U - N + M), x + 1)) / math.comb(N, U)}
na = C(a for _, a in K); num = den = 0
for a, k in na.items():
    if a != "unicorn" and k >= 5:
        c = C(s for s, b in K if b == a); num += sum(v * v for v in c.values()) / k; den += k
checks["Q23_hhi"] = {"recomputed": num / den, "matches": abs(num / den - R["Q23"]["card_rule"]["hhi_mean_by_seal"]["observed"]) < 1e-9, "seals": N == R["Q23"]["card_rule"]["seals"]}

# Q-0024: the different-animal pairs and how much they depend on the Ghaggar towns
checks["Q24_pairs_sites"] = sorted({tuple(sorted((a[2], b[2]))) for a, b, _ in R["Q24"]["exact_text"]["every_different_animal_pair"]})

# extra exploratory numbers
G = {"Banawali", "Kalibangan", "Rakhigarhi", "Farmana", "Bhirrana", "Rupar"}
ext = {f: rs[0]["region"] for f, rs in F.items()}
L = [(rs[0]["site"], rs[0]["symbol"]) for rs in F.values() if any(r["object_type"] == "SEAL:S" for r in rs)
     and rs[0]["site"] != "Unknown" and rs[0]["region"] not in ("Other", "Central Asia", "Persian Gulf", "Mesopotamia") and rs[0]["symbol"] not in bad]
uni = lambda s: s.lower().startswith("bull1")


def tail(sites):
    n_, k_, m_, z = len(L), sum(uni(y) for _, y in L), sum(s in sites for s, _ in L), sum(uni(y) and s in sites for s, y in L)
    return {"unicorn": f"{z}/{m_}", "elsewhere": f"{k_ - z}/{n_ - m_}",
            "exact_p_as_few": sum(math.comb(m_, i) * math.comb(n_ - m_, k_ - i) for i in range(0, z + 1)) / math.comb(n_, k_)}


checks["exploratory_unicorn_share"] = {"Banawali": tail({"Banawali"}), "Kalibangan": tail({"Kalibangan"}), "Ghaggar towns": tail(G), "Ghaggar towns without Banawali": tail(G - {"Banawali"})}
har = [(rs[0]["metadata"]["area-section"], {T.get(tuple(r["signs_reading_rtl"])) for r in rs} - {None}, rs[0]["metadata"]["excavation-idno"]) for rs in F.values()
       if rs[0]["site"] == "Harappa" and rs[0]["object_type"][:3] == "TAB"]
hf = [v for a, v, reg in har if a.startswith("F") and v and reg[:1] == "H" and "-" in reg]
checks["HARP_finds_on_Mound_F"] = f"{sum(4 in v for v in hf)}/{len(hf)} tablets with four strokes"
(PKG / "verification.json").write_text(json.dumps(checks, indent=1)); print(json.dumps(checks, indent=1))
