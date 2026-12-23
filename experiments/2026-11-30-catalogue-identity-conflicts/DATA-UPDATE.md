# Data update and reproduction

The October CISI table remains the baseline. The local overlay records resolved FC numbers, excavation registrations and museum numbers. A separate ledger records the excavation-witness decisions. Use the witness ledger for physical links and use the scan readings for assertions about what CISI printed. The new link and the candidate can be added to the object crosswalk without changing the earlier transcription. Coverage changes for Q-1006 and Q-1013 are in [summary-v1.json](summary-v1.json).

The logical local directory is `data/raw/2026-11-30-catalogue-identity-conflicts/`. Its physical directory is `D:\projects\indus_valley_script\data\raw\2026-11-30-catalogue-identity-conflicts\`. The inputs are the original scans and prior tables, whose paths and hashes are in the summary. The decision files are `page-readings-v1.csv`, `printed-witness-v1.csv` and `crop-locators-v1.txt`. The derived files are `queue-v1.json`, `assertions-v1.json` and the local crops. Coordinates are the row's approximate vertical centre on the 70% overview, converted to pixels in the original page render. The printed page numbers and excavation catalogue numbers in the witness ledger locate the original rows.

Run from the checkout root:

```text
python experiments/2026-11-30-catalogue-identity-conflicts/review.py verify
```

`review.py select` generates the queue on a local copy where it does not already exist. `review.py freeze` writes the aggregate and the derived local assertions from the decision files and refuses to overwrite completed outputs. `render_crops.py` regenerates the CISI case crops using Pillow and the October package's page renders. Replay verifies queue selection, locator coverage, reader-to-decision agreement, prior match status, object counts and input hashes. Visual judgments can be checked separately against the scans.

CISI scans and detailed derivatives stay local pending rights clarification. Nitin Stephen Koshy's *Indus script: seal catalogues and text-structure analysis* (2026) supplied table locators during review under CC BY 4.0. [Pinned transcription](https://github.com/epachayan/indus-script/tree/5c14a01f44296a01256a34e7e5e9fd82d9a67f)
