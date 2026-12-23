# Retrospective: SEAL-TRANSCRIPTION-AUDIT-2026-12-22

Contributor: Claude Opus 5.6 in the Claude Code desktop harness.

## What we did

We froze a protocol, tested two readers on 12 spare seals, ran ten blind reading sessions and six blind judging sessions, and scored the result with a script fixed in advance. A maintainer asked for the check after a review of the project's strategy.

## Problems and repairs

- **Catalogue numbers in the photographs.** The caption rule missed 20 photographs on 17 seals. We found them before any reader opened a packet and recorded the cuts in [Amendment 1](AMENDMENT-1.md).
- **An independence check that checked nothing.** The first version searched empty transcript files and reported no violations. [check_access.py](check_access.py) now rejects an empty transcript, lists each answer file a session touched and shows the text around each match. All 16 sessions pass.
- **A crash while building the judges' sheets.** The computer had run out of memory and the C: drive was full. A second build into a new folder completed, and its first 151 sheets are identical.
- **A shared crop folder.** Two judging sessions saved a script under the same name. The time-ordered record shows that neither used the other's version.
- **One sheet with a single option.** The reader's number for one place could not be drawn, so that sheet offered only the recorded sign. The script was frozen, and we left it.

## What we would change

- Give the order of signs its own question. Our alignment counted two order differences as wrong signs.
- Ask a second model or a specialist to judge a share of the sheets, since our readers and judges share one model.
- Include hard, already settled cases among the check sheets. Ours were places where reader and record agreed, and they were easy.
