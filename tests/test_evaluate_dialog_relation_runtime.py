import json
import unittest
from pathlib import Path

from scripts.evaluate_dialog_relation_runtime import evaluate


class DialogRelationRuntimeEvaluationTests(unittest.TestCase):
    def test_same_held_out_scenarios_compare_baseline_and_integrated_runtime(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads(
            (root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8")
        )
        report = evaluate(cases)
        comparison = report["comparison"]
        self.assertEqual(comparison["same_scenarios"], 18)
        self.assertEqual(comparison["baseline"]["cases_with_relation_metadata"], 0)
        self.assertEqual(comparison["baseline"]["cases_without_relation_metadata"], 18)
        self.assertEqual(
            comparison["integrated"]["cases_matching_expected_conservative_status"], 18
        )
        self.assertEqual(comparison["integrated"]["cases_with_relation_candidates"], 10)
        self.assertEqual(
            comparison["integrated"]["status_counts"],
            {
                "ambiguous_structure": 1,
                "candidate_structure": 5,
                "context_dependent": 4,
                "insufficient_evidence": 7,
                "not_parseable": 1,
            },
        )
        self.assertFalse(report["response_quality"]["response_text_improvement_measured"])
        self.assertFalse(report["runtime_use"])
        self.assertFalse(report["contains_corpus_text"])
        self.assertFalse(report["contains_response_templates"])


if __name__ == "__main__":
    unittest.main()
