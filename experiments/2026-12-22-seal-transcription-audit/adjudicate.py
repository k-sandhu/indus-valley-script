"""Build blind adjudication sheets from the readings, then turn the picks into rates.

build:  python -P adjudicate.py build KEY.json PACKETS OUTDIR first=a.jsonl[,b.jsonl] [second=c.jsonl]
decide: python -P adjudicate.py decide KEY.json OUTDIR RESULTS.json X=picks.jsonl[,..] Y=picks.jsonl[,..]

A query is a place where the first reader's best number is not the recorded number. Where
the counts differ, the whole stretch of non-matching signs around the gap is one query.
"hidden" queries are places on double-read seals where the first reader agreed and the
second did not. "control" sheets show places both readings leave unquestioned.
Every single-sign sheet has five drawings in shuffled order; division sheets have the
recorded run and the reader's run. Sheets carry no codes and do not mark their group.
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from prepare import FACES, LABEL_FONT, SEED, glyph, sha
from score import BASE, align

LETTERS = "ABCDE"


def load(spec):
    out = {}
    for p in spec.split(","):
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                k = r.get("label") or r.get("query")
                if k in out:
                    raise ValueError("read twice: " + k)
                out[k] = r
    return out


def segments(rec, signs):
    """Split an alignment into agreed positions and queries (recorded run, reader run, j)."""
    al, agreed, queries, k = align(rec, signs), [], [], 0
    while k < len(al):
        if al[k][2] == "exact":
            agreed.append((al[k][0], al[k][1]))
            k += 1
            continue
        e = k
        while e < len(al) and al[e][2] != "exact":
            e += 1
        run = al[k:e]
        if any(i is None or j is None for i, j, _ in run):
            queries.append(run)
        else:
            queries += [[x] for x in run]
        k = e
    return agreed, queries


def similar(code, codes, skip, n, rng):
    """Signs like this one: same graphic base first, then neighbours in the numbered chart."""
    fam = [c for c in codes if c not in skip and c != code and BASE.get(c) and BASE.get(c) == BASE.get(code)]
    rng.shuffle(fam)
    at = min(range(len(codes)), key=lambda t: abs(int(codes[t]) - int(code)))
    near = [c for c in codes[max(0, at - 6):at + 7] if c not in skip and c != code and c not in fam]
    rng.shuffle(near)
    return (fam[:max(1, n // 2)] + near + fam[max(1, n // 2):])[:n]


def draw_run(run):
    if not run:
        im = Image.new("L", (110, 96), 255)
        ImageDraw.Draw(im).text((8, 36), "no sign", fill=0, font=ImageFont.truetype(LABEL_FONT, 20))
        return im
    im = Image.new("L", (96 * len(run), 96), 255)
    for t, c in enumerate(run):
        im.paste(glyph(c), (96 * t, 0))
    return im


def sheet(qid, packet, text, left, right, options, out):
    pic = Image.open(packet).convert("L")
    pic.thumbnail((1360, 780))
    f = ImageFont.truetype(LABEL_FONT, 22)
    im = Image.new("L", (1400, pic.height + 330), 255)
    im.paste(pic, (20, 10))
    d, y = ImageDraw.Draw(im), pic.height + 20
    d.text((20, y), f"{qid}.  {text}", fill=0, font=f)
    d.text((20, y + 40), "Left neighbour", fill=0, font=f)
    im.paste(draw_run([left]) if left else Image.new("L", (96, 96), 235), (190, y + 34))
    d.text((330, y + 40), "Right neighbour", fill=0, font=f)
    im.paste(draw_run([right]) if right else Image.new("L", (96, 96), 235), (510, y + 34))
    x = 20
    for letter, run in zip(LETTERS, options):
        g = draw_run(run)
        d.text((x, y + 150), letter, fill=0, font=f)
        im.paste(g, (x + 28, y + 160))
        d.rectangle((x + 26, y + 158, x + 30 + g.width, y + 262), outline=120)
        x += g.width + 70
    im.save(out)


def single(group, lab, rec, read, left_of, i, j, reader_codes, codes, rng):
    """One sign, five drawings: the recorded one, the reader's, then similar signs."""
    opts = [rec[i]] + [c for c in dict.fromkeys(reader_codes) if c != rec[i] and c in codes][:3]
    srcs = opts[:2]
    while len(opts) < 5:
        opts.append(similar(srcs[len(opts) % len(srcs)], codes, set(opts), 1, rng)[0])
    return {"group": group, "kind": "single", "label": lab, "rec": [i], "options": [[c] for c in opts],
            "text": f"Which drawing fits sign {j + 1} from the left, of {len(read)} counted?",
            "nb": [rec[i - 1] if i - 1 in left_of else None, rec[i + 1] if i + 1 in left_of else None]}


def build(keyf, packets, outdir, spec):
    key = {k["label"]: k for k in json.loads(Path(keyf).read_text(encoding="utf-8"))}
    first, second = load(spec["first"]), load(spec["second"]) if "second" in spec else {}
    if set(first) != set(key):
        raise ValueError(f"first reader covers {len(set(first) & set(key))} of {len(key)} seals")
    codes = sorted({c for x in FACES.open(encoding="utf-8") for c in json.loads(x)["signs_visual_ltr"]
                    if c.isdigit() and int(c) > 0}, key=int)
    rng, items, calm = random.Random(SEED + "|adjudication"), [], []
    for lab, k in key.items():
        rec, read = k["signs_visual_ltr"], first[lab]["signs"]
        agreed, queries = segments(rec, read)
        left_of = {i: j for i, j in agreed}
        hidden = {}
        if lab in second:
            seen, _ = segments(rec, second[lab]["signs"])
            ok = {i for i, _ in seen}
            al2 = {i: j for i, j, _ in align(rec, second[lab]["signs"]) if i is not None}
            hidden = {i: al2.get(i) for i, _ in agreed if i not in ok}

        for run in queries:
            ri, rj = [i for i, _, _ in run if i is not None], [j for _, j, _ in run if j is not None]
            if len(run) == 1 and ri and rj:
                items.append(single("query", lab, rec, read, left_of, ri[0], rj[0],
                                    [c for c in read[rj[0]]["codes"] if c != "?"], codes, rng))
                continue
            a, b = [rec[i] for i in ri], [read[j]["codes"][0] for j in rj]
            if "?" in b or any(c not in codes for c in b):
                b = [c for c in b if c in codes]
            opts = [a] if a == b else [a, b]
            before = [j for i, j in agreed if (i < min(ri) if ri else j < min(rj))]
            at = max(before) + 1 if before else 0
            span = max(len(rj), 1)
            where = f"at sign {at + 1}" if span == 1 else f"at signs {at + 1} to {at + span}"
            lo = min(ri) - 1 if ri else max([i for i, j in agreed if j < min(rj)], default=-1)
            hi = max(ri) + 1 if ri else lo + 1
            items.append({"group": "query", "kind": "division", "label": lab, "rec": ri, "options": opts,
                          "text": f"Which row fits what stands {where} from the left, of about {len(read)} signs?",
                          "nb": [rec[lo] if lo in left_of else None, rec[hi] if hi < len(rec) and hi in left_of else None]})
        for i, j2 in hidden.items():
            alt = [c for c in second[lab]["signs"][j2]["codes"] if c != "?"] if j2 is not None else []
            items.append(single("hidden", lab, rec, read, left_of, i, left_of[i], alt, codes, rng))
        calm += [(lab, rec, read, left_of, i, j, [c for c in read[j]["codes"] if c != "?"])
                 for i, j in agreed if i not in hidden]
    n = max(30, math.ceil(sum(x["group"] == "query" for x in items) / 3))
    for args in rng.sample(calm, min(n, len(calm))):
        items.append(single("control", *args, codes, rng))
    rng.shuffle(items)
    out = Path(outdir)
    (out / "sheets").mkdir(parents=True, exist_ok=False)
    (out / "key").mkdir()
    for t, it in enumerate(items, 1):
        it["query"] = f"Q{t:03d}"
        order = list(range(len(it["options"])))
        rng.shuffle(order)
        it["options"] = [it["options"][o] for o in order]
        it["recorded_letter"] = LETTERS[order.index(0)]
        sheet(it["query"], Path(packets) / f"{it['label']}.png", it["text"], *it["nb"], it["options"],
              out / "sheets" / f"{it['query']}.png")
    (out / "key/QUERIES.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    print({"sheets": len(items), "groups": dict(Counter(f"{x['group']}/{x['kind']}" for x in items)),
           "queries_sha256": sha(out / "key/QUERIES.json")})


def verdict(it, x, y):
    """supported, contradicted or open, with the type of a contradiction."""
    r = it["recorded_letter"]
    if x == r and y == r:
        return "supported", None, 0
    if x in LETTERS and y in LETTERS and r not in (x, y):
        rec = it["options"][LETTERS.index(r)]
        picks = [it["options"][LETTERS.index(p)] for p in (x, y)]
        if it["kind"] == "division":
            lost = sum((Counter(rec) - Counter(picks[0])).values())
            return "contradicted", "division", lost
        same = all(BASE.get(p[0]) and BASE.get(p[0]) == BASE.get(rec[0]) for p in picks)
        return "contradicted", "variant" if same else "different sign", 1
    return "open", None, max(len(it["rec"]), 0)


def interval(per_seal, denom, reps=10000):
    if not denom:
        return None
    rng, a, b = np.random.default_rng(20261222), np.array(per_seal, float), np.array(denom, float)
    idx = rng.integers(0, len(a), (reps, len(a)))
    q = np.percentile(a[idx].sum(1) / b[idx].sum(1), [2.5, 97.5])
    return {"count": float(a.sum()), "of": float(b.sum()), "share": float(a.sum() / b.sum()), "ci95": [float(v) for v in q]}


def decide(keyf, outdir, results, spec):
    key = json.loads(Path(keyf).read_text(encoding="utf-8"))
    items = json.loads((Path(outdir) / "key/QUERIES.json").read_text(encoding="utf-8"))
    X, Y = load(spec["X"]), load(spec["Y"])
    miss = [i["query"] for i in items if i["query"] not in X or i["query"] not in Y]
    if miss:
        raise ValueError("sheets without two picks: " + " ".join(miss))
    for i in items:
        for P in (X, Y):
            if P[i["query"]]["pick"] not in (*LETTERS[:len(i["options"])], "none", "cannot"):
                raise ValueError("unusable pick on " + i["query"])
    ctr = [i for i in items if i["group"] == "control"]
    res = {"controls": {n: {"right": sum(P[i["query"]]["pick"] == i["recorded_letter"] for i in ctr), "of": len(ctr)}
                        for n, P in (("X", X), ("Y", Y))},
           "same_pick": {g: [sum(X[i["query"]]["pick"] == Y[i["query"]]["pick"] for i in items if i["group"] == g),
                             sum(i["group"] == g for i in items)] for g in ("query", "hidden", "control")}}
    lost, openn, seal_bad, seal_open, types, detail = Counter(), Counter(), set(), set(), Counter(), []
    classes = defaultdict(Counter)
    for i in items:
        v, t, n = verdict(i, X[i["query"]]["pick"], Y[i["query"]]["pick"])
        classes[i["group"]][v] += 1
        detail.append({"query": i["query"], "label": i["label"], "group": i["group"], "kind": i["kind"], "verdict": v,
                       "type": t, "recorded_positions": i["rec"], "X": X[i["query"]], "Y": Y[i["query"]]})
        if i["group"] != "query":
            continue
        if v == "contradicted":
            lost[i["label"]] += n
            seal_bad.add(i["label"])
            types[t] += max(n, 1)
        elif v == "open":
            openn[i["label"]] += n
            seal_open.add(i["label"])

    def block(ks):
        L, D, one = [k["label"] for k in ks], [len(k["signs_visual_ltr"]) for k in ks], [1] * len(ks)
        return {"seals": len(ks), "signs_contradicted": interval([lost[l] for l in L], D),
                "signs_contradicted_or_open": interval([lost[l] + openn[l] for l in L], D),
                "seals_contradicted": interval([l in seal_bad for l in L], one),
                "seals_contradicted_or_open": interval([l in seal_bad or l in seal_open for l in L], one)}

    res.update({"verdicts": {g: dict(c) for g, c in classes.items()}, "contradiction_types": dict(types), "all": block(key),
                "by_type": {t: block([k for k in key if k["type"] == t]) for t in sorted({k["type"] for k in key})},
                "by_site": {s: block([k for k in key if (k["site"] if k["site"] in ("Mohenjo-daro", "Harappa") else "other") == s])
                            for s in ("Mohenjo-daro", "Harappa", "other")}})
    Path(results).write_text(json.dumps(res, indent=1), encoding="utf-8")
    (Path(outdir) / "key/VERDICTS.json").write_text(json.dumps(detail, indent=1), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("controls", "same_pick", "verdicts", "contradiction_types", "all")}, indent=1))


if __name__ == "__main__":
    spec = dict(a.split("=", 1) for a in sys.argv[5:])
    (build if sys.argv[1] == "build" else decide)(sys.argv[2], sys.argv[3], sys.argv[4], spec)
