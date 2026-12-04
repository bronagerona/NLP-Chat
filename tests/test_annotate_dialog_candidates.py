import json
import tempfile
import unittest
from pathlib import Path

from scripts.annotate_dialog_candidates import load_annotated, sample_candidates


class AnnotateDialogCandidatesTests(unittest.TestCase):
    def test_sampling_is_deterministic_and_balanced(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "pairs.jsonl"
            rows = []
            for group in ("alpha", "beta"):
                for number in range(8):
                    rows.append({
                        "source_line": len(rows) + 1,
                        "candidate_group": group,
                        "utterances": [f"A {number}", f"B {number}"],
                    })
            source.write_text(
                "".join(json.dumps(row) + "\n" for row in rows),
                encoding="utf-8",
            )
            first = sample_candidates(source, set(), per_group=2, seed=7)
            second = sample_candidates(source, set(), per_group=2, seed=7)
            self.assertEqual(first, second)
            self.assertEqual([item["candidate_group"] for item in first],
                             ["alpha", "alpha", "beta", "beta"])

    def test_skips_previously_annotated_source_lines(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "pairs.jsonl"
            output = Path(temp) / "annotations.jsonl"
            rows = [
                {"source_line": 10, "candidate_group": "alpha", "utterances": ["A", "B"]},
                {"source_line": 11, "candidate_group": "alpha", "utterances": ["C", "D"]},
            ]
            source.write_text(
                "".join(json.dumps(row) + "\n" for row in rows),
                encoding="utf-8",
            )
            output.write_text(json.dumps({"source_line": 10}) + "\n", encoding="utf-8")
            annotated = load_annotated(output)
            selected = sample_candidates(source, annotated, per_group=3, seed=1)
            self.assertEqual([item["source_line"] for item in selected], [11])


if __name__ == "__main__":
    unittest.main()
