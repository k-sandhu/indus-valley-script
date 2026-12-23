"""Choose a detector on readable scripts only: leave one writing system out, several seeds.
Usage: compare_models.py HELD OUT [seeds]"""
import json, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
import roles as r

held, out = sys.argv[1], sys.argv[2]
seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 4
C = r.cached(); lengths = np.array(C.pop('_indus_lengths'))
SIZE = {'ur3': 1370, 'egypt': 900, 'sargonic': 129, 'brahmi': 273}
# columns: 0-7 type-common, 8 trigram-mid, 9 edge distance, 10 rel length, 11-14 left, 15-18 right, 19.. bigram counts etc.
SETS = {'all': None, 'formula': [8, 19, 20, 23, 24], 'formula+pmi': [8, 19, 20, 21, 22, 23, 24],
        'formula+type': [0, 4, 6, 7, 8, 11, 12, 13, 15, 16, 17, 19, 20, 21, 22, 23, 24]}
res = []
for seed in range(seeds):
    rng = np.random.default_rng(seed)
    tr = []
    for name, texts in C.items():
        if r.FAMILY[name] == r.FAMILY[held]: continue
        X, Xr, y, *_ = r.tokens(r.resize(texts, lengths, SIZE[name], rng))
        X, Xr = r.ranked(X, Xr); tr.append((X, Xr, y))
    test = r.resize(C[held], lengths, SIZE[held], np.random.default_rng(1000 + seed))
    X, Xr, y, pos, tid = r.tokens(test); X, Xr = r.ranked(X, Xr)
    gold = np.eye(4)[y]; nt = y < 2
    gs, _ = r.slope(gold[:, 1], gold[:, 0], pos, tid)
    for sname, cols in SETS.items():
        cols = list(range(X.shape[1])) if cols is None else cols
        A = np.vstack([np.vstack((a, b)) for a, b, _ in tr])[:, cols]
        Y = np.concatenate([np.concatenate((t, t)) for *_, t in tr])
        W = np.concatenate([np.concatenate([(1 / np.bincount(t, minlength=4).clip(1))[t]] * 2) for *_, t in tr]) * 1000
        k = Y < 2
        for mname, mod in (('logit', LogisticRegression(C=.3, max_iter=300)),
                           ('trees', ExtraTreesClassifier(150, min_samples_leaf=20, max_features=.4, random_state=seed, n_jobs=2))):
            mod.fit(A[k], Y[k], sample_weight=W[k])
            p = (mod.predict_proba(X[:, cols])[:, 1] + mod.predict_proba(Xr[:, cols])[:, 1]) / 2
            s, n = r.slope(p, 1 - p, pos, tid)
            res.append(dict(held=held, seed=seed, features=sname, model=mname, auc=r.auc(p[nt], y[nt] == 1), slope=s, gold=gs, texts=n))
json.dump(res, open(out, 'w'), indent=1)
import collections
g = collections.defaultdict(list)
for x in res: g[x['features'], x['model']].append((x['auc'], x['slope'], x['gold']))
for k, v in g.items():
    v = np.array(v); print(held, *k, 'auc %.3f slope %.3f±%.3f gold %.3f' % (v[:, 0].mean(), v[:, 1].mean(), v[:, 1].std(), v[:, 2].mean()))
