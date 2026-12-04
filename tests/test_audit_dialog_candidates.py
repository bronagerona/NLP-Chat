import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_dialog_candidates import (
    audit_candidates, pair_similarity, relation_candidates,
)


class DialogCandidateAuditTests(unittest.TestCase):
    def test_detects_identical_and_near_identical_turns(self):
        exact, near, score = pair_similarity("Ya!", "ya.")
        self.assertTrue(exact)
        self.assertFalse(near)
        self.assertEqual(score, 1.0)

        exact, near, score = pair_similarity("aku makan nasi", "aku makan nasii")
        self.assertFalse(exact)
        self.assertTrue(near)
        self.assertGreaterEqual(score, 0.88)

    def test_reports_duplicates_lengths_and_review_flags(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "pairs.jsonl"
            output = root / "audit"
            rows = [
                {"source_line": 10, "utterances": ["ya", "ya."]},
                {"source_line": 11, "utterances": ["halo, apa kabar", "baik, terima kasih"]},
                {"source_line": 12, "utterances": ["halo, apa kabar", "baik, terima kasih"]},
                {"source_line": 13, "utterances": ["aku pergi,", "...karena hujan"]},
                {"source_line": 14, "utterances": ["hai, selamat pagi", "selamat pagi"]},
            ]
            source.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )

            report = audit_candidates(source, output)

            self.assertEqual(report["records_audited"], 4)
            self.assertEqual(report["duplicate_pair_groups"], 1)
            self.assertEqual(report["duplicate_pair_records_beyond_first"], 1)
            self.assertEqual(report["internally_identical_turn_pairs"], 1)
            self.assertGreaterEqual(report["review_flag_counts"]["very_short_turn"], 1)
            self.assertGreaterEqual(
                report["review_flag_counts"]["possible_incomplete_fragment"], 1
            )
            flags = [
                json.loads(line)
                for line in (output / "candidate_audit_flags.jsonl")
                .read_text(encoding="utf-8")
                .splitlines()
            ]
            self.assertTrue(
                any(
                    "turns_identical_after_normalization" in row["flags"]
                    for row in flags
                )
            )
            self.assertFalse(report["runtime_use"])
            self.assertIn("literal_repeat_candidate", report["relation_candidate_counts"])
            self.assertIn("relation_candidates", flags[0])
            social_row = next(row for row in flags if row["source_line"] == 14)
            self.assertEqual(social_row["flags"], [])
            self.assertEqual(social_row["relation_candidates"], ["social_exchange_candidate"])


    def test_classifies_surface_relation_candidates_conservatively(self):
        self.assertEqual(
            relation_candidates("julia", "julia?", True, False),
            ["confirmation_candidate"],
        )
        self.assertEqual(
            relation_candidates("bersulang", "bersulang.", True, False),
            ["literal_repeat_candidate"],
        )
        self.assertEqual(
            relation_candidates(
                "kau tidak tahu", "aku tidak tahu", False, True
            ),
            ["perspective_shift_candidate"],
        )
        self.assertEqual(
            relation_candidates(
                "hai, selamat pagi", "selamat pagi", False, True
            ),
            ["social_exchange_candidate"],
        )
        self.assertEqual(
            relation_candidates("ada sesuatu", "oh, ada sesuatu", False, True),
            ["unclassified_similarity_candidate"],
        )
        self.assertEqual(
            relation_candidates(
                "aku tidak pernah ke florida",
                "kau tidak pernah ke florida?",
                False,
                True,
            ),
            ["confirmation_candidate", "perspective_shift_candidate"],
        )

    def test_rejects_malformed_candidate_record(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "bad.jsonl"
            source.write_text('{"utterances":["only one"]}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Baris JSONL 1"):
                audit_candidates(source, root / "audit")


if __name__ == "__main__":
    unittest.main()
