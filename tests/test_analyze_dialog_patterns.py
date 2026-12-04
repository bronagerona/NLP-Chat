import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts.analyze_dialog_patterns import analyze_stream, analyze_file


class AnalyzeDialogPatternsTests(unittest.TestCase):
    def test_aggregates_shapes_and_features_without_text(self):
        rows = [
            {"candidate_group": "g1", "utterances": ["Apa kabar?", "Baik."]},
            {"candidate_group": "g2", "utterances": ["Aku tidak tahu.", "Kenapa?"]},
            {"candidate_group": "g1", "utterances": ["Jika gagal,", "Mereka mati."]},
        ]
        stream = io.StringIO("\n".join(json.dumps(row) for row in rows))
        report = analyze_stream(stream)
        self.assertEqual(report["records_analyzed"], 3)
        self.assertEqual(report["turn_shape_counts"]["question_to_statement_or_fragment"], 1)
        self.assertEqual(report["turn_shape_counts"]["statement_or_fragment_to_question"], 1)
        self.assertEqual(report["aggregate_features"]["second_turn_acknowledgement_opening"], 1)
        self.assertEqual(report["aggregate_features"]["negation_opening_present"], 1)
        self.assertFalse(report["contains_dialog_text"])
        self.assertNotIn("utterances", json.dumps(report))

    def test_invalid_rows_are_counted_and_skipped(self):
        report = analyze_stream(io.StringIO('not-json\n{"utterances":["a","b"]}\n'))
        self.assertEqual(report["records_analyzed"], 1)
        self.assertEqual(report["invalid_records"], 1)

    def test_writes_compact_json_report(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "pairs.jsonl"
            output = Path(folder) / "report.json"
            source.write_text(json.dumps({"utterances": ["Halo", "Hai"]}) + "\n", encoding="utf-8")
            report = analyze_file(source, output)
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved["records_analyzed"], 1)
            self.assertFalse(saved["contains_dialog_text"])
            self.assertEqual(report["records_analyzed"], 1)


if __name__ == "__main__":
    unittest.main()
