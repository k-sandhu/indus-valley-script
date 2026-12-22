# Coverage and reproduction

13 December 2026 · [Report](REPORT.md) · [Review record](RETROSPECTIVE.md)

The study adds catalogue links, competing observations on the same objects, image measurements and exploratory comparisons. It adds **zero independently excavated inscriptions** to the existing population. We leave the master data, licence notices, earlier runs, knowledge map and generated registry unchanged. The [attempt card](../../knowledge/registry/attempts/FOUR-FRONTS-2026-12-13.json) points to the study.

## Source ledger

The logical root `data/raw/` resolves to `D:\projects\indus_valley_script\data\raw\`. The same suffix below applies to both paths. We checked the volume before acquisition. The normalized face table is `data/normalized/lipi_observed_faces.jsonl`. Existing photograph crops use `data/lipi/public/seal_images/`, physically `D:\projects\indus_valley_script\data\lipi\public\seal_images\`. Original sources retain their rights under the [redistribution policy](../../knowledge/provenance/REDISTRIBUTION.md). Images, scans, catalogue captures, search indexes, detailed object exports and illustrated HTML remain local.

| New local suffix | Files and changed coverage |
|---|---|
| `2026-12-13-four-girsu/` | [Log of 70 inputs](girsu/source-log.json), including 66 captures, three existing files and one derived index. [Fields, capacities, receipt searches and exceptions](girsu/SOURCES.md). Preserve the two seal flag versions. Use [v2](girsu/seal-links-v2.json). |
| `2026-12-13-four-oman/` | Vidale, National Museum and Aarhus catalogue captures. [Source descriptions](oman/SOURCES.md) and [checksums and measurements](oman/measurements.json). Add probable object concordance, conflicting room witnesses, eleven landmarks, scales, errors and surviving edge. |
| `2026-12-13-four-figures/` | Four new PDFs and [edition log](figures/sources.json). [Methods and negative searches](figures/SOURCES.md). Add image locators, trace windows, stroke alternatives, partner faces and proposed joins. `read.html` displays the source comparisons. |
| `2026-12-13-four-routes/` | Six catalogue and study captures in `fetch.jsonl`, three Louvre views in [witnesses](routes/witnesses-v1.json), plus `kenoyer1997.pdf` and its acquisition record. See the [chronology and search log](routes/SOURCES.md). Local `spelling-contexts.json` stores matched strings. `closure.json`, `objects.json` and `map.json` preserve the graphic inputs. `read.html` and `pair.html` display plates. |
| Existing Bisht report under `2026-10-21-town-orientations-verification/dating/` | [225 rows](routes/dholavira-index-v1.csv) align accession, stage list page and row, individual details page and entry, optional Lipi ID and method. [136 decisions](routes/register-v1.json) retain candidates and exceptions. Of 106 blank fields, 100 yield leads including four plate checks. The [audit](routes/REGISTER.md) explains why links remain provisional. |

The [archive and name output](routes/names-v1.json), [accession checks](routes/dholavira-v1.json) and [graphic inputs](routes/orders-v1.json) give the earlier local paths with SHA-256 hashes. [Janabiyah comparisons](routes/pair-v1.json) add one alternative pair query and hashes of the article and eight existing crops. These records document catalogue-level derivations. The same observation in two editions counts once.

## Check an existing copy

Run at the repository root using Python 3.13 with the data tree attached. The first command verifies the inventory, benchmark source and input digests, object joins and three private readers. The second also recalculates the 14 offline checks. Rebuilding the large private Girsu search index is optional. No command in this block contacts a server.

```text
python -B experiments/2026-12-13-four-fronts/verify.py
python -B experiments/2026-12-13-four-fronts/verify.py --replay
python -B -X utf8 experiments/2026-12-13-four-fronts/girsu/index_sources.py --check
```

The [study hashes](checks-v1.json) include dependency versions and the scripts. The [collector](routes/collect.py) reads the existing private acquisition log in check mode. The [guide generator](guide.py) needs the figure viewer first. All branches retain original outputs. New investigations require separate output paths.

## Benchmark record

The graphic-class analysis is the only fitted mapping in this study. [Prediction](routes/prediction.json), [synthetic output](routes/synthetic-v1.json), [observed output](routes/meaning-v1.json) and [exact rank calculation](routes/witnesses-v1.json) accompany the proposed readings. The test measures whether three graphic codes concentrate on round seals. It has no labels for agency, grain, portions, roles, languages or sounds. It cannot score those interpretations. The physical and archival questions have their own checks. The literal tablet comparison is in [comparisons.json](figures/comparisons.json). No confirmation sample was used.

The original scoring invocations are recorded here for provenance. To replicate in a separate copy, give each output a fresh path. Generate the local inputs with [analyse.py](routes/analyse.py) in a clean study copy. It reads the previously hashed discovery export through [study.py](../../ideas/two-sides/study.py). The spelling scan uses [names.py](routes/names.py). The two Dholavira scripts and [pair comparison](routes/kalibangan.py) read existing publications offline.

```text
python -B -m bench meaning-map --synthetic --seed 13122026 --permutations 999 --out experiments/2026-12-13-four-fronts/routes/synthetic-v1.json
python -B -m bench meaning-map --objects data/raw/2026-12-13-four-routes/objects.json --map data/raw/2026-12-13-four-routes/map.json --predictions experiments/2026-12-13-four-fronts/routes/prediction.json --seed 13122026 --permutations 9999 --out experiments/2026-12-13-four-fronts/routes/meaning-v1.json
```

For a direct review of positive and negative decisions, follow each branch’s protocol, run its checks and inspect the source images. [Verification code](verify.py) checks the current package for consistency. Formal independent reproduction remains open.
