"""List every file a reader opened and every command it ran, from its session transcript.

Usage: python -P check_access.py TRANSCRIPT.jsonl [...]
Prints the files read outside the packets, chart and brief, and any command that names
the key, the corpus or another project folder, with the text around each match. Also
names every answer file and packet it touched and any directory listing, so that one
reader opening another's answers shows up. An empty transcript is an error.
"""
import json
import re
import sys

ALLOWED = re.compile(r"([PS]\d{3}[\w.-]*\.png|chart-\d\.png|READER-BRIEF\.md|ADJUDICATOR-BRIEF\.md|Q\d{3}[\w.-]*\.png)$")
WATCH = re.compile(r"key(?!=lambda)(?!s?\()|normalized|lipi|mayig|indus_website|experiments[/\\](?!2026-12-22-seal)|knowledge[/\\]|score", re.I)
LISTING = re.compile(r"\bls\b|\bdir\b|listdir|iterdir|glob|\bfind\b|\btree\b|Get-ChildItem|\brg\b|grep", re.I)
for path in sys.argv[1:]:
    calls, other, flagged, answers, packets, listings = 0, [], [], set(), set(), []
    for line in open(path, encoding="utf-8"):
        content = (json.loads(line).get("message") or {}).get("content")
        for b in content if isinstance(content, list) else []:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                calls += 1
                f = b["input"].get("file_path")
                if f and not ALLOWED.search(f) and "scratchpad" not in f:
                    other.append((b["name"], f))
                text = json.dumps(b["input"])
                answers |= set(re.findall(r"[\w-]+\.jsonl", text))
                packets |= set(re.findall(r"\b[SPQ]\d{3}(?=\w*\.png)", text))
                if not f:
                    flagged += [text[max(0, m.start() - 60):m.end() + 60] for m in WATCH.finditer(text)]
                    if LISTING.search(text) or b["name"] in ("Glob", "Grep"):
                        m = LISTING.search(text)
                        listings.append(text[max(0, m.start() - 40):m.end() + 80] if m else text[:160])
    if not calls:
        sys.exit("no tool calls found in " + path)
    print(json.dumps({"transcript": re.split(r"[\\/]", path)[-1], "tool_calls": calls, "other_files": other, "flagged_commands": flagged,
                      "answer_files": sorted(answers), "packets_opened": len(packets), "listings": listings}, indent=1))
