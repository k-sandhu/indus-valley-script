"""Check that every statistic, with nothing masked, gives the number in the original result file.

Usage: python reproduce.py NAME...   writes nothing; prints one JSON line per number.
"""
import json
import sys

import findings
from inputs import ROOT

E = ROOT / "experiments"
STEP = E / "2026-10-12-structure-first"
SOURCES = {
    "edges": (STEP / "step6-language/run-2026-10-12/summary.json", "profiles/ivs_all_clean/edge_asymmetry",
              {"asymmetry": "asymmetry_initial_minus_final", "first": "initial_norm_entropy",
               "last": "final_norm_entropy", "texts": "texts"}),
    "previous": (ROOT / "research/methods/results/joint_nested_unique_conditioned_1000/joint_nested_results.json",
                 "observed", {"gain": "gain_bits_per_noninitial_sign", "signs": "noninitial_tokens"}),
    "two-signs": (E / "2026-10-02-six-hour/markov-order2/main/results.json", "models",
                  {"top1_two_signs": "Markov2/top1", "top1_one_sign": "Markov1/top1", "slots": "Markov2/slots",
                   "loss_two_signs": "Markov2/bucket_cross_entropy_bits",
                   "loss_one_sign": "Markov1/bucket_cross_entropy_bits"}),
    "families": (STEP / "step1-signs/run-2026-10-12/summary.json", "grouping_tests/B_coder1",
                 {"gain": "gain_bits", "new_signs": "by_training_frequency/seen0/tokens",
                  "new_sign_bits": "by_training_frequency/seen0/baseline_bits",
                  "new_sign_family_bits": "by_training_frequency/seen0/class_bits"}),
    "lines": (STEP / "step3-segmentation/run-linebreaks-2026-10-12-v3/summary.json", "conservative_best_order",
              {"lines": "faces_line_higher", "crossings": "faces_straddle_higher", "ties": "ties",
               "p": "sign_test_two_sided_p"}),
    "strokes": (STEP / "step4-numerals/run-2026-10-12/summary.json", "ivs_clean",
                {"mean_values": "mean_distinct_values_per_item", "pairs": "tokens",
                 "top_value_share": "token_weighted_top_value_share", "following_signs": "qualifying_items"}),
    "repeats": (E / "2026-10-12-seal-text-identity/run-2026-10-12/summary.json", "",
                {"seals": "eligible_seal_objects", "recurring_texts": "shared_texts",
                 "recurring_seals": "seal_objects_in_shared_texts",
                 "texts_across_sites": "shared_texts_spanning_sites/all",
                 "ratio_long": "S3_whole_text_reuse/len4plus/ratio",
                 "expected_pairs_long": "S3_whole_text_reuse/len4plus/expected"}),
    "fish": (E / "2026-10-20-fish-context/confirmation-v1/results.json", "comparisons/primary_seals/order",
             {"mean_vote": "mean_component_value", "for": "positive", "against": "negative", "ties": "ties",
              "p": "p_one_sided", "pairs": "pairs"}),
}


def dig(d, path):
    for k in filter(None, path.split("/")):
        d = d[k]
    return d


bad = 0
for name in sys.argv[1:]:
    path, base, fields = SOURCES[name]
    recorded = dig(json.loads(path.read_text(encoding="utf-8")), base)
    s = findings.ALL[name]().stat({})
    for ours, theirs in fields.items():
        a, b = s[ours], dig(recorded, theirs)
        same = abs(a - b) < 1e-9
        bad += not same
        print(json.dumps({"part": name, "number": ours, "recorded": b, "ours": a, "same": same}))
sys.exit(bad > 0)
