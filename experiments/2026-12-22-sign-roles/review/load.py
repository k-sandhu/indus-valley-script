"""Reviewer's own loader. Reads the raw faces file directly; imports nothing from the analysis."""
import json, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
ALL=[json.loads(x) for x in open(ROOT/'data/normalized/lipi_observed_faces.jsonl',encoding='utf8')]
fam=collections.defaultdict(list)
for r in ALL: fam[r['object_family_id']].append(r)
BAD={'3898.1','6000.1'}  # excluded by the analysis (sign list / signboard rows)
def ok(r,minlen=2): return r['record_id'] not in BAD and r['complete_observed'] and r['single_line'] and not r['has_unknown_sign'] and r['length']>=minlen
def S(r): return tuple(r['signs_reading_rtl'])
def med(r):
    t=r['object_type']
    return 'seal' if t.startswith('SEAL') else 'mould' if t=='TAB:B' else 'incised' if t=='TAB:I' else 'copper' if t=='TAB:C' else 'tag' if t.startswith('TAG') else 'pot' if t.startswith('POT') else 'other'
def tab(r): return med(r) in('mould','incised')
