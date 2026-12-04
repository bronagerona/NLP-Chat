import unittest

from scripts.evaluate_dialog_relation_knowledge import evaluate, evaluate_case


class HeldOutDialogRelationTests(unittest.TestCase):
    def setUp(self):
        self.knowledge = {
            "relation_rules": [
                {
                    "relation_type": "answering",
                    "turn1_role": ["information_request"],
                    "turn2_role": ["requested_information"],
                    "supporting_evidence_kinds": ["slot_match", "referent_match", "grounded_content"],
                    "counter_evidence_kinds": ["slot_mismatch", "referent_mismatch"],
                    "ambiguity_with": ["responding"],
                }
            ]
        }
        self.rules = {r["relation_type"]: r for r in self.knowledge["relation_rules"]}

    def test_positive_requires_multiple_semantic_evidence_kinds(self):
        case = {
            "target_relation": "answering",
            "turn1_role": "information_request",
            "turn2_role": "requested_information",
            "evidence": ["slot_match", "referent_match"],
            "counter_evidence": [],
        }
        self.assertEqual(evaluate_case(case, self.rules), "supported")

    def test_negative_counter_evidence_rejects_candidate(self):
        case = {
            "target_relation": "answering",
            "turn1_role": "information_request",
            "turn2_role": "requested_information",
            "evidence": ["slot_match", "referent_match"],
            "counter_evidence": ["slot_mismatch"],
        }
        self.assertEqual(evaluate_case(case, self.rules), "rejected")

    def test_role_mismatch_rejects_candidate(self):
        case = {
            "target_relation": "answering",
            "turn1_role": "assertion",
            "turn2_role": "requested_information",
            "evidence": ["slot_match", "referent_match"],
            "counter_evidence": [],
        }
        self.assertEqual(evaluate_case(case, self.rules), "rejected")

    def test_competing_relation_preserves_ambiguity(self):
        case = {
            "target_relation": "answering",
            "turn1_role": "information_request",
            "turn2_role": "requested_information",
            "evidence": ["slot_match", "referent_match"],
            "counter_evidence": [],
            "competing_relation": "responding",
        }
        self.assertEqual(evaluate_case(case, self.rules), "ambiguous")

    def test_insufficient_evidence_abstains(self):
        case = {
            "target_relation": "answering",
            "turn1_role": "information_request",
            "turn2_role": "requested_information",
            "evidence": ["slot_match"],
            "counter_evidence": [],
        }
        self.assertEqual(evaluate_case(case, self.rules), "unknown")

    def test_unknown_relation_stays_unknown(self):
        case = {
            "target_relation": "unlisted_relation",
            "turn1_role": "assertion",
            "turn2_role": "negative_stance",
            "evidence": ["negative_stance", "negation_scope"],
            "counter_evidence": [],
        }
        self.assertEqual(evaluate_case(case, self.rules), "unknown")

    def test_full_held_out_suite_matches_expected_statuses(self):
        from pathlib import Path
        import json

        root = Path(__file__).resolve().parents[1]
        knowledge = json.loads((root / "data/dialog/pengetahuan_relasi_dialog.json").read_text(encoding="utf-8"))
        cases = json.loads((root / "data/dialog/uji_relasi_heldout.json").read_text(encoding="utf-8"))
        report = evaluate(knowledge, cases)
        self.assertEqual(report["cases_failed"], 0)
        self.assertEqual(report["cases_evaluated"], 16)
        self.assertFalse(report["runtime_use"])
        self.assertFalse(report["contains_dialog_text"])
        self.assertFalse(report["contains_response_text"])


if __name__ == "__main__":
    unittest.main()
