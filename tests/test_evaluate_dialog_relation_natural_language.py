import json
import unittest
from pathlib import Path

from scripts.evaluate_dialog_relation_natural_language import evaluate


class NaturalLanguageRelationProbeTests(unittest.TestCase):
    def test_synthetic_indonesian_pairs_through_parser_and_semantics(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        self.assertEqual(report["cases_evaluated"], 18)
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

    def test_social_thanks_requires_help_context(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        results = {item["case_id"]: item for item in report["results"]}
        self.assertEqual(results["NL-SOCIAL-THANKS-01"]["predicted_structural_status"], "context_dependent")
        self.assertEqual(results["NL-SOCIAL-THANKS-UNRELATED-01"]["predicted_structural_status"], "insufficient_evidence")
        self.assertTrue(results["NL-SOCIAL-THANKS-01"]["passed"])
        self.assertTrue(results["NL-SOCIAL-THANKS-UNRELATED-01"]["passed"])

    def test_acknowledgement_probe_is_narrow_and_context_dependent(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        results = {item["case_id"]: item for item in report["results"]}
        self.assertEqual(results["NL-ACK-EXPLANATION-01"]["predicted_structural_status"], "context_dependent")
        self.assertEqual(results["NL-ACK-UNRELATED-01"]["predicted_structural_status"], "insufficient_evidence")
        self.assertTrue(results["NL-ACK-EXPLANATION-01"]["passed"])
        self.assertTrue(results["NL-ACK-UNRELATED-01"]["passed"])

    def test_clarification_requires_unresolved_slot_and_matching_question(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        results = {item["case_id"]: item for item in report["results"]}
        self.assertEqual(results["NL-CLARIFY-MISSING-COMPLEMENT-01"]["predicted_structural_status"], "context_dependent")
        self.assertEqual(results["NL-CLARIFY-COMPLETE-CONTROL-01"]["predicted_structural_status"], "insufficient_evidence")
        self.assertEqual(results["NL-CLARIFY-UNRELATED-QUESTION-01"]["predicted_structural_status"], "insufficient_evidence")
        self.assertTrue(all(results[key]["passed"] for key in (
            "NL-CLARIFY-MISSING-COMPLEMENT-01",
            "NL-CLARIFY-COMPLETE-CONTROL-01",
            "NL-CLARIFY-UNRELATED-QUESTION-01",
        )))


    def test_apology_and_farewell_are_distinct_context_dependent_social_functions(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        results = {item["case_id"]: item for item in report["results"]}
        expected = {
            "NL-SOCIAL-APOLOGY-CONTEXT-01": "context_dependent",
            "NL-SOCIAL-APOLOGY-UNRELATED-01": "insufficient_evidence",
            "NL-SOCIAL-FAREWELL-CONTEXT-01": "context_dependent",
            "NL-SOCIAL-FAREWELL-UNRELATED-01": "insufficient_evidence",
        }
        for case_id, status in expected.items():
            with self.subTest(case_id=case_id):
                self.assertEqual(results[case_id]["predicted_structural_status"], status)
                self.assertTrue(results[case_id]["passed"])

    def test_negative_control_rejects_unrelated_negative_predicate(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "data/dialog/uji_relasi_bahasa_alami.json").read_text(encoding="utf-8"))
        report = evaluate(cases)
        negative = next(item for item in report["results"] if item["case_id"] == "NL-NEG-CONTROL-01")
        self.assertEqual(negative["predicted_structural_status"], "rejected_structure")


if __name__ == "__main__":
    unittest.main()
