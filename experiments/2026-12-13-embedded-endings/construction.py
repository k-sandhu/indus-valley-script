"""Frozen tests of the two-stroke construction. See PREDICTIONS.json for decisions."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
import numpy as np
from sample import HERE, RAW, one_per_group, sample, save

M = "002"
TOP = {"861", "817", "820"}
TALLY = {f"{n:03}": n for n in range(3, 8)} | {f"{n+10:03}": n for n in range(3, 11)}


def load_training():
    path = RAW / "discovery.json"
    info = json.loads((HERE / "discovery-log.json").read_text(encoding="utf8"))
    assert sha256(path.read_bytes()).hexdigest() == info["local_sha256"]
    return one_per_group(json.loads(path.read_text(encoding="utf8")))


def texts(rows):
    return [tuple(r["text"]) for r in rows]


def vocabulary(training):
    ts = texts(training)
    finals = Counter(t[-1] for t in ts)
    pairs = {t[:2] for t in ts if M not in t}
    return {x for x, n in finals.items() if n >= 2}, pairs


def digest(group):
    return sha256(("2026-12-13-embedded-endings:" + group).encode()).digest()


def matched(rows, left):
    """Allocate each no-marker control once, before scoring either feature."""
    cases = defaultdict(list)
    controls = defaultdict(list)
    for r in rows:
        t = tuple(r["text"])
        if M not in t:
            controls[len(t)].append(r)
        elif t.count(M) == 1:
            i = t.index(M)
            if int(left) + 1 <= i <= len(t)-3 and not (left and t[i-1] in TOP):
                cases[len(t)].append((i, r))
    out = []
    for n, sub in sorted(cases.items()):
        # Assign integer counts by largest remainders. Ties favour earlier positions.
        counts = Counter(i for i, _ in sub)
        pool = sorted(controls[n], key=lambda r: digest(r["group"]))
        sizes = {i: len(pool)*c//len(sub) for i,c in counts.items()}
        order = sorted(counts, key=lambda i: (-(len(pool)*counts[i] % len(sub)), i))
        for i in order[:len(pool)-sum(sizes.values())]:
            sizes[i] += 1
        out.extend(((n,i), True, r) for i,r in sub)
        offset = 0
        for i,k in sorted(sizes.items()):
            for r in pool[offset:offset+k]:
                if not (left and r["text"][i-1] in TOP):
                    out.append(((n,i), False, r))
            offset += k
    assert len({r["group"] for _,_,r in out}) == len(out)
    return out


def edge_shuffle(rows):
    # At each vertex (length, position, sign), uniformly pair incoming and
    # outgoing edges. Each eligible adjacent pair is preserved at its own slot.
    return [((len(t), i, t[i+1]), t[i] == M, r)
            for r in rows for t in [r["text"]] for i in range(1,len(t)-2)]


def pmf(n, k, d):
    """Distribution of successes among d of n labels, k total hits."""
    return np.array([math.comb(k, x) * math.comb(n-k, d-x) / math.comb(n,d)
                     for x in range(min(k,d)+1)])


def exact(blocks):
    prob = np.array([1.])
    observed = expected = informative = moves = 0
    for a,b,c,d in blocks:
        # case hits, case misses, control hits, control misses
        n = a+b+c+d
        prob = np.convolve(prob, pmf(n, a+c, a+b))
        observed += a
        expected += (a+c)*(a+b)/n
        if (a+c)*(b+d)>0:
            informative += 1
            moves += a+b
    return dict(p=min(1., float(prob[observed:].sum())), expected=expected,
                variable_strata=informative, cases_in_variable_strata=moves)


def compare(observations, lookup, left=False):
    grouped = defaultdict(list)
    for key, is_case, r in observations:
        t, i = r["text"], key[1]
        feature = t[i-1] if left else tuple(t[i+1:i+3])
        grouped[key].append((is_case, feature if feature in lookup else None))
    blocks, wins, eligible = [], Counter(), []
    missing = 0
    for key, pairs in sorted(grouped.items()):
        a,b,c,d = (sum(z == case and (f is not None) == hit for z,f in pairs)
                   for case,hit in [(1,1),(1,0),(0,1),(0,0)])
        if a+b == 0 or c+d == 0:
            missing += a+b
            continue
        blocks.append([a,b,c,d])
        wins.update(f for z,f in pairs if z and f is not None)
        eligible.append(pairs)
    a,b,c,d = (sum(x) for x in zip(*blocks)) if blocks else (0,0,0,0)
    stats = exact(blocks)
    effect = (a - stats["expected"])/(a+b) if a+b else 0
    # Remove all credit for each successful feature in turn on both sides.
    effects = []
    for remove in wins:
        diff = 0
        for pairs in eligible:
            label = [int(f is not None and f != remove) for z,f in pairs]
            ncase = sum(z for z,f in pairs)
            diff += sum(x*z for x,(z,f) in zip(label,pairs)) - ncase*sum(label)/len(label)
        effects.append(diff/(a+b))
    worst = min(effects, default=0)
    return dict(cases=a+b, hits=a, controls=c+d, control_hits=c, unmatched_cases=missing,
                features=len(wins), largest_hit_count=max(wins.values(), default=0),
                excess=effect, min_excess_drop_feature=worst, tables=blocks, **stats)


def tally_data(rows, train):
    counts = Counter((TALLY[x],y) for t in texts(train) if M not in t
                     for x,y in zip(t,t[1:]) if x in TALLY)
    by_value = Counter()
    by_follower = Counter()
    for (k,y),n in counts.items():
        by_value[k] += n
        by_follower[y] += n
    def contrast(k,y):
        base = (by_follower[y]+1)/(counts.total()+len(by_follower)+1)
        def prob(num):
            return (counts[num,y]+4*base)/(by_value[num]+4)
        return math.log2(prob(k)/prob(k+2))
    data = []
    for t in texts(rows):
        if t.count(M) != 1:
            continue
        i = t.index(M)
        if not 1 <= i <= len(t)-3:
            continue
        k = TALLY.get(t[i+1])
        if k is not None and k <= 8:
            data.append((k,t[i+2],min(3,len(t)-i-1)))
    return data, contrast


def tally(rows, training, draws=49999):
    data, contrast = tally_data(rows, training)
    rng = np.random.default_rng(12132026)
    perm = np.zeros(draws)
    for label in (2,3):
        sub = [(x,y) for x,y,g in data if g==label]
        n = len(sub)
        if not n:
            continue
        scores = np.array([[contrast(k,y) for _,y in sub] for k,_ in sub])
        perm += scores[np.arange(n),rng.permuted(np.broadcast_to(np.arange(n),(draws,n)),axis=1)].sum(1)
    score = sum(contrast(k,y) for k,y,_ in data)
    p = (1+int((perm >= score-1e-10).sum()))/(1+draws)
    # Center each item by its own k's expectation over the matched follower pool.
    parts = Counter()
    for k,y,g in data:
        pool = [v for _,v,z in data if z==g]
        parts[y] += contrast(k,y)-sum(contrast(k,v) for v in pool)/len(pool)
    worst = sum(parts.values()) - max(parts.values(),default=0)
    return dict(n=len(data), values=dict(sorted(Counter(k for k,_,_ in data).items())),
                followers=len(parts), bits=score, random_mean_bits=float(perm.mean()),
                null_sd=float(perm.std()), p=p, draws=draws,
                min_centered_bits_deleting_one_follower_contribution=worst,
                passed=bool(len(data)>=12 and len(parts)>=4 and score>0 and p<=.05 and worst>0))


def examples(rows, training):
    # Independent reference dictionary fixed to discovery square seals only.
    dictionary = {tuple(r["text"]):r["id"] for r in training if M not in r["text"]}
    l,r,both = [],[],[]
    totals = Counter()
    for row in rows:
        t = tuple(row["text"])
        if t.count(M)!=1 or not 1<=t.index(M)<=len(t)-3:
            continue
        i = t.index(M)
        before, after = t[:i], t[i+1:]
        totals["before_eligible"] += int(len(before)>=3)
        totals["after_eligible"] += int(len(after)>=3)
        totals["both_eligible"] += int(min(len(before),len(after))>=3)
        if before in dictionary:
            l.append([row["id"],dictionary[before]])
        if after in dictionary:
            r.append([row["id"],dictionary[after]])
        if before in dictionary and after in dictionary:
            both.append(row["id"])
    return dict(totals=totals, before=l, after=r, both=both)


def evaluate(rows, training):
    left, right = vocabulary(training)
    result = dict(components=len(rows), discovery_components=len(training),
                  ending_inventory=len(left), opening_inventory=len(right))
    for name, obs, lookup, is_left in [
        ("P1",matched(rows, True),left,True), ("P2",matched(rows, False),right,False),
        ("P3",edge_shuffle(rows),right,False)]:
        s = compare(obs, lookup, is_left)
        s["passed"] = bool(s["p"]<=.05 and s["features"]>=4 and s["min_excess_drop_feature"]>0)
        result[name] = s
    result["P4"] = tally(rows, training)
    result["witnesses"] = examples(rows, training)
    p1,p2,p3,p4 = [result[x]["passed"] for x in ["P1","P2","P3","P4"]]
    result["joint_pass"] = p1 and p2
    result["credence"] = (.45 if p3 and p4 else .4 if p3 else .30) if p1 and p2 else .15 if p1 or p2 else .05
    return result


def robustness(rows, training):
    left, right = vocabulary(training)
    freq = Counter(x for t in texts(training) for x in t)
    end = Counter(t[-1] for t in texts(training))
    base = matched(rows, True)
    bands = [((*key, freq[r["text"][key[1]-1]].bit_length()), case,r) for key,case,r in base]
    prior = {t[i-1] for t in texts(training) for i in range(1,len(t)) if t[i]==M}
    unseen = [(key,c,r) for key,c,r in base if r["text"][key[1]-1] not in prior]
    return {"P1_frequency_bands":compare(bands,left,True),
            "P1_often_final":compare(base,{x for x in left if 5*end[x]>=freq[x]},True),
            "P1_unseen_host":compare(unseen,left,True),
            "P2_on_P1_rows":compare(base,right)}


if __name__ == "__main__":
    training = load_training()
    assert not (HERE / "result.json").exists() and not (RAW / "confirmation.json").exists()
    assert not json.loads((HERE/"round.json").read_text(encoding="utf8"))["opened"]
    records, access = sample("confirmation")
    rows = one_per_group(records)
    assert not ({r["group"] for r in rows} & {r["group"] for r in training})
    assert not (set(texts(rows)) & set(texts(training)))
    result = evaluate(rows, training)
    result["sensitivity"] = robustness(rows,training)
    result["exclude_H512"] = evaluate(rows, [r for r in training if r["id"]!="1489.1"])
    result["access"] = access
    save(HERE / "result.json", result)
