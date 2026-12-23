# Reproduction

Run from the repository root with Python 3.13 and PyMuPDF 1.28.0, python-docx 1.2.0 and pdfplumber 0.11.10. The [source manifest](source-manifest.json) gives acquisition URLs, byte hashes and source locators. Put restricted publications and detailed extraction results in the D: directory. The commands use a fresh tracked-output directory and local extraction filename on each rerun.

```powershell
$run = 'experiments/2026-11-30-farming-deposits'
$raw = 'D:/projects/indus_valley_script/data/raw/2026-11-30-farming-deposits'
python -X utf8 "$run/analyze.py" $raw "$run/run-reproduction" --label run-reproduction
python -X utf8 "$run/verify.py" $raw "$run/run-reproduction/verification.json" --label run-reproduction
```

[Protocol](PROTOCOL.md), [coding rules](CODING.md), [source eligibility](ELIGIBILITY.md), [report](REPORT.md), [coverage](DATA-UPDATE.md) and [work record](RETROSPECTIVE.md). Reported results use [run-v3](run-v3/summary.json).


