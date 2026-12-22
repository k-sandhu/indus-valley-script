# Protocol: stroke tiers on Harappa tablets and animals on seals

22 December 2026. Questions [Q-0021](../../knowledge/questions/Q-0021-test-w700-tier-stability-by-period.md), [Q-0022](../../knowledge/questions/Q-0022-test-same-tier-find-context-clustering.md), [Q-0023](../../knowledge/questions/Q-0023-test-seal-animal-site-concentration.md) and [Q-0024](../../knowledge/questions/Q-0024-test-same-text-different-animal-cross-site.md); conjectures [C-0005](../../knowledge/conjectures/C-0005-tablet-tiers.md) (P1, P2) and [C-0003](../../knowledge/conjectures/C-0003-unicorn-affiliation.md) (P1, P2). This file and the code were hashed in `PROTOCOL.sha256` before any table joining tiers to contexts or animals to sites was computed here.

## What was already known

The Lipi export (`data/normalized/lipi_observed_faces.jsonl`, SHA-256 `1220f559…`) has been read many times, and `bench/spent.json` lists `site`, `motif`, `seal_size` and `tablet_v_series` as spent. Results on it are internal replication or exploration.

- Q-0021: the overall tier totals (91, 120 and 110 tablets) are published. No tier-by-period table was found in earlier packages. We had read individual finds: H-962 and H-313 (two and four strokes, Stratum VI), H-248 and H-1922, and three tablets with three strokes at 9 ft in Mound F.
- Q-0022: the same H-962 and H-313 share a square and depth and differ in tier. The 22-tablet deposit H-2218 to H-2239 has one coded tier except H-2238, whose drawing leaves the count unresolved.
- Q-0023: the October 6 report gives unicorn and total counts of square seals for the six sites. The unicorn half of the prediction can be worked out from them: unicorns are 76% of known animals at Mohenjo-daro and 86% at Harappa, so their HHI should fall below the chance interval. We expect that half to fail and count it as replication. The sites of the rarer animals had not been read here.
- Q-0024: the October 12 report says that a Banawali text occurs with four different animals and that three Banawali seals share one text, so part of the outcome was known.

We skip the two-stage split that the cards suggest. The split would halve samples that are already small, no outcome was explored first, and the choices below were made from context fields and simulated outcomes. The reserved post-catalogue objects are absent from this export and stay closed. Records 3898.1 and 6000.1 are excluded.

## Common rules

A unit is one catalogue family. Families sharing whole text, registration, square, depth and size are merged (one case, H-316). Tests use 99,999 permutations and p = (1 + exceedances) / (1 + permutations).

## Q-0021, C-0005 P1

**Population.** Harappa tablets with a face reading exactly two, three or four tall strokes and sign 700, labelled Period 3B, 3B/C or 3C: 226 tablets in 182 groups with the same whole text (26, 146 and 54 by period). "Period 3", Periods 4 and 5A, and unlabelled tablets are left out. "3B/C" means undetermined between B and C and scores halfway.

**Unit and null.** Copies with the same whole text necessarily carry the same tier. We count each distinct text once per period and permute tiers among text groups, so copies move together.

**Statistics.** Trend: differences between tiers in mean period score (0, 0.5, 1). Omnibus: chi-square of tier by period. Change: tier shares in 3C minus 3B with a 90% bootstrap interval over text groups.

**Power** ([power-Q21.json](power-Q21.json)): a move of 0.20, 0.30 or 0.40 of the tablets from one tier to another between 3B and 3C is detected by the trend test in 38%, 76% and 95% of simulations. Vats's strata alone detect 0.40 in 40%.

**Decision.** The card's rule is met when both p values are at least 0.05. Q-0021 also says wide uncertainty leaves stability undecided, so a *pass* needs the 90% interval of every tier's change inside ±0.30, the smallest shift with about three-quarters power. A truly stable series meets that bound in 41% of simulations and a series with a 0.30 shift in 2% ([power-Q21-bound.json](power-Q21-bound.json)). A *strong trend* is trend p < 0.05 with a change of at least 0.20 in some tier. Otherwise the outcome is *card rule met, stability undecided* or *significant change, not a strong trend*.

**Sensitivities.** Every object counted; tiers permuted within object type; incised and moulded tablets separately; the 22-tablet deposit dated to Period 3B as its excavators do; 3C against everything earlier; 3B against 3C; the largest descriptor series left out; Mound F strata VII to I.

## Q-0022, C-0005 P2

**Population.** Tablets whose other faces are complete, in descriptor classes with at least two tiers, with a recorded square and depth. *Found together* means the same trench and grid square within 1 ft of depth. HARP lots are missing from the export (Q-1017).

**Stop.** Ten pairs were found together and all ten belong to one descriptor series ([audit.json](audit.json)). The card stops the test when one linked group makes up the whole population. No verdict will be drawn. In that series the test would detect tier-pure find spots in 96% of simulations if every shared find spot held one tier, 66% at three in four, and 34% at one in two ([power-Q22.json](power-Q22.json)).

**Descriptive output.** The together-rate of same-tier minus different-tier pairs within a descriptor, tiers permuted within descriptor; the same with exact depth, with square only, and within prisms and other bodies; and the excavation units of the 22-tablet deposit.

**Secondary question, outside the card's rule.** With one tablet per text group and find spot (110 tablets, 26 pairs together), are same-tier tablets found together whatever the descriptor? Tiers are permuted among text groups. Power is 86% if half of shared find spots held one tier and 40% at a quarter.

## Q-0023, C-0003 P1

**Population.** Square seals with a known animal at sites with at least 30 square seals: Mohenjo-daro, Harappa, Dholavira, Chanhu-daro, Kalibangan and Lothal, 1,482 seals. `Bull1:*` is the unicorn. Suffixes are dropped, so all goats are one animal. Placeholders (`None`, `-`, `?`, `Unknown`, `Othr`, `Misc`), scenes and signs, and `Bull:i` codes that may be mistyped unicorns are excluded. Rarer animals are those with at least five such seals: gaur, zebu, elephant, `Bull`, rhinoceros, tiger, buffalo, goat, composite bull, composite and `Bull2`, 286 seals.

**Card rule.** Rare part: the mean HHI of the rarer animals' site shares, weighted by seals, above the 95th percentile when animals are permuted among seals. Unicorn part: unicorn HHI inside its central 95%. Both met is a pass, neither met is the kill condition, one met is neither.

**Power** ([power-Q23.json](power-Q23.json)). The card's statistic mostly measures the share found at Mohenjo-daro, which holds two-thirds of the seals. If each rarer animal had a home site holding 30% of its seals, it would be detected in 52% of simulations when homes follow site size and in under 1% when every site is equally likely to be home, because a small home site lowers HHI. The rare part can therefore fail when the claim is true and pass because rarer animals as a group favour Mohenjo-daro.

**Predeclared companions that test the claim itself.** (a) Chi-square of the rarer animals against site totals (power 80% and 100% in the same two worlds). (b) Both statistics with animals permuted among non-unicorn seals only, which asks whether each rarer animal has its own sites once the group's common distribution is removed (HHI power 88% and 100%, [power-Q23-conditional.json](power-Q23-conditional.json)). We read (b) as the direct test of "each based in fewer places". (c) The five sites without Mohenjo-daro.

**Sensitivities.** Seals sharing text, site and animal counted once; short-horned bulls and gaur merged; each animal left out in turn.

## Q-0024, C-0003 P2

**Population.** Seals of every shape from named South Asian sites with a complete text of at least two signs and a known animal: 1,164 seals. Exact texts and texts with graphic variants merged by the Mayig crosswalk are scored separately.

**Stop.** Identical texts with different non-unicorn animals form seven pairs from two texts, six of them from one text. Identical texts with the same non-unicorn animal form one pair. The card stops the test when no supported same-animal comparison exists. Taking unicorn pairs as the comparison instead gives 38% power when half of the texts are forced to distinct sites ([power-Q24.json](power-Q24.json)). No verdict will be drawn.

**Descriptive output.** Every eligible pair with its sites, the cross-site shares, and a permutation p with sites shuffled among seals.

## Exploration afterwards

After the four runs we will look at animals by site, period, city quarter, seal size, object type and field object without predeclared tests. Those results are exploratory, with Benjamini–Hochberg correction over each scan.
