# Adversarial review of the comb and jar claims

22 December 2026. Reviewer: Claude Opus 5.6 in Claude Code, a separate agent from the one that did the analysis. This is a same-model review of data already explored, so it is not independent confirmation. The code here reads the raw files directly (`load.py`, `corp.py`) and has its own statistics (`sel.py`). Each main script writes a `.txt` and a `.json` with the same stem. Run them from this folder with `PYTHONHASHSEED=0`, which fixes the sampling; other seeds move the simulated scores by a few hundredths.

Two measures recur. "Selection" is the claims' own score: 0 means the neighbouring sign tells us nothing, 1 means it decides the outcome. "Between-host share" is the part of the variation in whether an element is present that lies between different preceding signs. It does not depend on how often those signs repeat.

| Claim | Verdict | Deciding number |
|---|---|---|
| C1 comb on tablets | Survives, with four corrections | Harappa, each find batch counted once: 42.7% of tablets against 2.9% of seals, difference 32 to 47 points |
| C2 transaction word, not title | Weakened | Of 11 additions enriched more than sixfold, 2 are case endings, 2 are forms of "is", 1 is an office noun and 6 are measures, quality words or "second" |
| C3 no free title, bound jar, like -sya | Fails as an inference | A free Sumerian title in realistic mixtures scores 0.33 to 0.50 on the closing pair; the jar scores 0.43 to 0.55 |
| C4 title-like part in front | Numbers survive, inference weakened | Opener and ending: -0.02, p = 0.74. A Markov chain gives 0.00 |
| C5 comb with count face | Weakened | Jar names at Harappa: 57% against 51%, p = 0.43 |
| C6 jar and comb differ in kind | The contrast survives, the interpretation fails | Same texts: 0.57 against 0.11. A plain case ending can score 0.74 |

## C1

The counts reproduce. The contrast holds within Harappa, within phases, at Mohenjo-daro alone (5 of 29 against 5 of 394), for faces recorded right to left, with sign variants merged, and with the completeness filter dropped (96 of 281 against 10 of 699). In the 15 excavation squares that yielded both media, the comb rate is higher on tablets in 7 and higher on seals in none. That weighs against a local or period habit. Sources: `c1.txt`, `c1b.txt`.

Corrections:

1. The man sign does not fill the same slot. Six texts read 740 090 400 and none reads 740 400 090, so the comb stands outside the man sign.
2. The comb is not confined to tablets. On ivory rods it follows the jar in 5 of 7 distinct texts. The "5 of 12" in C-0028 is the whole "other" class, not rods.
3. "Hardly ever on seals" is true only after the jar. The comb closes 49 of 1,364 seal texts and is the fifth commonest closing sign there. Forty of the 49 follow a sign other than the jar. After other signs the contrast is 22.4% against 5.0%.
4. The 15 to 0 stem count is not separate evidence. The media rates alone predict about 20.6 to 1.8, so a test against an even split uses the wrong null. A permutation within stems does support an effect (17 informative stems, p = 0.00005). Within Harappa the count is 3 to 0.

The match of 39.6% and 38.6% also hides length differences: for three-sign and four-sign stems the jar share is 47% on tablets against 33% and 29% on seals.

## C2

The enrichment figures reproduce, but the summary leaves out the top of the list: gur (701), geš (53), ban₂ (37), babbar (20) and sag₁₀ (11.5). Maškim, listed as a transaction word, is an office noun. Without it, the 21 other office nouns checked run from 0.14 to 3.0. At Indus sample size the 10 to 90% range for engar "farmer" is 0.9 to 8.4, which includes the comb's 7.6. Restricting to 955 names attested on seals changes little: engar 3.6, sukkal 2.6, all others at or below 1.2. Source: `c2.txt`.

The comparison also assumes that Indus seals state titles as Ur III seals do. If they do not, an ordinary title added on tablets would show the comb's pattern.

## C3

A title after a Sumerian name does score about zero, but only when the sample is cut exactly at the boundary between name and title. We cannot make that cut in Indus. When a free title written as one sign is mixed with untitled names, the closing pair scores 0.50. When it is mixed with names carrying other titles, the closing pair scores 0.33 and the final sign 0.44. The jar gives 0.43 to 0.55 and 0.55 to 0.62. Egyptian titles, read from the title edge, score 0.70. A planted title of three signs scores 0.65. A first-order Markov chain fitted to Indus gives 0.32 for the closing pair (90% range 0.27 to 0.39) and 0.55 for the final sign. Sources: `c3.txt`, `c3c.txt`, `c3d.txt`.

The resemblance to -sya does not separate a genitive from a free title. The jar closes 42% of texts with 43.5 hosts per 80 uses and a top host of 10%. Whole Brahmi legends give 47%, 31 and 11%. The free title dub-sar gives 35%, 51 and 5%. Source: `c3b.txt`.

## C4

The test has 93% power when three endings in ten depend on the opener, and 57% when two in ten do. Weak effects remain possible. A zero is also what a Markov chain gives, and the first sign of a Sumerian name predicts the following title at only 0.05 (p = 0.18). The test therefore cannot tell a title from the first part of a name. The opener does predict the next sign after 002 or 060 (0.16, p = 0.002). Source: `c4.txt`.

## C5

Counting each distinct text once gives 56% against 38% (p = 0.0004). The gap comes mostly from texts without the jar (57% against 35%). Among jar names it is 55% against 42% (p = 0.07), and at Harappa 57% against 51% (p = 0.43). With technique, length, site and phase held fixed the odds ratio is 1.33 (p = 0.20). Within 55 find batches the gap remains (50% against 36%, p = 0.03). Source: `c5.txt`.

## C6

**Matching.** The gap is not caused by sample size, base rate or host counts. With all three matched, selection is 0.73 for the jar on seals, 0.48 on tablets, 0.17 for -sya and 0.07 for ta. Source: `c6a.txt`.

**Power.** The comb is not low for lack of power. A dependence of jar strength would be detected every time at both sample sizes. At n = 459 a between-host share of 0.15 is detected 92% of the time, and at n = 193 a share of 0.3 is detected 93% of the time. The comb is not exactly zero on all tablet texts: 0.11, p = 0.003.

**Writing unit.** Using the last two signs as host widens the gap: 0.96 for the jar on seals against 0.17 for -sya. This only approximates whole words.

**Same tablets.** On the same 459 texts the between-host share is 0.57 for the jar and 0.11 for the comb (difference 0.24 to 0.66). On the 133 texts that carry the comb, the jar scores 0.90. Source: `c6b.txt`.

**The rival survives.** We took the Sumerian ending ta on names and compared it with account lines that also open with a name but close in a noun or title. A case ending chosen by the sentence then looks like the jar at every position. Source: `c6c.txt`.

| Between-host share | Last sign | Last two | Second back | Third back | First sign |
|---|---|---|---|---|---|
| Jar on seals | 0.69 | 0.96 | 0.30 | 0.10 | 0.02 |
| ta, other lines open with a name and close in a noun or title | 0.74 | 0.92 | 0.44 | 0.23 | 0.06 |
| ta, other lines contain no name | 0.40 | 0.73 | 0.32 | 0.38 | 0.58 |
| ta, other texts half such lines and half bare names | 0.27 | 0.31 | 0.11 | 0.07 | 0.03 |
| Free title "scribe" against other titles | 0.88 | 0.98 | 0.55 | 0.28 | 0.02 |

The jar can therefore be a case ending or a free title if most texts without it end in another kind of word. The version in which those texts are wholly different in kind fits poorly, because their first signs would differ and the Indus first signs do not. An ending whose form depends on the class of noun would also score high by construction.

The known cases do not separate the two kinds either. The Egyptian place sign (0.22 to 0.28) falls inside the range of -sya (0.22 to 0.36).

**Consequence for C-0029.** Its deciding prediction, that a jar name keeps the jar in at least 19 of 20 matches, would probably be passed by a real genitive. Only 4 of 123 Brahmi stems with -sya also occur without it. A better test asks whether one name takes the jar in one context and another closing sign in a different context.

## Wording this review supports

- **C1.** "After the jar, the comb closes 70 of 207 distinct tablet texts and 9 of 571 seal texts, and the gap holds within Harappa and within excavation squares. It also follows the jar on 5 of 7 ivory-rod texts. It stands outside the man sign, whose rate does not differ between seals and tablets."
- **C2.** "In Ur III accounts, signs added at a rate like the comb's are mostly measures, quality words, case endings and forms of 'is'. Among 22 office nouns only maškim reaches that rate. This mildly favours a non-title reading if Indus seals state titles as Ur III seals do."
- **C3.** "The last three signs of seal texts depend on one another more than a first-order chain predicts. We cannot yet tell whether the jar is a case ending, a class mark, part of a name or a title."
- **C4.** "We detect no influence of the opener on the ending. Strong dependence is excluded and weak dependence is not. The result does not show that the opener is a title."
- **C5.** "Tablets with a comb text more often carry a count face (56% against 38%), but among jar names at Harappa the difference is small and not significant."
- **C6.** "On the same tablet texts, the sign in front predicts the jar well (0.57) and the comb poorly (0.11). The jar therefore depends on the word before it, or on the kind of word that closes the text, and the comb depends on neither. This does not exclude a case ending."

## Limits

All tests use material open for exploration. The mixtures show what is possible, and they do not show that Indus legends are built that way. The Sumerian and Brahmi samples are single cases of their kinds.
