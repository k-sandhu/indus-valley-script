# The rod has four strokes beside its V

**Decision.** Use four as the preferred count for the published impression of Mohenjo-daro rod M-2104. Both arms of the angle are visible in addition to four free strokes. Retain three as the documented alternative. The photographs support a graphic count. They do not tell us what was counted.

[Compare the source images and turn on the position guides](../../../data/raw/2026-12-13-four-figures/read.html) · [Sources and access log](SOURCES.md) · [Trace measurements](traces.json) · [Object comparisons](comparisons.json) · [Follow-up checks](partners.json) · [Protocol](PROTOCOL.md)

## Why the editions disagree

Start at the bottom of [Marshall’s plate CXIV in the DLI scan](https://archive.org/details/in.ernet.dli.2015.107530/page/n205/mode/1up). No. 532 sits between two other rods. The smaller of the paired images shows the rod and the wider one its rolled impression. Turn both clockwise. The open angle points upwards in this view. Four nearly parallel strokes sit to its right. The label 528b beside them belongs to the object above, outside the pair. The [colour scan](https://ignca.gov.in/Asi_data/48270.pdf#page=206) shows the same layout.

| Witness | What it records |
| --- | --- |
| [Excavation description, p. 371](https://ignca.gov.in/Asi_data/47881.pdf#page=25) | No. 532, VS 875, ivory, in front of Room 70, House XXVII, 12 feet below surface. One end broken. It describes five characters across roughly two thirds of the circumference, without enumerating the strokes. |
| [Mahadevan 1977, text 1532, p. 54](https://archive.org/download/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan.pdf#page=65) | Four tall strokes beside a separate U. Appendix V, p. 818, assigns Marshall numbers 1–560 to entries 1001–1560. |
| [Koskenniemi and Parpola 1979, FC 1532](https://helda.helsinki.fi/bitstreams/33bcf646-4ba2-441d-aa98-fea243747a1f/download#page=37) | Three tall strokes beside a U, repeated in the [sorted list](https://helda.helsinki.fi/bitstreams/33bcf646-4ba2-441d-aa98-fea243747a1f/download#page=79). Both occurrences are the same editorial reading. |
| [Parpola 2020, p. 2, fig. 1 no. 12](https://www.academia.edu/169622827/Parpola_A_2020_Inscriptions_incised_on_Harappan_ivory_bone_rods) | Three strokes in the standardized drawing and an interpretation as three pots, contrasted with four on the moulded tablets. |
| Lipi 2527.1, M-2104 | `034 700 097 151`, in catalogue reading order. Its field string `VS 875CXIV:532` contains both the site number and the old plate locator. |

The split is visible by 1979. We cannot tell why an editor chose three. Counting a side of the V as a free stroke would be an easy way to create an extra mark. Here the two sides converge apart from the four parallel strokes. The four marks also occupy a compact band of the roll. A repeat at a join in the rolling would require evidence of a seam or repeated adjoining detail. I see neither in that band. Direct documentation of the original surface could still identify a crack or damage.

### What the scanner sees

The [script](audit.py) reads the native scan pixels. It does not measure an enlargement. In the colour scan, I averaged darkness across three strips that cut through the marks at different heights. Read the coordinates below from the original page’s upper left, before rotation. The entries are the vertical positions of the local dark minima in pixels. Each strip includes its first x coordinate and excludes its last.

| Strip across the impression | Four free marks | Two arms of the V | Next line |
| --- | --- | --- | --- |
| x 526 to 534 | 940, 946, 952, 957 | 966, 974 | 980 |
| x 534 to 542 | 939, 945, 952, 957 | 965, 975 | 980 |
| x 542 to 550 | 939, 945, 951, 957 | 965, 974 | 981 |

In a strip near the apex at x 517 to 520, the angle gives one trace near 968. The person’s neighbouring vertical stays near 980. In the photograph of the rod itself the glossy curved surface yields an extra minimum at 932. That is why my count relies on the rolled impression.

The colour scan is 867 × 1,161 pixels. The 2,646 × 3,516 black-and-white scan makes the gaps particularly clear. In its first full strip, x 1620 to 1640, the dark runs span y 2830–2837, 2849–2854, 2867–2874 and 2883–2890. The arms begin at 2909 and 2932. All 27 combinations of strip, colour channel and contrast threshold in the first scan and all nine combinations of strip and threshold in the second yielded four inside the selected windows. These windows were chosen after seeing the plate. The counts check sensitivity to image processing on **one impression**, so they provide no sample of independent readings.

## How the four fits a second object

[H-1916, H90-1597/3157-1, fig. 13.46g](https://www.harappa.com/sites/default/files/pdf/Harappa1986-90_13_Dales-Kenoyer-5_seasons_0.pdf#page=70) gives a control for H-1917. In the drawing, a broad V abuts four shorter strokes along a sloping edge of a triangular faience tablet. The other side has a different message. The three rectangular faience pieces drawn at i, j and k show long strokes nearly filling the available height. The tablet on the last row reverses the positions of the strokes and angle in the drawing.

| Object | Count face or first segment | Partner or continuation |
| --- | --- | --- |
| H-1916, triangular faience, 16 × 16 mm in Lipi | `004 700` | `832 255 070 520` |
| H-1917, triangular faience, 15 × 15 × 4.3 mm | `004 700` | `097 151 400` |
| M-2104, ivory | `034 700` | `097 151` |
| [M-478, M-479, M-480](https://ignca.gov.in/Asi_data/76884.pdf#page=151) and [M-1425](https://archive.org/download/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan_text.pdf#page=228) | `004 700` | `097 400` |

A plausible mechanism is that a designer shortens the strokes to fit the triangular outline. Among moulded tablet faces consisting only of a four and a V, both `004` cases are triangular. All 43 `034` cases have other shapes, 36 rectangular. Two short-form examples are a narrow basis for generalization. [H-239 B](https://ignca.gov.in/Asi_data/76884.pdf#page=252) is triangular and carries `033 700` in Lipi, though poorly preserved. And M-478 uses a short four in a longer rectangular composition. Layout could matter at the level of the individual sign group. Stroke length could also have distinguished separate categories.

**The missing witness is H-1917 itself.** Lipi identifies a triangular outline with rectangular cross-section, faience, Mound ET, Trench 27, H95-2411, fig. 22.05. The published 1994–95 summary illustrates a selection without that number. We located the reference to the separate 1995 field report. Its putative fig. 22.05 and the relevant CISI 3.1 photographs remain unverified. H-1916 gives a genuine control for the form, never an image substitute. H-1917’s count, carrier sign and final comb remain transcription evidence.

### The exact match still fails

We replayed the earlier comparison of eight rod records, six different strings, against 406 eligible two-face tablets. Both orders of faces were tried, with each face kept in reading order. The alternate run changes only M-2104’s opening count to three and applies the same possible short-to-long normalization to that number. Each face must retain at least two signs.

| Tablet operations allowed | Four on M-2104 | Three on M-2104 |
| --- | ---: | ---: |
| Neither change | 0 | 0 |
| Drop a final `400` only | 0 | 0 |
| Treat four as four or three as three regardless of stroke length before initial V | 0 | 0 |
| Both changes | 1, H-1917 | 0 |

The comparison puts an exact limit on the advance. The photograph favours one count. It cannot justify dropping the final comb or assuming a short group has the same force as a tall group. [Helsinki’s FC 1531 and 1532](https://helda.helsinki.fi/bitstreams/33bcf646-4ba2-441d-aa98-fea243747a1f/download#page=37) illustrate the comb on one rod and its absence on the next. A rule that rods cannot carry the comb would fail.

## Does a person replace a number?

First hold `415 220 520` fixed. It occurs as an entire face in 16 object families. Five have a count next to `700` on a partner face. Three have the figure at issue, four have other partners, one repeats the same string, and three have no second face in this pool. One potential identity problem concerns H-938 and H-1284, discussed in the [source notes](SOURCES.md). The figures deserve attention even if we collapse repeated types.

[H-346 B](https://ignca.gov.in/Asi_data/76884.pdf#page=266) has an extending arm and a large V. [H-940 B](https://archive.org/download/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan_text.pdf#page=375) has a sharply bent figure and a vessel-like outline. [Helsinki 1979, FC 3412 and 3453](https://helda.helsinki.fi/bitstreams/33bcf646-4ba2-441d-aa98-fea243747a1f/download#page=56) prints identical standardized groups for both faces of these two objects. Mahadevan 4412 and 4453 likewise use the same figure-with-vessel drawing. Lipi gives the first `090 700`, the second `110`. H-2148 has the latter code as well. A literal electronic search for `700` therefore drops two of the three candidates. The evidence for a recurring pairing is stronger than the evidence for a fixed number of signs within it.

Now change the question. Could a counted sign group **coexist** with a person?

- On M-478 A the outer scene contains a bent figure beside one V-like form. The text on the same side has four strokes next to another V, then a person between lines and a comb. The multiple impressions repeat one design. A maker could express the act in a scene and the quantity in a separate part of the composition.
- [H-246 B](https://ignca.gov.in/Asi_data/76884.pdf#page=253) and [H-1921, fig. 13.53d](https://www.harappa.com/sites/default/files/pdf/Harappa1986-90_13_Dales-Kenoyer-5_seasons_0.pdf#page=78) are both coded `033 700 125`. The latter is a broken circular piece. Compare the figure with an attached angular form beside the V on [H-894 B](https://archive.org/download/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan_text.pdf#page=372), coded `125 700`. The figure is more legible there. An identical posture across the three objects is uncertain.
- In the same [excavation drawing, fig. 13.53e](https://www.harappa.com/sites/default/files/pdf/Harappa1986-90_13_Dales-Kenoyer-5_seasons_0.pdf#page=78), H-1862 has different inscriptions on two faces. Lipi gives `091 368 033 700` and `388 740 400 033 700`. A pair of human forms appears on the first. The terminal group is crowded in the drawing. Its recurrence on both sides follows the transcription.

That last example suggested a new check. Among 1,236 families coded as incised or moulded tablets, 439 have at least one face with a stroke sign directly beside `700` under our stated code ranges. Just **three** have the pattern on two faces. H-1862 repeats three, and [H-355 B and C](https://ignca.gov.in/Asi_data/76884.pdf#page=267) repeat three on a poorly preserved prism. H-1881 is the exception with `036 700` on one side and `171 033 700 415` on the other. That is a candidate for different amounts on one object. Its photograph is needed before making an inference about six versus three. [Follow-up rows and counts](partners.json)

## Interpretation and review

**Proposed reading.** “Present four portions” remains a short way to express one possibility. I now favour separating the act, the amount and a participant. In this model the bent figure illustrates presenting, the V beside strokes specifies a quantity of something transferred, and the barred person or carrier identifies who takes part. A phrase such as “four portions for the carriers” makes a testable choice about the last group. Payment, receipt and offering all fit the surviving shapes. The direction of transfer and the contents of a portion remain undecided.

The narrow claim that every human form stands in for a number fails as a reading of an entire object. A more specific proposal still works for the short reverse. A single conventional image could summarize the same kind of event for which another tablet gives a count. A stable association between one count and one independently known group size would revive a participant-count reading. If a secure series shares the same figure and recipient but changes strokes with measured contents, I would favour a quantity reading.

**Review and retrospective.** I checked the difficult comparison against a second scan and two older editions, then replayed the tabulations. This is a self-review. The numerical image windows, expanded set of figure codes and two-count search arose after seeing the objects. Their results are exploratory. A mistaken assumption that repeated editions cast separate votes would have overstated the evidence. The main correction is to separate the physical count from decisions about stroke length and the comb. The next two accessions worth locating are H95-2411 and H2000-4384. The first can overturn the only proposed match, and the second can tell us whether one object really specifies two different counts.
