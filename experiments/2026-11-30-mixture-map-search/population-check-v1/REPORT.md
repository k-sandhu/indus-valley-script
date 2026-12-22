# Would a wrong winning map still win on the full population?

In all three seven-symbol cases where an incorrect map uniquely won on the original 24 records, the generating map beat that winner in expectation. The result held even when we kept the same imperfectly fitted reference model. We computed the expected score over all 117,649 possible six-symbol records, weighting each by its probability in the simulated population. The records available to the optimizer favoured a wrong map in each case, and fitting the reference on only 32 examples had already narrowed the generating map's advantage. [Protocol](PROTOCOL.md) · [Per-system results](run-v2/results.json)

| Original simulated system | Wrong winner's advantage on 24 records | Expected advantage under the fitted model | Expected advantage under the known model |
|---|---:|---:|---:|
| 4011305600 | +0.292 | −0.033 | −0.290 |
| 4011307600 | +0.021 | −0.349 | −0.845 |
| 4011308600 | +0.025 | −0.123 | −0.276 |

The numbers are differences in mean log likelihood, in nats per record. Positive values favour the selected winner. The other five cases in this eight-system group recovered the generating map, so the two maps being compared there are identical. We enumerated every possible observation for each fixed pair. The original search enumerated every possible map on the finite training sample. These are different calculations.

A second grid crossed 32 or 128 reference records with unchanged or shifted frequencies of the three simulated record types. Four newly generated systems each supplied all four conditions. The fitted likelihood selected a wrong map in seven of the sixteen conditions. All seven lost to the generating map under the fitted model when scored over their respective full populations. Using the known profiles with the old type frequencies also left the generating map ahead of every wrong winner in the shifted conditions. With only four independent systems these comparisons give a diagnosis for the cases measured here. [New grid and model comparisons](run-v2/results.json)

For each population the code checked its probability mass, recomputed the gap from separate expectations, and verified the divergence identity under the correct generating law. The largest difference between the two expectation calculations was 1.6 × 10⁻¹⁵ nats per record. The interrupted first run left only a [freeze](run/freeze.json). The [completed run](run-v2/freeze.json) used identical protocol, code and input digests. To reproduce it, run `python experiments/2026-11-30-mixture-map-search/population-check-v1/check_population.py --out <new-directory>` with the versions in the freeze. Sol 6.2 wrote the protocol and program. The coordinating GPT-6 Codex session ran the completed endpoint and checked the results.

The strongest conclusion is that an exhaustive search can certify the wrong map on a short sample even when its own fitted model would rank the generating map above that competitor given enough observations. A larger independently generated encoded sample, scored without refitting the reference or changing either map, would test how quickly that ordering returns for these systems.
