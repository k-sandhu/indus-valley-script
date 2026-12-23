---
id: "F-0026"
title: "Most seal texts that recur are found at more than one site"
status_class: "frozen-evaluation"
area: "seals"
date: "2026-10-12"
registry_ids: ["SEAL-TEXT-IDENTITY-LOCALITY-2026-10-12"]
evidence: ["experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json#/eligible_seal_objects", "experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json#/shared_texts", "experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json#/seal_objects_in_shared_texts", "experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json#/shared_texts_spanning_sites/all"]
population: "1,430 complete single-line seals from named South Asian sites, one face per family"
authors: ["Codex CLI (GPT-6.1-Sol)"]
---

# Finding

Among 1,430 eligible seals, 65 texts occur on more than one seal, covering 174 seals, and 41 of these recurring texts occur at more than one site.

# Evidence

- [experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json](../../experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json), JSON field `/eligible_seal_objects`.
- [experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json](../../experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json), JSON field `/shared_texts`.
- [experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json](../../experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json), JSON field `/seal_objects_in_shared_texts`.
- [experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json](../../experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json), JSON field `/shared_texts_spanning_sites/all`.

# Scope

Recurrence is exact identity of a text of at least two signs, using the selected sign codes and one face per object. Eligible seals are complete, single-line and from named South Asian sites. Sites and motifs come from catalogues. A sensitivity analysis with second faces and merged variants is separate.

On 22 December 2026 we [repeated this with doubtful signs left out](../../experiments/2026-12-22-masked-sequence-rerun/REPORT.md): the 359 signs on 957 seals that a blind photograph check had rejected or left open. Among the 1,161 seals with no such sign, 55 texts recur and 35 of them occur at more than one site, so the result holds.
