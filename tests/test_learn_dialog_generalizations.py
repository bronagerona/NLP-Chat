import io
import json
import unittest

from scripts.learn_dialog_generalizations import learn_stream


class DialogGeneralizationLearnerTests(unittest.TestCase):
    def _analyze(self, text):
        if text == "question":
            return (
                {"status": "cocok", "jenis_kalimat": "pertanyaan_objek"},
                {
                    "status": "lengkap",
                    "jenis_kalimat": "pertanyaan_objek",
                    "makna": {
                        "jenis": "pertanyaan",
                        "target_pertanyaan": "objek",
                        "pelaku": {"lemma": ["aku"]},
                        "predikat": {"lemma": ["makan"], "polaritas": "positif"},
                    },
                },
            )
        return (
            {"status": "cocok", "jenis_kalimat": "pernyataan"},
            {
                "status": "lengkap",
                "jenis_kalimat": "pernyataan",
                "makna": {
                    "jenis": "pernyataan",
                    "pelaku": {"lemma": ["aku"]},
                    "predikat": {"lemma": ["makan"], "polaritas": "positif"},
                    "objek": {"lemma": ["nasi"]},
                },
            },
        )

    def _classifier(self, first, second):
        return {
            "status": "candidate_structure",
            "candidates": [{
                "relation_type": "answering",
                "status": "candidate_structure",
            }],
        }

    def test_learns_compact_feature_generalization_without_text(self):
        rows = [
            {"utterances": ["question", "answer"]},
            {"utterances": ["question", "answer"]},
            {"utterances": ["question", "answer"]},
        ]
        source = io.StringIO("\n".join(json.dumps(row) for row in rows))
        report = learn_stream(source, self._analyze, min_support=3, relation_analyzer=self._classifier)
        self.assertEqual(report["source_records_analyzed"], 3)
        self.assertEqual(report["weakly_labeled_records"], 3)
        self.assertEqual(report["patterns_retained"], 1)
        self.assertFalse(report["contains_dialog_text"])
        self.assertFalse(report["contains_lexical_items"])
        self.assertEqual(report["patterns"][0]["relation"], "answering")
        self.assertNotIn("makan", json.dumps(report))
        self.assertNotIn("nasi", json.dumps(report))

    def test_ambiguous_or_multiple_weak_labels_are_not_learned(self):
        def ambiguous(first, second):
            return {
                "status": "ambiguous_structure",
                "candidates": [
                    {"relation_type": "answering", "status": "candidate_structure"},
                    {"relation_type": "denying", "status": "candidate_structure"},
                ],
            }
        source = io.StringIO(json.dumps({"utterances": ["question", "answer"]}))
        report = learn_stream(source, self._analyze, relation_analyzer=ambiguous)
        self.assertEqual(report["weakly_labeled_records"], 0)
        self.assertEqual(report["patterns_retained"], 0)

    def test_low_support_patterns_are_suppressed(self):
        source = io.StringIO(json.dumps({"utterances": ["question", "answer"]}))
        report = learn_stream(source, self._analyze, relation_analyzer=self._classifier)
        self.assertEqual(report["patterns_suppressed_by_support_or_purity"], 1)
        self.assertEqual(report["patterns_retained"], 0)


if __name__ == "__main__":
    unittest.main()
