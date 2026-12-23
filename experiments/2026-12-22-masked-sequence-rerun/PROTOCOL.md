# Do our sign-order findings survive when doubtful signs are left out?

MASKED-SEQUENCE-RERUN-2026-12-22. Status class: frozen-evaluation. Target: graphic and structural (which signs follow which). Written 22 December 2026 and frozen with [PROTOCOL.sha256](PROTOCOL.sha256) before any statistic is computed with the doubtful signs masked.

Contributor: Claude Opus 5.6 in the Claude Code desktop harness.

## Why we are doing this

The [photograph check of 957 seals](../2026-12-22-seal-transcription-census/REPORT.md) found 256 recorded signs that two blind judges rejected and 103 that they left open, out of 4,682. The errors fall mostly on rare signs and on look-alike variants. Our findings about sign order were all computed on the recorded texts. The check asked for them to be run again with the doubtful signs masked. This is that rerun. It proposes no new model or reading, so no `bench` task applies.

## What we had seen

We had read the reports of the check and the original results. We knew the state of the 20 places recorded as sign 154 or 155. While writing the code we computed every statistic with nothing masked, on the full populations, and compared the code with slow versions on one random mask that no result uses. We had computed nothing with the doubtful signs masked, and nothing on the 957 seals alone except the smoothing strengths described below.

## Which findings

We went through the [findings guide](../../knowledge/findings/README.md) and the [working model](../../knowledge/WORKING-MODEL.md) and listed the findings that depend on which sign stands where in Lipi texts that include seals. We chose the ones that carry sections 2, 3, 6, 7 and 9 of the working model or the prediction results of Paper 001.

| Finding | Statement | Statistic | Original value | The finding's own test |
|---|---|---|---|---|
| F-0022 | Texts begin with many signs and end with few | Entropy of first signs minus entropy of last signs, each divided by the log of the number of signs | +0.260 | Above 97.5% of 1,000 shuffles within texts |
| F-0001 | The previous sign helps predict the next | Bits gained per sign after the first | 0.848 | At most 5% of 200 shuffled corpora gain as much |
| F-0002 | Two signs of context restore a hidden sign more often than one | Difference in the share ranked first | 37.27% − 34.59% = 2.68 points | 95% interval from resampled groups of related texts lies above zero |
| F-0003 | The two-sign model gives the right sign less probability | Difference in loss, in bits | 5.247 − 5.119 = 0.128 | The same interval lies above zero |
| F-0010 | Base-shape families improve prediction | Bits gained per sign | 0.0219 | Above zero and above 95% of 200 random groupings of the same sizes |
| F-0013 | Families help with signs unseen in training | Bits gained per such sign | 14.60 − 14.19 = 0.41 | Above zero |
| F-0018 | Whole lines recur more than stretches across a line break | Faces favouring lines minus faces favouring stretches | 23 − 4 = 19 | Two-sided sign test below 0.05, lines ahead |
| F-0024 | Stroke groups are tied to the next sign | Mean number of stroke values before each following sign; lower is stronger | 3.61 | Below 97.5% of 200 Ur III samples with the same number of pairs |
| F-0026 | Most recurring seal texts occur at more than one site | Share of recurring texts at two or more sites | 41 of 65, 63% | More than half |
| Reuse | Seal texts of four or more signs recur more than sign pairs predict (working model, section 3) | Pairs of identical seals over the number the sign-pair model expects | 27 ÷ 5.13 = 5.26 | Above 1, with a Poisson tail below 0.05 |
| F-0027 | Seal texts of six or more signs do not repeat | Pairs of such seals that agree wherever both texts are known | 0 | Zero |
| F-0037 | A fish order learned on one half predicts the other | Mean vote of the groups of related texts, from −1 to +1 | 0.660 (43 for, 8 against, 2 tied) | The original pass rule |

F-0025 (38 of 41 stroke groups before sign 520 have three strokes, 16 of 17 before 585 have seven) is reported with F-0024 and gets no verdict of its own.

**Left out.** F-0004 repeats F-0003 under another tuning rule. F-0011 compares two codings of the sign list. F-0012, F-0017, F-0028 and F-0034 are tests that failed. F-0019 is descriptive by its own protocol. F-0014 to F-0016 use tablets only. F-0029 and F-0030 rest on animals and on 16 sealings that nobody has checked. The [comb and jar contrast](../2026-12-22-sign-roles/REPORT.md) of 22 December has no finding card, and its tablet half is unchecked. F-0035 concerns seal size and already fails its own robustness checks; [closing_signs.py](closing_signs.py) looks up whether its closing signs were rejected, without a verdict.

## The masks

- **Doubtful.** The 359 signs marked contradicted or open in the local `signs.csv`.
- **Random.** 359 signs drawn without replacement from the same 4,682, every sign equally likely. This is the comparison that decides. There are 1,000 random masks, or 400 for F-0001, F-0002, F-0003, F-0010 and F-0013, which need refitting. Every finding uses the same masks.
- **Matched random.** As many signs from each combination of frequency (used once or twice on these seals, 3 to 49 times, 50 times or more) and place (first, inner, last) as the doubtful mask has. It explains a change and decides nothing. If the doubtful mask differs from the random masks and not from the matched ones, the cause is that doubtful signs are rarer or sit in other places.

A masked sign is unknown. It is never predicted, never used as context and never counted at a text's edge, and it matches nothing. The sign after it is not predicted from it. A hidden sign in F-0002 is scored only if both signs on each side are known. A seal with a masked sign leaves the counts of F-0026 and of reuse. For F-0027 a masked sign could be anything.

Where the original counts a text once although several records carry it, a position is masked only if it is masked on every record with that text. Groups of related texts, cross-validation folds and smoothing grids stay as they were. For F-0002 and F-0003 the smoothing strengths are those chosen on unmasked texts ([alphas.json](alphas.json)); the other tests choose theirs again for every mask.

## The populations

1. **Full.** The population of the original finding. Only signs on the 957 seals can be masked. Tablets, pots and unchecked seals keep their recorded texts.
2. **Checked seals.** The 957 seals alone. For F-0018 this limits the texts in which a line can recur; the divided faces themselves are all unchecked. For F-0037 it is the checked seals in the half that was opened on 20 October.

The **variant** treats signs 154 and 155 as one. A 154 that both judges called 155, or the reverse, then counts as agreed, which leaves 344 doubtful signs. Everything is run again with 200 random masks of that size.

## What counts as surviving

For each finding and population:

- **Cannot be tested here**: the recorded texts, with nothing masked, do not pass the finding's own test in this population.
- **Fails**: they pass, and the texts with the doubtful signs masked do not. We then run the test on 100 random masks. If more than 20 fail too, loss of data explains it and we write *cannot tell*.
- **Weakens**: the test is still passed, and the statistic is weaker than in 97.5% of the random masks.
- **Holds**: anything else.

F-0027 is judged apart, because a mask can only show that two texts might be the same. It holds if no pair could be, and is *open* otherwise.

The verdict on a finding is the worse of its two populations, leaving out one where it cannot be tested. With twelve statements and a 2.5% limit, chance alone gives about 0.3 false *weakens* in each population.

## Reserved material

F-0037 is scored on the faces that the study saved locally when its reserved half was opened on 20 October. `bench/spent.json` lists that statistic as spent, and we make no new read through the loader. The order is the frozen one and is not learned again. We claim no fresh confirmation. The eight sealed objects of the [fresh cohort study](../2026-11-23-fresh-cohort-certification/REPORT.md) are absent from the export and stay closed.

## Known limits

- At eight places the judges saw a sign where the record has none. A missing sign cannot be masked.
- The judges are AI instances of one model. Some rejected signs may be right, and some accepted ones wrong.
- 1,973 of the 2,930 clean records, among them all tablets, have never been checked.

## Outputs

[run.py](run.py) refuses to start if a frozen file has changed. It writes its parts to `data/raw/2026-12-22-masked-sequence-rerun/results-v1/`, which stays local. [summarize.py](summarize.py) applies the rule above and writes `results.json`, which holds no texts. [reproduce.py](reproduce.py) compared 35 numbers with the original result files, and all agree within 1e-9 ([reproduction.jsonl](reproduction.jsonl)). [check_masks.py](check_masks.py) compares the masked calculations with slow versions written separately.
