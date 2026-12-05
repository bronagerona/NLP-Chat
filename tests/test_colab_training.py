import json
import tempfile
import unittest
from pathlib import Path

from colab.train_joni import (
    MAX_OUTPUT_BYTES,
    expand_training_turns,
    parse_teacher_conversation,
    source_chunks,
)


class JoniColabTrainingTests(unittest.TestCase):
    def test_supervision_output_cap_is_300_mib(self):
        self.assertEqual(MAX_OUTPUT_BYTES, 300 * 1024 * 1024)

    def test_teacher_conversation_requires_alternating_nonempty_turns(self):
        valid = json.dumps({
            "messages": [
                {"role": "user", "content": "Aku sedang membaca."},
                {"role": "assistant", "content": "Buku apa yang kamu baca?"},
                {"role": "user", "content": "Buku sejarah."},
                {"role": "assistant", "content": "Menarik, bagian sejarah mana?"},
            ]
        })
        parsed = parse_teacher_conversation(valid)
        self.assertEqual(len(parsed), 4)
        self.assertEqual(parsed[0]["role"], "user")
        self.assertEqual(parsed[-1]["role"], "assistant")

    def test_teacher_conversation_rejects_invalid_role_order(self):
        invalid = json.dumps({
            "messages": [
                {"role": "user", "content": "Halo"},
                {"role": "user", "content": "Apa kabar?"},
                {"role": "assistant", "content": "Baik."},
                {"role": "assistant", "content": "Terima kasih."},
            ]
        })
        self.assertIsNone(parse_teacher_conversation(invalid))

    def test_source_is_read_as_bounded_chunks(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clean.txt"
            path.write_text(
                "Kalimat pertama cukup panjang untuk masuk ke cuplikan sumber."
                + chr(10)
                + "Kalimat kedua juga cukup panjang untuk digabungkan bersama."
                + chr(10),
                encoding="utf-8",
            )
            chunks = list(source_chunks(path, minimum=40))
        self.assertEqual(len(chunks), 1)
        self.assertIn("Kalimat pertama", chunks[0])
        self.assertIn("Kalimat kedua", chunks[0])

    def test_training_split_unit_is_whole_conversation(self):
        conversation = {
            "messages": [
                {"role": "user", "content": "Aku membaca buku."},
                {"role": "assistant", "content": "Buku apa?"},
                {"role": "user", "content": "Buku sejarah."},
                {"role": "assistant", "content": "Topik sejarah apa yang menarik?"},
            ]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "teacher.jsonl"
            path.write_text(
                json.dumps(conversation) + chr(10),
                encoding="utf-8",
            )
            groups = expand_training_turns(path)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]), 2)
        self.assertEqual(groups[0][1]["history"][-1]["content"], "Buku sejarah.")


if __name__ == "__main__":
    unittest.main()
