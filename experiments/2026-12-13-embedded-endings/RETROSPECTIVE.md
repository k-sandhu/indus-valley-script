# How the reading changed

We approached the inscriptions as a collection of repeated expressions. The [plan](PLAN.md) allowed discovery in either direction and one frozen test. We read the prior summaries and checked [earlier failures](../2026-10-11-two-approaches/grammar/RETROSPECTIVE.md) and [work on sign structure](../2026-10-12-structure-first/RETROSPECTIVE.md). A shared split protects the second half from this fit. It cannot undo earlier study of the material.

Our first discovery call checked the schema and the Ur exclusions. The second made a local extract for repeated exploration. We tried different definitions of an ending, compared 002 with other candidates, counted complete shorter expressions and considered whether successive stroke groups add. The strongest examples suggested a general link between two expressions. Both the excess of previous endings and the excess of new beginnings weakened on the [single second-half calculation](result.json). This ended [the first reading](../../knowledge/conjectures/C-0024-two-stroke-link.md).

The photograph check recovered an older view of M-1777. The Lipi index lacks that view, but the town project held Mackay's plate volume. The excavation table supplied the cross-reference. The two H-512 photographs conflict even in print. An older concordance supports one of them. We kept the export and added an omission check before freezing. [Source details](SOURCES.md).

The second pass began when we noticed seven short strokes next to two related-looking shapes on the seals. The recurrence extends to a sealing on a bangle firing container. We read the [earlier source audit](../2026-11-23-physical-anchors-lothal/RETROSPECTIVE.md) and tested how exceptional the association was in the recorded texts. The first comparison frequently found two groups with the same count in shuffled data. Inspection of the frequencies showed that two dominates the pool. The [second calculation](frequency-sensitivity.json) accounts for unequal prevalence. We report both because the question changed. Checking the proposed value five for an angle then showed how much depended on assuming that inscriptions with identical surroundings have equal totals.

## Reproduction

Run at the repository root with Python 3.13.5. [Discovery](discovery-summary.json) records NumPy and [the source manifest](sources.json) records PyMuPDF. Base checkout 82521025e90485d0ee5a41b06aa9dc4f14391eda. OpenAI GPT-6 in Codex desktop performed the analysis, with parallel source, protocol and arithmetic checks. The verification tier is submitted.

These are the original commands. For replay copy the scripts, template, plans and prediction file into a **new dated directory** with a matching empty local storage directory. Set the path variable accordingly. Keep the seed unchanged. Timestamps and absolute paths will differ. Do not invoke the scorer on the saved round. The study loader writes derived local extracts under the directory name of the package.

```powershell
$p='experiments/2026-12-13-embedded-endings'
$env:PYTHONPATH=(Get-Location).Path
$env:PYTHONUTF8='1'
python -m bench shots --synthetic --out "$p/shots-synthetic.json"
python "$p/prepare.py"
python -m bench shots --action create --ledger "$p/ledger.json" --seed 2026-12-13-embedded-endings --split "$p/round.json" --out "$p/created.json"
python "$p/sample.py"
python "$p/discovery.py"
python -m bench shots --action register --split "$p/round.json" --ledger "$p/ledger.json" --shot embedding --predictions "$p/PREDICTIONS.json" --out "$p/registered.json"
python -m bench shots --action freeze --split "$p/round.json" --ledger "$p/ledger.json" --shot embedding --artifact "$p/construction.py" --artifact "$p/sample.py" --artifact "$p/discovery.py" --artifact "$p/discovery-log.json" --artifact "$p/discovery-summary.json" --artifact "$p/PLAN.md" --artifact "$p/PROTOCOL.md" --artifact "experiments/2026-10-12-structure-first/step1-signs/sign_components_v1.tsv" --out "$p/frozen.json"
python "$p/construction.py"
python -m bench shots --action inspect --split "$p/round.json" --ledger "$p/ledger.json" --out "$p/inspected.json"
python "$p/seven.py"
python "$p/rarity.py"
python "$p/substitution.py"
python "$p/guide.py"
python "$p/verify.py"
python "$p/crosscheck.py"
python tools/kb.py check
python tools/review_prose.py --path "$p" --no-write
python tools/verify_knowledge_repo.py --output "$p/repository-check.json"
```

The separate schema call was a discovery-only inspection and is unnecessary on replay. [The checks](checks.json) recompute exact tails with integer counts, compare all exposure and freeze records, recount the seven-stroke examples, check the permutation histograms and verify the exact probabilities by successive draws. The browser check opened all five comparisons in headless Chrome at widths 1190 and 385 pixels, toggled the marks and checked image loads and page width. No new plates outside the existing studies were reserved or unsealed.

The [separate tally calculation](tally-checks.json) reproduced all 49,999 draws' combined upper-tail result for P4 with and without H-512. It also checked the exact shorter legends and substitutions. The knowledge check passed with 713 items, one existing lapsed claim and two generated files awaiting the maintainer build. The prose flags concern paths. The [repository check](repository-check.json) reports four broken links outside this contribution, three in the November restoration package and one in the October release history.

## Maintainer notes

The [ledger](ledger.json) contains the recorded use of the closing and restart statistics under split 931805e36e4bf3468dded22aba512751ea1b2c60d5896aa14230f56a236165f9. Record the later exploratory uses of short-group concentration before 575 and 585 and of 900 substitution as prior exposure on the same input. The package proposes the [two object metadata updates](SOURCES.md) and two cards. Generated navigation, public releases and the shared ledger remain unchanged.
