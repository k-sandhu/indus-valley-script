# How the reading changed

The task was to push as far as we honestly could towards a reading. We worked by exploration, on the full Lipi export, and wrote down what each step did to the idea before it.

1. **Learn from scripts we can read.** We trained a model to tell titles from names on Sumerian, Akkadian, Egyptian and Brahmi seals, leaving one script out each time. The first run looked good and we reported that it recovered the order of title and name in all four. More seeds and other models gave different answers. The claim was partly luck. We withdrew it and did not apply the model to Indus.
2. **Follow single signs across objects.** We looked for signs that are added to a text otherwise complete. The comb stood out on tablets. The man sign, in the same place, did not, which gave us a control inside the corpus.
3. **Ask what a readable archive does.** The same search on Ur III seals and accounts found units, "from", "to" and the word for the responsible official. It also ranked two other case endings nowhere, so the method does not find every ending.
4. **Decide what the jar is.** We argued for "of", then against it, and neither argument held. The variety of signs before the jar supported "of" until the reviewer found a free Sumerian title with an even wider variety. The strong bond with the sign in front then seemed to exclude "of". The reviewer built a case where a real case ending scores just as high. A last test asked whether one name ever swaps the jar for another closing sign. The jar and the Sanskrit "of" gave the same answer. The question stays open.
5. **Have the claims attacked.** The [review](review/REVIEW.md) kept the contrast between tablets and seals and the contrast between jar and comb. It weakened the Sumerian comparison, the independence of the opening and the link with counts, and it overturned both arguments about the jar.

## Mistakes and repairs

- A progress note said that the comb follows any ending at the base rate. The pooled shares agreed by accident. Split by object, tablets and seals pull in opposite directions.
- One count was described as "all other endings" and covered 13 common ones. The report now gives the full count.
- The first parser for find spots left 738 of 845 tablets without a mound. We discarded that output and used the rule from the [tablet study](../2026-12-22-animals-and-tiers/REPORT.md).
- A final rerun of every script found one that crashed before saving its output and two whose results shifted slightly between runs. All three are fixed and give identical output twice. The completed comparison also showed that known class markers and case endings overlap.
- We tested the name pairs against an even split. The overall shares already predict most of the imbalance, and the report now uses a test that allows for that.
- We gave ivory rods as 5 of 12. That class also holds other objects. Rods alone are 5 of 7.
- The draft said that reserved objects had been left out by our code. No such step existed. The sealed objects are absent from the export, so none was read, and the report now says that.
- Five objects filed as seals have the layout of tablets. We treat them as tablets and give both counts in the [data note](DATA-UPDATE.md).

## Advice for the next attempt

Test the pattern on objects from outside the export. Another pass over the same texts can only refine the description. When a pooled rate matches a baseline, split it before believing it. Compare any proposed ending with endings whose job is known.

## Reproduction

Run from this directory with Python 3.13, NumPy, SciPy and scikit-learn. The Lipi export and the comparison corpora are local inputs.

```text
python results.py
python clitic.py
python man2.py
python layers.py
python jar_kind.py
python comb_kind.py
python swap.py
python places.py
python sumerian_control.py
```

`roles.py` writes a cache of the comparison corpora under `data/raw/2026-12-22-sign-roles/`. Random draws use fixed seeds. The verification tier is submitted.
