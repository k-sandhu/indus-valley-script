"""Statistics and permutation references used by both power.py and run.py."""
import numpy as np

PERIODS = ["3B", "3B/C", "3C"]


# ---------- Q-0021: tiers by period, tier labels permuted among text groups

def group_matrix(tabs, columns, key, strat=None):
    """Return tier code per text group, group-by-column object counts and stratum codes."""
    groups, tiers, strata = {}, [], []
    rows = []
    for t in tabs:
        c = key(t)
        if c not in columns or t["tier"] is None:
            continue
        g = t["text_group"]
        if g not in groups:
            groups[g] = len(groups)
            tiers.append(t["tier"] - 2)
            strata.append(strat(t) if strat else 0)
        rows.append((groups[g], columns.index(c)))
    N = np.zeros((len(groups), len(columns)))
    for g, c in rows:
        N[g, c] += 1
    return np.array(tiers), N, np.array(strata)


def tables(tiers, N):
    """Tier-by-column tables. tiers may be (G,) or (B, G)."""
    t = np.atleast_2d(tiers)
    return np.stack([(t == k).astype(float) @ N for k in range(3)], axis=1)


def chi2(T):
    n = T.sum((1, 2), keepdims=True)
    e = T.sum(2, keepdims=True) * T.sum(1, keepdims=True) / n
    return np.where(e > 0, (T - e) ** 2 / np.where(e > 0, e, 1), 0).sum((1, 2))


def trend(T, scores):
    """Between-tier variance of the mean period score (Kruskal-Wallis form)."""
    s = np.asarray(scores, float)
    n = T.sum(2)
    tot = n.sum(1, keepdims=True)
    m = np.where(n > 0, (T @ s) / np.where(n > 0, n, 1), 0)
    grand = (T @ s).sum(1, keepdims=True) / tot
    var = (T.sum(1) @ s ** 2) / tot[:, 0] - grand[:, 0] ** 2
    return (n * (m - grand) ** 2).sum(1) / np.where(var > 0, var, 1)


def permute_tiers(tiers, strata, B, rng):
    out = np.empty((B, len(tiers)), dtype=tiers.dtype)
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        out[:, idx] = rng.permuted(np.broadcast_to(tiers[idx], (B, len(idx))), axis=1)
    return out


def pval(obs, ref):
    return float((1 + np.sum(ref >= obs - 1e-9)) / (1 + len(ref)))


# ---------- Q-0022: together-rate of same-tier minus different-tier pairs in a descriptor class

def pair_arrays(items, together):
    """items: list of (class, object); returns index pairs within class and the together flag."""
    I, J, W = [], [], []
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            if items[a][0] == items[b][0]:
                I.append(a); J.append(b); W.append(together(items[a][1], items[b][1]))
    return np.array(I), np.array(J), np.array(W, float)


def together_diff(tiers, I, J, W):
    t = np.atleast_2d(tiers)
    same = (t[:, I] == t[:, J]).astype(float)
    ns, nd = same.sum(1), (1 - same).sum(1)
    return (same @ W) / np.maximum(ns, 1) - ((1 - same) @ W) / np.maximum(nd, 1)


# ---------- Q-0023: animal-by-site tables, animals permuted among seals

def animal_tables(labels, site_codes, n_animals, n_sites):
    """labels (B, seals) -> counts (B, animals, sites)."""
    B, n = labels.shape
    flat = (np.arange(B)[:, None] * n_animals + labels) * n_sites + site_codes
    return np.bincount(flat.ravel(), minlength=B * n_animals * n_sites).reshape(B, n_animals, n_sites)


def permuted_tables(labels, site_codes, n_animals, n_sites, B, rng, batch=2000):
    out = []
    for i in range(0, B, batch):
        b = min(batch, B - i)
        out.append(animal_tables(rng.permuted(np.broadcast_to(labels, (b, len(labels))), axis=1),
                                 site_codes, n_animals, n_sites))
    return np.concatenate(out)


def hhi(T):
    n = T.sum(-1, keepdims=True)
    return ((T / np.maximum(n, 1)) ** 2).sum(-1)


def rare_stats(T, rare, pi):
    """T (B, animals, sites). Card statistic and the version adjusted for site totals."""
    R = T[:, rare, :].astype(float)
    n = R.sum(-1)
    h = hhi(R)
    w = n.sum(1)
    adj = ((R - n[..., None] * pi) ** 2 / np.maximum(n[..., None] * pi, 1e-12)).sum((1, 2))
    return {"hhi_mean_by_animal": h.mean(1), "hhi_mean_by_seal": (h * n).sum(1) / w, "chi2_site_totals": adj}
