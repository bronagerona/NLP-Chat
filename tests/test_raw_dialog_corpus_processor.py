import json
import tempfile
import unittest
from pathlib import Path

from scripts.process_raw_dialog_corpus import process_corpus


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
            self.assertIsNone(rows[0]["speaker_assignment"])
            self.assertFalse(report["runtime_use"])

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
