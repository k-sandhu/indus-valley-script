# Calendar intervals for the site period labels

22 December 2026. Question: [Q-1021](../../knowledge/questions/Q-1021-chronology-calendar-ranges.md). Prepared by Claude Code (Claude Opus 5.6). Exploratory metadata work; no sign sequence was read.

We can now give 2,583 of the 4,695 inscribed objects (55.0%) a cited calendar interval. Before this work none had one. The gain comes in three grades, and they should be kept apart:

| Grade | Objects | Share | Meaning |
|---|---:|---:|---|
| `label` | 1,527 | 32.5% | A source dates this label, or the period it names or was correlated with |
| `envelope` | 926 | 19.7% | A source dates only the larger unit, so neighbouring labels share one interval |
| `database-only` | 130 | 2.8% | The only support is a period code added by the source database |

All 52 labels with at least five objects have an interval, three of them `database-only`. Another 38 objects carry rare labels that stay unmapped, and 2,074 objects have no chronology label at all.

The intervals are wide. Leaving out the `database-only` objects, 1,598 of 2,453 have an interval longer than 400 years and 236 have one of 200 years or less. At Mohenjo-daro no phase has a radiocarbon date we could find, so all 747 labelled objects share the site's range, 2600–1900 BCE.

The table is [labels.csv](labels.csv), counts are in [coverage.json](coverage.json), and [build.py](build.py) recomputes both.

## What an interval means

An interval is the range in which a source places the deposit, building level or cultural period named by the label. Its limits are the source's "circa" figures. It gives no probability for years inside the range, and an object can be older than the deposit it was found in.

The `label_kind` column says what the label names: a cultural period (HARP's Period 3B), a stratum (Vats's Stratum IV), a structural phase (Lothal III) or, at Mohenjo-daro, a depth band. HARP is the Harappa Archaeological Research Project.

The `basis` codes are the ones set for this task. `radiocarbon-modelled` here means an excavator's period scheme built on calibrated dates. None of the held schemes is a Bayesian model with a posterior interval. Where a stratum reaches a radiocarbon-dated period only through pottery or depth, we used the weaker code, `comparative-ceramic`. `analogy` is `yes` for 590 objects whose label reached its interval through a correlation with another trench, mound or period. A second interval is given in the `alt_` columns where a source supports a different reading.

## Coverage

| Site | Objects | Before | `label` | `envelope` | `database-only` | After |
|---|---:|---:|---:|---:|---:|---:|
| Harappa | 1,921 | 0 | 1,213 | 50 | 113 | 1,376 (71.6%) |
| Mohenjo-daro | 1,795 | 0 | 0 | 747 | 0 | 747 (41.6%) |
| Dholavira | 230 | 0 | 137 | 0 | 0 | 137 (59.6%) |
| Kalibangan | 197 | 0 | 33 | 120 | 0 | 153 (77.7%) |
| Lothal | 182 | 0 | 96 | 0 | 0 | 96 (52.7%) |
| Chanhu-daro | 72 | 0 | 0 | 0 | 0 | 0 |
| Nausharo | 38 | 0 | 35 | 3 | 0 | 38 (100%) |
| Banawali | 26 | 0 | 9 | 0 | 17 | 26 (100%) |
| Kanmer | 8 | 0 | 0 | 6 | 0 | 6 (75.0%) |
| Farmana | 7 | 0 | 4 | 0 | 0 | 4 (57.1%) |
| All other sites | 219 | 0 | 0 | 0 | 0 | 0 |

| Object type | Objects | `label` | `envelope` | `database-only` | After |
|---|---:|---:|---:|---:|---:|
| Seals (SEAL) | 2,239 | 454 | 706 | 45 | 1,205 (53.8%) |
| Tablets (TAB) | 1,426 | 734 | 105 | 76 | 915 (64.2%) |
| Pottery (POT) | 629 | 247 | 55 | 6 | 308 (49.0%) |
| Tags and sealings (TAG) | 213 | 62 | 22 | 1 | 85 (39.9%) |
| Other types | 188 | 30 | 38 | 2 | 70 (37.2%) |

Tablets do best because most come from Harappa. Seals depend on Mohenjo-daro, where only the site's range is available.

Nine objects, from the Gulf, Susa, Tello or an unknown place, have labels that are themselves rough dates, such as "2000BC". The export cites no source for them and we left them unmapped.

## What the `time` field is

`time` is a period code that the makers of the source database assigned to each combination of site, area, period and phase. The database is ICIT, the Interactive Corpus of Indus Texts. Its help file describes a "Time Line" menu where a site's period and phase are assigned to a time period ([Fuls 2010](https://www.epigraphica.de/indus/help_onlinedatabase.pdf), p. 7). The codes borrow HARP's names for Harappa and apply them to other sites. The export behaves this way: across 491 combinations of site, area, period and phase, none has two different codes, and two have a code on some objects and a blank on others.

The field therefore adds no dating evidence of its own. It is an editor's correlation between sites, with no published argument that we could find. Codes with a numbered sub-phase, such as `Period 3C-2`, have no published dates; a text search of 13 HARP papers held by the project found none of them.

## Where `time` conflicts with site sources

**Mohenjo-daro's middle levels look too late.** `time` puts Intermediate II and Intermediate I in Harappa's Period 3C, 2200–1900. The only published dates for these phases, by Green, Alam and Petrie ([2026](https://doi.org/10.15184/aqy.2026.10359), Table 1), start them at 2400 and 2300. Those dates come from dividing the city's occupation equally among its phases, so they are an estimate too. Read as 100-year slices, they have no overlap with `time` for 353 of the 696 objects that have both, including all 249 from Intermediate I and II. We found no radiocarbon date from the DK-G area to support either side. This is the largest open problem in the table.

**The same label gets two codes at Mohenjo-daro.** Late III is `3C-3` for 55 objects from northern or unspecified DK-G and `3C-4` for 101, nearly all from DK-G South. Late II is `3C-4` for 51 and `Period 4` for 33, split the same way.

**Urban objects are placed after the cities.** `time` puts 106 labelled Mohenjo-daro objects in `Period 4`, 1900–1800, after the end of the site's range. At Harappa it puts 29 objects in Periods 4 or 5: the top strata of Mound AB and Area J, two strata of Area G, and the Cemetery H area. HARP reports no sign that seals or formal inscriptions were in use in those levels (Kenoyer and Meadow 2010, p. li). These objects are probably older than their deposits, or the code is too late.

**Period numbers were matched by name.** Banawali's Period II is that town's Mature Harappan, dated by Bisht to about 2300–1750 on uncalibrated radiocarbon. `time` calls it `Period 2`, which at Harappa is the pre-urban phase of 2800–2600. Nine objects are affected, eight of them seals. Kanmer IIa and IIb (six objects, AMS dates 2500–2000) have the same error. One Dholavira object and one Kalibangan object also get codes that miss their site's dates.

**Kalibangan's levels do not separate.** `time` spreads Early, Middle and Late over 3B, 3B/C and 3C. In Lal's table five of the nine accepted late-level dates have calibrated values before 2200, and early and late levels both have dates in the 26th century. We give every Period II label the same interval, 2600–1900.

**Harappa's Stratum VII on Mound F** is coded `3B-1`, the start of 3B. Meadow and Kenoyer (2000) put it in the second half. Five objects are affected.

Elsewhere the two agree. At Dholavira the ranges overlap for 134 of 135 objects. The match at Harappa, 1,172 objects with identical ranges, is mostly by construction, because the codes are HARP's own names.

## Mohenjo-daro's phases are depth bands

The export's phase label at DK-G can be reproduced from depth alone. Mackay (1938, vol. I, pp. xiv–xv) printed an average level for each phase, for example 9.9 to 13 feet below datum for Intermediate I. Using those limits, the depth gives the recorded phase for all 721 labelled DK-G objects with a depth in feet; 30 lie exactly on a limit and fit both neighbours.

Mackay himself assigned finds near foundations to the phase of the building (p. xii), which would have produced exceptions. We conclude that the labels were derived from depth, probably when the database was made. A study that uses these labels as building levels is using depth, and depth and phase cannot confirm each other.

Mackay's phases do keep their order, so within DK-G they can still rank objects from early to late. The `alt_` columns hold the equal-division slices for anyone who wants a finer guess: Intermediate III 2500–2400, II 2400–2300, I 2300–2200, Late III 2200–2100, Late II and I 2100–1900.

## Harappa's strata

Vats numbered his strata separately in each excavation. Meadow and Kenoyer (2000) returned to his Trench I on Mound F and placed the change from Period 3B to 3C at about 12 feet below the surface. The recorded depths fit that line well:

| Stratum, Mound F | Above or at 12 ft | Below 12 ft | Interval BCE |
|---|---:|---:|---|
| I | 26 | 0 | 2200–1900 |
| II | 70 | 0 | 2200–1900 |
| III | 66 | 1 | 2200–1900 |
| IV | 93 | 4 | 2200–1900 |
| V | 41 | 49 | 2450–1900 |
| VI | 9 | 78 | 2450–1900 |
| VII | 0 | 5 | 2450–2200 |

Stratum VI could be narrowed to 2450–2200 from its depth. We kept the wider range because the same paper describes Strata V and VI together as 3B and the first part of 3C, and one date from Stratum VI is 2329–2140 cal BC. The narrower range is the alternative.

Mound AB, Mound D and Areas G and J have no such re-dating. Their intervals rest on Vats's own equation of strata between mounds, and Kenoyer (1991, p. 50) warns that precise correlation is not possible. All are marked low confidence and `analogy`.

## Which ambiguities matter most

1. **Mohenjo-daro's phases, 747 objects.** A few radiocarbon dates from stratified DK-G deposits would settle whether the Intermediate levels belong before or after 2200.
2. **Harappa's Period 3 without a sub-period, 160 objects,** and the 3B/C group, 241 objects. HARP's trench records could narrow both.
3. **The 106 Mound F objects coded `3B/C` with no stratum.** Of these, 87 have a recorded depth, 63 at or above 12 feet and 24 below. If the Trench I line holds across the mound, the 63 belong to 3C. We have not applied this, because the trench is unrecorded for 99 of the 106.
4. **Lothal, 96 objects.** Rao's phase dates rest on uncalibrated radiocarbon. We copied them and flagged them. Calibration would move them earlier, so they should not be compared directly with the calibrated sites.
5. **Kalibangan, 153 objects.** We assumed the export's Early, Middle and Late are Lal's level groups. No source we read says so.

## What we did not verify

We read the page or its text for HARP's period table, Meadow and Kenoyer 2000, Kenoyer 1991, Vats, Mackay, Bisht 2015, Lal 1997 p. 245, Rao 1979 pp. 39 and 44–46, Frenez and Tosi, Jarrige pp. 828 and 859, Bisht 1982, Kharakwal, Shinde and Green et al. 2026. The reading of Green's figures as 100-year slices is ours.

Three citations come from the project's earlier [town dating record](../2026-10-21-town-axes/) and were not checked again: Kenoyer 1998 p. 25 for Mohenjo-daro's 2600–1900, Lal 2003 for Kalibangan Period I, and Lal's table of individual dates.

We did not check individual objects against Vats's or HARP's registers. For Farmana we read the export's second number as a layer, which the export does not state. For Dholavira we did not read Sengupta et al. 2020 beyond the abstract, which argues for a longer occupation than Bisht's.

## Sources worth acquiring

- The ICIT "Time Line" table with its reasoning, from Fuls ([Q-1011](../../knowledge/questions/Q-1011-icit-access-and-fuls-wells-corpora.md)), and Wells 2011, *Epigraphic Approaches to Indus Writing*, chapter 1; Wells 2015, chronological table.
- Franke-Vogt's studies of Mohenjo-daro's stratigraphy and Jansen 1993, on whether Mackay's phases mean anything beyond elevation.
- The 2025–26 Mohenjo-daro preliminary report, known here only through press quotations.
- Sengupta et al. 2020 with its supplement, for Dholavira.
- Quivron 2000 and Jarrige 2008, for Nausharo.

## Rerun

```text
python experiments/2026-12-22-calendar-intervals/build.py
python experiments/2026-12-22-calendar-intervals/build.py --check
```

The first command fills the counts in `labels.csv` and writes `coverage.json`. The second changes nothing and fails if either file is out of date, a label is missing, an interval is malformed or a citation has no page.
