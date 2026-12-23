# Three sealed records for Ur-Lamma

13 December 2026 · [Queries](accounts.py) · [Counts and document numbers](accounts.json) · [Private line contexts](../../data/raw/2026-12-13-six-fronts/cdli-neighbours.json)

The most useful cuneiform comparison came from reading **the lines immediately before a name**. A recurring name has a grain total in one field and a much smaller number associated with his seal in another. If an Indus tablet shortens an account in this way, its strokes could count deliveries or sealed records even when the volume of grain changes.

## A small archive within the grain accounts

[OTR 242, CULC 200](https://cdli.earth/artifacts/123177) and [PPAC 5, 612, BM 026968](https://cdli.earth/artifacts/202783) are close parallels. Read the second obverse column of each. The name Ur-Lamma carries the designation `dumu me-luh-ha`. A literal “son of Meluhha” leaves open what Meluhha designates in that formula. The year formula, officer Lu-Šulgi and several totals coincide. The two accounts may reuse one set of underlying records. [Vermaak discusses the Girsu attestations](https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/IndOc-Gulf/Lagash-Vermaak2008.pdf#page=14).

| Entry in column ii | CULC 200 | BM 026968 |
|---|---|---|
| First count by Ur-dam | 3 at line 4 | 2 at line 3 |
| Amount immediately before Ur-Lamma's count | 265 gur, 1 barig, 5 ban, 5 sila at line 7 | Same amount at line 6 |
| `kišib₃-bi` count | 3 at line 8 | 3 at line 7 |
| Seal reference and designation | Ur-Lamma, lines 9–10 | Ur-Lamma, lines 8–9 |
| Next seal name | Gudea | Gudea |

The [capacity system](https://oracc.museum.upenn.edu/dccmt/Metrology/index.html) gives 265 × 300 + 60 + 50 + 5 = **79,615 sila**. CULC 200 supplies the last unit editorially. The neighbouring 3 counts seal-related items, plausibly sealed documents. The first amount and count also change between versions. A set of three receipts matching the subtotal would tell us what the count includes. [Ur III bookkeeping practice](https://journals.openedition.org/comptabilites/1980) explains how individual receipts could feed a later account.

We checked how far the agreement extends by adding the two visible numerical entries in obverse column i, lines 1 and 7, and comparing them with the subtotal in line 9. In CULC 200, 578,267 + 450 = 578,717 sila. In BM 026968, 577,967 + 450 = 578,417, one gur below the same stated subtotal. The editions differ at the units of gur in line 1. We leave the discrepancy open. It is a reason to check that stroke on the originals before treating either file as a complete copy of the other.

A third tablet, [UDT 64, NBC 64](https://cdli.earth/artifacts/136196), gives the same three seal names in order, with a different official and amount. The field before Ur-Lamma gives 60 gur, 2 barig, 4 ban, or 18,160 sila, without an explicit count of three. We searched the local transliteration file for the three names directly after the seal term. Seven records had two or more of the names. Only these three records had all three. The names were selected from the accounts themselves.

Here is the best physical search target. Look for the *underlying receipts* of this group or their envelopes. Compare seal impressions with each other, and compare the receipts' amounts with the two subtotals above. The label in an account can point to a document filed elsewhere. It does not show that this account carries the corresponding impression. We found no Indus die attached to one of these named entries.

## How small counts behave in a readable system

We searched every P-number record in the held CDLI ATF file for the literal seal field followed by an integer from one to nine, with or without the suffix `-am3`. The next numbered line had to open with the seal term and a following string. We retained the preceding line for quantity parsing and allowed the designation to continue on the following line. Column markers and blank or damaged lines require inspection in the originals. This screen generates candidates. It does not establish that every following string is a personal name.

* 316 records contain the literal field. The narrow pattern gives 293 occurrences in 130 documents. Counts of two, three and four account for 146, 62 and 31 occurrences respectively.
* 59 occurrences in 45 records have a plainly parseable preceding capacity in gur. We accept a single descending sequence of conventional units, optional barley and royal-standard terms, and the editorially supplied unit in CULC 200. Broken numerals and intervening words drop out.
* The 13 entries with count three range from [900 sila](https://cdli.earth/artifacts/248887) to [466,515 sila](https://cdli.earth/artifacts/203645). A fixed grain volume per seal does poorly here.
* Three longer designations containing `dumu` recur in this restricted list. **Ur-Ninĝešzida, son of Lugal-sa₆-ga**, takes all three counts. [P202782](https://cdli.earth/artifacts/202782) has two with 26,535 sila, [P203593](https://cdli.earth/artifacts/203593) three with 26,700, and [P108499](https://cdli.earth/artifacts/108499) four with 198,996. The first two totals differ by only 165 sila. Identity of the individual across documents remains open.

The [Harappa comparison](crossings.json) contains two texts that take two, three and four strokes even when strokes must precede the V, `176 740 400` and `491 817 740 400`. We can now specify the rival to “three measures due” more sharply. Try **“three issues on this account.”** In a sealed group with a surviving aggregate tag, count the enclosed units, weigh or measure their contents and compare both predictors against the strokes. Mixed-size units give the cleanest separation.

## Words and materials at Ur

The [existing register](../../experiments/2026-11-22-external-contact-register/meluhha-commodities-titles-v1.csv) contains 60 Ur III administrative entries. Our local ATF parser found 56 of the source records and 53 with the literal substring `me-luh-ha` in a numbered line. The same line has the granary term `i3-dub` on 11 documents, `dumu` on nine and `uruda` on two. These overlap. Line membership alone cannot tell us what modifies what.

* [UET 3, 368](https://cdli.earth/artifacts/136689), line 2, puts **six minas of copper** immediately before Meluhha. In [P249043](https://cdli.earth/artifacts/249043) the metal comes later in a description of furniture. Coding both as shipments of Meluhhan copper would lose a distinction that matters for decipherment.
* The ivory expression `zu2 am-si` shares no numbered line with the place-name in this subset. Yet all five Ur records with the Meluhha bird formula also mention ivory. They are [UET 3, 757](https://cdli.earth/artifacts/137081), [UET 3, 761](https://cdli.earth/artifacts/137085), [UET 3, 764](https://cdli.earth/artifacts/137088), [UET 3, 768](https://cdli.earth/artifacts/137092) and [UET 3, 770](https://cdli.earth/artifacts/137094). Across the ATF file 32 entries contain both written names Dingir-su-rabi and Ahu-waqar, 13 also the ivory expression. All five bird records lie inside that cluster. They represent a recurring production context. The [study of ivory bird figures from Ur](https://ignca.gov.in/Asi_data/74968.pdf#page=136) lets the place-name describe an object type without establishing where the tusk came from.
* [TUT 154](https://cdli.earth/artifacts/135727), the numbered line 22 containing the place-name, joins the designation with personnel of the house of Nanše. [P130369](https://cdli.earth/artifacts/130369), line 15, puts the name in an orchard entry with Ninmar. These give temple institutions an economic role worth testing. They offer no direct identification of an Indus deity.

If the Ur birds inspired an image on a seal, the best test would be a surviving carved object tied by its dimensions and context to the workshop. If the three receipts survive, a shared die and reconcilable totals would be more useful than a word borrowed across five languages. We would search for those first.
