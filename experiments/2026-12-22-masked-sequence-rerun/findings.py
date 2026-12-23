"""The eight statistics, each able to run on texts with some signs masked.

A masked sign is unknown. It is never predicted, never used as context, never counted at a text's
edge, and never matches anything. With an empty mask every class gives the original result; see
reproduce.py. Where several records carry one text and the original analysis counts it once, a
position is masked only if it is masked on every record that carries the text.
"""
import collections
import hashlib
import json
import math
import random
import sys

import numpy as np
from scipy.sparse import csr_matrix

import inputs
from inputs import ROOT

FIRST = ROOT / "experiments/2026-10-12-structure-first"
for p in (FIRST, FIRST / "step1-signs", FIRST / "step3-segmentation", FIRST / "step4-numerals",
          ROOT / "src/methods", ROOT / "src/six_hour", ROOT / "experiments/2026-10-12-seal-text-identity", ROOT):
    sys.path.insert(0, str(p))
import common  # noqa: E402
import analyze_step1  # noqa: E402
import analyze_step4  # noqa: E402
import analysis as identity  # noqa: E402
import conditional_structure as cs  # noqa: E402
import linebreaks  # noqa: E402
import nested_conditional as nested  # noqa: E402

sys.path.insert(0, str(ROOT / "experiments/2026-10-20-fish-context"))
import study as fish_study  # noqa: E402

CODING = FIRST / "step1-signs/sign_components_v1.tsv"
FISH_MODEL = ROOT / "experiments/2026-10-20-fish-context/discovery-v2/model.json"
SEED = inputs.SEED


def hidden(records, mask):
    """Positions masked on every record that carries the text."""
    sets = [mask.get(r) for r in records]
    return set.intersection(*sets) if all(sets) else set()


def distinct_texts(population, variant):
    common.CLEAN = inputs.path("clean", population, variant)
    return common.load_clean()


class Finding:
    larger_is_stronger = True

    def __init__(self, population="full", variant="base"):
        self.population, self.variant = population, variant
        self.prepare()


# ------------------------------------------------------------------ F-0022
class Edges(Finding):
    """Entropy of first signs minus entropy of last signs, divided by the log of the sign count."""
    main = "asymmetry"

    def prepare(self):
        self.texts = [d for d in distinct_texts(self.population, self.variant) if len(d["text"]) >= 2]

    def masked(self, mask):
        out = []
        for d in self.texts:
            h = hidden(d["records"], mask)
            out.append([None if i in h else s for i, s in enumerate(d["text"])])
        return out

    @staticmethod
    def measure(texts):
        inv = math.log2(len({s for t in texts for s in t if s is not None}))
        ends = [collections.Counter(t[i] for t in texts if t[i] is not None) for i in (0, -1)]
        h = [-sum(v / n * math.log2(v / n) for v in c.values()) / inv for c in ends for n in [sum(c.values())]]
        return {"asymmetry": h[0] - h[1], "first": h[0], "last": h[1],
                "ends_in_740": ends[1]["740"] / sum(ends[1].values()), "texts": len(texts)}

    def stat(self, mask):
        return self.measure(self.masked(mask))

    def criterion(self, mask, reps=1000):
        texts = self.masked(mask)
        obs = self.measure(texts)["asymmetry"]
        rng = random.Random(SEED)
        null = []
        for _ in range(reps):
            shuffled = []
            for t in texts:
                known = [s for s in t if s is not None]
                rng.shuffle(known)
                it = iter(known)
                shuffled.append([None if s is None else next(it) for s in t])
            null.append(self.measure(shuffled)["asymmetry"])
        hi = float(np.quantile(null, .975))
        return {"met": bool(obs > hi), "shuffle_p2_5": float(np.quantile(null, .025)), "shuffle_p97_5": hi}


# ------------------------------------------------------------------ F-0001
class Previous(Finding):
    """Bits per sign gained by knowing the previous sign, with nested choice of model and smoothing."""
    main = "gain"
    SEED0 = 20261001

    def prepare(self):
        path = inputs.path("clean", self.population, self.variant)
        rows, _ = cs.load_records(path, 3, True)
        carriers = collections.defaultdict(list)
        for r in inputs.read_jsonl(path):
            carriers[tuple(r["signs_reading_rtl"])].append(r["record_id"])
        groups = cs.group_records(rows)
        outer, _ = cs.make_folds(rows, groups, 5, self.SEED0)
        for g, idx in enumerate(groups):
            for i in idx:
                rows[i]["analysis_group"] = g
        self.rows, self.records = rows, [carriers[r["seq"]] for r in rows]
        self.outer = np.array([outer[i] for i in range(len(rows))])
        self.inner = np.full((5, len(rows)), -1)
        for f in range(5):
            train = [i for i in range(len(rows)) if self.outer[i] != f]
            part = [rows[i] for i in train]
            a, _ = cs.make_folds(part, nested.fixed_groups(part), 3, self.SEED0 + f)
            for j, i in enumerate(train):
                self.inner[f, i] = a[j]
        signs = sorted({s for r in rows for s in r["seq"]})
        num = {s: i for i, s in enumerate(signs)}
        self.V = len(signs)  # index V is the bucket for signs unseen in training
        pk, mk = {}, {}
        tok = []
        for n, r in enumerate(rows):
            L = len(r["seq"])
            for i, s in enumerate(r["seq"]):
                p = pk.setdefault((L, i), len(pk))
                tok.append((n, i, num[s], p, mk.setdefault((p, r["stratum"]), len(mk))))
        self.row, self.i, self.sign, self.pk, self.mk = np.array(tok).T
        self.mk_to_pk = np.zeros(len(mk), int)
        self.mk_to_pk[self.mk] = self.pk

    def visible(self, mask):
        ok = np.ones(len(self.row), bool)
        start = np.flatnonzero(self.i == 0)
        for n, recs in enumerate(self.records):
            for i in hidden(recs, mask):
                ok[start[n] + i] = False
        return ok

    def split(self, sign, ok, pair_ok, train_rows, test_rows):
        """Total log2 probability of the test signs under each model and smoothing strength."""
        V, tr, te = self.V, train_rows[self.row], test_rows[self.row]
        fit, big, test = tr & ok, tr & pair_ok, np.flatnonzero(te & pair_ok)
        n = np.bincount(sign[fit], minlength=V + 1).astype(float)
        seen = n > 0
        uni = np.where(seen, n + .5, 0.)
        uni[V] = .5
        uni /= uni.sum()
        sparse = lambda r, c, shape: csr_matrix((np.ones(len(r)), (r, c)), shape)
        P = sparse(self.pk[fit], sign[fit], (len(self.mk_to_pk), V + 1))
        M = sparse(self.mk[fit], sign[fit], (len(self.mk_to_pk), V + 1))
        b = np.flatnonzero(big)
        B = sparse(sign[b - 1], sign[b], (V + 1, V + 1))
        p = np.where(seen[sign[test - 1]], sign[test - 1], V)
        c = np.where(seen[sign[test]], sign[test], V)
        k, m = self.pk[test], self.mk[test]
        at = lambda A, r: np.asarray(A[r, c]).ravel()
        size = lambda A, r: np.asarray(A.sum(1)).ravel()[r]
        # Sum over all signs of metadata model times bigram ratio, in closed form for every strength.
        R = B.multiply(np.divide(1., uni, out=np.zeros_like(uni), where=uni > 0)).tocsr().T.tocsr()
        across = lambda A, r: np.asarray((A @ R)[r, p]).ravel()
        Pc, Mc, Bc = at(P, k), at(M, m), at(B, p)
        Pn, Mn, Bn = size(P, k), size(M, m), size(B, p)
        PR, MR = across(P, k), across(M, m)
        out = {("U", 20): np.log2(uni[c]).sum()}
        for a in nested.GRID:
            pc = (a * uni[c] + Pc) / (Pn + a)
            mc = (a * pc + Mc) / (Mn + a)
            bc = (a * uni[c] + Bc) / (Bn + a) / uni[c]
            over_p = (a + (a * Bn + PR) / (Pn + a)) / (Bn + a)
            over_m = (a * over_p + (a * Mn + MR) / (Bn + a)) / (Mn + a)
            out["P", a] = np.log2(pc).sum()
            out["PM", a] = np.log2(mc).sum()
            out["PMB", a] = np.log2(mc * bc / over_m).sum()
        return out, len(test)

    def gain(self, sign, ok):
        pair_ok = ok & np.r_[False, ok[:-1]] & (self.i > 0)
        base = dep = count = 0
        for f in range(5):
            totals = collections.Counter()
            for j in range(3):
                s, _ = self.split(sign, ok, pair_ok, (self.inner[f] >= 0) & (self.inner[f] != j), self.inner[f] == j)
                totals.update(s)
            first = max([("U", 20)] + [(k, a) for k in ("P", "PM") for a in nested.GRID], key=lambda k: totals[k])
            second = max([("PMB", a) for a in nested.GRID], key=lambda k: totals[k])
            s, n = self.split(sign, ok, pair_ok, self.outer != f, self.outer == f)
            base, dep, count = base + s[first], dep + s[second], count + n
        return {"gain": float((dep - base) / count), "without": float(-base / count),
                "with": float(-dep / count), "signs": int(count)}

    def stat(self, mask):
        return self.gain(self.sign, self.visible(mask))

    def shuffled(self, ok, rng, table):
        """Move the unmasked signs between texts of one length, site and type; keep texts distinct."""
        free = np.flatnonzero(ok)
        home = free[np.argsort(self.mk[free], kind="stable")]
        while True:
            key = rng.random(len(free))
            sign = self.sign.copy()
            sign[home] = self.sign[free[np.lexsort((key, self.mk[free]))]]
            code = np.zeros(len(self.rows), np.uint64)
            np.add.at(code, self.row, table[self.i, sign])
            if len(np.unique(code)) == len(code):
                return sign

    def null(self, mask, ks):
        ok = self.visible(mask)
        table = np.random.default_rng(SEED).integers(0, 2 ** 63, (self.i.max() + 1, self.V), dtype=np.uint64)
        return [self.gain(self.shuffled(ok, np.random.default_rng([SEED, 7, k]), table), ok)["gain"] for k in ks]


# ------------------------------------------------------------------ F-0002 and F-0003
class TwoSigns(Finding):
    """Restoring one hidden sign with two signs of context on each side against one."""
    main = "top1_difference"

    def prepare(self):
        rows, _ = cs.load_records(inputs.path("clean", self.population, self.variant), 3, True)
        carriers = collections.defaultdict(list)
        for r in inputs.read_jsonl(inputs.path("clean", self.population, self.variant)):
            carriers[tuple(r["signs_reading_rtl"])].append(r["record_id"])
        self.rows, self.records = rows, [carriers[r["seq"]] for r in rows]
        self.groups = cs.group_records(rows)
        a, _ = cs.make_folds(rows, self.groups, 5, 20261006)
        self.fold = [a[i] for i in range(len(rows))]
        self.group = {i: g for g, idx in enumerate(self.groups) for i in idx}
        self.alphas = json.loads((inputs.HERE / "alphas.json").read_text())[f"{self.population}-{self.variant}"]

    def scores(self, mask):
        seqs = []
        for r, recs in zip(self.rows, self.records):
            h = hidden(recs, mask)
            seqs.append([None if i in h else s for i, s in enumerate(r["seq"])])
        out = []
        for f in range(5):
            train = [s for s, k in zip(seqs, self.fold) if k != f]
            test = [(i, s) for i, (s, k) in enumerate(zip(seqs, self.fold)) if k == f]
            out.append(self.fold_scores(train, test, 20., self.alphas[f]))
        return np.concatenate(out)

    def fold_scores(self, train, test, alpha1, alpha2):
        signs = sorted({s for t in train for s in t if s is not None}) + [cs.UNKNOWN]
        num = {s: i for i, s in enumerate(signs)}
        n = len(signs)
        END, START = n, n + 1
        uni, starts, counts = np.full(n, .5), np.zeros(n), np.zeros((n, n + 1))
        second = collections.defaultdict(collections.Counter)
        firsts = lasts = 0
        for t in train:
            x = [None if s is None else num[s] for s in t]
            if x[0] is not None:
                starts[x[0]] += 1
                firsts += 1
            lasts += x[-1] is not None
            y = [START, START] + x + [END]
            for a, b, c in zip(y, y[1:], y[2:]):
                if c is None:
                    continue
                if c != END:
                    uni[c] += 1
                if b is not None and b != START:
                    counts[b, c] += 1
                if a is not None and b is not None:
                    second[a, b][c] += 1
        prior = np.append(uni, lasts + .5)
        prior = prior / prior.sum()
        uni = uni / uni.sum()
        start = (starts + alpha1 * uni) / (firsts + alpha1)
        T = (counts + alpha1 * prior) / (counts.sum(1)[:, None] + alpha1)
        start0 = np.r_[start, 0.]
        obs, after, before = {}, collections.defaultdict(list), collections.defaultdict(list)
        O = np.empty((len(second), n + 1))
        for h, ((a, b), c) in enumerate(second.items()):
            v = alpha2 * (start0 if b == START else T[b])
            for k, m in c.items():
                v[k] += m
            O[h] = v / (sum(c.values()) + alpha2)
            obs[a, b] = h
            if b != START:
                after[a].append((b, h))
            if a != START:
                before[b].append((a, h))
        after, before = ({k: np.array(v).T for k, v in d.items()} for d in (after, before))
        q = []
        for row, t in test:
            x = [START, START] + [None if s is None else num.get(s, n - 1) for s in t] + [END, -1]
            for k in range(2, len(t) + 2):
                around = x[k - 2:k + 3]
                if None not in around:
                    # a, b before the hidden sign; d, e after it; its index; whether training knows it
                    q.append((self.group[row], *around[:2], *around[3:], around[2], t[k - 2] in num))
        # Small blocks keep the arrays in cache.
        return np.concatenate([self.block(np.array(q[i:i + 64]).T, n, START, END, start, T, obs, O, after, before)
                               for i in range(0, len(q), 64)])

    def block(self, q, n, START, END, start, T, obs, O, after, before):
        group, a, b, d, e, g, known = q
        first = np.where((b == START)[:, None], start, T[np.where(b == START, 0, b), :n])
        one = first * T[:, d].T
        one = one / one.sum(1, keepdims=True)
        two = first
        row = np.array([obs.get(k, -1) for k in zip(a.tolist(), b.tolist())])
        two[row >= 0] = O[row[row >= 0], :n]
        two = two * self.override(T[:, d].T.copy(), b, after, O, d)
        w = np.repeat(T[np.where(d == END, 0, d), np.where(d == END, 0, e)][:, None], n, 1)
        w = self.override(w, np.where(d == END, -9, d), before, O, e)
        two = np.where((d == END)[:, None], two, two * w)
        two = two / two.sum(1, keepdims=True)
        i = np.arange(len(g))
        return np.column_stack([group, *[(m.argmax(1) == g) & (known == 1) for m in (one, two)],
                                *[-np.log2(m[i, g]) for m in (one, two)]])

    @staticmethod
    def override(w, key, table, O, target):
        """Replace first-order values by second-order ones for the histories seen in training."""
        qs, cs_, hs = [], [], []
        for i, k in enumerate(key.tolist()):
            if k in table:
                c, h = table[k]
                qs.append(np.full(len(c), i))
                cs_.append(c)
                hs.append(h)
        if qs:
            qs, cs_, hs = map(np.concatenate, (qs, cs_, hs))
            w[qs, cs_] = O[hs, target[qs]]
        return w

    def stat(self, mask):
        s = self.scores(mask)
        m = s.mean(0)
        m = [float(v) for v in m]
        return {"top1_difference": m[2] - m[1], "top1_one_sign": m[1], "top1_two_signs": m[2],
                "loss_difference": m[4] - m[3], "loss_one_sign": m[3], "loss_two_signs": m[4], "slots": len(s)}

    def criterion(self, mask, reps=2000):
        s = self.scores(mask)
        g = s[:, 0].astype(int)
        k = g.max() + 1
        w = np.bincount(g, minlength=k)
        sums = [np.bincount(g, s[:, b] - s[:, a], minlength=k) for a, b in ((1, 2), (3, 4))]
        keep = w > 0
        rng = np.random.default_rng(SEED)
        draws = []
        for _ in range(reps):
            i = rng.integers(0, keep.sum(), keep.sum())
            draws.append([v[keep][i].sum() / w[keep][i].sum() for v in sums])
        q = np.quantile(np.array(draws), [.025, .975], axis=0)
        return {"met": bool(q[0, 0] > 0), "top1_difference_ci": q[:, 0].tolist(),
                "loss_difference_ci": q[:, 1].tolist(), "loss_rises": bool(q[0, 1] > 0)}


# ------------------------------------------------------------------ F-0010 and F-0013
class QuickHash:
    """hashlib.sha256 with a memory; analyze_step1 hashes one string per component for every token."""
    seen = {}

    @classmethod
    def sha256(cls, b):
        if b not in cls.seen:
            cls.seen[b] = hashlib.sha256(b)
        return cls.seen[b]


analyze_step1.hashlib = QuickHash


class Families(Finding):
    """Bits per sign gained by falling back on the base-shape family."""
    main = "gain"

    def prepare(self):
        self.items = distinct_texts(self.population, self.variant)
        coding = common.load_coding(CODING)
        texts = [d["text"] for d in self.items]
        names = sorted({d["component"] for d in self.items})
        num = {c: i for i, c in enumerate(names)}
        self.component = [num[d["component"]] for d in self.items]
        vocab = sorted(set(coding) | {s for t in texts for s in t})
        self.data = analyze_step1.Data(texts, [d["fold"] for d in self.items], vocab)
        self.cls, self.ncls = analyze_step1.class_array(self.data, common.inventories(coding, vocab)["B"])
        self.begin = np.r_[0, np.cumsum([len(t) for t in texts])[:-1]]
        self.whole = (self.data.prev, self.data.cur, self.data.fold, self.data.text_id)

    def evaluator(self, mask):
        ok = np.ones(len(self.whole[0]), bool)
        for b, d in zip(self.begin, self.items):
            for i in hidden(d["records"], mask):
                ok[b + i] = False
                if i + 1 < len(d["text"]):
                    ok[b + i + 1] = False  # its context is unknown
        d = self.data
        d.prev, d.cur, d.fold, d.text_id = (x[ok] for x in self.whole)
        return analyze_step1.Evaluator(d, self.component)

    def stat(self, mask):
        ev = self.evaluator(mask)
        bits, _, tok = ev.evaluate(self.cls, self.ncls, keep_tokens=True)
        new = np.concatenate([np.bincount(s["ct"], minlength=self.data.V)[s["ce"]] == 0 for s in ev.splits])
        base = np.concatenate([-np.log2(s["kn"]) for s in ev.splits])
        return {"gain": float(ev.base_bits - bits), "base_bits": float(ev.base_bits), "signs": int(ev.n),
                "new_signs": int(new.sum()), "new_sign_bits": float(base[new].mean()),
                "new_sign_family_bits": float(tok[new].mean()),
                "new_sign_gain": float((base[new] - tok[new]).mean())}

    def null(self, mask, ks):
        ev = self.evaluator(mask)
        out = []
        for k in ks:
            labels = np.random.default_rng([SEED, 8, k]).permutation(self.cls[:-1])
            out.append(float(ev.base_bits - ev.evaluate(np.r_[labels, self.cls[-1]], self.ncls)[0]))
        return out


# ------------------------------------------------------------------ F-0018
class Lines(Finding):
    """Do whole lines recur on other objects more often than stretches that cross a line break?"""
    main = "net_faces"

    def prepare(self):
        self.faces = []
        for f in inputs.read_jsonl(inputs.path("faces", "full", self.variant)):
            if "/" not in f["text_code_visual_ltr"] or f["direction"] == "BUS":
                continue
            ls = linebreaks.lines_of(f)
            if ls is None:
                continue
            lines = [L for L in ls if len(L) >= 2]
            order = {"forward": [], "reverse": []}
            for A, B in zip(ls, ls[1:]):
                for name, (a, b) in (("forward", (A, B)), ("reverse", (B, A))):
                    joined, cut = a + b, len(a)
                    for m in {len(A), len(B)} - {1}:
                        for i in range(max(0, cut - m + 1), min(cut, len(joined) - m + 1)):
                            order[name].append(joined[i:i + m])
            if lines and any(order.values()):
                self.faces.append((f["object_family_id"], lines, [v for v in order.values() if v]))
        want = {w for _, ls, os in self.faces for w in ls + [x for o in os for x in o]}
        sizes = {len(w) for w in want}
        self.found = collections.defaultdict(list)
        for r in inputs.read_jsonl(inputs.path("clean", self.population, self.variant)):
            t = tuple(r["signs_reading_rtl"])
            for m in sizes:
                for i in range(len(t) - m + 1):
                    if t[i:i + m] in want:
                        self.found[t[i:i + m]].append((r["object_family_id"], r["record_id"], range(i, i + m)))

    def stat(self, mask):
        def hit(w, fam):
            return any(f != fam and not (r in mask and any(i in mask[r] for i in span))
                       for f, r, span in self.found.get(w, ()))
        better = worse = 0
        for fam, lines, orders in self.faces:
            a = sum(hit(w, fam) for w in lines) / len(lines)
            b = max(sum(hit(w, fam) for w in o) / len(o) for o in orders)
            better += a > b
            worse += a < b
        n = better + worse
        p = min(1., 2 * sum(math.comb(n, k) for k in range(max(better, worse), n + 1)) / 2 ** n) if n else 1.
        return {"net_faces": better - worse, "lines": better, "crossings": worse,
                "ties": len(self.faces) - n, "p": p}

    def criterion(self, mask):
        s = self.stat(mask)
        return {"met": bool(s["p"] < .05 and s["lines"] > s["crossings"])}


# ------------------------------------------------------------------ F-0024 and F-0025
class Strokes(Finding):
    """How many different stroke counts stand before each following sign?"""
    main = "mean_values"
    larger_is_stronger = False
    _ur3 = None

    def prepare(self):
        self.items = distinct_texts(self.population, self.variant)
        coding = common.load_coding(CODING)
        self.count = {s: int(r["count"]) for s, r in coding.items() if r["base"] in ("B001", "B031") and r["count"]}
        self.stroke_base = {s for s, r in coding.items() if r["base"] in ("B001", "B031")}

    def pairs(self, mask):
        out = []
        for d in self.items:
            t, h = d["text"], hidden(d["records"], mask)
            for i, s in enumerate(t):
                if s in self.count and i not in h and i + 1 not in h:
                    item = t[i + 1] if i + 1 < len(t) else "</s>"
                    if item not in self.stroke_base:
                        out.append((self.count[s], item))
        return out

    def stat(self, mask):
        pairs = self.pairs(mask)
        m = analyze_step4.measures(pairs)
        c = collections.Counter(pairs)
        n = collections.Counter(i for _, i in pairs)
        return {"mean_values": m["mean_distinct_values_per_item"], "pairs": len(pairs),
                "following_signs": m["qualifying_items"], "top_value_share": m["token_weighted_top_value_share"],
                "three_before_520": c[3, "520"], "strokes_before_520": n["520"],
                "seven_before_585": c[7, "585"], "strokes_before_585": n["585"]}

    def criterion(self, mask, reps=200):
        if Strokes._ur3 is None:
            Strokes._ur3 = analyze_step4.ur3_pairs(common.read_jsonl(common.BRONZE))
        s = self.stat(mask)
        u = analyze_step4.subsample(Strokes._ur3, s["pairs"], random.Random(SEED), reps)["mean_distinct_values_per_item"]
        return {"met": bool(s["mean_values"] < u["p2_5"]), "ur3_mean": u["mean"], "ur3_p2_5": u["p2_5"],
                "ur3_p97_5": u["p97_5"], "ratio_to_ur3": s["mean_values"] / u["mean"]}


# ------------------------------------------------------------------ F-0026 and F-0027
class Repeats(Finding):
    """Which seal texts recur, across how many sites, and more often than sign pairs predict?

    A seal with any masked sign leaves the counts, because its whole text is unknown.
    """
    main = "ratio_long"

    def prepare(self):
        faces = inputs.read_jsonl(inputs.path("faces", self.population, self.variant))
        self.seals = [(tuple(f["signs_reading_rtl"]), f["site"], f["record_id"]) for f in identity.eligible_seals(faces)]
        carriers = collections.defaultdict(list)
        for f in faces:
            if identity.legible(f, 1):
                carriers[tuple(f["signs_reading_rtl"])].append(f["record_id"])
        self.carriers = sorted(carriers.items())
        self.vocab = sorted({s for t in carriers for s in t})
        self.num = {s: i for i, s in enumerate(self.vocab)}

    def bigram(self, mask):
        """identity.kn_bigram, leaving out every step into or out of a masked sign."""
        V = len(self.vocab)
        n = np.zeros((V + 1, V + 1))
        for t, recs in self.carriers:
            h = hidden(recs, mask)
            x = [V] + [None if i in h else self.num[s] for i, s in enumerate(t)] + [V]
            for a, b in zip(x, x[1:]):
                if a is not None and b is not None:
                    n[a, b] += 1
        D = (n == 1).sum() / ((n == 1).sum() + 2 * (n == 2).sum())
        cont = (n > 0).sum(0).astype(float)
        cont /= cont.sum()
        total = n.sum(1, keepdims=True)
        P = np.where(total > 0, np.maximum(n - D, 0) / np.maximum(total, 1)
                     + D * (n > 0).sum(1, keepdims=True) / np.maximum(total, 1) * cont, cont)
        return P[V, :V], P[:V, :V], P[:V, V]

    def stat(self, mask):
        seals = [s for s in self.seals if s[2] not in mask]
        groups = collections.defaultdict(list)
        for t, site, _ in seals:
            groups[t].append(site)
        shared = {t: v for t, v in groups.items() if len(v) > 1}
        span = sum(len(set(v)) > 1 for v in shared.values())
        lens = collections.Counter(len(t) for t, _, _ in seals)
        s, T, e = self.bigram(mask)
        model = identity.coincidence_by_length(s, T, e, max(lens))
        expected = sum(math.comb(n, 2) * model[L][1] / model[L][0] ** 2 for L, n in lens.items() if L >= 4)
        observed = sum(math.comb(len(v), 2) for t, v in shared.items() if len(t) >= 4)
        could = self.compatible(mask)
        return {"ratio_long": observed / expected, "observed_pairs_long": observed, "expected_pairs_long": expected,
                "recurring_texts": len(shared), "recurring_seals": sum(map(len, shared.values())),
                "texts_across_sites": span, "share_across_sites": span / len(shared) if shared else 0.,
                "seals": len(seals), "seals_six_plus": sum(n for L, n in lens.items() if L >= 6),
                "six_plus_exact_repeats": sum(len(t) >= 6 for t in shared), "six_plus_could_match": could}

    def compatible(self, mask):
        """Pairs of seals with six or more signs that agree wherever both texts are known."""
        by = collections.defaultdict(list)
        for t, _, r in self.seals:
            if len(t) >= 6:
                h = mask.get(r, ())
                by[len(t)].append([-1 if i in h else self.num[s] for i, s in enumerate(t)])
        pairs = 0
        for rows in by.values():
            x = np.array(rows)
            for i in range(len(x) - 1):
                rest = x[i + 1:]
                pairs += int(((rest == x[i]) | (rest < 0) | (x[i] < 0)).all(1).sum())
        return pairs

    def criterion(self, mask):
        s = self.stat(mask)
        k, m = s["observed_pairs_long"], s["expected_pairs_long"]
        p = 1 - sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(k))
        return {"met": bool(s["ratio_long"] > 1 and p < .05), "poisson_p": p,
                "most_cross_sites": bool(s["share_across_sites"] > .5), "no_long_repeat": s["six_plus_could_match"] == 0}


# ------------------------------------------------------------------ F-0037
class Fish(Finding):
    """The fish order learned on one half, scored on the half opened on 20 October."""
    main = "mean_vote"

    def prepare(self):
        rows = inputs.read_jsonl(inputs.FISH)
        checked = {r["rid"] for r in inputs._table(self.variant)[0]}
        if self.population == "checked":
            rows = [r for r in rows if r["record_id"] in checked]
        if self.variant == "merged":
            rows = [inputs.merge_row(r) for r in rows]
        self.codes = fish_study.fish_codes(fish_study.coding())
        self.rows = fish_study.sequences(rows, seals=True)
        carriers = collections.defaultdict(list)
        for r in rows:
            if r["clean_rtl_singleline"] and fish_study.is_seal(r):
                carriers[tuple(s.zfill(3) for s in r["signs_reading_rtl"])].append(r["record_id"])
        self.records = [carriers[r["seq"]] for r in self.rows]
        self.model = json.loads(FISH_MODEL.read_text(encoding="utf-8"))

    def stat(self, mask):
        rows = []
        for r, recs in zip(self.rows, self.records):
            h = hidden(recs, mask)
            rows.append(dict(r, seq=tuple(None if i in h else s for i, s in enumerate(r["seq"]))) if h else r)
        s, _ = fish_study.score_order(rows, self.codes, self.model)
        return {"mean_vote": s["mean_component_value"], "for": s["positive"], "against": s["negative"],
                "ties": s["ties"], "p": s["p_one_sided"], "pairs": s["pairs"], "passes": s["pass"]}

    def criterion(self, mask):
        return {"met": self.stat(mask)["passes"]}


ALL = {"edges": Edges, "previous": Previous, "two-signs": TwoSigns, "families": Families,
       "lines": Lines, "strokes": Strokes, "repeats": Repeats, "fish": Fish}
