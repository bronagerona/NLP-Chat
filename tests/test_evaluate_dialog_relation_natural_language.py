import json
import unittest
from pathlib import Path

from scripts.evaluate_dialog_relation_natural_language import evaluate


class NaturalLanguageRelationProbeTests(unittest.TestCase):
    def test_synthetic_indonesian_pairs_through_parser_and_semantics(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        self.assertEqual(report["cases_evaluated"], 8)
        self.assertEqual(report["cases_failed"], 0, report["results"])
        self.assertEqual(report["pass_rate_percent"], 100.0)
        self.assertFalse(report["runtime_use"])
        self.assertFalse(report["contains_corpus_text"])
        self.assertFalse(report["contains_response_templates"])

    def test_thanks_is_identified_but_relation_remains_context_dependent(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        social = next(item for item in report["results"] if item["case_id"] == "NL-SOCIAL-THANKS-01")
        self.assertEqual(social["predicted_structural_status"], "context_dependent")
        self.assertTrue(social["passed"])

    def test_negative_control_rejects_unrelated_negative_predicate(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        negative = next(item for item in report["results"] if item["case_id"] == "NL-NEG-CONTROL-01")
        self.assertEqual(negative["predicted_structural_status"], "rejected_structure")


if __name__ == "__main__":
    unittest.main()
