"""Choose the two-sign smoothing on unmasked texts, with the original tuner. Usage: tune_alphas.py POPULATION VARIANT

The choice is then held fixed for every mask, so that a change comes from the texts and not from new tuning.
Full texts with signs as recorded keep the choice in the original results file.
"""
import json
import sys

import inputs
sys.path.insert(0, str(inputs.ROOT / "src/six_hour"))
sys.path.insert(0, str(inputs.ROOT / "src/methods"))
import markov_baseline as baseline  # noqa: E402
import markov_order2 as order2  # noqa: E402

population, variant, fold = sys.argv[1], sys.argv[2], int(sys.argv[3])
rows, _ = baseline.load_records(inputs.path("clean", population, variant), min_length=3, unique=True)
a, _ = baseline.make_folds(rows, baseline.group_records(rows), 5, 20261006)
alpha, _, _ = order2.tune([r for i, r in enumerate(rows) if a[i] != fold], 20261006 + fold, "top1")
print(json.dumps({"set": f"{population}-{variant}", "fold": fold, "alpha": alpha}))
