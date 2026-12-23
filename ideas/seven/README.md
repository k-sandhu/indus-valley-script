# The Seven and the Fish

13 December 2026 · Exploratory reading · [Photographs and drawings on the local data drive](../../data/raw/2026-12-13-seven-jar/read.html)

> **Source correction, 13 December 2026.** Vats 86 is H-57. The [follow-up](../two-sides/README.md) compares Helsinki 4086, the likely counterpart to H-1048. The older reading changes the fish and removes the unique three-way match. We retain the original predictions and counts below as a record of the Lipi reading.

**Our bet is that the Seven and the Fish can identify parties to the same transaction.** On one piece of clay from Ropar we would read the left impression as **“The Seven, under seal”** and the upper right as **“The Fish of the Two-and-Lattice group, under seal.”** A workshop and an inspector could each have stamped the clay. So could two members of one house. One person might have used both seals.

This is a proposed reading by function. We give the signs nicknames from their shapes. “Of” and “under seal” supply English grammar and a possible force for the closing sign. We have no words or sounds for them. The most convincing part of the reading is where the two designations can go in a line. The weakest is who used them.

## Start with the clay

[Y. D. Sharma describes the Ropar find](https://ignca.gov.in/Asi_data/86221.pdf#page=57). In [the photograph, figure 1.22](https://ncertbooks.solutions/wp-content/uploads/2020/01/lehs101.pdf#page=15), start at the right edge of each impression. A third, damaged impression lies below the other two. We use Lipi numbers in reading order. A, B and the third impression belong to the same piece of clay.

| Impression | Visible group in catalogue order | Closest match elsewhere after removing the whole object |
|---|---|---|
| A, left, Lipi 3872.2 | `017 585 740` · seven strokes, frame with inner angle, barred U | The entire text of M-1777. Ten other faces end with the same sequence. M-98 adds just one sign. |
| B, upper right, 3872.1 | `235 032 877 740` · marked fish, two tall strokes, patterned diamond, barred U | The last four of eight signs on M-56. No second whole text in the sample. |
| Lower, 3872.3 | One unknown and two recorded signs | We leave it unread. |

Koskenniemi and Parpola put A alongside the matching Mohenjo-daro text in [1979, p. 115, lines 8202A and 2214](https://helda.helsinki.fi/bitstreams/33bcf646-4ba2-441d-aa98-fea243747a1f/download#page=116) and [listed the correspondence in 1980, p. 97](https://tuhat.helsinki.fi/ws/portalfiles/portal/207886811/indus_duplicates_1980.pdf#page=97). See also [B, 8202B, p. 118](https://helda.helsinki.fi/bitstreams/33bcf646-4ba2-441d-aa98-fea243747a1f/download#page=119). The photographs support a text comparison. Establishing a common die would require measurements of the sign spacing, borders and defects.

B helps us divide the line. M-217 begins with a different fish and continues `032 877 740`. H-586 has just those three signs. H-27 and H-143 start with them and carry on. M-355 ends with them. In A the break worth testing is after `017 585`. Can that pair do the work of B’s fish?

The barred U is the commonest final sign. It appears somewhere in 891 of 1,857 distinct texts and ends 655 of them. [The count](compare.py) makes a shared final sign weak evidence of affiliation. We therefore ask what happens when we hold several surrounding signs fixed.

## Put the fish in place of the Seven

We searched every complete right-to-left single line in the sample for two texts in which **one sign replaces two adjacent signs and every other sign stays fixed**. We allowed the exchange at the beginning, in the middle or at the end. We required at least one unchanged sign. We found three settings for `017 585` and fish `235`. All three survive removing Ropar. [Exact replacements and object IDs](swaps.json)

| Signs before | Two signs in the gap | One sign in the gap | Signs after | Other single signs that fit |
|---|---|---|---|---|
| None | M-1777, also Ropar A | Allahdino AD73-157 | `740` | 47 |
| None | M-578, M-580, M-581, M-1534 | M-1817 | `388 740` | 1, a tall stroke |
| `817 002` | M-776 | H-1048 | `840 032 740` | 0 |

Of 56 single signs that can replace `017 585` somewhere, only `235` does it in three settings. The first setting is very easy to match. Remove it and `222` and `540` tie the fish at two each. Only the last comparison has writing on both sides. It is also the only one left when we restrict the search to seals. Across the full inventory 17 of 8,827 observed pair-to-single exchanges have three or more distinct nonempty continuations. We chose the comparison after seeing the material. These are counts of possibilities, with many shared texts.

**The Harappa photograph matters.** Lipi calls H-1048 complete and in poor condition. We initially associated the bare number 086 with [Vats, plate LXXXVIII, no. 86](https://ignca.gov.in/Asi_data/9842.pdf#page=184). The concordance and photograph assign that plate to H-57. We withdraw that identification. [A catalogue locator](https://www.indusproject.org/section-headers-1-1/light-and-dark/orientation/) points to *Corpus of Indus Seals and Inscriptions*, vol. 3.1, p. 145, both views. Without H-1048 the fish loses its lead. We can still see the same last five signs on M-1152, whose first sign differs. The comparison between M-578 and Mackay 608, M-1817, crosses from a tablet to a seal. Four tablets repeating the same line supply one setting.

### Two openings, two fish and two predictions

The [H-9 photograph](../../data/lipi/public/seal_images/H-9_imp_a.jpg) shows four strokes above three beside a fish with fins. Its code is `220`. Ropar B has `235`. In the export H-9 is the only `017 220`, and there is no `017 235`. [Mahadevan describes the Dravidian fish and star proposal](https://www.harappa.com/content/indus-script-5). That reading could give H-9 a celestial name. Reading the Ropar pair as “seven stars” would join signs from different impressions and change the fish.

The two fish replace each other in four exact settings. Fish `220` never directly replaces `017 585` in a nonempty setting. The following table shows how `235` connects them. Every line ends in `840 032 740`. [Photographic comparisons](../../data/raw/2026-12-13-seven-jar/read.html#exchange) · [All six cells and the two fish counts](fish.json)

| First two signs | Fish `220` | Fish `235` | Seven with frame `017 585` |
|---|---|---|---|
| `817 002` | **Predicted** | H-1048, uncertain | M-776 |
| `861 002` | M-453, faience tablet | M-1152 | **Predicted** |

If the opening identifies a house, the middle names a party and the ending identifies a shared office, two houses can use the same office and some of the same agents. A commodity, grade and measure could produce the same table. Predicting the empty cells tests whether the two positions vary independently. It cannot choose the English nouns.

1. Look for `861 002 017 585 840 032 740`. This combines the opening on M-1152 with the rest of M-776 and survives as a prediction even if H-1048 is misread.
2. Look for `817 002 220 840 032 740`. This extends the fish contrast on M-453 and M-1152 to the other opening.
3. A riskier prediction transfers the exchange directly to Ropar B, giving `017 585 032 877 740`. This asks whether the Seven can precede the Two-and-Lattice group.

All three strings are absent even as contiguous fragments in the wider export we searched. We chose them here. Their absence defines the targets. A newly published example should be read from an image without showing the reader these strings. Repeated new examples that keep each middle confined to one opening would favour a pairing rule. A blank cell in this small table carries little weight.

## Why keep the two frames apart?

In [the previous reading](../../experiments/2026-12-13-seven-at-the-gate/REPORT.md), we gave the open frame `575` to a principal and the frame with an angle `585` to a delegate. We now prefer to distinguish their behaviour before assigning rank. Ropar A has **585**. The strongest three-sign pattern in the corpus uses **575**.

Take every three consecutive signs. Ask whether the first two ever occur without the third immediately after, or the last two without the first immediately before. Include occurrences against a line edge. Among 3,600 distinct triples, 108 occur at least four times after we count each different text once. Four pass both tests. [Counts, contexts, site breakdowns and exceptions](observations.json)

| Triple | Occurrences in distinct texts | On seals only |
|---|---:|---|
| `017 575 740` | 12 | 9 |
| `032 877 740` | 7 | 6 |
| `240 636 740` | 6 | 3 |
| `413 575 335` | 4 | 0 |

Only the first two pass among the 77 eligible seal triples. Even removing Ropar, jar E and the two-sided seal M-1989 leaves 10 and 6 occurrences respectively. We know too few different uses of `877` to infer much about its function.

We can see the difference between the frames most clearly inside a line, where both neighbours are visible.

| Frame | Followed by `740` after seven | Followed by `740` after any other predecessor |
|---|---:|---:|
| Open `575` | 12 of 12 | 0 of 11 |
| Inner angle `585` | 11 of 16 | 8 of 10 |

The open group can take something after the U. Six lines stop there, three add `400` and three add `679`. For the form with the angle, eleven stop at the U and five put other signs immediately after the angle. Pooling the frames loses the sharp distinction. M-728 and M-1138 have the same surrounding signs, but the animals differ and the latter frame also has side strokes. A workshop convention could account for some of the contrast. We would first ask several readers to code the frames with their neighbours hidden.

### The reverse that breaks the rule

Allowing either direction gives 3,093 faces and 1,941 distinct texts. One reverse breaks the open-frame rule. Of 24 comparisons of complete seal faces of at least two signs on the same object, only M-1989 has a shorter line that exactly reproduces the end of the longer line.

| Marshall, plate CXIII, A 148 | Catalogue order |
|---|---|
| 435 | `798 017 575 740 679` |
| 440, opposite direction | `575 740 679` |

[Sidney Smith discussed the difficulty in 1931, pp. 420–421](https://ignca.gov.in/Asi_data/47881.pdf#page=74). The second face leaves space on the right. Abbreviation and an abandoned carving both explain it. A worn impression made from the short face would favour deliberate use. In the wider export L-103 and M-1965 have unreadable material before `575 740`. On damaged M-1153 another sign intervenes between `032 877` and `740`. L-222 lacks an assigned direction and ends at `877`. We retain these in the exception list.

H-2183 changes only the last sign of 435 to `400`. Its other face has `032 700`. [H-296, Vats 457](https://ignca.gov.in/Asi_data/9842.pdf#page=200) has `920 017 575 740 400` with `033 700` on the other face. Two tall strokes beside a V become three while the seven stays fixed. The opening also changes and the long face of H-296 is worn. We used the catalogue for H-2183. A third related line occurs on [H-1051, Vats 119](https://ignca.gov.in/Asi_data/9842.pdf#page=186). The [interpretation involving seven deities in *Proto-Indica*](https://lib.kunstkamera.ru/files/lib/978-5-88431-363-7/978-5-88431-363-7.pdf#page=460) gives a rival in which the recipient of an offering stays fixed while the amount varies.

## A tempting address in Mohenjo-daro

The two best matches to Ropar come from the same modern excavation block. We checked Mackay’s *Further Excavations at Mohenjo-daro*, vol. I, against [the excavation join](../../experiments/2026-10-13-mackay-marshall-tables/run-2026-10-13/join-table.csv).

| Match | Mackay no. and printed page | DK field number | Location | Level in feet |
|---|---|---|---|---:|
| M-1777, whole A | 214, p. 376 | 5912 | Block 7, House I, Room 6 | −8.3 |
| M-56, ends in B | 406, p. 382 | 7925 | Block 7, House V, Room 78 | −12.5 |
| M-98, one sign before A | 12, p. 370 | 3353 | Block 7, House V, Room 63 | −2.9 |
| M-1708, two signs before A | 478, p. 384 | 4967 | Block 4, Room 13 | −14.1 |

[The findspot calculation](findspots.json) keeps 326 distinct first seal faces with exact DK joins and explicit block numbers. Block 7 has 46. Among square unicorn seals ending in `740`, pairing all twelve three-sign texts with all four eight-sign texts gives six same-block pairs out of 48. Hold M-56 fixed and four of twelve short seals come from its block. We selected this comparison after seeing the addresses. Different levels and a common find area leave open whether the seals ever circulated together. The block number comes from the excavators.

Of 57 tag families with eligible texts of at least three signs, only Ropar supplies two distinct complete lines. Two more families repeat a line. The filter makes it hard to see damaged multiple impressions. We need more photographed pieces before estimating how often two designations occur together.

## The excavators counted fragments beside jar G

One reading of M-1383 adds the tall stroke before the seven as ten or twelve. The result would be 17 or 19 bangles. [Wells, pp. 94–95](https://ru.scribd.com/document/1007007442/The-Archaeology-and-Epigraphy-of-Indus-Writing-Bryan-K-Wells-Andreas-Fuls-Archaeopress-Publishing-Ltd-Oxford-2015-Archaeopress-Publishing) and [Fuls, figure 15](https://www.academia.edu/41952485/Ancient_Writing_and_Modern_Technologies_Structural_Analysis_of_Numerical_Indus_Inscriptions) connect the numeral argument to 82 fragments and an estimated 15–20 bangles. [The earlier source audit](../../experiments/2026-11-23-physical-anchors-lothal/REPORT.md) located the object in *Corpus of Indus Seals and Inscriptions*, vol. II, pp. 182 and 439, and left the count open.

We traced the vessel in the 1984 field report edited by M. Jansen and G. Urban. Read M. A. Halim and Massimo Vidale, *Kilns, Bangles and Coated Vessels. Ceramic Production in Closed Containers at Moenjodaro*, alongside Ute Franke, *A Selection of Inscribed Objects Recovered from Mohenjo-Daro*.

- **Jar E** was sealed before firing and opened before excavation. Franke identifies the impression as MN 82a. Match [the description on p. 118](https://ignca.gov.in/Asi_data/74331.pdf#page=121), [the reading on p. 121](https://ignca.gov.in/Asi_data/74331.pdf#page=124) and [plate 6](https://ignca.gov.in/Asi_data/74331.pdf#page=132) to [the field identification MNSE/82/597 on p. 86](https://ignca.gov.in/Asi_data/74331.pdf#page=89). A second partial impression may repeat the same stamp. The damaged inscription makes the opening uncertain even though the export marks the line complete. [Page 78](https://ignca.gov.in/Asi_data/74331.pdf#page=81) records a layer of brown-green dust up to two centimetres deep beneath debris.
- **Jar G** is associated with at least **83 terracotta bangle fragments**. [Page 75](https://ignca.gov.in/Asi_data/74331.pdf#page=78) describes collapse, the possibility that bangles arrived as fragments and the absence of systematic refitting. We cannot equate this group with the reported 82. We found no documented refit from E that verifies either proposed total.

This removes the count as evidence for the numeral value. A new inventory securely tied to E could reopen it. Even then a range of 15–20 would include both candidates.

### Could seven count the supports?

[Figures 59–61](https://ignca.gov.in/Asi_data/74331.pdf#page=91) show something worth testing. The excavators reconstructed seven stacks of supporting bangles **under** E. Read [their method on p. 87](https://ignca.gov.in/Asi_data/74331.pdf#page=90). They give an average angle near 51° for E and 56° for F.

We marked the centres of the seven dark rings on the drawing of E by eye. The gaps about the drawn centre range from 23.1° to 69.1°. Their mean is exactly 360° divided by seven, whatever the spacing. The reported mean cannot independently corroborate the count if calculated from seven gaps around the circle. The [coordinates and sensitivity check](observations.json) describe the drawing. They do not recover seven excavated stacks. The partial impression on F cannot decide the issue.

For another possibility, compare the three texts where three tall strokes immediately precede seven short ones. H-268, M-50 and M-714 all have `705` or `706` immediately before the tall strokes. That combination also occurs on M-355 before `032 877 740`. In the sample 84 of 147 occurrences of `033` follow `705` or `706`. We would try a division after the tall strokes before adding two apparent numbers together.

## What could decide the reading?

We would test a mark of affiliation first, a standard lot second and a seven-person or seven-river polity much later. The [three accounts from Puzriš-Dagan](../../experiments/2026-12-13-seven-at-the-gate/REPORT.md) show what to seek. One repeated seal legend names the four quarters while the accounts open with one, four and fifteen sheep. The parallel suggests how a number can travel inside a title across transactions. It gives us a way to test an Indus reading without borrowing the Sumerian words.

| Rival | Evidence we would seek before reading the signs | Result that would change our view |
|---|---|---|
| A named party or house | Match repeated dies from their borders, animal details and flaws on newly documented sealings. Record partners, contents and attachments separately. | A stable group used with several measured loads and different partner seals favours affiliation. If groups track load size across independent dies, favour metrology. |
| Lot or firing instruction | On closed vessels record intact contents separately from basal support imprints. Have another reader count inscription strokes. | Six and seven alternating with support positions while loads vary favours a firing instruction. Variation with contents while supports stay fixed favours a tally. |
| Offering to a designated recipient | Compare tablets with the same full long face and different short-face counts from well-recorded ritual and production deposits. | Concentration in offerings coupled with variable amounts would move the recipient reading up. |
| Independent choice of opening and party | Check the two missing combinations above against equally common alternatives on new, independently transcribed objects. | A repeatable restriction to one opening despite many opportunities would weaken the free exchange model. |

A useful next object is [H-904](../../experiments/2026-11-23-physical-anchors-lothal/REPORT.md). It already carries `002 840 032 740` on one face and ends in `033 700` on the other. It links the ending in our substitution table to the short count seen on H-296. A series of such tablets could reveal whether an unchanged ending accompanies changing tall strokes.

Our strongest reading is **a reusable designation inside a longer inscription**. At Ropar the Seven and the Fish could be two parties marking one closure. The test that would most change our confidence is a series of impressions from one identifiable die on goods with independently recorded quantities and different co-signers.

## Sources, exposure and replay

We used the [Lipi export](https://github.com/yajnadevam/lipi) at `fc8813a`, normalized in `data/normalized/lipi_observed_faces.jsonl`. Its 5,680 faces represent 4,695 families. We checked the hash against the [earlier exposure record](../../experiments/2026-12-13-embedded-endings/inspected.json). Both halves of that split were already examined. We kept the two Ur records 3898.1 and 6000.1 out of the comparisons and used `clean_rtl_singleline` without a minimum length. That yields 2,928 faces and 1,857 distinct strings, including short lines that can break a longer pattern. Repeat occurrences within one string count separately. In the Ropar lists, `exact_full` compares with the original full impression even when the list includes shorter suffixes. None of this is a confirmation run. The [reserved cohort](../../experiments/2026-11-23-fresh-cohort-certification/REPORT.md) remained closed.

The three new complete scans, their URLs, SHA-256 hashes, sizes and storage paths are in [sources.json](sources.json). The local folder `data/raw/2026-12-13-seven-jar/` resolves to `D:\projects\indus_valley_script\data\raw\2026-12-13-seven-jar\`. It holds the 1984 report, Sharma’s *Harappan Remains at Ropar* in *Puratattva* 31, the NCERT chapter *Bricks, Beads and Bones*, inspection renders and the private guide. The guide also uses the previously held Marshall, Mackay, Vats and Helsinki plates and Lipi photographs. The [template](guide.html.in) needs the [builder](guide.py) and local inputs. The local copy keeps catalogue images on the data drive under their [source terms](../../REUSE.md).

New observations include the A/B joins, the search for exact replacements, the corrected Vats 86 identification, the comparison to an excavation block, the jar letters, and coordinates on a reconstruction. We made no edits to the object register. The sources above and the objects in the guide are exposed for future studies. Code and outputs belong to this exploration.

Run from the repository root with Python. The guide additionally uses PyMuPDF and Poppler. The scripts compare the recorded outputs with regenerated text. The guide checks its rendered HTML and the hashes of its principal sources.

```text
python -B ideas/seven/compare.py --check
python -B ideas/seven/blocks.py --check
python -B ideas/seven/swaps.py --check
python -B ideas/seven/fish.py --check
python -B ideas/seven/guide.py --check
```
