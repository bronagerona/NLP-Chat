import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts.learn_dialog_patterns import learn_stream, semantic_signature, transition_signature, write_artifact


def _semantic(kind, predicate=None, subject=None, obj=None, target=None, polarity="positif"):
    meaning = {
        "jenis": kind,
        "pelaku": {"jenis": "entitas_nominal", "lemma": [subject]} if subject else None,
        "predikat": {
            "kategori": "tindakan",
            "lemma": [predicate] if predicate else [],
            "polaritas": polarity,
            "aspek": [],
        } if predicate else None,
        "objek": {"jenis": "entitas_nominal", "lemma": [obj]} if obj else None,
        "pelengkap": None,
        "keterangan": [],
    }
    if target:
        meaning["target_pertanyaan"] = target
    return {"status": "lengkap", "jenis_kalimat": "deklaratif", "makna": meaning}


class DialogBatchLearningTests(unittest.TestCase):
    def test_signature_keeps_structure_not_lexical_content(self):
        parsed = {"status": "cocok", "jenis_kalimat": "deklaratif"}
        semantic = _semantic("pernyataan", "makan", "aku", "nasi")
        signature = semantic_signature(parsed, semantic)
        encoded = json.dumps(signature, ensure_ascii=False)
        self.assertIn('"meaning_type": "pernyataan"', encoded)
        self.assertNotIn("makan", encoded)
        self.assertNotIn("nasi", encoded)
        self.assertNotIn("aku", encoded)

    def test_transition_captures_shared_roles_as_boolean_features(self):
        first = semantic_signature(
            {"status": "cocok", "jenis_kalimat": "deklaratif"},
            _semantic("pertanyaan", "makan", "aku", target="objek"),
        )
        second = semantic_signature(
            {"status": "cocok", "jenis_kalimat": "deklaratif"},
            _semantic("pernyataan", "makan", "aku", "nasi"),
        )
        first["_meaning"] = _semantic("pertanyaan", "makan", "aku", target="objek")["makna"]
        second["_meaning"] = _semantic("pernyataan", "makan", "aku", "nasi")["makna"]
        result = transition_signature(first, second)
        self.assertTrue(result["cross_turn"]["shared_predicate_lemma"])
        self.assertTrue(result["cross_turn"]["shared_subject_lemma"])
        self.assertTrue(result["cross_turn"]["second_is_declarative"])
        self.assertNotIn("makan", json.dumps(result, ensure_ascii=False))

    def test_batch_learning_aggregates_repeated_patterns_without_text(self):
        rows = [
            {"utterances": ["Aku makan nasi.", "Aku makan nasi."]},
            {"utterances": ["Aku makan roti.", "Aku makan roti."]},
            {"utterances": ["Aku makan mi.", "Aku makan mi."]},
            {"utterances": ["malformed"]},
        ]
        stream = io.StringIO("\n".join(json.dumps(row) for row in rows))
        parsed = {"status": "cocok", "jenis_kalimat": "deklaratif"}

        def analyze(_text):
            return parsed, _semantic("pernyataan", "makan", "aku", "nasi")

        report = learn_stream(stream, analyze, min_support=2)
        self.assertEqual(report["source_records_analyzed"], 3)
        self.assertEqual(report["invalid_records"], 1)
        self.assertEqual(report["patterns_retained"], 1)
        self.assertEqual(report["patterns"][0]["support"], 3)
        self.assertFalse(report["runtime_use"])
        self.assertFalse(report["contains_dialog_text"])
        self.assertFalse(report["contains_lexical_items"])
        self.assertNotIn("Aku makan nasi", json.dumps(report, ensure_ascii=False))

    def test_write_artifact_respects_folder_and_file_caps(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "learned.json"
            report = {"patterns": [], "runtime_use": False}
            size = write_artifact(report, output, max_folder_bytes=4096)
            self.assertEqual(size, output.stat().st_size)
            self.assertLess(size, 4096)


if __name__ == "__main__":
    unittest.main()
