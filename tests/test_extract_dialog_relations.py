import gzip
import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts.extract_dialog_relations import (
    classify_relation_pair,
    extract_file,
    extract_stream,
)


class ExtractDialogRelationsTests(unittest.TestCase):
    def test_question_and_answer_is_only_a_candidate(self):
        record = classify_relation_pair("Apa kabar?", "Saya baik.", 12)
        relation = record["candidate_relations"][0]
        self.assertEqual(relation["relation_type"], "answering")
        self.assertEqual(relation["status"], "candidate")
        self.assertEqual(relation["reliability"]["calibration"], "uncalibrated")
        self.assertFalse(record["contains_dialog_text"])
        self.assertNotIn("utterances", json.dumps(record))

    def test_affirmation_after_question_can_be_confirmation_candidate(self):
        record = classify_relation_pair("Kamu sudah makan?", "Iya.", 13)
        labels = {item["relation_type"] for item in record["candidate_relations"]}
        self.assertIn("confirming", labels)

    def test_negative_reply_is_not_automatically_refusal(self):
        record = classify_relation_pair("Kamu datang?", "Tidak.", 14)
        labels = {item["relation_type"] for item in record["candidate_relations"]}
        self.assertIn("denying", labels)
        self.assertNotIn("refusing", labels)

    def test_refusal_requires_request_context_and_refusal_cue(self):
        record = classify_relation_pair("Tolong datang besok.", "Saya tidak bisa.", 15)
        labels = {item["relation_type"] for item in record["candidate_relations"]}
        self.assertIn("refusing", labels)

    def test_correction_and_topic_overlap_are_candidates(self):
        record = classify_relation_pair("Kita bertemu hari Senin.", "Maksud saya hari Selasa.", 16)
        labels = {item["relation_type"] for item in record["candidate_relations"]}
        self.assertIn("correcting", labels)
        self.assertTrue(all(item["status"] == "candidate" for item in record["candidate_relations"]))

    def test_ambiguous_or_unmarked_pair_stays_unknown(self):
        record = classify_relation_pair("Langit berwarna biru.", "Kucing tidur.", 17)
        self.assertEqual(record["candidate_relations"][0]["relation_type"], "unknown")
        self.assertEqual(record["candidate_relations"][0]["status"], "unknown")

    def test_stream_skips_invalid_rows_and_keeps_no_text(self):
        rows = [
            {"source_line": 20, "utterances": ["Apa ini?", "Buku."]},
            {"source_line": 21, "utterances": ["Halo"]},
        ]
        records, report = extract_stream(io.StringIO("\n".join(json.dumps(row) for row in rows)))
        self.assertEqual(report["records_analyzed"], 1)
        self.assertEqual(report["invalid_records"], 1)
        self.assertNotIn("Buku", json.dumps(report))
        self.assertNotIn("Buku", json.dumps(records))


    def test_quality_diagnostics_report_uncertainty_without_claiming_accuracy(self):
        rows = [
            {"source_line": 30, "utterances": ["Apa kabar tentang cuaca?", "Cuaca baik."]},
            {"source_line": 31, "utterances": ["Kamu sudah makan?", "Iya."]},
            {"source_line": 32, "utterances": ["Langit biru.", "Kucing tidur."]},
        ]
        _, report = extract_stream(io.StringIO("\n".join(json.dumps(row) for row in rows)))
        quality = report["quality_diagnostics"]
        self.assertEqual(report["records_analyzed"], 3)
        self.assertGreaterEqual(quality["multiple_hypothesis_records"], 1)
        self.assertEqual(quality["unknown_only_records"], 1)
        self.assertEqual(quality["reliability_assessment"], "uncalibrated_surface_proxy_not_accuracy")
        self.assertIn("answering", report["relation_hypothesis_counts"])
        self.assertIn("candidate_hypotheses_per_record", quality)
        self.assertIn("relation_cooccurrence_counts", quality)
        self.assertEqual(
            quality["single_candidate_records"] + quality["multiple_candidate_records"],
            quality["records_with_candidate"],
        )
        self.assertNotIn("Baik", json.dumps(report))

    def test_file_output_respects_folder_size_cap(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "pairs.jsonl"
            output = root / "learning"
            source.write_text(json.dumps({"source_line": 1, "utterances": ["Apa kabar?", "Baik."]}) + "\n", encoding="utf-8")
            report = extract_file(source, output, max_total_bytes=2 * 1024 * 1024)
            self.assertEqual(report["records_analyzed"], 1)
            self.assertLessEqual(report["folder_total_bytes"], 2 * 1024 * 1024)
            self.assertTrue((output / "dialog_relation_candidates.jsonl.gz").is_file())
            with gzip.open(output / "dialog_relation_candidates.jsonl.gz", "rt", encoding="utf-8") as stream:
                candidate = json.loads(stream.readline())
            self.assertEqual(candidate["candidate_id"], "line-1")
            self.assertFalse(json.loads((output / "dialog_relation_report.json").read_text(encoding="utf-8"))["contains_dialog_text"])


if __name__ == "__main__":
    unittest.main()
