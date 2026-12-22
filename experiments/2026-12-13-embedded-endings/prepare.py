"""Build a study-local union of the project and unmerged usage records."""
from pathlib import Path
import json
import hashlib

here = Path(__file__).resolve().parent
ledger = json.loads(Path("bench/spent.json").read_text(encoding="utf8"))
for source in sorted(Path("experiments").glob("2026-10-20-*/shots/spent-ledger.json")) + [
    Path("experiments/2026-10-20-foreign-script-audit/private-spent.json"),
    Path("experiments/2026-10-20-seal-legend-units/spent-entry.json")
]:
    obj = json.loads(source.read_text(encoding="utf8"))
    for key, entry in (obj["splits"] if "splits" in obj else {obj["proposed_ledger_key"]: obj}).items():
        if key not in ledger["splits"]:
            ledger["splits"][key] = entry
with (here / "ledger.json").open("x", encoding="utf8") as f:
    json.dump(ledger, f, indent=2)
print(hashlib.sha256((here / "PLAN.md").read_bytes()).hexdigest())
