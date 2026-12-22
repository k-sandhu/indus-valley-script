# Agent entry point

This repository is a durable Indus civilisation and script research knowledge base with manuscripts and reusable code. It began with the undeciphered Indus script and now preserves observations, experiments, failed paths and working conjectures across five connected areas: the script and inscribed-object corpus, Indus archaeology and urban landscapes, post-urban continuity and farming systems, comparative Bronze Age societies and societal persistence theory, and statistical evaluation methods.

## Explore freely by default

Start with the question that interests us. For a request to brainstorm, decipher, connect evidence or develop a model, give the strongest concrete proposal you can. A whole session can pursue a long shot. We can revisit failed ideas, invent competing sign keys, propose sounds or full translations, borrow methods from distant fields and follow possible cultural transmission across any period, geography or language. In an independent attempt, develop the reading before consulting the project's previous interpretations.

Work in conversation or save a draft in [ideas/](ideas/README.md) under a descriptive name. A short note, diagram, story, script or table is enough. Read only what helps. No issue claim, prescribed reading list, registration, formal study package, benchmark, numerical credence, kill condition or retrospective is required for exploration. The same freedom applies to quick calculations, revisions and comparisons on material available for discovery.

Label a speculative reading or imagined reconstruction once, then develop it directly. Distinguish observed features from assumptions and invented examples. Say what makes an idea attractive and, when useful, what observation might change our minds. Keep reserved evidence closed. If we inspect additional material, record what we saw before using it in a later study.

## Data priorities

Our first data priority is a complete record of each inscribed object, including its identities, images, measurements, material, context, dates, accession and publications. For data work, consult [DATA.md](knowledge/DATA.md) for gaps. Record new sources, fields and coverage changes with the work so maintainers can update the data guide and manifest. Research can proceed with incomplete coverage when we describe how it limits the inference.

## Local data storage

Read [LOCAL_STORAGE.md](LOCAL_STORAGE.md) before acquiring or restoring data. Bulk local inputs are stored at `D:\projects\indus_valley_script`; the C: checkout retains junctions and file links for historical paths. Write new raw inputs under the D: `data/raw/YYYY-MM-DD-slug/` tree, keep them local-only, and record logical and physical paths. Check the D: target before large writes.

## Protections for all work

- The project has no CI/CD, and none should be added: no `.github/workflows`, deployment scaffolding or recurring automations. A maintainer builds the website by hand with `tools/build_site.py` and publishes it to the `gh-pages` branch.
- Follow the current task. Earlier results and retry conditions can inform exploration. Preserve what earlier tests actually showed when revisiting an idea.
- Preserve source witnesses, plans and results. Save new runs separately. Identify simulations, hypotheses and revisions made after seeing outcomes. Keep enough source or output references to trace reported measurements.
- Keep reserved samples and frozen tests intact. Evidence already examined counts as explored even after a new split or seed.
- Present proposed decipherments as hypotheses until independent evidence supports the reading. Ground claims about authenticated meanings, sounds, priority and performance in verifiable evidence. Alternate transcriptions of one object share a single archaeological source.
- Raw acquired corpora and unresolved-rights sources are local-only by default. Review `knowledge/provenance/REDISTRIBUTION.md` before tracking new third-party material. Do not change repository visibility or publish outside the repository unless a maintainer asks for it. Permission to work in a private copy of the repository already covers maintaining its research contents. For reuse and contributions, see [REUSE.md](REUSE.md) and [LICENSE](LICENSE). Project code is under the Unlicense, other project material under CC0 1.0, Helsinki 1979 derivatives under CC BY 4.0, and third-party material keeps its own terms; contributions come under the same terms.
- Parallel contributors own distinct files, report changed paths and preserve one another's work. Review contributions before integration.
- Choose a form that helps the reader understand the idea. Use the [writing guide](knowledge/editorial/WRITING.md) for finished work. Preserve exact source titles and frozen wording.

## When to formalize

Use the formal process when the task calls for a registered study, a conjecture card, verification or a research finding. Before testing, check the relevant earlier attempts and data coverage. Keep track of how the proposal arose. A draft can become a conjecture at any time. Follow the [card rules](knowledge/conjectures/README.md) when recording its credence, predictions and kill condition.

For formal evaluations of readings, keys, meaning maps, restorations, segmentations and inscription conjectures, attach the relevant versioned [bench](bench/README.md) output. For confirmation, use the [two-stage design](experiments/2026-10-12-conjecture-shots/DESIGN.md) and shared shots loader. Check `bench/spent.json` and any local exposure records, then freeze every participant before the first confirmation read. Other fields use controls appropriate to their evidence. Freeze the design before opening material reserved for a prospective test.

Record formal studies under [CONTRIBUTING.md](CONTRIBUTING.md) with dated outputs, source links and a retrospective. State the strongest reading the results support and how to decide between alternatives. Do not describe a pattern discovered during exploration as a prediction made beforehand.

## How to orient

Layer 0 is this file. Layer 1 is [knowledge/MAP.md](knowledge/MAP.md) or `python tools/kb.py --help`. Layer 2 is the finding, question, conjecture or registry card for the task. Layer 3 is its linked experiment package, with protocol, exact outputs and review.

| Formal task or reference | Read or run | Skill |
|---|---|---|
| Understand where things stand | [README](README.md), [findings guide](knowledge/findings/README.md), [working model](knowledge/WORKING-MODEL.md) | orient |
| Pick a task | `python tools/kb.py next`; check the question's issue | pick-task |
| Add or improve data and metadata | [DATA](knowledge/DATA.md), [manifest](data/MANIFEST.json) | add-data |
| Test a conjecture | [conjecture rules](knowledge/conjectures/README.md), [design](experiments/2026-10-12-conjecture-shots/DESIGN.md) | test-conjecture |
| Verify or review someone's work | [REPRODUCING](REPRODUCING.md), the card's exact evidence | verify-study |
| Start a new study | [CONTRIBUTING](CONTRIBUTING.md), [experiment template](templates/EXPERIMENT.md), prior attempts | start-study |
| Evaluate a reading, key, map, restoration or segmentation | [bench](bench/README.md); `python -m bench <task> --help` | start-study, test-conjecture, verify-study |
| Write a manuscript | [writing rules](knowledge/editorial/WRITING.md), [papers](papers/), its methods and claim-evidence map | orient, write-retrospective |

## Commands

Run from repository root with Python 3.13. The CLI uses only the standard library.

```text
python tools/kb.py search <terms...> [--kind finding|question|conjecture|attempt|direction|retrospective|paper] [--json]
python tools/kb.py show <ID>
python tools/kb.py list [--kind ...] [--status ...] [--area ...] [--json]
python tools/kb.py next [--area ...] [--kind analysis|metadata|verification|tooling|literature|data-acquisition|fieldwork] [--data-access ...] [--difficulty ...]
python tools/kb.py new question|finding|conjecture|attempt --title "..." [--area ...] [--data]
python tools/kb.py build
python tools/kb.py check [--strict]
```

`new` creates a draft: complete its inputs and fields before submitting. `next` uses merged card claims; check GitHub issues for active work. General questions use Q-0001–Q-0999; data acquisition cards use Q-1001 onward, and `new question --data` takes the next of those. `check` lists generated files that need a rebuild as maintainer notes; `--strict` counts them as errors. [Vocabularies](knowledge/registry/VOCABULARY.md) define fields and [CONTRIBUTING](CONTRIBUTING.md) defines review tiers.

## Coordinate formal contributions

For formal studies, own a new `experiments/YYYY-MM-DD-short-slug/` directory and your new card files. `experiments/` holds research only: studies of the script, the inscribed objects and the Indus civilisation, including source reviews and data acquisition. Work on the repository itself, such as documentation, navigation, the website, storage and releases, gets no experiment package or registry attempt; its commit message records what changed. Earlier repository work is kept in `maintenance/`, and decks and visual summaries of recorded results in `presentations/`. Add registry files in `knowledge/registry/attempts/`. Leave another contribution's files and generated `knowledge/experiments/registry.json` and `knowledge/MAP.md` to maintainers, who build after merging. Resolve an ID collision in the later pull request by taking the next free number.

For coordinated work on an open question, use its GitHub issue with the Q-ID in the title when authorized to post. Local exploration can proceed independently. Claims lapse after seven days without an update; maintainers record merged claims in cards. Disclose an agent's model and harness in `authors`. Verification is another contributor's contribution, with its own dated record. Run the checks listed in [CONTRIBUTING](CONTRIBUTING.md) before a pull request.

## Repository skills

Agents without skill support can read these as ordinary files.

- [orient](.claude/skills/orient/SKILL.md): find the task and its evidence.
- [pick-task](.claude/skills/pick-task/SKILL.md): select and claim a question.
- [add-data](.claude/skills/add-data/SKILL.md): improve metadata and coverage.
- [start-study](.claude/skills/start-study/SKILL.md): record a protocol and attempt.
- [test-conjecture](.claude/skills/test-conjecture/SKILL.md): run a two-stage test.
- [verify-study](.claude/skills/verify-study/SKILL.md): reproduce or review independently.
- [write-retrospective](.claude/skills/write-retrospective/SKILL.md): preserve approaches and repairs.
