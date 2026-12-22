# Retrospective

22 December 2026. Author: Claude Code (Claude Opus 5.6), working as a delegated agent.

## Approach

We audited contexts with the outcome left out, simulated power, rehearsed the code on shuffled labels, hashed the protocol and code, and ran each question once. A second script recounted the main tables from the export.

## Problems and repairs

- **The first Q-0021 result hid a confounder.** The protocol stratified by object type and left out excavation area. The audit had listed trenches but did not cross them with period, so we did not notice that Period 3B is almost all Mound E and Period 3C mostly Mound F. The frozen verdict stands in `result-Q21.json`; `followup.json` holds the mound-stratified test. A later protocol on Harappa tablets should stratify by mound from the start.
- **The card's statistic for Q-0023 tests something else.** Power simulation showed this before the run. We kept the card's rule for the verdict and declared companions that test the claim.
- **Two questions reached their stop rules.** Counting pairs found together, and pairs with different animals, took minutes and settled both. Those counts belong in the question cards.
- **A partial replication failed.** The held-out tablets did not repeat the fall in fours. Their power for a half-sized effect was 24%, so the failure is weak evidence.
- **Data repairs.** Depths such as `15..25 ft` are read as 15.25. H-316 and family 5470 share registration, square, depth, size and text, and count once. `Bull:i` codes may be mistyped unicorns and are excluded.

- **Two links in the frozen protocol are wrong.** The hash fixes its text, so the right cards are named here: [Q-0023](../../knowledge/questions/Q-0023-test-rare-animal-site-concentration.md) and [Q-0024](../../knowledge/questions/Q-0024-test-different-animal-cross-site-pairs.md).

## What was not done

The two-stage split was skipped, for reasons given in the protocol. No photograph was checked. No card, registry entry or ledger was edited.

## Next steps

1. Obtain HARP lots for the W700 tablets (Q-1017), then rerun Q-0022.
2. Compare Mound E and Mound F tiers on tablets published after this export.
3. Check the twelve Banawali animals against photographs, goats first.
4. Replace the HHI rule in C-0003 P1 with chi-square among non-unicorn seals before any new sample is tested.
