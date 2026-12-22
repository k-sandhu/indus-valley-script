"""Check saved scores by multiplying probabilities and enumerate in reverse order."""
import argparse
from collections import Counter
import hashlib
from itertools import islice, permutations
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

TOL = 1e-8
ROOT = Path(__file__).resolve().parents[2]


def scalar(rows, model, mapping):
    return math.fsum(math.log(math.fsum(
        weight * math.prod(profile[slot][mapping[code]] for slot, code in enumerate(row))
        for weight, profile in zip(model['pi'], model['theta'], strict=True)
    )) for row in rows)


def product_scores(rows, model, candidates):
    theta = np.asarray(model['theta'])
    decoded = np.asarray(candidates)[:, rows]
    probability = np.empty((len(candidates), len(rows), len(model['pi'])))
    for component, weight in enumerate(model['pi']):
        probability[:, :, component] = weight
        for slot in range(rows.shape[1]):
            probability[:, :, component] *= theta[component, slot][decoded[:, :, slot]]
    return np.log(probability.sum(axis=2)).sum(axis=1)


def independent_oracle(rows, model, anchor, codes):
    codes = sorted(codes, reverse=True)
    images = sorted((anchor[c] for c in codes), reverse=True)
    scored = {}
    iterator = permutations(images)
    while batch := list(islice(iterator, 64)):
        candidates = np.broadcast_to(anchor, (len(batch), len(anchor))).copy()
        candidates[:, codes] = batch
        values = product_scores(rows, model, candidates)
        scored.update(zip(map(tuple, candidates.tolist()), values, strict=True))
    best = max(scored.values())
    return len(scored), float(best), {m for m, score in scored.items() if score >= best - TOL}


def independent_bound(rows, model):
    terms = []
    for row, count in Counter(map(tuple, rows)).items():
        components = []
        for weight, profiles in zip(model['pi'], model['theta'], strict=True):
            groups = [[j for j, code in enumerate(row) if code == c] for c in sorted(set(row))]
            matrix = np.array([[math.fsum(math.log(profiles[j][image]) for j in slots)
                                for image in range(len(profiles[0]))] for slots in groups])
            a, b = linear_sum_assignment(-matrix)
            components.append(weight * math.exp(math.fsum(matrix[a, b])))
        terms.append(count * math.log(math.fsum(components)))
    return math.fsum(terms)


def verify(result):
    checks = Counter()
    largest_score_error = 0

    def check(name, condition):
        if not condition:
            raise ValueError(f'Failed {name} for {case["key"]}')
        checks[name] += 1

    def score(value, expected, name):
        nonlocal largest_score_error
        error = abs(value - expected)
        largest_score_error = max(largest_score_error, error)
        check(name, error <= TOL)

    for population in ('historical', 'fresh_full', 'fresh_small'):
        for case in result[population]:
            rows = case['scoring_input']['rows']
            model = case['scoring_input']['model']
            k = len(model['theta'][0][0])
            check('fixed_component_count', len(model['pi']) == len(model['theta']) == 3)
            check('valid_model', all(p > 0 for profiles in model['theta'] for row in profiles for p in row)
                  and all(abs(math.fsum(row) - 1) < 1e-12 for profiles in model['theta'] for row in profiles)
                  and min(model['pi']) > 0 and abs(math.fsum(model['pi']) - 1) < 1e-12)
            truth = scalar(rows, model, case['truth'])
            score(truth, case['truth_score'], 'scalar_truth_score')
            for name in ('baseline', 'proposed'):
                run = case[name]
                check('equal_query_budget', run['evaluations'] == 2048)
                check('valid_returned_permutation', sorted(run['mapping']) == list(range(k)))
                value = scalar(rows, model, run['mapping'])
                score(value, run['score'], 'scalar_returned_score')
                score(value - truth, run['minus_truth'], 'scalar_truth_difference')
                check('strict_domination_witness', (value - truth > TOL) == run['dominated_truth'])
                check('strict_shortfall_witness', (truth - value > TOL) == run['shortfall_below_truth'])
                check('exact_map_recovery', (run['mapping'] == case['truth']) == run['exact_recovery'])
                check('incumbents_preserved', value >= case['initial_score'] - TOL)
                tied = run['ties']
                if 'maps' in tied:
                    check('distinct_reported_ties', len({tuple(m) for m in tied['maps']}) == tied['count'])
                    for mapping in tied['maps']:
                        check('valid_tied_permutation', sorted(mapping) == list(range(k)))
                        score(scalar(rows, model, mapping), value, 'scalar_tie_score')
            if population == 'historical':
                previous = scalar(rows, model, case['old']['mapping'])
                score(previous, case['old']['score'], 'scalar_saved_score')
                score(previous - truth, case['old']['minus_truth'], 'scalar_saved_truth_difference')
                check('saved_search_shortfall', previous < truth - TOL)
                score(independent_bound(rows, model), case['global_upper_bound'], 'global_upper_bound')
                check('global_interval_order', case['global_lower_bound'] <= case['global_upper_bound'] + TOL)
                check('global_lower_bound_witness', case['global_lower_bound'] == max(
                    case['restricted_oracle']['score'], case['baseline']['score'], case['truth_score']))
                oracle = case['restricted_oracle']
                anchor = case['proposed']['mapping']
            elif population == 'fresh_small':
                oracle = case['oracle']
                anchor = list(range(k))
                check('whole_permutation_space', oracle['codes'] == list(range(k)))
            else:
                continue
            count, best, ties = independent_oracle(np.asarray(rows), model, anchor, oracle['codes'])
            check('enumeration_size', count == oracle['evaluated'] == math.factorial(len(oracle['codes'])))
            score(best, oracle['score'], 'enumerated_best_score')
            check('enumerated_tie_count', len(ties) == oracle['ties']['count'])
            if 'maps' in oracle['ties']:
                check('enumerated_tie_membership', ties == set(map(tuple, oracle['ties']['maps'])))
            else:
                check('all_permutations_tie', len(ties) == math.factorial(k))
            if population == 'fresh_small':
                check('truth_in_optimum_set', (tuple(case['truth']) in ties) == oracle['contains_truth'])
                for name in ('baseline', 'proposed'):
                    run = case[name]
                    check('global_regret_nonnegative', run['oracle_regret'] >= -TOL)
                    score(best - scalar(rows, model, run['mapping']), run['oracle_regret'], 'oracle_regret')
                if case['key'][1] == 'uniform':
                    check('uniform_control', len(ties) == math.factorial(k) and tuple(case['truth']) in ties)

    return dict(status='pass', total_checks=sum(checks.values()), checks=dict(checks),
                largest_score_error_nats=largest_score_error)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    freeze = json.loads((args.run / 'freeze.json').read_bytes())
    for path, expected in freeze['source_hashes'].items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Frozen input changed: {path}')
    raw_result = (args.run / 'results.json').read_bytes()
    audit = verify(json.loads(raw_result))
    audit['result_sha256'] = hashlib.sha256(raw_result).hexdigest()
    with args.out.open('x', encoding='utf-8', newline='\n') as output:
        json.dump(audit, output, indent=2)
        output.write('\n')
    print(json.dumps(audit))


if __name__ == '__main__':
    main()
