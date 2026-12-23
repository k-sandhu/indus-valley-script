# Do our sign-order findings survive when doubtful signs are left out?

MASKED-SEQUENCE-RERUN-2026-12-22. Status class: frozen evaluation. 22 December 2026.

Contributor: Claude Opus 5.6 in the Claude Code desktop harness. Verification tier: submitted.

## Answer

Yes. We left out the 359 signs that a [photograph check of 957 seals](../2026-12-22-seal-transcription-census/REPORT.md) had rejected or left open, and none of the twelve statements we tested fails. Eight hold, three weaken and one stays open.

The three that weaken still pass their own tests. Two concern the gain from grouping signs by base shape. The third says that a model with two signs of context gives the right sign less probability, and that disadvantage shrinks.

Several findings come out slightly stronger. The gain from knowing the previous sign is larger with the doubtful signs masked than with 97.5% of random masks of the same size.

## What we compared

For each finding we computed its original statistic three times: on the recorded texts, with the doubtful signs masked, and with 359 randomly chosen signs from the same seals masked. The random masks show what losing that much text does by itself. There are 1,000 of them, or 400 where the model must be refitted. A finding *weakens* if it still passes its own test but is weaker than under 97.5% of the random masks. The [protocol](PROTOCOL.md) fixed these rules before any doubtful sign was masked.

With nothing masked, our code gives 35 of 35 numbers in the original result files ([reproduction.jsonl](reproduction.jsonl)).

## Results on the full populations

Only signs on the 957 checked seals can be masked. Tablets, pots and unchecked seals keep their recorded texts.

| Finding | Statistic | Recorded | Doubtful masked | Random masks: median (95% range) | Here |
|---|---|---:|---:|---:|---|
| F-0022, varied beginnings and fixed endings | Entropy difference | 0.260 | 0.267 | 0.260 (0.256 to 0.263) | Holds |
| F-0001, the previous sign helps | Bits per sign | 0.848 | 0.840 | 0.826 (0.811 to 0.839) | Holds |
| F-0002, two signs of context restore more | Percentage points | 2.68 | 2.63 | 2.42 (1.88 to 2.86) | Holds |
| F-0003, but give the right sign less probability | Bits per sign | 0.128 | 0.123 | 0.134 (0.119 to 0.150) | Holds |
| F-0010, base-shape families help | Bits per sign | 0.0219 | 0.0252 | 0.0240 (0.0215 to 0.0265) | Holds |
| F-0013, families help with unseen signs | Bits per such sign | 0.410 | 0.274 | 0.401 (0.345 to 0.455) | Weakens |
| F-0018, whole lines recur | Faces for minus against | 23 − 4 = 19 | 24 − 3 = 21 | 19 (16 to 22) | Holds |
| F-0024, strokes are tied to the next sign | Stroke values per sign, lower is stronger | 3.61 | 3.50 | 3.58 (3.47 to 3.71) | Holds |
| F-0026, recurring texts cross sites | Share of recurring texts | 41 of 65, 63% | 35 of 55, 64% | 63% (57% to 69%) | Holds |
| Reuse of texts of four or more signs | Pairs over expected pairs | 5.26 | 5.15 | 5.72 (4.18 to 7.42) | Holds |
| F-0027, long texts do not repeat | Pairs that could be the same | 0 | 6 | 2 (0 to 9) | Open |
| F-0037, fish order | Mean vote | 0.660 (43 to 8) | 0.680 (41 to 7) | 0.653 (0.591 to 0.739) | Holds |

## Results on the 957 checked seals alone

| Finding | Recorded | Doubtful masked | Random masks: median (95% range) | Here |
|---|---:|---:|---:|---|
| F-0022 | 0.281 | 0.298 | 0.281 (0.273 to 0.289) | Holds |
| F-0001 | 0.732 | 0.742 | 0.700 (0.671 to 0.732) | Holds |
| F-0002 | 0.98 | 0.92 | 0.78 (0.16 to 1.50) | Holds |
| F-0003 | 0.122 | 0.096 | 0.132 (0.107 to 0.152) | Weakens |
| F-0010 | 0.0187 | 0.0153 | 0.0193 (0.0159 to 0.0221) | Weakens |
| F-0013 | 0.260 | 0.240 | 0.254 (0.227 to 0.291) | Holds |
| F-0018 | 14 − 7 = 7 | 15 − 5 = 10 | 7 (4 to 10) | Cannot be tested here |
| F-0024 | 3.23 | 2.97 | 3.15 (2.97 to 3.32) | Holds |
| F-0026 | 21 of 34, 62% | 18 of 26, 69% | 60% (48% to 72%) | Holds |
| Reuse | 1.36 | 1.16 | 1.31 (0.36 to 2.36) | Cannot be tested here |
| F-0027 | 0 | 5 | 2 (0 to 8) | Open |
| F-0037 | 0.674 (35 to 6) | 0.700 (33 to 5) | 0.667 (0.588 to 0.778) | Holds |

*Cannot be tested here* means that the recorded texts, with nothing masked, already miss the finding's own test on this smaller set.

Treating signs 154 and 155 as one changes no verdict in either population. [results.json](results.json) has every figure, with the tests, the random ranges and the matched masks.

## Each finding in plain words

- **F-0022 holds.** Shuffled texts reach at most 0.02, against 0.267. The slight rise comes from masking rarer signs, because random masks matched for frequency and place give the same value.
- **F-0001 holds.** None of 200 shuffled corpora comes near the gain. It also beats the matched masks (99% of them on the full texts), so the doubtful signs fit their neighbours worse than other signs of the same frequency and place do.
- **F-0002 holds, with a smaller size than recorded.** See the first check below.
- **F-0003 weakens.** On the checked seals the penalty for using two signs falls from 0.122 to 0.096 bits. It is still clear of zero (0.059 to 0.136).
- **F-0010 weakens.** On the checked seals the gain falls by a fifth and is still about four times the 95% limit for random groupings (0.0153 against 0.0039). On the full texts it rises, but only through the tuning step described in the second check below. Against the matched masks it is inside the range, so part of the fall comes from losing rare signs.
- **F-0013 weakens.** A third of the gain on unseen signs disappears on the full texts. The second check below traces this to a tuning step.
- **F-0018 holds.** The divided faces themselves are all unchecked. Only the texts in which their lines recur were masked.
- **F-0024 holds.** The Ur III samples of the same size start at 4.46 values. The pairs behind F-0025 lose nothing: 38 of 41 stroke groups before sign 520 still have three strokes, and 16 of 17 before 585 have seven.
- **F-0026 holds.**
- **Reuse holds, and leans on unchecked seals.** See the third check.
- **F-0027 is open by our rule and has no counter-example.** With six masked pairs that could match, against up to nine for random masks, nothing unusual shows. The fourth check looks at the pairs.
- **F-0037 holds.** Three of 55 fish pairs contain a doubtful sign.

## Checks made after seeing the result

These explain results. They change no verdict above.

1. **The size of F-0002 depends on how the texts are divided.** Merging 154 and 155 lowered the recorded advantage from 2.68 to 1.95 points with nothing masked. We therefore divided the texts into folds in 12 ways, with one smoothing strength. The advantage ran from 1.5 to 2.8 points with a mean of 2.1, and on the checked seals from 0.3 to 1.2 with a mean of 0.7 ([follow-up-folds.json](follow-up-folds.json)). The recorded 2.68 is near the top.
2. **The fall in F-0013 comes from one tuning step.** The model mixes sign and family predictions with a weight chosen inside each fold. With the doubtful signs masked, every fold chose to lean less on families. With the original weights kept, the gain is 0.390, against 0.397 (0.376 to 0.427) for random masks. The same step lifts F-0010 on the full texts: with the original weights its gain is 0.0218, almost exactly the recorded 0.0219 ([follow-up-families.json](follow-up-families.json)).
3. **Most repeated long texts involve a seal nobody has checked.** Of the 27 pairs of seals that share a text of four or more signs, 7 join two checked seals, 15 join a checked and an unchecked one, and 5 join two unchecked ones. One sign-pair model fitted to all texts expects 2.2, 2.3 and 0.6. The checked seals alone therefore still show reuse, at 3.2 times expectation (Poisson p = 0.007). They miss the frozen test because its model was refitted on fewer texts ([follow-up-reuse.json](follow-up-reuse.json)).
4. **No judge's reading makes two long texts the same.** Four of the six pairs in F-0027 involve M-1095, where four of six signs are masked. The closest are M-1152 with H-1048, which differ in one sign, and M-260 with Ns-5. On M-1152 both judges chose a third sign. On M-260 one judge kept the record and the other saw one sign fewer. H-1048 is unchecked ([long-pairs.json](long-pairs.json)).

We also looked up the closing signs behind F-0035. M-6, M-16 and M-649 end in 820 as recorded, and no checked seal ending in 001, 595, 679 or 820 has a doubtful closing sign ([closing-signs.json](closing-signs.json)).

## Limits

- Masking tests whether a finding leans on the doubtful signs. It cannot show errors that the check missed, and it leaves tablets and unchecked seals as recorded.
- At eight places the judges saw a sign that the record lacks. We could not mask those.
- The judges are instances of one AI model. A specialist may side with the record at some places.
- With twelve statements, chance alone gives about 0.3 *weakens* in each population. We found one in the full texts and two in the checked seals. All three use the same texts, and F-0010 and F-0013 come from the same model, so they are not independent.
- F-0037 is scored on faces opened on 20 October. This is no fresh confirmation.

## Decision and next evidence

The main sign-order results can be used without waiting for a corrected transcription. On 23 December a maintainer asked us to add the results to the knowledge base. Each of the eleven finding cards tested here now has a dated note in its scope section, and the [working model](../../knowledge/WORKING-MODEL.md) has notes at the start of Part 1 and in sections 3 and 7. The most important ones are that

- the advantage in F-0002 is about 2 points and moves between 1.5 and 2.8 with the division into folds;
- the gain in F-0010 is about a fifth smaller on the checked seals;
- the size of F-0013 depends on the mixing weight;
- 20 of the 27 repeated pairs involve an unchecked seal.

The recorded figures and credences are unchanged.

The stop on new sequence modelling stays in place for objects nobody has checked.

The boldest reading is that the grammar of the seals sits in the common signs, which the export records well, and that its transcription errors add noise without creating any pattern we have reported. The same blind check on the seals still without a catalogue photograph, and on a sample of tablets, would decide it. If the findings again match their random masks, the reading stands. The unchecked seals in the 20 repeated pairs come first, because a few objects carry that result.

## Reproduce

Run from this directory with the local inputs in place. [PROTOCOL.sha256](PROTOCOL.sha256) fixes the protocol, code and input hashes, and `run.py` stops if one has changed. [OUTPUTS.sha256](OUTPUTS.sha256) covers the results. Parts are saved in `data/raw/2026-12-22-masked-sequence-rerun/` (`D:\projects\indus_valley_script\data\raw\2026-12-22-masked-sequence-rerun\`), which holds recorded texts and stays out of Git. The masked runs took about 10 minutes with 12 processes.

```text
python inputs.py build
python tune_alphas.py POPULATION VARIANT FOLD
python reproduce.py edges previous two-signs families lines strokes repeats fish
python check_masks.py previous        (also two-signs, families, small)
python run.py jobs | xargs -P 12 -L 1 python run.py
python summarize.py results.json
python closing_signs.py closing-signs.json
python long_pairs.py long-pairs.json
python follow_up.py families follow-up-families.json        (also reuse, folds)
```

The slow versions in `check_masks.py` were written separately from the fast code. They agree with it on a random mask ([mask-checks.jsonl](mask-checks.jsonl)) and on the doubtful one ([doubtful-mask-checks.jsonl](doubtful-mask-checks.jsonl)).
