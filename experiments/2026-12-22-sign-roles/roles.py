"""Direction-blind sign-role detector learned from readable seal and label scripts.

Every text is a sequence of anonymous sign identities. Features describe how a sign
behaves (how free its neighbours are, how often its surroundings recur, how close it
sits to an edge) and never say which end of the text is which: each prediction is the
average over the text and its mirror image. Roles: NAME, TITLE, LINK (kin and servant
words), OTHER.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import math
import re

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SEALS = ROOT / 'data/raw/2026-10-21-head-direction-corpora/normalized'
BRONZE = ROOT / 'data/raw/2026-10-12-bronze-age-comparison/normalized-v4/records.jsonl'
LIPI = ROOT / 'data/normalized/lipi_observed_faces.jsonl'
ROLES = ('NAME', 'TITLE', 'LINK', 'OTHER')
R = {r: i for i, r in enumerate(ROLES)}
MAP = {'NAME': 'NAME', 'TITLE': 'TITLE', 'KIN': 'LINK', 'PLACE': 'OTHER', 'DIVINE': 'OTHER',
       'OTHER': 'OTHER', 'NUMBER': 'OTHER', 'GRAM': 'OTHER'}
EGY_KIN = re.compile(r'^(zꜣ|zꜣ,t|sn|sn,t|ḥm,t|mw,t|jt|jt\(j\)|ms|ḥm,t≡f|zꜣ≡f|zꜣ,t≡f|zꜣ\(,t\))$')


def _split(units, members, tags):
    """Give each sign the role of the word member it writes, by proportional length."""
    if len(members) == 1:
        return [MAP[tags[0]]] * len(units)
    want = [max(1, len(re.split(r'[-{}.\s]+', m.strip('-{}_<>')))) for m in members]
    total, out, acc = sum(want), [], 0
    for w, t in zip(want, tags):
        acc += w
        out += [MAP[t]] * (round(len(units) * acc / total) - len(out))
    return out[:len(units)] + [MAP[tags[-1]]] * (len(units) - len(out))


def load_seals():
    """family -> list of texts; a text is a list of words; a word is [(sign, role), ...]."""
    out = defaultdict(dict)
    files = {'sux-ur3.adapted.jsonl': 'ur3', 'sux-sargonic.adapted.jsonl': 'sargonic',
             'akk-sargonic.adapted.jsonl': 'sargonic', 'brahmi.jsonl': 'brahmi'}
    for f, fam in files.items():
        for line in open(SEALS / f, encoding='utf8'):
            r = json.loads(line)
            if r['completeness'] not in ('complete', 'restored') or not r.get('units') or len(r['units']) < 2:
                continue
            words = [list(zip(u, _split(u, m, t))) for u, m, t in zip(r['word_units'], r['members'], r['tags']) if u]
            key = (r['corpus'],) + tuple(s for w in words for s, _ in w)
            out[fam].setdefault(key, words)
    return {k: list(v.values()) for k, v in out.items()}


def load_egypt():
    seen = {}
    for line in open(BRONZE, encoding='utf8'):
        if '"glyph_sentence"' not in line:
            continue
        r = json.loads(line)
        if r['corpus'] != 'egyptian' or not r['units'] or not all(r['word_units']):
            continue
        roles = []
        for w, g in zip(r['words'], r['gold']):
            roles.append('NAME' if g == 'NAME' else 'LINK' if EGY_KIN.match(w)
                         else 'TITLE' if g == 'UNKNOWN' and 'ḥtp-ḏi' not in w else 'OTHER')
        good = sum(x != 'OTHER' for x in roles)
        if 'NAME' not in roles or good < .7 * len(roles):
            continue
        seen.setdefault(tuple(r['units']), [[(s, x) for s in u] for u, x in zip(r['word_units'], roles)])
    return list(seen.values())


def corpora():
    c = load_seals()
    c['egypt'] = load_egypt()
    return c


FAMILY = {'ur3': 'cuneiform', 'sargonic': 'cuneiform', 'egypt': 'egyptian', 'brahmi': 'brahmi'}


def load_indus(kind='SEAL'):
    rows = [json.loads(x) for x in open(LIPI, encoding='utf8')]
    out = {}
    for r in rows:
        if (r['object_type'].startswith(kind) and r['complete_observed'] and r['single_line']
                and not r['has_unknown_sign'] and r['length'] >= 2 and r['record_id'] not in ('3898.1', '6000.1')):
            out.setdefault(tuple(r['signs_reading_rtl']), r)
    return out


def resize(texts, lengths, n, rng):
    """Draw n texts and cut whole-word windows to lengths drawn from the target distribution."""
    pick = rng.choice(len(texts), size=n, replace=len(texts) < n)
    out = {}
    for i in pick:
        words = texts[i]
        L = int(rng.choice(lengths))
        a = int(rng.integers(len(words)))
        win = list(words[a])
        lo, hi = a, a
        while len(win) < L and (lo > 0 or hi < len(words) - 1):
            if hi < len(words) - 1 and (lo == 0 or rng.random() < .5):
                hi += 1
                win = win + list(words[hi])
            else:
                lo -= 1
                win = list(words[lo]) + win
        if len(win) >= 2:
            out.setdefault(tuple(s for s, _ in win), win)
    return list(out.values())


def features(texts):
    """texts: list of sign tuples. Returns a token matrix and its mirror, in text order."""
    n_tok = sum(map(len, texts))
    c = Counter(s for t in texts for s in t)
    n_text = Counter(s for t in texts for s in set(t))
    L, Rr = defaultdict(Counter), defaultdict(Counter)
    grams = Counter()
    first, last, lens, rep = Counter(), Counter(), defaultdict(list), Counter()
    exp_edge = defaultdict(float)
    whole = {tuple(t) for t in texts}
    drop = Counter()
    for t in texts:
        first[t[0]] += 1
        last[t[-1]] += 1
        k = len(t)
        for g in set(tuple(t[i:i + m]) for m in (2, 3, 4) for i in range(k - m + 1)):
            grams[g] += 1
        cc = Counter(t)
        for i, s in enumerate(t):
            lens[s].append(k)
            exp_edge[s] += 2 / k
            rep[s] += cc[s] > 1
            L[s][t[i - 1] if i else '^'] += 1
            Rr[s][t[i + 1] if i < k - 1 else '^'] += 1
            drop[s] += (t[:i] + t[i + 1:]) in whole
    mean_len = n_tok / len(texts)
    ranks = {s: i / len(c) for i, (s, _) in enumerate(c.most_common())}

    def spread(ct):
        n = sum(ct.values())
        if n < 2:
            return 0.5, 1.0, 0.5
        h = -sum(v / n * math.log(v / n) for v in ct.values())
        return h / math.log(n), max(ct.values()) / n, len(ct) / n

    common, side_l, side_r = {}, {}, {}
    for s, n in c.items():
        common[s] = [math.log(n / n_tok), ranks[s], math.log(n), n_text[s] / n,
                     (first[s] + last[s]) / max(exp_edge[s], .1), rep[s] / n,
                     np.mean(lens[s]) / mean_len, drop[s] / n]
        side_l[s] = list(spread(L[s])) + [first[s] / n]
        side_r[s] = list(spread(Rr[s])) + [last[s] / n]
    blank_c, blank_s = [0.] * 8, [0.] * 4
    fwd, rev = [], []
    for t in texts:
        k = len(t)
        for i, s in enumerate(t):
            def nb(j):
                return (common[t[j]], side_l[t[j]], side_r[t[j]]) if 0 <= j < k else (blank_c, blank_s, blank_s)
            pl, pr = nb(i - 1), nb(i + 1)
            gl = math.log(grams[t[i - 1:i + 1]]) if i else -1
            gr = math.log(grams[t[i:i + 2]]) if i < k - 1 else -1
            el = math.log(grams[t[i - 1:i + 1]] * n_tok / c[t[i - 1]] / c[s]) if i else 0
            er = math.log(grams[t[i:i + 2]] * n_tok / c[t[i + 1]] / c[s]) if i < k - 1 else 0
            tl = math.log(grams[t[i - 2:i + 1]]) if i > 1 else -1
            tr = math.log(grams[t[i:i + 3]]) if i < k - 2 else -1
            tm = math.log(grams[t[i - 1:i + 2]]) if 0 < i < k - 1 else -1
            base = common[s] + [tm, min(i, k - 1 - i), k / mean_len]
            a = base + side_l[s] + side_r[s] + [gl, gr, el, er, tl, tr] + pl[0] + pl[1] + pl[2] + pr[0] + pr[1] + pr[2]
            b = base + side_r[s] + side_l[s] + [gr, gl, er, el, tr, tl] + pr[0] + pr[2] + pr[1] + pl[0] + pl[2] + pl[1]
            fwd.append(a)
            rev.append(b)
    return np.array(fwd, float), np.array(rev, float)


def tokens(win_texts):
    X, Xr = features([tuple(s for s, _ in w) for w in win_texts])
    y = np.array([R[x] for w in win_texts for _, x in w])
    pos = np.array([(i / (len(w) - 1)) if len(w) > 1 else .5 for w in win_texts for i in range(len(w))])
    tid = np.array([j for j, w in enumerate(win_texts) for _ in w])
    return X, Xr, y, pos, tid


def fit(train, seed, trees=300):
    from sklearn.ensemble import ExtraTreesClassifier
    X = np.vstack([np.vstack((a, b)) for a, b, *_ in train])
    y = np.concatenate([np.concatenate((t[2], t[2])) for t in train])
    w = []
    for t in train:
        cnt = np.bincount(t[2], minlength=len(ROLES)).astype(float)
        w += [1 / cnt[t[2]] / (cnt > 0).sum()] * 2
    m = ExtraTreesClassifier(trees, min_samples_leaf=8, max_features=.35, random_state=seed, n_jobs=3)
    return m.fit(X, y, sample_weight=np.concatenate(w) * len(y))


def predict(m, X, Xr):
    p = np.zeros((len(X), len(ROLES)))
    q = (m.predict_proba(X) + m.predict_proba(Xr)) / 2
    p[:, m.classes_] = q
    return p


def auc(score, pos):
    from scipy.stats import rankdata
    n1, n0 = pos.sum(), (~pos).sum()
    if not n1 or not n0:
        return float('nan')
    return float((rankdata(score)[pos].sum() - n1 * (n1 + 1) / 2) / n1 / n0)


def slope(p_title, p_name, pos, tid):
    """Mean within-text covariance of position with title-versus-name score.
    Positive: titles sit later in reading order. Range is comparable across corpora."""
    d = p_title - p_name
    out = []
    order = np.argsort(tid, kind='stable')
    cuts = np.flatnonzero(np.diff(tid[order])) + 1
    for ix in np.split(order, cuts):
        if len(ix) < 2 or d[ix].std() < 1e-9:
            continue
        out.append(np.corrcoef(d[ix], pos[ix])[0, 1])
    return float(np.mean(out)), len(out)


CACHE = ROOT / 'data/raw/2026-12-22-sign-roles/corpora.json'


def cached():
    """Parsed corpora plus the Indus length distribution, kept local. Built once from the held sources."""
    if not CACHE.exists():
        c = corpora()
        c['_indus_lengths'] = [len(t) for t in load_indus()]
        CACHE.write_text(json.dumps(c, ensure_ascii=False), encoding='utf8')
    return json.loads(CACHE.read_text(encoding='utf8'))


def ranked(X, Xr):
    """Within-corpus rank transform, shared by a text and its mirror, so scales transfer."""
    from scipy.stats import rankdata
    both = np.vstack((X, Xr))
    both = np.apply_along_axis(rankdata, 0, both) / len(both)
    return both[:len(X)], both[len(X):]
