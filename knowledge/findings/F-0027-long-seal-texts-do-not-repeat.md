---
id: "F-0027"
title: "Long seal texts do not repeat"
status_class: "frozen-evaluation"
area: "seals"
date: "2026-10-12"
registry_ids: ["SEAL-TEXT-IDENTITY-LOCALITY-2026-10-12"]
evidence: ["experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json#/S3_whole_text_reuse/by_length"]
population: "445 eligible seals with six or more signs"
authors: ["Codex CLI (GPT-6.1-Sol)"]
---

# Finding

No two of the 445 seals with six or more signs shared their complete text.

# Evidence

- [experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json](../../experiments/2026-10-12-seal-text-identity/run-2026-10-12/summary.json), JSON field `/S3_whole_text_reuse/by_length`.

# Scope

The count uses exact identity of complete texts among single-line seals from named sites, one face per object. It covers the recorded corpus and selected faces, not damaged texts or unselected second faces.

On 22 December 2026 we [repeated this with doubtful signs left out](../../experiments/2026-12-22-masked-sequence-rerun/REPORT.md): the 359 signs on 957 seals that a blind photograph check had rejected or left open. None of the 326 long seals with no such sign shares its text with another. Six pairs agree wherever both texts are certain, against 0 to 9 when random signs are left out, so the rerun counts this finding as open. No reading by the photograph judges makes any of the six pairs the same.
