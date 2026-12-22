# How closely do weights from different Indus towns match?

Two surviving cuboid weights from different towns, assigned the same nominal size, agreed within 5% in **65.8%** of substitutions when we gave each town pair equal weight. Substitutions within the same town agreed in **67.3%**. The objects cluster around common mass levels, but individual pairs often differ appreciably. Our prediction that four substitutions in five would meet the 5% tolerance failed. At a 10% tolerance, agreement across towns reached 81.0%. [Frozen protocol](PROTOCOL.md) · [Exact counts and decision](results-v1.json#/analyses/0/summary)

| Largest permissible difference | Across towns | Within the same town | Uniform log masses in the same size class |
|---|---:|---:|---:|
| 2% | 42.4% | 43.3% | 5.6% |
| 5% | 65.8% | 67.3% | 13.6% |
| 10% | 81.0% | 81.2% | 25.6% |

We used one identified catalogue series per town from Richard Sproat's compilation. Of 1,154 source rows, 482 belonged to the four series and 356 passed the object and mass rules. These comprise 174 weights from Mohenjo-daro, 136 from Harappa, 27 from Chanhu-daro and 19 from Lothal. Two Lothal objects shared a level for which we required three specimens per town. The other 354 supplied 8,584 cross-town pairs in 27 comparisons of towns at a particular size. Sites, objects and archaeological contexts recur across pairs. These percentages describe the collections. [Source record](sources.json) · [Selection counts](results-v1.json#/analyses/0/coverage_rows)

For example, at the nominal 13.7 g level we compared 48 weights from Mohenjo-daro with 25 from Harappa, eight from Chanhu-daro and three from Lothal. Within each comparison we counted every pair, using the lighter object's mass as the denominator. We then averaged size classes within each town pair and gave the six town pairs equal weight. Simply pooling all pairs would give 6,124 matches out of 8,584, or 71.3%, and give the larger excavated series much more influence. [Cell counts](results-v1.json#/analyses/0/cells)

| Towns compared | Shared levels | Within 5% across towns | Within 5% locally at those levels |
|---|---:|---:|---:|
| Chanhu-daro and Harappa | 5 | 58.7% | 60.3% |
| Chanhu-daro and Lothal | 4 | 66.7% | 61.7% |
| Chanhu-daro and Mohenjo-daro | 5 | 61.5% | 65.6% |
| Harappa and Lothal | 4 | 65.3% | 70.2% |
| Harappa and Mohenjo-daro | 5 | 73.0% | 72.9% |
| Lothal and Mohenjo-daro | 4 | 69.6% | 73.0% |

We assigned weights to five doubling levels centred on 3.425, 6.85, 13.7, 27.4 and 54.8 g. A weight anywhere in the intervening half-octave on either side of a centre qualified. This gives a testable rule where the maker's intended denomination is unknown. One printed counterexample shows its cost. Lothal specimen 13 weighs 8.5753 g. We assigned it to 6.85 g, whereas Rao discussed it among specimens that might follow a different series. A failed substitution can therefore reflect a different denomination, damage or the original adjustment of the stone. Our tolerance of 5% describes a mass difference one can measure today. [Rao, pp. 562–563](https://archive.org/details/masi78lothalaharappanporttownraos.r.part2_531_D) · [Source audit](SOURCE-AUDIT.md)

## How much does the sample matter?

Moving the anchor from 13.7 to 13.0 g left the 5% match rate at 65.8%. Moving it to 14.4 g raised the rate to 66.1%. Omitting one town at a time gave 63.6–69.3%. These checks still include objects with chips and objects whose condition the compilation leaves unstated. [Anchor and town sensitivities](results-v1.json#/analyses)

Restricting the comparison to explicitly good, perfect or undamaged specimens gave **30.9% across towns and 52.9% locally**. Harappa supplies no condition label for its 136 eligible weights, and Lothal supplies only one size class with three qualifying weights. None of the 27 comparisons between those three Lothal stones and nine from Mohenjo-daro fell within 5%. That one size class represents the entire Lothal–Mohenjo-daro comparison after restriction. A check added after scoring held the six surviving town-and-size comparisons fixed and restored all conditions. Cross-town agreement then reached 44.2%. Both which comparisons survive and which objects survive within them change the answer. The all-condition result cannot establish how well an undamaged merchant's set worked. [Restricted counts](results-v1.json#/analyses/1/cells) · [Post-outcome comparison](verification-v1.json)

## What the excavation tables say

All twelve masses in our fixed source check agree with print. Vats gives **8409** for the 14.1 g weight transcribed as **8499**. Correcting this identifier causes no collision and changes no comparison. The Lothal weights come from Rao's Table XVIII on p. 563. Table XIX concerns a different group of objects. Hall's 36 Boston cube weights appear in Table IV on p. 247 of the 1943 Chanhu-daro report. The compilation cites a different year and table. Hall records a second weighing at MIT, then explains that Hemmy's table uses those results. The two tables preserve a common measurement. [Twelve source checks and locators](SOURCE-AUDIT.md) · [Arithmetic verification](verification-v1.json)

Sproat had already compared site means around several nominal masses. The [earlier project study](../2026-10-06-weight-metrology/REPORT.md) estimated the scale and its dispersion at Dholavira. The present result answers what happens when one object stands in for another. The strongest reading we can support is that four towns shared recognisable sizes, while precision depended on which stones were brought together. Hall documented weights and copper scale pans in one Chanhu-daro workshop. We propose that craftspeople kept more closely calibrated weights together in individual kits. A test on unopened, independently dated workshop deposits can decide whether stones within a kit agree more closely than comparable stones elsewhere in the same town. [Workshop-kit conjecture and kill condition](../../knowledge/conjectures/C-0023-workshop-weight-kits.md)
