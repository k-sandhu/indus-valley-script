"""Frozen searches for the CRYPTO-10 finite-sample map objective."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
from itertools import combinations, islice, permutations
import json
import math
from pathlib import Path
import platform
import sys
from time import perf_counter

import numpy as np
import scipy
from scipy.optimize import linear_sum_assignment
from scipy.special import logsumexp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / 'experiments/2026-10-02-six-hour'
OVERLAP = PRIOR / 'overlapping-forms/main-v1'
LATENT = PRIOR / 'latent-forms'
PACKAGE = LATENT / 'git-package/main-results-v1'
DIAGNOSTICS = LATENT / 'review-v1/objective-diagnostics.json'
TOL = 1e-8
BUDGET = 2048


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sources():
    module_paths = {
        'graph_mapping': OVERLAP / 'graph_snapshot.py',
        'slot_mapping': OVERLAP / 'slot_snapshot.py',
        'reference_selector': OVERLAP / 'selector_snapshot.py',
        'overlap': OVERLAP / 'code_snapshot.py',
        'latent': LATENT / 'main-v1/code_snapshot.py',
    }
    modules = {name: load(name, path) for name, path in module_paths.items()}
    paths = [Path(__file__), HERE / 'PROTOCOL.md', HERE / 'verify.py',
             *module_paths.values(), OVERLAP / 'worlds.json', DIAGNOSTICS,
             LATENT / 'main-v1/execution-freeze.json', PACKAGE / 'manifest.json']
    hashes = {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths}
    return modules, hashes


def unpack_original():
    manifest = read_json(PACKAGE / 'manifest.json')
    payload = bytearray()
    chunk_hashes = {}
    for part in manifest['chunks']:
        compressed = (PACKAGE / part['file']).read_bytes()
        plain = gzip.decompress(compressed)
        if (sha(compressed), len(compressed), sha(plain), len(plain)) != (
            part['compressed_sha256'], part['compressed_bytes'],
            part['uncompressed_sha256'], part['uncompressed_bytes']
        ):
            raise ValueError(f"Chunk differs from manifest: {part['file']}")
        payload.extend(plain)
        chunk_hashes[part['file']] = part['compressed_sha256']
    if len(payload) != manifest['original_bytes'] or sha(payload) != manifest['original_sha256']:
        raise ValueError('Reconstructed original differs from manifest')
    return json.loads(payload), dict(stream_sha256=sha(payload), chunk_sha256=chunk_hashes)


class Objective:
    def __init__(self, rows, model):
        self.rows, self.counts = np.unique(rows, axis=0, return_counts=True)
        self.pi = np.asarray(model['pi'])
        self.theta = np.asarray(model['theta'])
        self.log_pi = np.log(self.pi)
        self.log_theta = np.log(self.theta)
        self.k = self.theta.shape[-1]
        self.slot = np.arange(self.rows.shape[1])
        self.cells = (self.rows + self.k * self.slot).ravel()

    def joint(self, maps):
        decoded = np.asarray(maps, dtype=int)[:, self.rows]
        return self.log_theta[:, self.slot, decoded].sum(axis=-1).transpose(1, 2, 0) + self.log_pi

    def scores(self, maps):
        return (logsumexp(self.joint(maps), axis=2) * self.counts).sum(axis=1)

    def update(self, mapping):
        joint = self.joint([mapping])[0]
        responsibilities = np.exp(joint - logsumexp(joint, axis=1, keepdims=True))
        weighted = responsibilities * self.counts[:, None]
        counts = np.array([
            np.bincount(self.cells, weights=np.repeat(column, len(self.slot)),
                        minlength=self.k * len(self.slot)).reshape(len(self.slot), self.k)
            for column in weighted.T
        ])
        weights = np.einsum('zjc,zjr->cr', counts, self.log_theta)
        return tuple(linear_sum_assignment(weights, maximize=True)[1].tolist())

    def upper_bound(self):
        """Relax the common permutation across records and components."""
        terms = []
        for row, count in zip(self.rows, self.counts):
            _, code_index = np.unique(row, return_inverse=True)
            upper_joint = self.log_pi.copy()
            for component, profiles in enumerate(self.log_theta):
                weights = np.zeros((int(code_index.max()) + 1, self.k))
                np.add.at(weights, code_index, profiles)
                a, b = linear_sum_assignment(weights, maximize=True)
                upper_joint[component] += weights[a, b].sum()
            terms.append(float(logsumexp(upper_joint)) * count)
        return math.fsum(terms)


def tie_set(maps, k):
    maps = sorted(set(maps))
    if len(maps) == math.factorial(k):
        return dict(count=len(maps), representation='all permutations')
    return dict(count=len(maps), maps=maps)


def transpositions(mapping, pairs):
    for a, b in pairs:
        candidate = list(mapping)
        candidate[a], candidate[b] = candidate[b], candidate[a]
        yield tuple(candidate)


def search(objective, initial, seed, hybrid):
    records = [(tuple(mapping), float(score)) for mapping, score in
               zip(initial, objective.scores(initial), strict=True)]
    incumbent, best_score = max(records, key=lambda item: item[1])
    used = updates = perturbations = 0
    history = hashlib.sha256()
    rng = np.random.default_rng(seed)
    pairs = list(combinations(range(objective.k), 2))

    def evaluate(maps):
        nonlocal used, incumbent, best_score
        scores = objective.scores(maps)
        for mapping, score in zip(maps, scores, strict=True):
            history.update(bytes(mapping))
            history.update(float(score).hex().encode('ascii') + b'\n')
            records.append((mapping, float(score)))
            if score > best_score:
                incumbent, best_score = mapping, float(score)
        used += len(maps)
        return float(scores[-1])

    started = perf_counter()
    while used < BUDGET:
        if hybrid:
            previous_best = best_score
            for start in range(0, min(len(pairs), BUDGET - used), 32):
                if start == 0:
                    neighbors = list(transpositions(incumbent, pairs[:BUDGET - used]))
                evaluate(neighbors[start:start + 32])
            if used == BUDGET:
                break
            if best_score > previous_best + TOL:
                continue
        if hybrid and perturbations % 4 != 3:
            current = list(incumbent)
            local_perturbation = perturbations - perturbations // 4
            for _ in range(2 + local_perturbation % 4):
                a, b = pairs[int(rng.integers(len(pairs)))]
                current[a], current[b] = current[b], current[a]
            current = tuple(current)
        else:
            current = tuple(rng.permutation(objective.k).tolist())
        perturbations += 1
        score = evaluate([current])
        visited = {current}
        for _ in range(min(25, BUDGET - used)):
            candidate = objective.update(current)
            updates += 1
            new_score = evaluate([candidate])
            if new_score < score - 1e-7:
                raise RuntimeError('Assignment-EM score decreased')
            if candidate in visited:
                break
            visited.add(candidate)
            current, score = candidate, new_score
    return dict(mapping=incumbent, score=best_score, evaluations=used, updates=updates,
                restarts=perturbations, trace_sha256=history.hexdigest(),
                ties=tie_set([m for m, s in records if s >= best_score - TOL], objective.k),
                elapsed_seconds=perf_counter() - started)


def enumerate_maps(anchor, codes):
    for images in permutations(sorted(anchor[c] for c in codes)):
        mapping = list(anchor)
        for code, image in zip(codes, images, strict=True):
            mapping[code] = image
        yield tuple(mapping)


def exhaustive(objective, anchor, codes):
    iterator = enumerate_maps(anchor, codes)
    scored = []
    while batch := list(islice(iterator, 48)):
        scored.extend(zip(batch, objective.scores(batch), strict=True))
    best = float(max(score for _, score in scored))
    return dict(codes=codes, evaluated=len(scored), score=best,
                ties=tie_set([m for m, score in scored if score >= best - TOL], objective.k))


def case_result(key, rows, model, truth, initial, seed, historical=None):
    objective = Objective(rows, model)
    truth = tuple(truth)
    initial = list(dict.fromkeys(tuple(m) for m in initial))
    initial_score = float(objective.scores(initial).max())
    baseline = search(objective, initial, seed + 1_000_000, hybrid=False)
    proposed = search(objective, initial, seed + 1_000_000, hybrid=True)
    truth_score = float(objective.scores([truth])[0])
    result = dict(key=key, search_seed=seed + 1_000_000, initial_count=len(initial),
                  initial_score=initial_score, truth=truth, truth_score=truth_score,
                  baseline=baseline, proposed=proposed)
    for arm in (baseline, proposed):
        arm['exact_recovery'] = arm['mapping'] == truth
        arm['minus_truth'] = arm['score'] - truth_score
        arm['dominated_truth'] = arm['minus_truth'] > TOL
        arm['shortfall_below_truth'] = arm['minus_truth'] < -TOL
    if objective.k == 7:
        result['oracle'] = exhaustive(objective, list(range(7)), list(range(7)))
        for arm in (baseline, proposed):
            arm['oracle_regret'] = result['oracle']['score'] - arm['score']
        result['oracle']['contains_truth'] = truth_score >= result['oracle']['score'] - TOL
    if historical is not None:
        old, recorded_delta = historical
        old_map = old['mapping']
        old_score = float(objective.scores([old_map])[0])
        if abs(old_score - old['likelihood']) > TOL or abs(old_score - truth_score - recorded_delta) > TOL:
            raise ValueError('Historical scores disagree with recorded result')
        counts = np.bincount(np.asarray(rows).ravel(), minlength=20)
        codes = sorted(sorted(range(20), key=lambda code: (counts[code], code))[:7])
        result['old'] = dict(mapping=old_map, score=old_score, minus_truth=old_score - truth_score)
        result['restricted_oracle'] = exhaustive(objective, proposed['mapping'], codes)
        result['global_upper_bound'] = objective.upper_bound()
        result['global_lower_bound'] = max(result['restricted_oracle']['score'], baseline['score'], truth_score)
    # The compact input is also an inspection record for the separate verifier.
    result['scoring_input'] = dict(rows=np.asarray(rows).tolist(), model={k: model[k] for k in ('pi', 'theta')})
    return result


def condition_key(record):
    return tuple(record[field] for field in ('seed', 'variant', 'shift', 'reference_records'))


def historical_cases():
    blob, provenance = unpack_original()
    worlds_path = OVERLAP / 'worlds.json'
    prior_freeze = read_json(LATENT / 'main-v1/execution-freeze.json')
    if sha(worlds_path.read_bytes()) != prior_freeze['source_hashes'][worlds_path.relative_to(ROOT).as_posix()]:
        raise ValueError('Saved worlds differ from the CRYPTO-10 freeze')
    worlds = {(w['seed'], w['variant'], w['shift']): w for w in read_json(worlds_path)}
    models = {(m['seed'], m['variant'], m['reference_records']): m
              for m in blob['models'] if m['stage'] == 'full_reference'}
    runs = {condition_key(row): row for row in blob['mapping_runs']}
    diagnostics = [d for d in read_json(DIAGNOSTICS)
                   if not d['recovered'] and d['returned_minus_truth_nats'] < -TOL]
    if len(diagnostics) != 6:
        raise ValueError('Expected six independently recorded historical misses')
    cases = []
    for d in diagnostics:
        seed, variant, shift, size = d['condition']
        world = worlds[seed, variant, shift]
        model = models[seed, variant, size]
        old = runs[seed, variant, shift, size]
        initial = [candidate['mapping'] for candidate in old['candidates']]
        cases.append(case_result(d['condition'], world['training'], model, world['truth'],
                                 initial, old['mapping_seed'], (old, d['returned_minus_truth_nats'])))
    return cases, provenance


def initial_maps(modules, rows, reference, model, seed, graph_seed=None):
    latent = modules['latent']
    graph, slot = modules['graph_mapping'], modules['slot_mapping']
    k = latent.K
    weights = slot.weights(slot.cell_counts(rows, k), slot.cell_counts(reference, k), k)
    slot_map = linear_sum_assignment(weights, maximize=True)[1]
    graph_map = slot_map
    if graph_seed is not None:
        edges, unigrams = graph.counts(rows, k)
        ref_edges, ref_unigrams = graph.counts(reference, k)
        logp = graph.reference_matrix(ref_edges, k)
        graph_map = graph.fit(edges, logp, unigrams, ref_unigrams, k, graph_seed)[-1]['mapping'][:k]
    fitted = latent.map_records(rows, reference, model, slot_map, graph_map, seed)
    return [candidate['mapping'] for candidate in fitted['candidates']]


def full_cases(modules):
    overlap, latent = modules['overlap'], modules['latent']
    for index in range(4):
        seed = 3011302600 + 1000 * index
        encoded = np.random.default_rng(seed + 4).permutation(20)
        truth = np.argsort(encoded).tolist()
        spec = overlap.generate(seed)
        for vi, variant in enumerate(overlap.VARIANTS[1:]):
            all_reference, _ = overlap.stream(spec, variant, 400, seed + 1)
            for ri, size in enumerate((40, 400)):
                reference = all_reference[:size]
                fit_seed = 3011312600 + 1000 * index + 100 * vi + 10 * ri
                model = latent.fit_reference(reference, fit_seed)
                for si, shift in enumerate((0.0, 0.35)):
                    plain, _ = overlap.stream(spec, variant, 640, seed + 2, shift)
                    rows = encoded[plain].tolist()
                    map_seed = 3011322600 + 1000 * index + 100 * vi + 10 * si + ri
                    graph_seed = 3011332600 + 1000 * index + 10 * si + ri
                    initial = initial_maps(modules, rows, reference, model, map_seed, graph_seed)
                    yield case_result([seed, variant[0], shift, size], rows, model, truth, initial, map_seed)
        print(f'Finished fresh 20-symbol system {seed}', flush=True)


def sample(pi, profiles, count, seed):
    rng = np.random.default_rng(seed)
    labels = rng.choice(len(pi), size=count, p=pi)
    return np.asarray([[rng.choice(profiles.shape[-1], p=p) for p in profiles[label]] for label in labels])


def small_cases(modules):
    latent = modules['latent']
    latent.K = 7
    try:
        for index in range(8):
            seed = 4011302600 + 1000 * index
            rng = np.random.default_rng(seed)
            pi = rng.dirichlet(np.full(3, 3.0))
            dispersed = rng.dirichlet(np.full(7, .4), size=(3, 6))
            shared = rng.dirichlet(np.ones(7), size=6)
            encoded = np.random.default_rng(seed + 4).permutation(7)
            truth = np.argsort(encoded).tolist()
            for name, mass, ref_size, train_size in (
                ('distinct', .15, 128, 96), ('overlap', .80, 32, 24), ('uniform', 1.0, 32, 24)
            ):
                theta = np.full((3, 6, 7), 1 / 7) if name == 'uniform' else (1 - mass) * dispersed + mass * shared
                reference = sample(pi, theta, ref_size, seed + 1).tolist()
                rows = encoded[sample(pi, theta, train_size, seed + 2)].tolist()
                model = (dict(pi=pi.tolist(), theta=theta.tolist()) if name == 'uniform'
                         else latent.fit_reference(reference, seed + 5))
                initial = initial_maps(modules, rows, reference, model, seed + 6)
                yield case_result([seed, name], rows, model, truth, initial, seed + 6)
            print(f'Finished exact-oracle system {seed}', flush=True)
    finally:
        latent.K = 20


def paired(cases):
    result = Counter(dict(wins=0, losses=0, ties=0, baseline_exact=0, proposed_exact=0))
    for case in cases:
        baseline, proposed = case['baseline'], case['proposed']
        delta = proposed['score'] - baseline['score']
        result['wins' if delta > TOL else 'losses' if delta < -TOL else 'ties'] += 1
        result.update(baseline_exact=int(baseline['exact_recovery']), proposed_exact=int(proposed['exact_recovery']))
    return dict(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir()
    modules, hashes = sources()
    write_json(args.out / 'freeze.json', dict(
        created_utc=datetime.now(timezone.utc).isoformat(), source_hashes=hashes,
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
        budget=BUDGET, tolerance=TOL
    ))
    started = perf_counter()
    historical, provenance = historical_cases()
    print('Finished the six historical misses', flush=True)
    full = list(full_cases(modules))
    small = list(small_cases(modules))
    summary = dict(historical=paired(historical), fresh_full=paired(full), fresh_small=paired(small))
    summary['historical_gaps_closed'] = sum(not c['proposed']['shortfall_below_truth'] for c in historical)
    summary['full_by_system'] = {str(seed): paired([c for c in full if c['key'][0] == seed])
                                 for seed in sorted({c['key'][0] for c in full})}
    summary['passes_score_improvement_rule'] = (
        summary['historical_gaps_closed'] >= 4 and summary['fresh_full']['wins'] > summary['fresh_full']['losses']
    )
    write_json(args.out / 'results.json', dict(
        source_package=provenance, historical=historical, fresh_full=full, fresh_small=small,
        summary=summary, elapsed_seconds=perf_counter() - started
    ))
    print(summary, flush=True)


if __name__ == '__main__':
    main()
