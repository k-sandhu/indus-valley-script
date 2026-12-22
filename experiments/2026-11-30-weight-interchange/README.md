# Four-town balance-weight comparison

The [report](REPORT.md) gives substitution rates for four excavated weight series. The [protocol](PROTOCOL.md) and its [digest](PROTOCOL.sha256) precede the first comparison. [Source checks](SOURCE-AUDIT.md) and the [source manifest](sources.json) identify the measured columns and the catalogues' overlapping tables.

## Reproduce the calculation

Use Python 3.13 from the repository root. The computation uses the standard library. Download the XML once under the logical path below, or supply an identical file with `compare.py --xml`. The script checks its SHA-256 before parsing. The verification script reads the logical path. Both commands require a new output filename and leave earlier results intact.

```powershell
$rawWeights = 'data/raw/2026-11-30-weight-interchange'
New-Item -ItemType Directory -Force $rawWeights | Out-Null
if (!(Test-Path "$rawWeights/weights.xml")) {
    Invoke-WebRequest 'https://richardsproat.com/indus_weights/weights.xml' -OutFile "$rawWeights/weights.xml"
}
$study = 'experiments/2026-11-30-weight-interchange'
python "$study/compare.py" --out "$rawWeights/comparison-replay.json"
python "$study/verify.py" --out "$rawWeights/verification-replay.json"
```

Compare the replay with [results-v1.json](results-v1.json) as parsed JSON. The [second calculation](verify.py) checks the published results directly against the XML. The [verification record](verification-v1.json) gives input and code hashes. The replay requires no access to archaeological images. Repeating the visual checks requires the scans at the locators in the source manifest.

## Coverage for the data register

Two new local files are the 1,154-row source XML and the eight-page Vats extract. Four identified tables contain 482 source rows and the selection retains 356. Fields used here are source edition, site, catalogue number, shape, condition and measured mass in grams. Our [source audit](SOURCE-AUDIT.md) corrects two table locators, the date of the Chanhu-daro volume as cited in the XML, and one Harappa identifier. The [manifest](sources.json) records handling and both storage paths. For the working model, the new archaeological proposal is [C-0023](../../knowledge/conjectures/C-0023-workshop-weight-kits.md). Its workshop prediction still awaits a prospective test.
