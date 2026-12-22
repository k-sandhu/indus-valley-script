# From the excavation register to the seal plates at Dholavira

[225-row concordance](dholavira-index-v1.csv) · [136 face decisions](register-v1.json) · [Extraction](register.py) · [First two plate checks](dholavira-v1.json) · [Analysis](REPORT.md)

The two consecutive catalogues in R. S. Bisht’s 2015 [Excavations at Dholavira](https://archive.org/details/dholavirareportpreliminaryjan2015_860_K) use different serial numbers. The first arranges finds by stage. The second gives individual descriptions and, in many cases, a photograph. Every accession in one has **exactly one** counterpart in the other. This is an internal cross-reference within a single report.

To find a specimen, look up either its accession or its Lipi face in the CSV. Use the PDF page numbers in the two columns ending in `_pdf`. Subtract 17 for the printed page. For example, accession 50395 is row 161 in the first list and entry 176 in the second. Entry 161 of the second list would take the reader to another object. A blank Lipi field means that this procedure supplies no link.

## How much we can join

We began with a figure on a round seal. The two catalogue matches in the [first audit](REPORT.md) led to this wider search. We screened all 136 Dholavira faces whose object type begins with `SEAL`. Among the 30 records that already had an excavation identifier we joined 16 with an explicit DHR prefix. Fourteen with other identifiers remain in the decision log. We did not assume that the numerical parts belonged to the same system.

Of the **106 blank excavation identifiers**, 100 now have a lead. None has been written back to the master catalogue.

| Basis, applied to blank fields | Faces | Evidential status |
|---|---:|---|
| Photographs inspected alongside the tables | 4 | 22198, 50395, 4341 and 24820. Check segmentation separately. |
| Same grid and first two dimensions | 82 | One matching table entry in each case. The data may derive from the report itself. |
| Grid punctuation or doubled separator normalized, three measurements agree | 4 | Dots or a doubled x in 4181.1, 4207.1, 4224.1 and 4253.1. |
| Surface row, missing grid, three measurements agree | 3 | 4149.1, 4163.1 and 4167.1. |
| Context or recording difference | 5 | See the `basis` field for 4161.1, 4175.1, 4177.1, 4191.1 and 4265.1. Check the plate before using the link. |
| Unique grid alone | 2 | 4202.1 and 4205.1. A grid can contain more than one find. |
| Unresolved | 6 | 145.1, 146.1, 4197.1, 4210.1, 4211.1 and 5571.1. |

The [script](register.py) uses word coordinates in the 938-page PDF. It checks both lists for serials 1–225 and checks equality and uniqueness of their accession sets. It separates page numbers from dimensions and keeps decimal measurements at their printed precision. The two-measure rule normally uses length and width in order. The disc uses diameter and surviving thickness. The code compares both the number of grid candidates and the number remaining after dimensions, and flags competing claims to an accession. None collided. The five context exceptions were selected manually after the first pass. We checked 4211.1 against table row 88, accession 21100. Grid, depth and first measurement agree, but the row specifies a different thickness and no inscription. The disagreement is too large to close.

## The shared ending and two further photographs

The square seals from Kish and Gonur end `590 390 740` in the digital transcription. We followed that observation after scoring order. Fifty exposed faces end that way, including the two foreign finds. Twenty distinct complete South Asian reference seal texts do. Among 50 eight-sign reference texts only 4182.1 ends that way. This figure depends on the one-line and direction criteria. For example, M-66 has the ending but a recorded change of direction. The search was prompted by the match, so it supplies no independent probability of contact.

| Face and accession | Location of the record | What we saw |
|---|---|---|
| 4182.1, **4341** | [Stage IV, Castle XF-22/4, stratum 24](https://archive.org/download/dholavirareportpreliminaryjan2015_860_K/Dholavira%20Report%20%28preliminary%2C%20Jan%202015%29.pdf#page=266), 28.62 × 17.93 mm preserved. [Entry 15](https://archive.org/download/dholavirareportpreliminaryjan2015_860_K/Dholavira%20Report%20%28preliminary%2C%20Jan%202015%29.pdf#page=279). | The lower portion is lost. Marks run along the surviving top. The description counts seven signs. The catalogue divides the line into eight. |
| 4229.1, **24820** | [Stage V, East Reservoir 37 × 35 × 1, stratum 5, depth −280 cm](https://archive.org/download/dholavirareportpreliminaryjan2015_860_K/Dholavira%20Report%20%28preliminary%2C%20Jan%202015%29.pdf#page=270), 24.21 × 23.85 mm. [Entry 121](https://archive.org/download/dholavirareportpreliminaryjan2015_860_K/Dholavira%20Report%20%28preliminary%2C%20Jan%202015%29.pdf#page=303). | A square unicorn seal with a worn upper line. The description counts eight and the catalogue nine. The last four coded positions `220 590 390 740` recur at Kish. |

The count also differs by one on the round seal 50395. The three examples came from searches for unusual signs or shared endings. They cannot estimate a general error rate. The difference could reflect a convention for compounds, a broken edge or a counting error. Test the shared ending by having readers mark boundaries on complete die and impression photographs before seeing either transcription. If a recurring boundary disappears on the objects, rerun the order comparison under both segmentations.
