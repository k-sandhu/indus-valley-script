# What travels with the seven strokes?

On two seals from Mohenjo-daro, M-728 and M-1138, the inscriptions differ in just one sign. In the impressions we read from right to left. An oval with crossing lines comes first, then two short strokes and a group of four over three. Next comes a shape like a doorway. The inside is open on M-728 and contains an angle on M-1138. Both texts end in the same barred U. The [photographs and catalogue references](SOURCES.md) let us see the distinction behind the codes 575 and 585.

Across 936 groups of square seals, a plain short-stroke group immediately precedes one of those two shapes 17 times. **All 17 groups have seven strokes.** This observation emerged after our original reading failed. We propose that the seven belongs to a recurring designation. The consequence concerns M-1383, a sealing on a firing container. Its tall stroke beside seven short ones has been used to estimate the number of bangles fired inside. The same seven recurs without that tall stroke. Counting the contents from the marks alone requires an additional assumption about what the potters recorded.

The [first test](result.json) retired our proposed general reading of the two short strokes. The [second analysis](seven-exploratory.json) concerns the seven. Only the first had predictions frozen before the test sample opened.

## The test we set before opening the second half

We started from the catalogue's sign order, with no language, phonetic values or inherited list of meanings as inputs. The project summaries and earlier literature had already exposed common combinations. The independence lies in fitting the rule anew on a grouped split. The population has been studied before. We left the [reserved material](../2026-11-23-fresh-cohort-certification/REPORT.md) closed.

We asked whether a writer could put an otherwise complete expression inside a longer one by adding a mark. Our [search](discovery-summary.json) on 479 square seal groups singled out 002, two short strokes. The three signs 861, 817 and 820 account for 106 of 185 eligible predecessors. In our working reading of X 002 Y, X qualifies Y and Y can stand alone. Comparable connective readings precede this study, including [Mukhopadhyay (2019), figures 8–16](https://www.nature.com/articles/s41599-019-0274-1). Our test asks what survives after removing common openings and preserving ordinary adjacent sign pairs.

The [loader](inspected.json) grouped aliases and copies before splitting the 4,695 provisional object families. We kept one text per component within the square seals, at least three signs long, complete and single-line in the catalogue's right-to-left order. The [access log](round.access.jsonl) records two discovery calls and one confirmation call after the [freeze](frozen.json). The recorded reuse of prior closing-structure work limits this to internal replication.

The [protocol](PROTOCOL.md) specifies how we matched texts by length and sign position. We fixed both dictionaries on discovery. For the first three tests the reference column gives the expected number of hits after conditioning on the matched groups. The final row gives a log likelihood difference in bits. All four rules required a one-sided probability at most 0.05 and checks against one repeated feature carrying the result.

| Frozen prediction on 457 further square seal groups | Observed | Reference | p | Decision |
|---|---:|---:|---:|---|
| P1. Outside the three common openings, the sign before 002 ends at least two discovery legends | 9 of 50 | 7.94 | 0.3892 | Failed |
| P2. The next two signs start a discovery legend without 002 | 26 of 149 | 20.82 | 0.0609 | Failed |
| P3. The same prediction still works when we preserve every adjacent pair at its original position | 12 of 60 | 14.87 | 0.9548 | Failed |
| P4. The next short group k fits its following sign better as k than as k plus two | +7.58 bits on 22 cases | +1.97 bits | 0.1712 | Failed |

The [full results](result.json) include every table. In P1 we required at least two preceding and two following signs. Removing credit for the strongest predecessor reversed the excess. The other P1 checks gave 6 hits against 3.99 expected within frequency bands, 8 against 5.15 for signs ending at least a fifth of their occurrences, and only 1 against 2.38 for predecessors never paired with 002 in discovery. On the P1 sample P2 scored 6 against 5.48. In P3 only 23 cases had a comparison where the result could change. Its large upper-tail probability supplies no evidence for a new start beyond local pairings. P4 shuffled the next sign 49,999 times within length categories. The direction favours keeping the strokes apart, with little power to decide the issue.

Two held-out remainders out of 113 long enough for comparison exactly matched a shorter discovery legend. Jk-2 repeats the whole of M-238 after the opening pair, and M-1704 similarly repeats M-986. No eligible left portion matched among 24. The two matches show why individual examples tempt us. Neither primary prediction passed. Under the [joint rule](PREDICTIONS.json), [C-0024](../../knowledge/conjectures/C-0024-two-stroke-link.md) falls from 0.25 to 0.05 and is retired. Removing the disputed [H-512](SOURCES.md) from training changes none of the four decisions.

## The pattern we found afterwards

The [follow-up](FOLLOW-UP.md) used the extracts already produced by the loader. We saw the examples before choosing both signs. The [inventory](seven-exploratory.json) shows why the direction of the claim matters.

| Next sign | All occurrences | At the start | Immediately after seven short strokes | After any other plain short count | Other predecessors |
|---|---:|---:|---:|---:|---:|
| 575 | 22 | 11 | 5 | 0 | 6 |
| 585 | 18 | 0 | 12 | 0 | 6 |

Seven can precede other signs too. Ten of the 27 nonfinal occurrences of code 017 have another follower. The close association concerns the choice of stroke count **when a short group occurs immediately before 575 or 585**. The main inventory covers plain short codes 001–007 and 012–020. The local photographs support the main comparison. Our [source record](SOURCES.md) distinguishes the export counts from the examples we could check visually.

To allow other pairs of signs the same chance, we selected the last eligible short group followed by a non-stroke sign in each of 444 square seal components. We shuffled the counts among groups in the same position and length. We asked how often any two followers each appeared at least five times, always with the same count as one another. In [19,999 rearrangements](seven-exploratory.json) 4,354 did, giving 0.218 with the observed draw included. Choosing the first eligible group gave 0.705, keeping the final sign fixed gave 0.536, including variant short groups gave 0.218 and allowing tall groups as separate categories gave 0.075. Restricting short counts to three or more gave 0.0016. The broad comparison is sensitive to the common small groups.

We then changed the measure to account for rarity. Two occurs 259 times in the main comparison and seven occurs 28 times. For a specified pair of followers and a specified count we computed the probability that **every** eligible example carries that count. In a matched cell with n rows, s sevens and m target rows, this is the number of ways to choose m from s divided by the number of ways to choose m from n. Multiplying across cells gives 1 in 1,101,380,093,100 for the recorded 17. Allowing 10 counts and all 7,381 pairs of 122 followers gives an upper bound of 6.71 × 10⁻⁸ for a match this improbable under that particular shuffle.

This [frequency calculation](frequency-sensitivity.json) followed the first result. Its correction covers the specified search over counts and followers. It leaves the choice of statistic and all prior exploration outside the calculation. Keeping the last sign fixed raises the bound to 0.00048. Omitting two unavailable images and one unclear one gives 0.0000026. These numbers measure how strongly the signs travel together under one model of position. A recurring title and a fixed production lot would both produce this result.

## Can we read a number?

[Andreas Fuls, figures 15–17](https://www.researchgate.net/publication/373522958_Ancient_Writing_and_Modern_Technologies_-_Structural_Analysis_of_Numerical_Indus_Inscriptions), discusses the association of 017 with 585, Wells's proposal for sign 900 and the firing container. One proposed equation uses the seals H-472 and M-1138. Their openings and endings agree. In the intervening position H-472 has four strokes and 900, where M-1138 has two strokes and seven. If both entries report the same total and the marks add, then 4 + value(900) = 2 + 7. This gives **five** for 900. The equality of the totals is precisely what the seals do not tell us.

Our [substitution audit](substitution.json) found this one complete match when replacing a short group and 900 with a short group alone or two followed by another short group. Of 558 distinct frames made by removing one short group, seven admitted multiple texts. Six of those seven had different counts. Equal surroundings therefore allow a change in count. We retain five as a conditional solution only. This is a check of a published argument.

The [physical audit](../2026-11-23-physical-anchors-lothal/REPORT.md) places M-1383 on a stoneware-bangle firing container. One tall stroke worth ten plus seven would give 17 bangles. A base of twelve gives 19. The reported refit range lacks independent verification in the held sources. Our competing reading groups the seven with 575 and the final barred U. It leaves the tall stroke unresolved.

**Our strongest working reading** is that the seven and the following shape form a fixed designation that can recur on different loads. [C-0025](../../knowledge/conjectures/C-0025-seven-stroke-designation.md) starts at 0.30. Look for sealed containers whose contents can be counted independently. If adding a tall stroke repeatedly adds ten objects while the rest of the inscription stays fixed, we will abandon the designation reading for that series.
