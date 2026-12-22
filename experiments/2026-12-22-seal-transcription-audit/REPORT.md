# How often does our seal transcription differ from the photographs?

SEAL-TRANSCRIPTION-AUDIT-2026-12-22. Status class: source review. 22 December 2026.

Contributor: Claude Opus 5.6 in the Claude Code desktop harness, as coordinator, readers and judges. Each reader and judge worked in a separate session without access to our transcription. No human specialist has reviewed these results.

## Answer

About one recorded sign in twenty looks wrong when it is read against the photographs. Two blind judges both preferred another drawing for 52 of 971 signs, or 5.4% (95% interval 3.9% to 7.0%). These signs lie on 44 of the 200 seals, or 22% (16.5% to 28%). Adding the places the judges left undecided gives 6.9% of signs.

More than half of these cases, 29 of the 52, are between look-alike signs that share a basic shape. If look-alike signs count as the same sign, the rate falls to 2.4% (1.3% to 3.6%).

The rate falls in the band where [the protocol](PROTOCOL.md) says to stop new sequence modelling on this export until every photographed seal has been checked. The estimate is just over the 5% line and its interval reaches well below it, so the sample does not settle which side the true rate is on. The whole interval lies above 2%, the level at which we would have kept using the export unchanged.

## What we compared

The Lipi export holds 1,342 clean seals with one inscribed face. Of these, 957 have a usable catalogue photograph in our collection, and we drew 200 at random. The first reader read all 200 from the photographs and a chart of 713 sign drawings. A second reader read a random 50 of them. We then compared the readings with the recorded text and sent every difference to the judges.

The judges saw 163 sheets. Of these, 117 were differences, 39 were places where reader and record agreed, mixed in as a check, and 7 were places where only the second reader differed. Each sheet showed the photographs and lettered drawings in shuffled order, with no mark for the recorded sign.

## Results

| Measure | Result |
|---|---|
| Recorded signs the first reader matched at once | 848 of 971 |
| Differences where both judges chose the recorded sign | 51 of 117 |
| Differences where both judges rejected it | 53 of 117 |
| Differences left open | 13 of 117 |
| Check sheets the judges answered as expected | 38 and 39 of 39 |
| Differences on which the two judges made the same choice | 102 of 117 |
| Signs on which the two readers gave the same number | 216 of 232 |

By type of difference, the rejected places comprise 29 look-alike signs, 12 different signs and 12 differences in how the marks are divided. The division cases contain 11 recorded signs, and four of them show a sign where the record has none.

| Group | Seals | Signs contradicted | 95% interval |
|---|---|---|---|
| Mohenjo-daro | 137 | 5.0% | 3.3% to 6.9% |
| Harappa | 38 | 4.8% | 1.7% to 8.7% |
| Other sites | 25 | 8.1% | 2.9% to 13.3% |
| Square seals | 159 | 5.4% | 3.7% to 7.2% |
| Rectangular seals | 41 | 5.2% | 2.0% to 9.1% |

The groups are too small to show a difference between them. On the seven sheets where only the second reader differed, both judges chose the recorded sign five times and split twice.

[results.json](results.json) holds the registered figures.

## Checks made after seeing the result

We looked at all 53 rejected places again, this time knowing which drawing was recorded. [sensitivity.json](sensitivity.json) holds the recalculations.

- On two seals, H-70 and M-154, the record has the same signs in a different order. On H-70 the animal faces left, and the record may follow the reading direction. Without these two seals the rate is 5.05% (3.6% to 6.6%).
- Eight rejected places had a low-confidence judge. Without them and the two order cases the rate is 4.3% (3.0% to 5.8%).
- Several places are on worn or broken seals, among them M-974, M-984 and H-295, where a specialist may side with the record.
- Some look like plain slips in the record. M-1139 shows two short strokes that the record leaves out, and M-1317 shows a leafed branch where the record has a plain arrow.
- Both readers recognised M-304, the seated figure with animals. Their readings matched the record throughout, and leaving the seal out changes nothing.

## Limits

The readers and judges are the same model. They can share a blind spot, and their agreement is weaker evidence than two human specialists would give. The check sheets show that the judges can pick a clear sign, and say less about the hard cases that make up the differences.

A mismatch does not prove an error. The record may follow a better photograph, the object itself or a rule for merging forms. The result covers clean seals with photographs, and tablets, pots, damaged texts and seals without photographs may differ.

## Decision and next evidence

We follow the protocol and pause new sequence modelling on this export. The next step is to read the other 757 photographed seals in the same way. Results that depend on fine distinctions between look-alike signs are most exposed. Results that group signs by basic shape are less exposed.

A specialist can start with the local list described in [DATA-UPDATE.md](DATA-UPDATE.md). It gives 68 places on 55 seals with their photographs, the clearest differences first.

The boldest reading is that the export is sound at the level of basic shapes and unreliable for fine variants. A specialist's ruling on the 29 look-alike cases would decide it. If the specialist sides with the record on most of them, the working error rate is near 2%.

## Reproduce

Run from the checkout root with the local inputs in place. The protocol, briefs and scripts were hashed before scoring: [PROTOCOL.sha256](PROTOCOL.sha256), [AMENDMENT-1.sha256](AMENDMENT-1.sha256), [ADJUDICATION.sha256](ADJUDICATION.sha256), [READINGS.sha256](READINGS.sha256), [PICKS.sha256](PICKS.sha256).

```text
python -P prepare.py sample
python score.py KEY.json OUT.json first=... second=...
python adjudicate.py build KEY.json PACKETS OUTDIR first=... second=...
python adjudicate.py decide KEY.json OUTDIR results.json X=... Y=...
python sensitivity.py KEY.json OUTDIR FIRST SECOND sensitivity.json
```
