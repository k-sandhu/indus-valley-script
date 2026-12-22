# Catalogue, plates and data changes

We used the [Lipi export](https://github.com/yajnadevam/lipi) at fc8813a, normalized as recorded in [the plan](PLAN.md). Numbers such as 017 identify drawings in this export. We count visible strokes separately from hypotheses about numerical values. Read an impression from right to left and its seal face in the mirror direction. All checks here were informed by the catalogue. The local guide `data/raw/2026-12-13-embedded-endings/read.html` compares the photographs. Rebuild it with [guide.py](guide.py) on a machine with the local holdings.

## Image checks

The two printed catalogues are Joshi and Parpola, *Corpus of Indus Seals and Inscriptions. 1. Collections in India* (1987), and Shah and Parpola, *Corpus of Indus Seals and Inscriptions. 2. Collections in Pakistan* (1991). Page numbers are printed pages. Use the [page index](../2026-10-13-image-index-and-units/run-2026-10-13/pages/key-pages.csv), [face links](../2026-10-13-image-index-and-units/run-2026-10-13/images/face-image-links.csv), [missing views](../2026-10-13-image-index-and-units/run-2026-10-13/images/faces-without-image.csv), [source hashes](sources.json) and [additional image hashes](substitution.json).

| Objects | Location | What we could check |
|---|---|---|
| M-728 and M-1138 | Vol. 2, pp. 50 and 126, impressions a | The former has the open form and the latter the inner angle. The group of two strokes sits high on M-728. The grouping on M-1138 is tighter. The export assigns both a separate group of seven. |
| H-3 and M-1138 | Vol. 1, p. 179 and vol. 2, p. 126, A and a | The two short strokes, four marks over three, the shape containing an angle and the barred U recur after different beginnings. Opposing views show the mirror arrangement. |
| M-1777 | E. J. H. Mackay, *Further Excavations at Mohenjo-daro*, vol. II (1938), pl. LXXXVI, no. 214, scan p. 186 | The short impression preserves the group without the two extra strokes. The [table join](../2026-10-13-mackay-marshall-tables/run-2026-10-13/join-table.csv#L195) links 2324, DK 5912, Mackay 214 and M-1777. We used the [scan held by the town project](../2026-10-21-town-axes/measure-plan-B/sources.json#L382), clipping the label and impression at PDF points (308, 713, 376, 798). Resolution limits fine strokes. |
| M-1383 | Vol. 2, p. 182, A (1), A (2) and B, basic data p. 439 | The mouth sealing preserves the tall stroke next to the seven. The [November audit](../2026-11-23-physical-anchors-lothal/REPORT.md) describes the broken portion, attachment and limits on counting. This object is outside the square seal analysis. |
| H-472 and M-260 | Vol. 2, p. 281 and vol. 1, p. 64 | H-472 shows two marks above two followed by an angle. The export treats the four as 014. M-260 illustrates the difficulty of dividing stacked strokes. Our conditional calculation uses the export's groups. |
| Jk-2 and M-238 | Vol. 1, pp. 356 and 59, impressions a | The three forms on M-238 recur at the left of Jk-2. These are records 1875.1 and 2761.1 in the [exact-match result](result.json). The other held match links M-1704 and M-986 through the export. |
| L-98 and M-650 | Vol. 1, p. 261 and vol. 2, p. 25 | The short run visible on worn L-98 recurs on M-650 with two additional forms. L-98 is a different seal type and lies outside the test. |

The [17 record IDs](seven-exploratory.json) come from the transcriptions. We inspected the available images for H-3, H-268, H-272, H-592, K-13, M-50, M-98, M-644, M-714, M-728, M-776, M-792, M-856 and M-1138, plus Mackay 214. Wear and close spacing limit individual stroke counts, especially on H-272. M-1708 maps to Mackay 478, DK 4967, but we could not identify the numbered photograph securely. H-1051 also lacks a verified view here. The [omission check](frequency-sensitivity.json) drops these last two objects and H-272. The Rupar clay sealing 3872.2 shares a text component with M-1777. It has no image key and supplies no extra square seal observation.

## The H-512 discrepancy

Vol. 2 p. 286, scan p. 321, labels two photographs H-512 A and H-512 a. Both animals face left. A bears a marked lozenge and fork. The other photograph bears five strokes, an angle and a barred U. The print reproduces the conflict visible in the Lipi images. The corrigenda on p. 447 have no entry for p. 286.

The basic data on p. 442, scan p. 477, identify H-512 as FC 3165, excavation 10830, HM 14, photographs AV 432 and P 837. Koskenniemi and Parpola, *Corpus of Texts in the Indus Script* (1979), p. 51, scan p. 52, row FC 3165, shows a three-pronged stem and a marked lozenge in mirror order. This comparison supports A. The export's discovery record 1489.1 agrees with the lowercase photograph's shapes. We propose a disputed image assignment for a and leave its object unresolved. M-1368 A and a independently show the five-stroke, angle and barred-U group on a rectangular seal. That correspondence does not establish the identity of the stray photograph.

Retain both H-512 images and the original transcription. The [exclusion analysis](result.json) removes the row from the discovery dictionary. Trace the two photograph numbers against the original negatives and HM 14 before changing the object register.

## Coverage and storage

No objects added. The two proposed changes for maintainer review are an image reference for M-1777 through Mackay 214 and the H-512 conflict flag. The analytical inputs comprise 2,824 discovery faces and 2,856 confirmation faces before selection. After the length, direction, completeness and Ur filters, 1,031 and 1,074 rows remained across all types. Removing repeated texts within type left 857 and 790. These are cached derivatives, with SHA-256 recorded in [discovery-log.json](discovery-log.json) and [result.json](result.json). Square seal selection retained 479 and 457 components.

The local path data/raw/2026-12-13-embedded-endings/ resolves to D:\projects\indus_valley_script\data\raw\2026-12-13-embedded-endings\. It holds discovery.json, confirmation.json, read.html, local previews and the platecheck folder. The current M-1777 crop is platecheck/mackay-214.png. The H-512 comparison crop is platecheck/cisi2-printed286-pdf321-H512-only.png, SHA-256 fecfcf9fffb05806be9259f392db6f498e39b2dbdbbb7a0c4d927c6c1d57567e. The original sources retain their terms under [REUSE](../../REUSE.md). No acquired photographs, catalogue pages or bulk sign sequences enter the tracked package.
