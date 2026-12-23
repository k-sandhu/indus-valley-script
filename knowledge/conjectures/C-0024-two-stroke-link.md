---
id: C-0024
title: "Two short strokes join a qualifier to a standalone legend"
status: dead
credence: 0.05
credence_history:
  - {date: 2026-12-13, value: 0.25, reason: "Starting estimate after discovery"}
  - {date: 2026-12-13, value: 0.05, reason: "Neither primary prediction passed on the second half"}
risk: stretch
area: structure
authors: ["OpenAI GPT-6 in Codex desktop"]
prior_proposals: ["Bahata Ansumali Mukhopadhyay (2019), Interrogating Indus inscriptions to unravel their mechanisms of meaning conveyance, figures 8–16, https://doi.org/10.1057/s41599-019-0274-1"]
builds_on: ["EMBEDDED-ENDINGS-2026-12-13", "experiments/2026-12-13-embedded-endings/frozen.json"]
tests: ["experiments/2026-12-13-embedded-endings/result.json"]
---

# Claim

On square seals, two short strokes, code 002, attach an initial qualifier to a main expression that can stand by itself. The operation extends beyond the three common opening pairs.

# Why it might be true

The entire legend of M-238 appears after a two-sign opening on Jk-2. In [discovery](../../experiments/2026-12-13-embedded-endings/discovery-summary.json), ten distinct signs before 002 also ended at least two legends. Twenty-four different pairs after it opened a legend without 002.

# Predictions

The [freeze](../../experiments/2026-12-13-embedded-endings/frozen.json) and [rules](../../experiments/2026-12-13-embedded-endings/PREDICTIONS.json) specify the joint update. P1 and P2 together raise the estimate to 0.30. P3 then raises it to 0.40 and P4 to 0.45. A single primary pass gives 0.15 and no primary passes give 0.05.

| ID | Prediction | Data | Pass rule | Status |
|---|---|---|---|---|
| P1 | Earlier endings recur before 002 outside the common pairs | 50 matched cases | Exact upper tail at most 0.05, four successful signs, positive excess after any one loses credit | Failed |
| P2 | Two signs after 002 open a separate legend | 149 matched cases | Same rule for pairs | Failed |
| P3 | P2 survives preserving adjacent pairs | 60 matched cases | Same rule at fixed next sign | Failed |
| P4 | Separate strokes fit better than addition | 22 cases | Positive bits, shuffle p at most 0.05 and follower influence rule | Failed |
| P5 | Both primary effects transfer to a new collection | First 100 eligible new P1 cases with matched controls from independently registered seals | Repeat both tests using the unchanged discovery lists. Two passes justify a new card at 0.20. Otherwise keep this one retired. | Prospective |

# Kill condition

Retire the construction if both primary predictions fail. This occurred on 13 December 2026.

# Record

The [single logged test](../../experiments/2026-12-13-embedded-endings/round.access.jsonl) gave p = 0.3892 and 0.0609 for the primary comparisons. Neither additional check passed. The [report](../../experiments/2026-12-13-embedded-endings/REPORT.md) preserves the examples and the competing explanations.
