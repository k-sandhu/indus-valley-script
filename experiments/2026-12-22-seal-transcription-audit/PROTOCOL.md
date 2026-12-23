# How often does our seal transcription differ from the photographs?

SEAL-TRANSCRIPTION-AUDIT-2026-12-22. Status class: source-review. Target: graphic (which signs are on the object). Draft of 22 December 2026, frozen with [PROTOCOL.sha256](PROTOCOL.sha256) after a pilot on spare seals and before any sampled seal is viewed.

## Why we are doing this

Almost every sequence result in the project uses one digital transcription, the Lipi export. We have never measured how often its signs differ from the published photographs on a random sample. The [1 October plate audit](../../research/corpus/plate_audit/README.md) compared 25 preselected Mohenjo-daro unicorn seals with a second transcription and states that it gives no accuracy estimate. The [line-division audit](../2026-10-20-seal-legend-units/plate-audit/audit-summary.json) checked where lines break, and the [13 October plate checks](../2026-10-13-plate-checks/README.md) looked at chosen seals.

## Population and sample

The frame is every object that meets four conditions: seal type `SEAL:S` or `SEAL:R`; one recorded face; a text in the clean, single-line, right-to-left set the sequence models use; and an impression or photograph of the inscribed side in the [13 October image index](../2026-10-13-image-index-and-units/README.md). That gives 957 seals of the 1,342 that meet the first three conditions. [prepare.py](prepare.py) shuffles the frame with the seed `2026-12-22-seal-transcription-audit`. The first 200 seals are the sample and the next 12 are the pilot.

The result describes seals with held photographs, mostly from volumes 1 and 2 of the *Corpus of Indus Seals and Inscriptions*. It does not cover tablets, pottery, damaged texts or seals known only from later volumes. All sampled texts have been used in earlier studies. No reserved or certified-unseen object is in the frame, and no conjecture is scored here.

## Blind reading

Each packet shows the impression and the flipped seal photograph under a neutral label, with the printed caption cut off. Readers get the packets, a chart of all 713 sign drawings that occur in the export, and the [reader brief](READER-BRIEF.md). They do not get the transcription, its sign count or the catalogue number. A first reader reads all 200 seals, in eight batches of 25 handled by separate instances. A second reader reads 50 of them, drawn at random with the same seed, in two batches. Every instance is Claude Opus 5.6 and sees only its own batch. Each session transcript is checked with [check_access.py](check_access.py) for files outside the packets, chart and brief.

The pilot set this arrangement. On the 12 spare seals (57 recorded signs) an Opus 5.6 reader put the recorded number first for 52 signs and matched the sign count on all 12 seals. A Sonnet reader did so for 39 signs and 10 seals. A blind match on one number out of 713 is strong support for the recorded sign, so a second full reading would mostly repeat the first. The 50 double-read seals measure what one reader misses. All instances share one model, so they can share a habit, such as reading a rare variant as its common form. Errors of that kind in the transcription would go unnoticed here, and the measured rate leaves them out.

## Scoring

[score.py](score.py) aligns each reading with the recorded text. A recorded sign is **agreed** when the first reader puts its number first. Every other place is a **query**. Where the number of signs differs, the whole stretch around the difference is one query, comparing the recorded run of signs with the reader's run.

On the 50 double-read seals, places where the first reader agreed and the second did not form a separate group of queries. They estimate how often a contradiction hides behind a first-reader match and stay out of the main figures.

## Adjudication

Each query goes to two adjudicators who have not read the seal. They see the packet, the position described in words, the drawings of its agreed neighbours, and drawings of the competing signs in shuffled order: the recorded sign, the readers' choices and similar signs from the chart. They pick the best drawing, or none, or say the photograph cannot decide. They are not told which drawing is the recorded one.

Agreed positions, drawn at random and matched in number to one third of the queries and at least 30, are mixed in as controls with the same kind of alternatives. The adjudication script is hashed before the first reading is scored. The share of controls on which an adjudicator picks the agreed sign measures how reliable the picks are.

Each query ends in one class:

- **Supported**: both adjudicators pick the recorded sign.
- **Contradicted**: both pick the same other drawing, or both pick drawings other than the recorded one.
- **Open**: anything else, including a photograph that cannot decide.

Contradicted signs are split into **variant** (the recorded and chosen signs share a graphic base in the [October sign coding](../2026-10-12-structure-first/step1-signs/sign_components_v1.tsv)), **different sign**, and **division** (one sign against two, or a sign missing or added). A contradicted run counts every recorded sign in it that the chosen run lacks. A sign only the reader sees adds to the count of affected seals and not to the count of recorded signs.

## What we report

1. The share of recorded signs contradicted, and the share of seals with at least one contradicted sign, each with a 95% interval from 10,000 resamples of seals. An upper figure adds the open signs.
2. The same shares by type of difference, by seal type and for Mohenjo-daro, Harappa and other sites.
3. Reader agreement on the 50 double-read seals, the hidden contradictions found there, and adjudicator accuracy on the controls.
4. A list of contradicted and open seals for a specialist.

If either adjudicator picks the agreed sign on fewer than 85% of the controls, we report the queries without a contradiction rate, because the picks would be too noisy to support one. The main figures are never adjusted using the control results.

These are disagreements between AI readings and a transcription. A specialist, or the object itself, decides which is right.

## Decision the result feeds

- Under 2% of signs contradicted: sequence results can keep using the export with the rate stated.
- 2% to 5%: rerun the main sequence results with contradicted signs masked to see what moves.
- Over 5%: stop new sequence modelling on this export until the frame has been checked in full.
