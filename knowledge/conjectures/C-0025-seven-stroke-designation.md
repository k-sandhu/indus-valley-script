---
id: C-0025
title: "Seven strokes form a fixed designation with signs 575 and 585"
status: open
credence: 0.30
credence_history:
  - {date: 2026-12-13, value: 0.30, reason: "Exploratory starting estimate after the square seal comparison"}
risk: stretch
area: numerals
authors: ["OpenAI GPT-6 in Codex desktop"]
prior_proposals: ["Bryan K. Wells (2011), p. 128, as reported in Andreas Fuls (2020), Ancient Writing and Modern Technologies – Structural Analysis of Numerical Indus Inscriptions, figures 15–17. They discuss the recurring 017 and 585 pair and numerical alternatives."]
builds_on: ["EMBEDDED-ENDINGS-2026-12-13", "NUMERAL-BEHAVIOUR-2026-10-12", "experiments/2026-11-23-physical-anchors-lothal/REPORT.md"]
tests: ["experiments/2026-12-13-embedded-endings/inspected.json (source split only)", "experiments/2026-12-13-embedded-endings/seven-exploratory.json (post-outcome)"]
---

# Claim

Seven short strokes and the following shape, 575 or 585, form a fixed designation. On the sealing M-1383 the seven belongs with 575. The same designation can recur on loads of different sizes.

# Why it might be true

In 936 square seal groups, all 17 plain short groups directly before these two signs have seven strokes. [M-728 and M-1138](../../experiments/2026-12-13-embedded-endings/SOURCES.md) differ only in the next sign. A standard lot of seven can explain this regularity too. The [frequency comparison](../../experiments/2026-12-13-embedded-endings/frequency-sensitivity.json) was chosen after inspection. The [shots record](../../experiments/2026-12-13-embedded-endings/inspected.json) covers the split on which we developed the claim. No independent test of it has run.

# Predictions

Freeze a source list and object order before opening new plates. Require two readers to agree on tall and short strokes, direction and the following shape. Group aliases and copies by seal die and complete text. Use one impression per group for P1. Have a separate team count intact contents without seeing the inscriptions for P2. Use distinct assemblages for the two predictions.

| ID | Prediction | Data | Pass rule | Effect on credence | Status |
|---|---|---|---|---|---|
| P1 | Seven dominates the short groups in the same position | First 20 new square seal groups with a plain short group immediately before 575 or 585 | At least 18 of 20 have seven, with at least three observations of each following shape | 0.40 on pass, 0.10 on failure. Inadequate representation leaves 0.30. | Prospective |
| P2 | The same text covers different loads | First three independent pairs of intact firing containers within workshops, each pair carrying the same die impression with the seven and 575 | At least two pairs differ in verified bangle count by two or more | 0.60 on pass, 0.15 on failure, replacing the P1 estimate unless killed | Prospective |

# Kill condition

Abandon the reading if at most ten of the 20 qualifying groups contain seven, or if three independent matched pairs differing only by one extra preceding tall stroke each show exactly ten additional bangles on the marked vessel. In either case reduce credence to 0.02.

# Record

13 December 2026. The [post-outcome comparison](../../experiments/2026-12-13-embedded-endings/REPORT.md) motivates the starting estimate. The [physical audit](../../experiments/2026-11-23-physical-anchors-lothal/REPORT.md) verifies the type of vessel and leaves the number of bangles unresolved.
