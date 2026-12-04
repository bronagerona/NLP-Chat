import json
import tempfile
import unittest
from pathlib import Path

from scripts.preview_dialog_candidates import ambil_sampel


class PreviewDialogCandidatesTests(unittest.TestCase):
    def test_returns_deterministic_balanced_examples_without_writing_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "dialog_pairs.jsonl"
            rows = [
                {"candidate_group": "question", "source_line": i, "utterances": [f"a{i}", f"b{i}"]}
                for i in range(1, 8)
            ] + [
                {"candidate_group": "negation", "source_line": 8, "utterances": ["tidak", "ikut"]}
            ]
            source.write_text(
                "".join(json.dumps(row) + "\n" for row in rows),
                encoding="utf-8",
            )

            first = ambil_sampel(source, per_group=2, seed=7)
            second = ambil_sampel(source, per_group=2, seed=7)

            self.assertEqual(first, second)
            self.assertEqual(first["question"]["total_candidates"], 7)
            self.assertEqual(len(first["question"]["examples"]), 2)
            self.assertEqual(len(first["negation"]["examples"]), 1)
            self.assertEqual(list(Path(temp_dir).iterdir()), [source])

    def test_rejects_nonpositive_sample_size(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "empty.jsonl"
            source.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                ambil_sampel(source, per_group=0)


if __name__ == "__main__":
    unittest.main()
