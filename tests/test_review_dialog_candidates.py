import json
import tempfile
import unittest
from pathlib import Path

from scripts.review_dialog_candidates import build_review_report


class DialogCandidateReviewTests(unittest.TestCase):
    def test_builds_local_report_grouped_by_relation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            pairs = root / "pairs.jsonl"
            flags = root / "flags.jsonl"
            output = root / "review.txt"
            pair_rows = [
                {"source_line": 10, "utterances": ["julia", "julia?"]},
                {"source_line": 11, "utterances": ["kau tidak tahu", "aku tidak tahu"]},
                {"source_line": 12, "utterances": ["halo", "halo"]},
                {"source_line": 13, "utterances": ["hai, selamat pagi", "selamat pagi"]},
            ]
            flag_rows = [
                {
                    "source_line": 10,
                    "flags": ["turns_identical_after_normalization"],
                    "relation_candidates": ["confirmation_candidate"],
                },
                {
                    "source_line": 11,
                    "flags": ["turns_near_identical"],
                    "relation_candidates": ["perspective_shift_candidate"],
                },
                {
                    "source_line": 12,
                    "flags": ["turns_identical_after_normalization"],
                    "relation_candidates": ["literal_repeat_candidate"],
                },
                {
                    "source_line": 13,
                    "flags": [],
                    "relation_candidates": ["social_exchange_candidate"],
                },
            ]
            pairs.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in pair_rows),
                encoding="utf-8",
            )
            flags.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in flag_rows),
                encoding="utf-8",
            )

            counts = build_review_report(pairs, flags, output)
            report = output.read_text(encoding="utf-8")

            self.assertEqual(counts["dialog_entries_written"], 4)
            self.assertIn("julia  →  julia?", report)
            self.assertIn("kau tidak tahu  →  aku tidak tahu", report)
            self.assertIn("## literal_repeat_candidate (1)", report)
            self.assertIn("## social_exchange_candidate (1)", report)
            self.assertIn("hai, selamat pagi  →  selamat pagi", report)
            self.assertFalse("runtime_use: true" in report)

    def test_filters_one_category_and_limit(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            pairs = root / "pairs.jsonl"
            flags = root / "flags.jsonl"
            output = root / "review.txt"
            rows = [
                {"source_line": 1, "utterances": ["hai", "hai?"]},
                {"source_line": 2, "utterances": ["halo", "halo?"]},
            ]
            audits = [
                {"source_line": 1, "flags": [], "relation_candidates": ["confirmation_candidate"]},
                {"source_line": 2, "flags": [], "relation_candidates": ["confirmation_candidate"]},
            ]
            pairs.write_text(
                "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
            )
            flags.write_text(
                "".join(json.dumps(row) + "\n" for row in audits), encoding="utf-8"
            )

            counts = build_review_report(
                pairs, flags, output, category="confirmation_candidate", limit=1
            )
            report = output.read_text(encoding="utf-8")
            self.assertEqual(counts["dialog_entries_written"], 1)
            self.assertIn("Baris sumber: 1", report)
            self.assertNotIn("Baris sumber: 2", report)

    def test_rejects_duplicate_audit_source_line(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            pairs = root / "pairs.jsonl"
            flags = root / "flags.jsonl"
            pairs.write_text("", encoding="utf-8")
            row = {"source_line": 1, "flags": [], "relation_candidates": []}
            flags.write_text(
                json.dumps(row) + "\n" + json.dumps(row) + "\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "source_line duplikat"):
                build_review_report(pairs, flags, root / "out.txt")


if __name__ == "__main__":
    unittest.main()
