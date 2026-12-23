"""Exhaustive expected likelihood for fixed simulated map pairs."""
import argparse
from datetime import datetime, timezone
import importlib.util
from itertools import permutations
import math
from pathlib import Path
import time

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE.parents[1]
SOURCE = BASE / 'main-v1/results.json'
TOL = 1e-10
WORDS = np.indices((7,) * 6).reshape(6, -1).T
SLOTS = np.arange(6)


def load_prior():
    spec = importlib.util.spec_from_file_location('saved_search', BASE / 'run.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prior = load_prior()


def known_model(seed):
    rng = np.random.default_rng(seed)
    weights = rng.dirichlet(np.full(3, 3.0))
    dispersed = rng.dirichlet(np.full(7, .4), size=(3, 6))
    shared = rng.dirichlet(np.ones(7), size=6)
    mass = .80
    return weights, (1 - mass) * dispersed + mass * shared


def normalized(weights, profiles):
    return weights / weights.sum(), profiles / profiles.sum(axis=2, keepdims=True)


def shift_weights(weights):
    return .65 * weights + .35 * np.roll(weights, 1)


def law(rows, weights, profiles):
    return (profiles[:, SLOTS, rows].prod(axis=2) * weights[:, None]).sum(axis=0)


def alignment(fitted, known):
    ranks = sorted((float(np.square(fitted[list(order)] - known).sum()), order)
                   for order in permutations(range(3)))
    return ranks[0][1], ranks[1][0] - ranks[0][0]


def verify(condition, detail):
    if not condition:
        raise ValueError(detail)


def measures(population, p_truth, p_winner, correct):
    verify(abs(math.fsum(p_truth) - 1) < 1e-12, 'Truth permutation mass')
    verify(abs(math.fsum(p_winner) - 1) < 1e-12, 'Winner permutation mass')
    log_ratio = np.log(p_winner / p_truth)
    gap = math.fsum(population * log_ratio)
    truth = math.fsum(population * np.log(p_truth))
    winner = math.fsum(population * np.log(p_winner))
    discrepancy = abs(gap - (winner - truth))
    verify(discrepancy < TOL, 'Separate expectation and ratio disagree')
    result = dict(truth=truth, winner=winner, winner_minus_truth=gap,
                  expectation_check_error=discrepancy)
    if correct:
        terms = -population * log_ratio - population + p_winner
        divergence = math.fsum(terms)
        verify(float(terms.min()) >= -1e-12, 'Negative generalized KL term')
        verify(gap <= TOL and abs(population - p_truth).max() <= 1e-12
               and abs(gap + divergence) < TOL, 'Correct-model KL identity')
        result['kl_divergence'] = divergence
    return result


def diagnose(seed, kind, size, training_shift, truth, winner, rows, fitted, fitted_score_data):
    weights, profiles = normalized(*known_model(seed))
    aligned, margin = alignment(np.asarray(fitted['theta']), profiles)
    fitted_profiles = np.asarray(fitted['theta'])[list(aligned)]
    fitted_weights = np.asarray(fitted['pi'])[list(aligned)]
    encoding = np.argsort(truth)
    wrong = np.asarray(winner)[encoding][WORDS]
    populations = {}
    for shift in (0.0, .35):
        target_weights = weights if shift == 0 else shift_weights(weights)
        p = law(WORDS, target_weights, profiles)
        verify(abs(math.fsum(p) - 1) < 1e-12, 'Target law is normalized')
        specifications = dict(
            correct_target=(target_weights, profiles),
            known_source=(weights, profiles),
            fitted_weights_only=(fitted_weights, profiles),
            fitted_profiles_only=(weights, fitted_profiles),
            fitted_source=(fitted_weights, fitted_profiles),
        )
        populations[str(shift)] = {
            name: measures(p, law(WORDS, pi, theta), law(wrong, pi, theta), name == 'correct_target')
            for name, (pi, theta) in specifications.items()
        }
    a = np.asarray(rows, dtype=int)
    objective = prior.Objective(rows, fitted)
    gap = float(np.diff(objective.scores([truth, winner]))[0]) / len(rows)
    scalar_gap = math.fsum(
        np.log(law(np.asarray(winner)[a], fitted_weights, fitted_profiles)) -
        np.log(law(np.asarray(truth)[a], fitted_weights, fitted_profiles))
    ) / len(rows)
    verify(abs(gap - scalar_gap) < TOL, 'Sample likelihood check')
    p = populations[str(training_shift)]
    gaps = {name: scores['winner_minus_truth'] for name, scores in p.items()}
    decomposition = dict(correct_model_gap=gaps['correct_target'],
                         shift_effect=gaps['known_source'] - gaps['correct_target'],
                         fitted_reference_effect=gaps['fitted_source'] - gaps['known_source'],
                         encoded_sample_residual=gap - gaps['fitted_source'])
    verify(abs(math.fsum(decomposition.values()) - gap) < TOL, 'Decomposition closure')
    return dict(seed=seed, kind=kind, reference_size=size, training_shift=training_shift,
                training_records=len(rows), truth=truth, winner=winner, sample_gap=gap,
                fitted_score_data=fitted_score_data, fitted_component_for_known_index=aligned,
                alignment_margin=margin, population_scores=populations, decomposition=decomposition)


def historical():
    records = prior.read_json(SOURCE)
    cases = [case for case in records['fresh_small'] if case['key'][1] == 'overlap']
    verify(len(cases) == 8, 'Saved overlap grid size')
    for case in cases:
        seed = case['key'][0]
        raw_weights, raw_profiles = known_model(seed)
        encoding = np.random.default_rng(seed + 4).permutation(7)
        truth = np.argsort(encoding).tolist()
        rows = encoding[prior.sample(raw_weights, raw_profiles, 24, seed + 2)].tolist()
        verify(truth == case['truth'] and rows == case['scoring_input']['rows'], 'Saved rows/encoding')
        oracle = case['oracle']
        verify(oracle['ties']['count'] == 1, 'Saved optimum is unique')
        winner = oracle['ties']['maps'][0]
        diagnosed = diagnose(seed, 'saved', 32, 0.0, truth, winner, rows,
                             case['scoring_input']['model'], oracle)
        verify(abs(diagnosed['sample_gap'] - (oracle['score'] - case['truth_score']) / len(rows)) < TOL,
               'Saved sample gap')
        yield diagnosed


def fresh(latent):
    latent.K = 7
    for i in range(4):
        seed = 5011302600 + 1000 * i
        raw_weights, raw_profiles = known_model(seed)
        encoding = np.random.default_rng(seed + 4).permutation(7)
        truth = np.argsort(encoding).tolist()
        reference = prior.sample(raw_weights, raw_profiles, 128, seed + 1)
        for size in (32, 128):
            fitted = latent.fit_reference(reference[:size], seed + 5)
            for shift in (0.0, .35):
                weights = raw_weights if shift == 0 else shift_weights(raw_weights)
                rows = encoding[prior.sample(weights, raw_profiles, 24, seed + 2)].tolist()
                objective = prior.Objective(rows, fitted)
                oracle = prior.exhaustive(objective, list(range(7)), list(range(7)))
                ties = oracle['ties'].get('maps')
                verify(ties is not None and oracle['evaluated'] == math.factorial(7), 'Fresh oracle coverage')
                winner = ties[int(np.argmax(objective.scores(ties)))]
                yield diagnose(seed, 'fresh', size, shift, truth, winner, rows, fitted, oracle)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    modules, hashes = prior.sources()
    for path in (Path(__file__), HERE / 'PROTOCOL.md', SOURCE, BASE / 'main-v1/freeze.json'):
        hashes[path.relative_to(ROOT).as_posix()] = prior.sha(path.read_bytes())
    original = prior.read_json(BASE / 'main-v1/verification.json')
    verify(hashes[SOURCE.relative_to(ROOT).as_posix()] == original['result_sha256'], 'Original result digest')
    args.out.mkdir()
    prior.write_json(args.out / 'freeze.json', dict(
        utc=datetime.now(timezone.utc).isoformat(), source_hashes=hashes,
        python=prior.platform.python_version(), numpy=np.__version__, scipy=prior.scipy.__version__,
        expected_tolerance=TOL, records_per_population=len(WORDS)
    ))
    started = time.perf_counter()
    saved = list(historical())
    grid = list(fresh(modules['latent']))
    prior.write_json(args.out / 'results.json', dict(saved=saved, fresh=grid,
                                                    elapsed_seconds=time.perf_counter() - started))


if __name__ == '__main__':
    main()
