import json
import tempfile
import unittest
from pathlib import Path

from scripts.process_raw_dialog_corpus import classify_pair, process_corpus


class RawDialogCorpusProcessorTests(unittest.TestCase):
    def test_extracts_only_single_unambiguous_delimiter_candidates(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.txt"
            output = root / "out"
            source.write_text(
                "halo./hai\n"
                "pecahan 1/2 biasa\n"
                "teks./dua./tiga\n"
                "metadata | subtitle\n"
                "\n",
                encoding="utf-8",
            )

            report = process_corpus(source, output)

            self.assertEqual(report["lines_read"], 5)
            self.assertEqual(report["pair_candidates"], 1)
            self.assertEqual(report["ambiguous_pair_lines"], 1)
            self.assertEqual(report["pipe_lines"], 1)
            self.assertEqual(report["blank_lines"], 1)

            rows = [
                json.loads(line)
                for line in (output / "dialog_pairs.jsonl").read_text(
                    encoding="utf-8"
                ).splitlines()
            ]
            self.assertEqual(rows[0]["utterances"], ["halo", "hai"])
            self.assertEqual(rows[0]["source_line"], 1)
            self.assertEqual(rows[0]["status"], "candidate_unverified")
            self.assertEqual(rows[0]["candidate_group"], "no_explicit_surface_cue")
            self.assertEqual(rows[0]["classification_status"], "heuristic_unverified")
            self.assertIsNone(rows[0]["speaker_assignment"])
            self.assertFalse(report["runtime_use"])

    def test_classifies_question_and_acknowledgement_surface_cues(self):
        question = classify_pair("apa kabar?", "baik.")
        self.assertEqual(question["candidate_group"], "first_turn_question_marked")
        self.assertIn("first_turn_ends_with_question_mark", question["surface_cues"])

        followup = classify_pair("aku pulang", "kenapa?")
        self.assertEqual(followup["candidate_group"], "second_turn_question_marked")

        acknowledgement = classify_pair("aku bukan polisi", "baik.")
        self.assertEqual(
            acknowledgement["candidate_group"],
            "possible_acknowledgement_or_confirmation",
        )

    def test_negation_is_only_a_surface_cue_not_a_refusal_label(self):
        result = classify_pair("tidak ikut", "mungkin.")
        self.assertEqual(result["candidate_group"], "negation_cue_present")
        self.assertIn("negation_word_at_start_of_a_turn", result["surface_cues"])

    def test_start_line_and_limit_sample_a_later_range(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.txt"
            source.write_text(
                "awal./satu\n"
                "tengah./dua\n"
                "akhir./tiga\n",
                encoding="utf-8",
            )

            report = process_corpus(source, root / "out", limit=1, start_line=2)
            rows = [
                json.loads(line)
                for line in (root / "out" / "dialog_pairs.jsonl").read_text(
                    encoding="utf-8"
                ).splitlines()
            ]

            self.assertEqual(report["start_line"], 2)
            self.assertEqual(report["lines_read"], 1)
            self.assertEqual(report["pair_candidates"], 1)
            self.assertEqual(rows[0]["source_line"], 2)
            self.assertEqual(rows[0]["utterances"], ["tengah", "dua"])

    def test_output_limit_stops_before_exceeding_byte_cap(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.txt"
            output = root / "out"
            source.write_text("halo./hai\n" + "x" * 200 + "./y\n", encoding="utf-8")

            report = process_corpus(source, output, max_data_bytes=300)

            data_path = output / "dialog_pairs.jsonl"
            report_path = output / "corpus_report.json"
            self.assertTrue(report["output_limit_reached"])
            self.assertLessEqual(data_path.stat().st_size, 300)
            self.assertLessEqual(
                data_path.stat().st_size + report_path.stat().st_size,
                100 * 1024 * 1024,
            )
            rows = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 1)
            self.assertNotIn("source_text", rows[0])

    def test_limit_stops_after_requested_number_of_lines(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.txt"
            source.write_text("a./b\nc./d\n", encoding="utf-8")

            report = process_corpus(source, root / "out", limit=1)

            self.assertEqual(report["lines_read"], 1)
            self.assertEqual(report["pair_candidates"], 1)
            self.assertTrue(report["limit_reached"])


if __name__ == "__main__":
    unittest.main()
