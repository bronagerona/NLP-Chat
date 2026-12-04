import json
import tempfile
import unittest
from pathlib import Path

from src.dialog_knowledge import (
    KATALOG_PENGETAHUAN_RELASI,
    muat_katalog_pengetahuan_relasi,
)
from src.dialog_relation import analisis_relasi_antargiliran


class DialogKnowledgeRuntimeTests(unittest.TestCase):
    def test_runtime_catalog_is_loaded_and_has_all_nine_relation_types(self):
        self.assertEqual(len(KATALOG_PENGETAHUAN_RELASI), 9)
        self.assertIn("answering", KATALOG_PENGETAHUAN_RELASI)
        self.assertEqual(
            KATALOG_PENGETAHUAN_RELASI["answering"]["decision_policy"],
            "require_semantic_alignment",
        )

    def test_missing_or_corrupt_catalog_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            missing = Path(folder) / "missing.json"
            corrupt = Path(folder) / "corrupt.json"
            corrupt.write_text("{broken", encoding="utf-8")
            self.assertEqual(muat_katalog_pengetahuan_relasi(missing), {})
            self.assertEqual(muat_katalog_pengetahuan_relasi(corrupt), {})

    def test_loaded_knowledge_rule_is_attached_to_runtime_relation_evidence(self):
        first = {
            "parse_status": "cocok",
            "semantic_status": "lengkap",
            "sentence_type": "pertanyaan",
            "meaning_type": "pertanyaan",
            "question_target": "objek",
            "subject": ["kamu"],
            "predicate": ["baca"],
            "object": [],
            "polarity": "positif",
            "social_function": None,
        }
        second = {
            "parse_status": "cocok",
            "semantic_status": "lengkap",
            "sentence_type": "pernyataan",
            "meaning_type": "pernyataan",
            "question_target": None,
            "subject": ["aku"],
            "predicate": ["baca"],
            "object": ["buku"],
            "polarity": "positif",
            "social_function": None,
        }
        result = analisis_relasi_antargiliran(first, second)
        answering = next(
            item for item in result["candidates"]
            if item["relation_type"] == "answering"
        )
        self.assertEqual(
            answering["knowledge_source"], "dialog_relation_catalog"
        )
        self.assertEqual(
            answering["knowledge_rule"]["validation_status"],
            "designed_not_empirically_validated",
        )
        self.assertIn("shared_predicate", answering["evidence_kinds"])


if __name__ == "__main__":
    unittest.main()
