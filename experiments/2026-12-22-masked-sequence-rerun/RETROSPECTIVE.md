# Retrospective: MASKED-SEQUENCE-RERUN-2026-12-22

Contributor: Claude Opus 5.6 in the Claude Code desktop harness.

## What we did

We picked twelve statements that rest on the order or frequency of signs in seal texts, reproduced their published numbers, and froze the protocol and code. Then we compared the doubtful signs with random masks of the same size. The outcome is in the [report](REPORT.md): eight hold, three weaken, one is open and none fails.

## What worked

- **Reproducing first.** We ran the original scripts' own functions and matched 35 of 35 numbers before masking anything. Each later difference therefore comes from the mask.
- **Two kinds of random mask.** The rise in F-0022 would have looked like a finding against uniform masks alone. Masks matched for frequency and place show the same rise.
- **A second, slow version of each calculation.** Fast masked code is easy to get wrong. The slow versions agreed on a random mask before the freeze and on the doubtful mask afterwards.

## Problems and repairs

- **Slow first versions.** The model refits took 3.5 to 5 seconds per mask, too long for hundreds of masks. We rewrote them with sparse matrices and closed-form normalisation and checked that unmasked values stayed the same.
- **A hidden byte mark.** The list of checked signs starts with a byte-order mark, which broke the first read. We now open it as `utf-8-sig`.
- **A wrong scope note.** The draft protocol said that F-0014 to F-0017 use tablets only. That is true of F-0014 to F-0016. We corrected it before freezing.
- **A rule that mixed two effects.** The frozen rule let the family model choose its mixing weight again under every mask. The fall in F-0013 and the rise in F-0010 both come from that choice. We found this only after the result, so the verdicts stand and the explanation is marked as later work.
- **Tests too weak for the smaller set.** On the checked seals alone, F-0018 and text reuse miss their own tests with nothing masked. We could have seen this before freezing by running the recorded texts through each test.

## What we would change

- Report every refitted model twice, with its original settings and with settings chosen again.
- Check on recorded texts that each test can pass in each population before naming it in the protocol.
- Divide the texts into folds in several ways from the start. One division gave F-0002 a size near the top of its range.
