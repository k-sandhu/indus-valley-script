---
id: C-0029
title: "The jar is fixed to the name and the comb is added for the occasion"
status: open
credence: 0.55
credence_history:
  - {date: 2026-12-22, value: 0.55, reason: "Exploratory starting estimate after the adversarial review"}
risk: safe
area: structure
authors: ["Claude Opus 5.6 in Claude Code"]
prior_proposals: ["Iravatham Mahadevan (1982), Terminal Ideograms in the Indus Script, is reported to stress the tie between closing signs and what precedes them. We have not read the text."]
builds_on: ["SIGN-ROLES-2026-12-22", "experiments/2026-12-22-sign-roles/REPORT.md"]
tests: []
---

# Claim

Two common closing signs do different work. Sign 740, the jar, stays with a given name wherever that name is written, on seals and on tablets. Sign 400, the comb, joins the same name in some texts and is absent in others.

# Why it might be true

On the same 459 tablet texts the sign in front accounts for 0.57 of the variation in whether the jar appears and 0.11 for the comb ([review](../../experiments/2026-12-22-sign-roles/review/REVIEW.md)). Names that take the jar are found with another closing sign in 3.1% of cases and bare in 1.3% ([swap test](../../experiments/2026-12-22-sign-roles/swap.json)). About 22% of comb names also occur without the comb.

The claim leaves the meaning of the jar open. It can be "of", a class marker, part of the name or a free title. The Sanskrit ending for "of" is just as steady on Brahmi seals.

# Predictions

| ID | Prediction | Data | Pass rule | Effect on credence | Status |
|---|---|---|---|---|---|
| P1 (R6) | A name known with the jar keeps it | 20 new texts of three or more signs that match a jar name in the export with or without the jar ([rule](../../experiments/2026-12-22-sign-roles/PREDICTIONS-2.md)) | At most 1 in 20 lacks the jar | 0.70 on pass, 0.15 on failure | Prospective |
| P2 (R7) | A name known with the comb often occurs without it | 20 new texts that match a comb text in the export with or without the comb | At least 2 lack the comb, one of them on a tablet | plus or minus 0.10 after P1 | Prospective |
| P3 | A name keeps the jar when it moves from a seal to a tablet | 15 new names of two or more signs found on both kinds of object, at least one with the jar | At least 14 have the jar on both | plus or minus 0.05 after P1 | Prospective |

# Kill condition

The claim is dead if at least 1 in 5 of the matching texts in P1 lack the jar. In that case reduce the credence to 0.02.

# Record

22 December 2026. The [exploratory study](../../experiments/2026-12-22-sign-roles/REPORT.md) first drew a stronger conclusion, that the jar is not a case ending. The review showed that this does not follow. No independent test has run.
