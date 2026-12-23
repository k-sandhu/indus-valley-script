"""Leave-one-writing-system-out validation on readable scripts only. Never loads Indus signs,
only the Indus length distribution. Usage: validate.py HELD SEED OUT"""
import json
import sys

import numpy as np

import roles as r

held, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rng = np.random.default_rng(seed)
C = r.corpora()
lengths = np.array([len(t) for t in r.load_indus()])
SIZE = {'ur3': 1370, 'egypt': 900, 'sargonic': 129, 'brahmi': 273}

train = []
for name, texts in C.items():
    if r.FAMILY[name] == r.FAMILY[held]:
        continue
    for _ in range(3):
        train.append(r.tokens(r.resize(texts, lengths, SIZE[name], rng)))
m = r.fit(train, seed)
rng2 = np.random.default_rng(1000 + seed)
test = r.resize(C[held], lengths, SIZE[held], rng2)
X, Xr, y, pos, tid = r.tokens(test)
p = r.predict(m, X, Xr)

res = {'held': held, 'seed': seed, 'texts': len(test), 'tokens': len(y),
       'role_share': {k: float((y == i).mean()) for i, k in enumerate(r.ROLES)}}
nt = (y == 0) | (y == 1)
res['auc_title_vs_name'] = r.auc(p[nt, 1] - p[nt, 0], y[nt] == 1)
res['auc_link_vs_rest'] = r.auc(p[:, 2], y == 2)
res['auc_name_vs_rest'] = r.auc(p[:, 0], y == 0)
res['auc_title_vs_rest'] = r.auc(p[:, 1], y == 1)
# Single-feature rivals: sign frequency, and recurrence of the surrounding pair.
res['rival_frequency_title_vs_name'] = r.auc(X[nt, 0], y[nt] == 1)
res['rival_bigram_title_vs_name'] = r.auc(np.maximum(X[nt, 19], X[nt, 20]), y[nt] == 1)
gold = np.eye(4)[y]
res['gold_slope'], _ = r.slope(gold[:, 1], gold[:, 0], pos, tid)
res['pred_slope'], res['slope_texts'] = r.slope(p[:, 1], p[:, 0], pos, tid)
# Type level: mean predicted title-minus-name for signs seen at least 5 times.
signs = np.array([s for w in test for s, _ in w])
rows = []
for s in set(signs):
    k = (signs == s) & nt
    if k.sum() >= 5:
        rows.append((float((p[k, 1] - p[k, 0]).mean()), float((y[k] == 1).mean())))
a = np.array(rows)
res['types'] = len(a)
res['type_auc_title'] = r.auc(a[:, 0], a[:, 1] > .5) if len(a) else None
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items() if k != 'role_share'}))
