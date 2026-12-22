# Searching the fixed three-component map likelihood

This experiment addresses [Q-0034](../../knowledge/questions/Q-0034-repair-retained-mixture-search-misses.md) with six saved misses, 48 fresh conditions with twenty symbols and 24 fresh conditions with seven symbols. Read the [report](REPORT.md) for the findings and the [protocol](PROTOCOL.md) for the comparison fixed before evaluation. The experiment uses simulated records and supplies the number of mixture components.

## Reproduction

Run from the repository root with Python 3.13, NumPy and SciPy. The [freeze](main-v1/freeze.json) lists exact versions and hashes. Keep a new output directory and verification filename on every rerun.

```powershell
$study = 'experiments/2026-11-30-mixture-map-search'
python "$study/run.py" --out "$study/reproduction-v1"
python "$study/verify.py" "$study/reproduction-v1" --out "$study/reproduction-v1/verification.json"
```

The run reconstructs the [lossless CRYPTO-10 result](../2026-10-02-six-hour/latent-forms/git-package/main-results-v1/RECONSTRUCT.md) in memory and checks its hashes. It uses the tracked [original records](../2026-10-02-six-hour/overlapping-forms/main-v1/worlds.json) and [objective diagnostics](../2026-10-02-six-hour/latent-forms/review-v1/objective-diagnostics.json). The large local result link is unnecessary. Source files need no changes and the run uses no external or untracked data. The experiment contributes generated controls, fixed scoring inputs, map outputs and diagnostics. Archaeological and inscription metadata coverage is unaffected.

In [results.json](main-v1/results.json), each case identifies the generating permutation, training records and fixed fitted model. Scores are total natural-log likelihoods. Every distinct candidate within 1e-8 nats of a reported search maximum is recorded in its tie set. A full factorial tie is represented by its count and the statement that every permutation belongs. The trace hashes cover the additional candidate maps and their binary64 scores in the order of evaluation. Times and timestamps are run-specific.

The [verification program](verify.py) uses products of probabilities to check the scores independently of the search's log-domain implementation. It enumerates the small spaces in reversed order. The historical global bounds are recomputed with separately constructed assignment matrices and the same assignment solver. The [verification output](main-v1/verification.json) is an author computation check. The contribution is at the submitted tier.
