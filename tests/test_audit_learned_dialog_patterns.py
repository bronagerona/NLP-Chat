import unittest

from scripts.audit_learned_dialog_patterns import audit_patterns


def _pattern(pattern_id, support, first_status="lengkap", second_status="lengkap",
             first_type="pertanyaan", second_type="pernyataan", shared=False):
    return {
        "pattern_id": pattern_id,
        "support": support,
        "signature": {
            "first": {
                "semantic_status": first_status,
                "meaning_type": first_type,
                "sentence_type": "interogatif",
                "predicate_category": "tindakan",
                "subject_shape": "entitas_nominal",
                "object_shape": "absent",
                "complement_shape": "absent",
                "predicate_polarity": "positif",
                "question_target": "objek",
            },
            "second": {
                "semantic_status": second_status,
                "meaning_type": second_type,
                "sentence_type": "deklaratif",
                "predicate_category": "tindakan",
                "subject_shape": "entitas_nominal",
                "object_shape": "entitas_nominal",
                "complement_shape": "absent",
                "predicate_polarity": "positif",
                "question_target": "none",
            },
            "cross_turn": {
                "shared_subject_lemma": shared,
                "shared_predicate_lemma": shared,
                "shared_object_lemma": False,
                "first_is_question": first_type == "pertanyaan",
                "second_is_question": second_type == "pertanyaan",
                "second_is_declarative": second_type == "pernyataan",
            },
        },
    }


class LearnedDialogPatternAuditTests(unittest.TestCase):
    def test_only_both_complete_patterns_are_audited(self):
        report = {
            "patterns": [
                _pattern("complete", 7),
                _pattern("partial", 11, second_status="sebagian"),
            ]
        }
        result = audit_patterns(report)
        self.assertEqual(result["patterns_both_turns_semantically_complete"], 1)
        self.assertEqual(result["support_of_complete_patterns"], 7)
        self.assertEqual(result["patterns_total"], 2)

    def test_reports_structural_distributions_without_lexical_content(self):
        result = audit_patterns({"patterns": [_pattern("p1", 3, shared=True)]})
        self.assertEqual(
            result["dimensions_by_turn_pattern_counts"]["first"]["meaning_type"],
            {"pertanyaan": 1},
        )
        self.assertEqual(
            result["cross_turn_structure_pattern_counts"]
            ["shared_subject_lemma+shared_predicate_lemma"],
            1,
        )
        self.assertFalse(result["runtime_use"])
        self.assertFalse(result["contains_dialog_text"])
        self.assertNotIn("aku", str(result))
        self.assertNotIn("nasi", str(result))

    def test_rejects_invalid_support(self):
        with self.assertRaises(ValueError):
            audit_patterns({"patterns": [_pattern("bad", 0)]})


if __name__ == "__main__":
    unittest.main()
