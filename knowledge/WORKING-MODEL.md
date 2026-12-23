# Working model of the Indus civilisation and script

Version 3, 22 November 2026. This is our current best account of the Indus inscriptions and of the cities, institutions and post-urban continuity that produced and outlived them, stated at full strength in two integrated parts. Each part carries a credence, our probability that it holds as stated, and links to the measurements or source audits it rests on. We revise the model whenever a test or a new observation moves a credence, and the changelog at the end records each revision; the evidence record in `experiments/` and the registry is unaffected by this file. Claims under active test have their own cards in [conjectures](conjectures/README.md).

## Part 1: The script and inscribed objects

Signs are named by their numbers in the Wells sign list: 740 is the jar sign and 700 a U-shaped sign, also written W700. A face is one inscribed side of an object. A seal legend is the text cut on a seal; a sealing is clay impressed with a seal, so it carries that seal's text and animal. Object numbers such as M-895 are those of the Corpus of Indus Seals and Inscriptions (CISI). A shot is a single frozen test: we divide the corpus into a discovery half, explored freely, and a confirmation half, read once after the predictions are frozen.

The model does not yet include a language. Every attempt to choose one by fitting it to the texts has failed calibration, the test described in section 8. We will write a language section once the units of the script and the boundaries between them are fixed.

On 22 December 2026 we repeated twelve of the sequence measurements behind Part 1 with doubtful signs left out: the 359 signs on 957 seals that a blind photograph check had rejected or left open. Eight hold, three weaken but still pass their own tests, and none fails ([masked rerun](../experiments/2026-12-22-masked-sequence-rerun/REPORT.md)). The twelfth stays open: six pairs of long seal texts could be the same once those signs are left out, although no judge's reading makes them so (section 1). The figures below are the original ones. Tablets and the remaining seals have not been checked.

## 1. Three kinds of inscribed object, three jobs

The script was used for three different jobs, and most of its apparent oddness comes from mixing their texts in one corpus. Seals carry identity legends: who, or which office, authorises something. Harappa's moulded and incised tablets are standard tokens made in series: one face, the descriptor, names what the token is for, and another states its tier, a level or quantity class. Marks on pottery and small objects label contents or owners. Credence 0.6.

The evidence is the different behaviour of the three groups. Long seal texts are almost all unique: none of 445 seals with six or more signs shares its text ([seal-text identity](../experiments/2026-10-12-seal-text-identity/REPORT.md)). Tablet texts recur in large series, and within each kind of tablet a recurring text stays with one class of image ([structure-first step 2](../experiments/2026-10-12-structure-first/step2-image-text/REPORT.md)). The three commonest texts in the corpus are a group of two, three or four tall strokes followed by sign 700, on 93, 127 and 111 faces, all but five of them on Harappa tablets. The texts on all faces of a tablet are copied together as a unit, and opposite the same descriptor face the W700 face carries different numbers of tall strokes ([two approaches, administrative](../experiments/2026-10-11-two-approaches/administrative/REPORT.md)).

## 2. A seal legend is a name with a title

A seal legend has two parts. The opening part, made of many different signs, identifies the individual holder; it is a personal or family name. The closing part names a title or office from a small shared stock, often ending in the jar sign 740 or in the comb sign 400. Credence 0.45.

Texts begin with many different signs and end with few. The entropy, or variety, of first signs minus that of last signs is +0.260, against a range of ±0.018 when signs are shuffled within each text, and 35.2% of texts end in 740 ([step 6](../experiments/2026-10-12-structure-first/step6-language/REPORT.md)). Many signs that look like closing signs stand directly before a final 740 or 400, so the closing unit is often a two-sign formula ([anchor-expansion review](../experiments/2026-10-12-anchor-expansion/claude-review.md)). Catalogued line divisions fall between recurring units, where a scribe would break a name from a title ([step 3](../experiments/2026-10-12-structure-first/step3-segmentation/REPORT.md)). Larger seal faces carry longer legends, 1.16 more sign positions for each doubling of face area ([sign context and seals](../experiments/2026-10-06-sign-context-and-seals/REPORT.md)).

The first shot at a full reading built on this structure failed. [Shot B](../experiments/2026-10-12-conjecture-shots/shot-b-reading/REPORT.md) assigned the 118 commonest signs to classes such as household, name element and office, and predicted where seals carrying them were found and how large they were. On both halves the map did no better than rearrangements of its own labels among the signs: −0.44 standard deviations from their mean on the confirmation half, +0.88 on the discovery half. The test detects only large effects and leaves the two-part structure itself untested, but it gives no support to the proposed sign meanings, so the credence here drops from 0.5 to 0.45.

### 2a. A legend closing in sign 820 marks an upper grade

Seals whose legend closes with sign 820, a sign that usually opens legends, are cut larger: across both halves the ten such seals average nearly twice the face area of seals of the same type, length and site class (six named sites, the rest pooled), and on the photographs 820 sits at the closing end at normal size and spacing. Credence 0.15.

[Shot A](../experiments/2026-10-12-conjecture-shots/shot-a-rank/REPORT.md) froze a version of this claim with four closing signs, and it passed on the confirmation half (p = 0.021). The [adversarial review](../experiments/2026-10-12-conjecture-shots/review/REVIEW.md) found the pass carried by three very large seals ending in 820, one of them silver, and we narrowed the claim to 820 only after seeing that outcome. Card [C-0001](conjectures/C-0001-rank-written-twice.md).

## 3. Short recurring legends are titles of offices that existed in many cities

The 65 seal texts that recur, on 174 seals, are mostly short, and 41 of them occur at more than one site. Copies of a recurring text at Mohenjo-daro are found together in that city no more often than chance predicts. These texts are titles or role formulae held by several people, not names shared by relatives. Credence 0.55.

Identical texts of four or more signs occur three to five times as often as a bigram model of the corpus predicts; such a model composes texts from the frequencies of adjacent sign pairs. These texts are therefore reused as wholes, not recomposed by chance. The evidence leans on seals nobody has checked against a photograph, which appear in 20 of the 27 pairs of seals that share such a text. The checked seals alone give 7 pairs, against 2.2 expected from the model of the whole corpus and 5.2 from a model fitted to those seals only ([masked rerun](../experiments/2026-12-22-masked-sequence-rerun/REPORT.md)). Some duplicates at smaller sites stay local: about 15% of shared texts by our estimate, and up to 25% is compatible with the data. Those may be family names or local offices ([seal-text identity](../experiments/2026-10-12-seal-text-identity/REPORT.md)).

## 4. Offices worked across cities

Seals were used to seal goods and documents that travelled between cities, and a sealing was often made far from where the matching seal was found. Most sealings that carry a seal text match seals from other cities: 13 of the 16 matching sealings, carrying 4 of the 6 texts involved. Ten Lothal sealings carry the four-sign text of the Mohenjo-daro seal fragment M-895. Either the same office had holders in both cities, or one holder's goods moved between them. Credence 0.6 for the first reading over the second.

The Lothal sealings show an elephant and M-895 is recorded with a unicorn. If both records are right, the legend names an office that was not tied to one emblem. In the [plate check](../experiments/2026-10-13-plate-checks/README.md) of 13 October, two AI readers of the CISI photographs found the same four signs in the same order on the sealings and on M-895. The sealings were impressed by a different seal, whose face is as wide (23.4 against 23.3 mm) but whose signs are spaced and cut differently. The readers agree on an elephant on the sealings and disagree on M-895, whose animal still needs a specialist. Conjecture [C-0004](conjectures/C-0004-m895-office-text.md).

## 5. The field animal is an affiliation, and the unicorn affiliation was everywhere

The animal in a seal's picture field marks the holder's affiliation: a clan, guild or institution. The unicorn affiliation was present in every city and accounts for most seals, 77% of square seals with a recorded animal in our corpus. The rarer animals mark smaller or more local affiliations. Credence 0.45.

Seals with identical texts share their animal mainly when it is the unicorn: of the 89 pairs of identical-text seals that share an animal, 88 are unicorn pairs, and of 42 pairs involving another animal, 1 shares it ([seal-text identity](../experiments/2026-10-12-seal-text-identity/REPORT.md)). Unicorn seals are no more uniform in size than others (coefficient of variation differs by 0.013, p = 0.65), and a seal's text does not predict whether its animal is a unicorn ([sign context and seals](../experiments/2026-10-06-sign-context-and-seals/REPORT.md)). So the affiliation is not written in the legend, and unicorn seals were not cut to one template. Conjecture [C-0003](conjectures/C-0003-unicorn-affiliation.md) holds the predictions.

## 6. Strokes count tiers on tokens and are frozen parts of names on seals

On tablets, tall strokes before sign 700 count a tier or quantity class: two, three or four of a standard unit. On seals, most stroke groups are fixed parts of names or titles and do not count goods; Parpola read some groups of strokes and a fish sign in this way, as names of asterisms (star groups). Credence 0.5.

The number of strokes is far more fixed by the sign that follows than a count in the Sumerian Ur III administrative records is fixed by its commodity. A sign that follows strokes takes 3.61 distinct stroke values on average, against 4.53–5.15 in matched Ur III samples, and sign 520 follows three tall strokes in 38 of 41 cases ([step 4](../experiments/2026-10-12-structure-first/step4-numerals/REPORT.md)). Names and titles produce that fixity. The tablet face with sign 700 is the exception: opposite one descriptor face it takes several stroke values, which is what a tier produces. Conjecture [C-0005](conjectures/C-0005-tablet-tiers.md) holds the predictions.

## 7. Signs are built from bases and added marks, and the bases carry meaning

Many signs combine a base shape with added marks such as inner strokes or an enclosure. Signs that share a base behave alike in context, so bases are meaningful units and the added marks modify them. Credence 0.55.

Grouping signs into families by their base improves the prediction of rare signs in texts held out from fitting, beyond random groupings of the same sizes, although the Wells numbering, which already places similar shapes together, captures most of that gain ([step 1](../experiments/2026-10-12-structure-first/step1-signs/REPORT.md)). On 957 seals checked against photographs the gain is about a fifth smaller once doubtful signs are left out, and it still beats random groupings ([masked rerun](../experiments/2026-12-22-masked-sequence-rerun/REPORT.md)). Grouping signs by their added marks did not improve prediction, so the marks do not act as one consistent system.

## 8. What the model says about decipherment claims

A key (sound values for signs) or a meaning map that fits the corpus says little by itself. Random consonant strings pass a dictionary-based readability test 92% to 100% of the time, and keys fitted to one half of the corpus fit the other half equally well under unrelated languages ([published-claim tests](../experiments/2026-10-12-published-claim-tests/README.md)). A correct key stands far above rearrangements of its own values: on synthetic corpora shaped like the Indus texts, by 27 to 72 standard deviations. Any reading this model eventually supports must pass that [calibration](directions/key-calibration-2026-10-12.md) or predict something outside the texts.

## 9. Fish labels and four-unit tablets

Fish combinations form an ordered designation field within seal legends. Credence 0.45. The frozen order predicts 43 independent text groups, with eight opposing it and two ties. The numeral result depends heavily on two-stroke constructions and does not decide between fixed expressions and standardized quantities. The narrow asterism-coverage model failed its registered rules, leaving credence 0.05. [Fish study](../experiments/2026-10-20-fish-context/REPORT.md), [C-0007](conjectures/C-0007-fish-compound-designations.md), [C-0008](conjectures/C-0008-fish-numerals-asterism-coverage.md).

H-912 B belongs to a standard four-unit series indexed to the Fish category. Credence 0.40. Four catalogue entries preserve three four–V–fish constructions and one four–fish–V construction, with fish-bearing texts on their other faces. The fixed-four category model is a post-outcome conjecture; the confirmation examples supply only one independent text component and cannot distinguish contents, account or recipient roles. The literal four-vessel-units-of-fish reading remains at 0.35. The excavation source describes a broad collection spanning two squares and three months, with no direct container or fish-lot association. [H-912 report](../experiments/2026-10-20-h912-tablet-series/REPORT.md), [C-0012](conjectures/C-0012-fish-category-four-unit-records.md), [C-0009](conjectures/C-0009-h912-vessels-of-fish.md).

A securely new example of the exact short-stroke, plain-V and plain-fish construction with another numeral defeats the fixed-four prediction. A registered tablet–container or tablet–allotment relation must decide its function. Four physical vessels containing fish require a counted membership and contents test; four measures require an independently calibrated unit. The long-stroke forty-litre literature supplies no short-stroke capacity calibration here.

The parallel source audit distinguishes forty pre-firing vessel stamps from six clay tags and one jar stopper. Two stamps have individual locus, lot and item links; contents and attachment evidence remain missing. The parallel graphic-variation model loses 0.01584 bits per target when city is added across 306 independent text groups, with a 95% interval from −0.04107 to +0.00610. This result leaves a common written convention compatible with several spoken-language and institutional mechanisms. [Manufacture and deposition](../experiments/2026-10-20-archaeological-setting/REPORT.md), [graphic variation](../experiments/2026-10-20-script-variation/REPORT.md).

## Part 2: Cities, institutions and post-urban continuity

Part 2 integrates our current account of Harappan urban coordination, town layout, and what survived urban decline after 1900 BCE. Unlike Part 1, these claims rest on published architectural plans, radiocarbon determinations, archaeobotanical assemblages, comparative Bronze Age tables and textual audits, and are tested through prospective or withheld-sample designs rather than the inscription corpus split.

## 10. Shared urban rules preserved streets and services across rebuilding

Indus building groups altered their houses under common rules that preserved shared streets, drains, entrances and enclosure lines across rebuilding. Credence 0.55. Across 287 source-qualified assertions for twelve core towns, Banawali's replanning, Kanmer's aligned infill, Farmana's local encroachments and the wall and hydraulic sequences at Dholavira and Lothal show durable shared frameworks alongside local changes ([urban form study](../experiments/2026-10-24-urban-form-and-inscription-ecology/REPORT.md), [C-0017](conjectures/C-0017-shared-routes-across-rebuilding.md)).

Placed beside 21 contemporary societies of 2600–1900 BCE, the Mature Harappan civilisation spread one material culture across 650,000–1,000,000 km² and is the only coded literate society with planned streets, drainage and standard weights that lacks an identified palace or royal tomb ([contemporary civilisations](../experiments/2026-10-20-contemporary-civilisations/README.md)). Two companion institutional claims link urban coordination directly to Part 1's inscribed objects: sealings recorded responsibility at handovers between urban groups in controlled passages and storage settings (Credence 0.35; [C-0018](conjectures/C-0018-sealings-at-urban-handovers.md)), and, as a long shot, Harappa's repeated tablet series recorded obligations or entitlements for work on shared infrastructure (Credence 0.10; [C-0019](conjectures/C-0019-tablets-for-shared-work.md)).

## 11. Plains cities followed true north while regional towns followed local landforms

Builders of the Indus-plain cities laid out major axes within two degrees of true north, whereas walled regional towns in Kutch, Saurashtra and the Ghaggar plain followed local landforms (river channels, ridges or shorelines) turned anticlockwise by 5 to 30 degrees. Credence 0.30. On imagery checked blind by two measurers, Harappa's Mound F (+0.01 ± 0.51°), Mohenjo-daro's house blocks (+0.5 ± 0.4°) and the Lothal dock (−1.9 ± 0.3°) lie close to cardinal, while published plans of Surkotada, Kalibangan, Chanhu-daro, Farmana, Kanmer and Rojdi turn anticlockwise by 8 to 29 degrees ([town axes](../experiments/2026-10-21-town-axes/REPORT.md), [C-0016](conjectures/C-0016-plains-cities-on-true-north.md)).

The 34-town register (1,380 line and system records, 118 dated-part assertions and 620 radiocarbon assertions) shows that individual cities preserve distinct architectural systems and rebuilding episodes, such as Mohenjo-daro's near-cardinal house blocks alongside streets turned roughly 6 to 7.5 degrees clockwise ([town register](../experiments/2026-10-24-q1032-town-axis-register/REPORT.md)). The competing hypothesis that builders aligned town axes on setting stars failed its Pleiades prediction and sits at credence 0.04 ([C-0015](conjectures/C-0015-towns-laid-out-on-star-settings.md)).

## 12. Local farming and craft networks carried practical knowledge past urban decline

Farming households and local specialist networks carried practical knowledge across the decline of Indus urban institutions after 1900 BCE, while practices dependent on long-distance procurement or city-wide coordination faded or reorganized. Credence 0.65. Our [crop continuity audit](../experiments/2026-10-25-crop-continuity/REPORT.md) verifies post-1900 BCE crop dates at Jognakhera (green gram 1880–1691 cal BCE; rice 1517–1428 cal BCE) and recalculates nine phase summaries across five sites from Petrie and Bates (2017), showing crop persistence alongside shifting seasonal balances (winter crops rising from 6.87% to 17.29% at Bahola). Card [C-0020](conjectures/C-0020-practical-knowledge-through-local-networks.md).

This selective survival matches both our [societal persistence models](../experiments/2026-10-11-societal-persistence/REPORT.md), where renewal capacity and shared prerequisites separate locally maintainable operations from fragile ones, and the [Indus living atlas](../experiments/2026-10-26-indus-living-atlas/README.md), whose 18-case town review documents regional persistence through urban reorganization without establishing an uninterrupted Indus-to-present occupation sequence at any single town.

## 13. Regional farming knowledge crossed language boundaries into early Indo-Aryan communities

Early Indo-Aryan-speaking communities acquired regional crop knowledge and agricultural vocabulary through contact with older South Asian farming communities, contributing to the agricultural repertoire reflected in Vedic texts. Credence 0.50. The mechanism is selective inheritance combined with intellectual recombination developed in our [early Indian continuity study](../experiments/2026-10-11-early-indian-continuity/REPORT.md) and [continuity theories](../experiments/2026-10-25-continuity-theories/REPORT.md), leaving the donor language open and distinct from the language of the Indus script. Card [C-0021](conjectures/C-0021-farming-knowledge-across-language-contact.md).

### 13a. A Vedic farming rite retains a regional operation from the Indus period

As a long-shot extension of section 13, a diagnostic agricultural operation preserved in a Vedic farming rite descends through regional farming communities from an Indus-period practice, placed inside a changed ritual and explanatory frame. Credence 0.20. The 11 October audit found zero verified diagnostic joins across archaeological and textual domains; testing requires freezing an unusual linked operation bundle and tracking dated intermediate contexts against Indo-Iranian controls. Card [C-0022](conjectures/C-0022-vedic-rite-retains-regional-operation.md).

## What would change the model most

- Complete, well-described data, now our first priority: object identities joined across catalogues, every face photographed, dimensions, findspots and dates ([DATA.md](DATA.md)). Every section in Part 1 is limited because only 28.8% of objects have all three dimensions and 55.8% have a period label.
- A specialist reading of the animal on M-895 and of the trunk-and-tusk element on the Lothal sealings (section 4).
- Photographs of the seals ending in 820 that we do not hold (M-1701, M-1761 and the Dholavira seal), and seals ending in 820 in material none of these analyses has seen, tested with a rule based on ranks or on leaving out one seal at a time (section 2a).
- One excavated deposit with both seals and sealings, or primary-use sealing and tablet contexts in independently coded urban passages and work areas (sections 2, 4 and 10).
- The expanded concordance planned by the Iravatham Mahadevan chair at the Roja Muthiah Research Library, which would supply texts none of these analyses has seen.
- True-north surveys of named, phase-linked walls at Mohenjo-daro, Surkotada, Kalibangan, Kanmer, Chanhu-daro, Farmana and Lothal, tied to construction-phase radiocarbon samples (sections 10 and 11).
- Sample-level, directly dated archaeobotanical sequences across local post-urban transitions (starting with the Jognakhera supplement and layer-to-phase mapping), paired with blind etymological coding of agricultural vocabulary against Indo-Iranian controls (sections 12 and 13).

## Changelog

- 12 October 2026, version 0: written from the October 6–12 results before the two conjecture shots reported.
- 13 October 2026, version 1: Shot B's reading failed its frozen test (section 2 lowered to 0.45); Shot A's closing-sign result added as section 2a at 0.15 after review; the plate check moved section 4 to 0.6; data completeness added at the head of the list of what would change the model. The reversed-locality pattern seen after Shot B's outcome is left out: it reverses on the other half.
- 20 October 2026, version 2: added the ordered fish field, failed narrow asterism test, standard four-unit Fish conjecture and source-qualified archaeological and regional comparisons. Frozen evaluations retain historical-exposure and author-verification status.
- 27 October 2026: added the list of conjectures outside the integrated model.
- 22 November 2026, version 3: expanded the working model into two integrated parts (Part 1: The script and inscribed objects; Part 2: Cities, institutions and post-urban continuity), bringing open urbanism, town-layout and continuity claims (C-0016 to C-0022) into sections 10–13 while keeping dead, weakened and rival conjectures listed below.
- 23 December 2026: added the rerun with doubtful signs left out, at the start of Part 1 and in sections 3 and 7. No credence changed.

## Conjectures outside the integrated model

These cards hold dead, weakened or rival claims outside the affirmative account above. Each line gives the card's current status and credence; the card preserves its tests and revision history.

- [C-0002](conjectures/C-0002-working-reading.md) Indus legends use seven classes arranged as household, name and office. Status dead; credence 0.02.
- [C-0006](conjectures/C-0006-closing-stock-fixed-from-lowest-levels.md) Mohenjo-daro seal legends kept their closing stock while their opening signs, variants and length drifted through the excavated sequence. Status dead; credence 0.02.
- [C-0010](conjectures/C-0010-seal-legend-fixed-pattern.md) Harappa seal legends kept their closing stock, opening signs, variants, length and inventory through Periods 3B and 3C. Status dead; credence 0.02.
- [C-0011](conjectures/C-0011-proto-dravidian-min-fish-and-star.md) Proto-Dravidian mīn meant both fish and star. Status strengthened; credence 0.20.
- [C-0013](conjectures/C-0013-fish-runs-are-birth-star-names.md) Fish runs in a seal legend's name field give the holder's birth-star name from a closed class of about 30 to 40 forms. Status open; credence 0.03.
- [C-0014](conjectures/C-0014-parpola-interlocks-measure-the-lexicon.md) Parpola's interlocks arise from Tamil compound vocabulary and the choice of sign sequences examined. Status open; credence 0.55.
- [C-0015](conjectures/C-0015-towns-laid-out-on-star-settings.md) Harappan builders laid out town axes on a setting star, so deviation records layout date. Status weakened; credence 0.04.
