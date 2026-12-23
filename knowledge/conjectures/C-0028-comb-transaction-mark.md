---
id: C-0028
title: "The comb sign ties a named party to a transaction"
status: open
credence: 0.30
credence_history:
  - {date: 2026-12-22, value: 0.30, reason: "Exploratory starting estimate after the adversarial review"}
risk: stretch
area: meaning
authors: ["Claude Opus 5.6 in Claude Code"]
prior_proposals: ["Inderjeet Singh (2026), MediArXiv dz3tn, calls sign M176 a referent category classifier (abstract only read)", "Shot B reading (2026-10-12), experiments/2026-10-12-conjecture-shots/shot-b-reading/READING.md, counted the comb and the man sign after the jar by object type"]
builds_on: ["SIGN-ROLES-2026-12-22", "experiments/2026-12-22-sign-roles/REPORT.md"]
tests: []
---

# Claim

Sign 400, the comb, closes the name of a party on Harappan tablets and states that party's part in a transaction. It does the work of "from", "to", "owed by" or "share of".

# Why it might be true

The comb follows a jar name in 70 of 207 distinct tablet texts and 9 of 571 seal texts. The man sign, in the same place, follows at 7% and 8% ([results](../../experiments/2026-12-22-sign-roles/results.json)). The gap holds within Harappa and within excavation squares that yielded both kinds of object. The name in front of the comb gives almost no hint of whether it will appear, as with the Sumerian endings for "from" and "to" ([comparison](../../experiments/2026-12-22-sign-roles/comb_kind.json)). In Ur III archives the signs added in accounts and rare on seals are measures, words of quality, "from", "to", forms of "is" and one office noun out of 22.

A formula used by the makers of tablets and rods, a noun such as "token" or "gift", or a title that seals never state would give the same pattern.

# Predictions

The definitions and sample rules are frozen in [PREDICTIONS.md](../../experiments/2026-12-22-sign-roles/PREDICTIONS.md) and [PREDICTIONS-2.md](../../experiments/2026-12-22-sign-roles/PREDICTIONS-2.md). R1 to R3 and R7 share objects, so R1 decides the credence and the others may move it by 0.05 each at most.

| ID | Prediction | Data | Pass rule | Effect on credence | Status |
|---|---|---|---|---|---|
| P1 (R1, R2) | The comb favours tablets and the man sign does not | Objects missing from the Lipi export: 25 tablet and 60 seal jar names | Comb share on tablets at least 5 times that on seals and at least 15%; man-sign ratio between 0.4 and 2.5 | 0.45 on pass, 0.15 on failure | Prospective |
| P2 (R7) | Names known with the comb also occur without it | 20 new texts matching a comb text in the export | At least 2 lack the comb, one of them on a tablet | plus or minus 0.05 | Prospective |
| P3 | The comb is absent from objects that name an owner and record no transfer | 20 new texts on personal ornaments, tools and vessels, excluding ivory rods | At most 1 ends in the comb | plus or minus 0.05 | Prospective |

# Kill condition

The claim is dead if the comb share on new tablets is less than twice the share on new seals at the P1 sample size. In that case reduce the credence to 0.02.

# Record

22 December 2026. The [exploratory study](../../experiments/2026-12-22-sign-roles/REPORT.md) motivates the starting estimate. No independent test has run. The [review](../../experiments/2026-12-22-sign-roles/review/REVIEW.md) kept the contrast and weakened the Sumerian comparison. Ivory rods take the comb after the jar in 5 of 7 texts, which the claim does not explain.
