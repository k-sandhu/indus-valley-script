# Search error and wrong optima in a simulated symbol map

The transposition search closed all six saved score gaps. It recovered the generating permutation in three cases and found a different map that strictly outscored it in each of the other three. At the same budget, extra random EM restarts closed four gaps and recovered the same three generating maps. In the fresh twenty-symbol grid, the transposition search won four score comparisons, lost three and tied forty-one. Both searches recovered the same 25 of 48 generating maps. The frozen improvement criterion passed on the score counts. [Protocol](PROTOCOL.md), [results](main-v1/results.json).

## The six saved misses

All six came from the .70 shared-mass condition. The table subtracts the generating map's training score from each answer's score, in nats. The last column gives the exact restricted maximum after we held thirteen code images fixed.

| System seed | Reference records | Mixture shift | Saved map | More EM restarts | Transposition search | Restricted maximum |
|---|---:|---:|---:|---:|---:|---:|
| 1010263002 | 40 | 0 | −4.759 | −4.759 | +0.676 | +0.676 |
| 1010263002 | 40 | .35 | −5.461 | −0.981 | +3.348 | +3.348 |
| 1010264002 | 400 | .35 | −1.034 | 0 | 0 | 0 |
| 1010270002 | 400 | .35 | −23.825 | 0 | 0 | 0 |
| 1010271002 | 400 | 0 | −1.878 | 0 | 0 | 0 |
| 1010272002 | 40 | 0 | −1.515 | +14.270 | +12.005 | +14.857 |

The three cases with 40 reference records show both effects. A better map existed than the one the original search found, and a better map existed than the one that generated the data. In the last case, the restricted enumeration improved on both extended searches. Each restricted space had a unique maximizer within tolerance. Across the historical cases, the full-space bounds still had widths from 2,986 to 3,646 nats. The recovered generating maps are therefore feasible answers at their recorded scores, with global optimality undetermined. [Historical rows](main-v1/results.json).

## Fresh cases

All seven twenty-symbol score differences occurred where both methods returned a wrong map. The four gains ranged from 0.797 to 7.546 nats and the three losses from 6.739 to 8.873 nats. Both methods outscored the generating map in the same 23 cases and returned it in the other 25. Across the four systems the proposed search's win–loss counts were 2–1, 0–0, 0–1 and 2–1. Conditions sharing a system also share generator parameters and draws, so we report these counts by system. The proposed method spent 46.0 seconds on the additional search across this grid, compared with 143.4 seconds for the extra-restart comparator on the recorded workstation. [Fresh rows by system](main-v1/results.json).

Both searches attained every global optimum on the 24 seven-symbol cases. They recovered the unique generating optimum in all eight cases with lower profile overlap and in five of the eight cases with higher overlap and smaller samples. In the other three higher-overlap cases, the single global maximizer was a wrong map and beat the generating map by 0.513, 0.597 and 7.003 nats. All 5,040 maps tied in each of the eight uniform controls. Both searches returned a tied map different from the generating one on all eight controls. Because the two nonuniform settings change both overlap and sample size, their contrast measures the combined change. [Exhaustive results](main-v1/results.json), [verification](main-v1/verification.json).

## What the likelihood measures

The CRYPTO-10 objective scores one permutation from encoded codes to reference symbols. We fit a three-component product mixture to the reference records. With the fitted weights `pi` and slot probabilities `theta` fixed, a map `f` earns this score on the training rows `y`.

```text
L(f) = sum_y log(sum_z pi[z] product_j theta[z, j, f(y[j])])
```

Whenever the generating map scores higher than a search result, it is itself a feasible witness that the search missed a better map. Whenever another feasible map scores higher than the generating map, the objective prefers a wrong answer regardless of how much computation we give the optimizer. Both can hold on the same records. An exact optimum on a seven-symbol space detects both cases and records when the generating map ties with another answer. CRYPTO-11's population result concerns identification of the latent components under its fixed model. The present tests condition on estimated reference profiles and finite training samples. [CRYPTO-10 study](../2026-10-02-six-hour/latent-forms/METHODS.md), [CRYPTO-11 study](../2026-10-02-six-hour/latent-generator-identification/METHODS.md).

## Search and verification

Both arms began with the same candidate pool and received 2,048 additional full-map evaluations. The baseline spent them on random starts followed by the original responsibility-weighted assignment updates. The proposed search scanned pairs of code images for improvements, then perturbed a locally stable map before running the same assignment updates. The common initialization, fixed reference model and common likelihood isolate the added search. The programs record runtime and assignment updates separately because an objective query does not measure the work of solving an assignment. [Protocol](PROTOCOL.md), [results](main-v1/results.json).

On the full twenty-symbol space we relax the shared-map constraint across records and mixture components. For each record and each component, we maximize the product over injective assignments of the codes appearing in that record. Every feasible full map uses one of these assignments. Summing the component maxima with the fixed mixture weights and then taking logs gives an upper bound. A lower bound comes from the best known feasible map, including the generating permutation for this diagnostic. The narrower search permutes seven images and certifies an optimum conditional on the other thirteen. The verifier repeats the enumeration with direct multiplication of probabilities. Its 14,326 checks passed, with a maximum score discrepancy of 3.64 × 10⁻¹² nats against the declared tolerance of 10⁻⁸ nats. [Computation](run.py), [verification](main-v1/verification.json).

## What would decide the next step

Stronger search removes the recorded below-truth gaps while preserving the original objective, and it exposes wrong preferences that the original search concealed. The next deciding test would vary reference sample size and encoded mixture shift independently in an exhaustive grid, scoring each map under both the fitted reference model and the generating reference model. This would measure how many wrong optima survive when reference estimation error is removed.

We ran that comparison on the seven-symbol systems. All three saved wrong winners lost to the generating map once every possible observation received its population weight, even under the original fitted reference. The same reversal occurred in all seven wrong selections in a new sixteen-condition grid. [Population comparison](population-check-v1/REPORT.md)
