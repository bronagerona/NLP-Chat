import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts.learn_dialog_distributional_knowledge import (
    learn_stream,
    token_id as learner_token_id,
    write_artifact,
)
from src.dialog_distributional_knowledge import (
    association_support,
    load_knowledge,
    score_association,
    token_id,
)


class DistributionalLearnerTests(unittest.TestCase):
    def test_learns_token_associations_without_parser_or_raw_text(self):
        rows = [
            {"utterances": ["aku makan nasi", "kamu minum air"]},
            {"utterances": ["aku makan nasi", "kamu minum air"]},
            {"utterances": ["aku makan nasi", "kamu minum air"]},
        ]
        stream = io.StringIO("\n".join(json.dumps(row) for row in rows))
        report = learn_stream(stream, min_support=2)
        self.assertEqual(report["source_records_analyzed"], 3)
        self.assertGreater(report["cross_turn_retained"], 0)
        self.assertFalse(report["contains_dialog_text"])
        self.assertFalse(report["contains_lexical_items"])
        self.assertFalse(report["contains_raw_tokens"])
        serialized = json.dumps(report, ensure_ascii=False)
        self.assertNotIn("makan", serialized)
        self.assertNotIn("nasi", serialized)
        self.assertEqual(learner_token_id("Nasi"), token_id("nasi"))

    def test_uses_one_in_five_records_as_heldout_without_training_on_them(self):
        rows = [
            {"utterances": ["aku makan nasi", "kamu minum air"]}
            for _ in range(5)
        ]
        stream = io.StringIO("\n".join(json.dumps(row) for row in rows))
        report = learn_stream(stream, min_support=3)
        self.assertEqual(report["training_records"], 4)
        self.assertEqual(report["heldout_records"], 1)
        self.assertEqual(report["split_method"], "every_fifth_valid_record_held_out")
        self.assertGreater(
            report["cross_turn_holdout_evaluation"]["occurrence_coverage"], 0
        )
        self.assertFalse(report["runtime_use"])
        within_lift = report["within_turn_holdout_lift_evaluation"]
        cross_lift = report["cross_turn_holdout_lift_evaluation"]
        self.assertGreater(within_lift["scored_pair_occurrences"], 0)
        self.assertGreater(cross_lift["scored_pair_occurrences"], 0)
        self.assertEqual(
            within_lift["interpretation"],
            "descriptive_heldout_recurrence_by_training_lift_not_semantic_accuracy",
        )
        self.assertIn("lift_2_to_5", within_lift["buckets"])

    def test_rejects_malformed_records_without_stopping_stream(self):
        stream = io.StringIO(
            '{"utterances":["aku makan","kamu minum"]}\n'
            '{"utterances":["only one"]}\n'
        )
        report = learn_stream(stream, min_support=1)
        self.assertEqual(report["source_records_analyzed"], 1)
        self.assertEqual(report["invalid_records"], 1)

    def test_reader_scores_only_existing_hashed_associations(self):
        pair = ":".join(sorted((token_id("makan"), token_id("nasi"))))
        knowledge = {
            "within_turn": [{"token_pair": pair, "support": 7}]
        }
        self.assertEqual(
            association_support(["makan"], ["nasi"], knowledge, relation="within_turn"), 7
        )
        self.assertEqual(
            association_support(["tidur"], ["kantor"], knowledge), 0
        )

    def test_scores_association_against_marginal_frequency(self):
        pair = ":".join(sorted((token_id("makan"), token_id("nasi"))))
        knowledge = {
            "within_turn": [{"token_pair": pair, "support": 4}],
            "cross_turn": [{"token_pair": pair, "support": 4}],
            "within_token_turn_frequency": {
                token_id("makan"): 8,
                token_id("nasi"): 5,
            },
            "cross_first_frequency": {
                token_id("makan"): 6,
                token_id("nasi"): 1,
            },
            "cross_second_frequency": {
                token_id("makan"): 1,
                token_id("nasi"): 5,
            },
            "training_turns": 10,
            "training_records": 10,
        }
        within = score_association(["makan"], ["nasi"], knowledge, "within_turn")
        cross = score_association(["makan"], ["nasi"], knowledge, "cross_turn")
        self.assertTrue(within["available"])
        self.assertEqual(within["expected_support"], 4.0)
        self.assertEqual(within["lift"], 1.0)
        self.assertEqual(within["pmi_bits"], 0.0)
        self.assertAlmostEqual(cross["expected_support"], 3.1)
        self.assertGreater(cross["lift"], 1.0)
        self.assertEqual(cross["evidence_type"], "statistical_cooccurrence_only")

    def test_reader_rejects_unknown_or_oversized_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "knowledge.json"
            path.write_text('{"artifact_type":"wrong","schema_version":"1.0"}')
            self.assertIsNone(load_knowledge(path))
            path.write_bytes(b" " * (10 * 1024 * 1024 + 1))
            self.assertIsNone(load_knowledge(path))

    def test_artifact_writer_enforces_folder_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "existing.bin").write_bytes(b"x" * 20)
            with self.assertRaises(ValueError):
                write_artifact({"small": True}, root / "artifact.json", max_folder_bytes=20)


if __name__ == "__main__":
    unittest.main()
