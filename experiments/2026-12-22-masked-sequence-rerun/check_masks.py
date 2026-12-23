"""Compare each fast masked calculation with a slow one written separately, on a random mask no result uses.

Usage: python check_masks.py NAME
"""
import collections
import json
import math
import sys

import numpy as np

import findings as F
import inputs
from findings import cs, nested

NAME = sys.argv[1]
MASK = inputs.mask("uniform", 10 ** 6)


def hide(seq, records):
    h = F.hidden(records, MASK)
    return tuple(None if i in h else s for i, s in enumerate(seq))


class SlowModel(cs.Model):
    """The original model, fitted by loops that skip every masked sign."""

    def __init__(self, rows, alpha):
        self.alpha = float(alpha)
        self.signs = sorted({s for r in rows for s in r["m"] if s}) + [cs.UNKNOWN]
        self.index = {s: i for i, s in enumerate(self.signs)}
        self.unigram = np.full(len(self.signs), .5)
        self.position, self.metadata, self.bigram = (collections.defaultdict(collections.Counter) for _ in range(3))
        for r in rows:
            L = len(r["m"])
            for i, s in enumerate(r["m"]):
                if s:
                    c = self.index[s]
                    self.unigram[c] += 1
                    self.position[L, i][c] += 1
                    self.metadata[L, i, r["stratum"]][c] += 1
                    if i and r["m"][i - 1]:
                        self.bigram[self.index[r["m"][i - 1]]][c] += 1
        self.unigram /= self.unigram.sum()
        self.pc, self.mc, self.bc, self.combo = {}, {}, {}, {}


def previous():
    f = F.Previous()
    ok = f.visible(MASK)
    pair_ok = ok & np.r_[False, ok[:-1]] & (f.i > 0)
    for r, recs in zip(f.rows, f.records):
        r["m"] = hide(r["seq"], recs)
    fast, n = f.split(f.sign, ok, pair_ok, f.outer != 2, f.outer == 2)
    worst, count = 0., 0
    for a in (5, 100, 2000):
        model = SlowModel([r for r, k in zip(f.rows, f.outer) if k != 2], a)
        total, count = collections.Counter(), 0
        for r, k in zip(f.rows, f.outer):
            if k != 2:
                continue
            m = r["m"]
            for i in range(1, len(m)):
                if m[i] and m[i - 1]:
                    c = model.index.get(m[i], model.index[cs.UNKNOWN])
                    for name, p in zip(("P", "PM", "PMB"), model.distributions(len(m), i, r["stratum"], m[i - 1])):
                        total[name] += math.log2(p[c])
                    count += 1
        worst = max([worst] + [abs(total[k] - fast[k, a]) for k in total])
    return {"signs": [n, count], "largest_difference_bits": worst, "same": n == count and worst < 1e-6}


def two_signs():
    """Score 150 hidden signs by multiplying the probability of the whole text for every candidate."""
    f = F.TwoSigns()
    seqs = [hide(r["seq"], recs) for r, recs in zip(f.rows, f.records)]
    train = [s for s, k in zip(seqs, f.fold) if k != 1]
    test = [(i, s) for i, (s, k) in enumerate(zip(seqs, f.fold)) if k == 1]
    fast = f.fold_scores(train, test, 20., 20)
    signs = sorted({s for t in train for s in t if s}) + [cs.UNKNOWN]
    n = len(signs)
    uni = collections.Counter(s for t in train for s in t if s)
    weight = {s: uni[s] + .5 for s in signs}
    mass = sum(weight.values())
    one, two = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for t in train:
        x = ("<", "<") + t + (">",)
        for a, b, c in zip(x, x[1:], x[2:]):
            if b and c:
                one[b][c] += 1
                if a:
                    two[a, b][c] += 1
    ends = sum(t[-1] is not None for t in train) + .5

    def p1(b, c):
        if b == "<":
            prior = 0. if c == ">" else weight[c] / mass
        else:
            prior = (ends if c == ">" else weight[c]) / (mass + ends)
        return (one[b][c] + 20 * prior) / (sum(one[b].values()) + 20)

    def p2(a, b, c):
        t = two.get((a, b))
        return p1(b, c) if t is None else (t[c] + 20 * p1(b, c)) / (sum(t.values()) + 20)

    known, rows, k = set(signs), [], 0
    for _, t in test:
        x = [s if s is None or s in known else cs.UNKNOWN for s in t]
        x = ["<", "<"] + x + [">"]
        for i in range(2, len(t) + 2):
            if None in x[i - 2:i + 3]:
                continue
            if k % 11 == 0 and len(rows) < 150:
                full = []
                for m in (lambda a, b, c: p1(b, c), p2):
                    v = []
                    for s in signs:
                        y = x[:i] + [s] + x[i + 1:]
                        v.append(math.prod(m(*y[j - 2:j + 1]) for j in range(i, min(i + 3, len(y)))))
                    full.append(np.array(v) / sum(v))
                g = signs.index(x[i])
                rows.append((k, *[-math.log2(v[g]) for v in full],
                             *[float(np.sort(v)[-1] - v[g] < 1e-13 and x[i] == t[i - 2]) for v in full]))
            k += 1
    rows = np.array(rows)
    sel = fast[rows[:, 0].astype(int)]
    loss = float(np.abs(sel[:, 3:5] - rows[:, 1:3]).max())
    hits = int((sel[:, 1:3] != rows[:, 3:5]).sum())
    return {"slots": [len(fast), k], "compared": len(rows), "largest_difference_bits": loss,
            "different_hits": hits, "same": len(fast) == k and loss < 1e-6 and hits == 0}


def families():
    """Kneser-Ney and family model for one fold by loops, at the smoothing weight the fast version chose."""
    f = F.Families()
    ev = f.evaluator(MASK)
    _, lams, _ = ev.evaluate(f.cls, f.ncls)
    fold = 3
    s = ev.splits[fold]
    n = collections.defaultdict(collections.Counter)
    cn, cc = collections.defaultdict(collections.Counter), collections.Counter()
    vocab, cls = f.data.vocab, dict(zip(f.data.vocab, f.cls))
    size, use = collections.Counter(cls.values()), collections.Counter()
    rows = [(hide(d["text"], d["records"]), d["fold"]) for d in f.items]
    pairs = [[(a, b) for t, k in rows if (k == fold) == want for a, b in zip(("<",) + t, t) if a and b]
             for want in (False, True)]
    for a, b in pairs[0]:
        n[a][b] += 1
        cn[cls.get(a, "<")][cls[b]] += 1
        use[b] += 1
        cc[cls[b]] += 1
    left = collections.Counter(b for a in n for b in n[a])
    kinds = sum(left.values())
    total = 0.
    for a, b in pairs[1]:
        p = (left[b] + .5) / (kinds + .5 * len(vocab))
        N = sum(n[a].values()) if a in n else 0
        if N:
            p = max(n[a][b] - .75, 0) / N + .75 * len(n[a]) / N * p
        q = cn[cls.get(a, "<")]
        c = (q[cls[b]] + .5) / (sum(q.values()) + .5 * len(size)) * (use[b] + .5) / (cc[cls[b]] + .5 * size[cls[b]])
        total -= math.log2(lams[fold] * p + (1 - lams[fold]) * c)
    pc = F.analyze_step1.class_probs(s["pt"], s["ct"], s["pe"], s["ce"], f.cls, f.ncls)
    fast = -float(np.log2(lams[fold] * s["kn"] + (1 - lams[fold]) * pc).sum())
    return {"signs": [len(s["ce"]), len(pairs[1])], "largest_difference_bits": abs(fast - total),
            "same": len(s["ce"]) == len(pairs[1]) and abs(fast - total) < 1e-6}


def small():
    """Lines, strokes, edges, seal repeats and fish, each rebuilt from texts with the masked signs replaced."""
    out = {}
    f = F.Lines()
    ref = collections.defaultdict(set)
    for r in inputs.read_jsonl(inputs.CLEAN):
        ref[hide(r["signs_reading_rtl"], [r["record_id"]])].add(r["object_family_id"])
    ref = list(ref.items())
    has = lambda w, fam: F.linebreaks.contains(ref, w, fam)
    better = worse = 0
    for fam, lines, orders in f.faces:
        a = np.mean([has(w, fam) for w in lines])
        b = max(np.mean([has(w, fam) for w in o]) for o in orders)
        better, worse = better + (a > b), worse + (a < b)
    s = f.stat(MASK)
    out["lines"] = [int(better), int(worse)] == [s["lines"], s["crossings"]]
    f = F.Strokes()
    coding = F.common.load_coding(F.CODING)
    texts = [tuple(x or "?" for x in hide(d["text"], d["records"])) for d in f.items]
    out["strokes"] = (sorted(p for p in F.analyze_step4.ivs_pairs(texts, coding)[0] if p[1] != "?")
                      == sorted(f.pairs(MASK)))
    f = F.Repeats()
    s0, T0, e0, _ = F.identity.kn_bigram([t for t, _ in f.carriers], f.vocab)
    out["bigram_without_mask"] = all(np.allclose(a, b, rtol=0, atol=1e-14) for a, b in zip(f.bigram({}), (s0, T0, e0)))
    long = [hide(t, [r]) for t, _, r in f.seals if len(t) >= 6]
    n = sum(len(a) == len(b) and all(x == y or not x or not y for x, y in zip(a, b))
            for i, a in enumerate(long) for b in long[i + 1:])
    out["long_seals_that_could_match"] = n == f.stat(MASK)["six_plus_could_match"]
    f = F.Fish()
    rank = {s: i for i, s in enumerate(f.model["order"]["codes"])}
    votes = collections.defaultdict(list)
    for r, recs in zip(f.rows, f.records):
        t = hide(r["seq"], recs)
        for a, b in zip(t, t[1:]):
            if a in rank and b in rank and a != b:
                votes[r["component"]].append(1 if rank[a] < rank[b] else -1)
    out["fish"] = math.isclose(np.mean([np.mean(v) for v in votes.values()]), f.stat(MASK)["mean_vote"])
    return {**out, "same": all(out.values())}


print(json.dumps({NAME: {"previous": previous, "two-signs": two_signs, "families": families, "small": small}[NAME]()},
                 default=lambda o: o.item()))
