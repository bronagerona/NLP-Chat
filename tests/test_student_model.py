import tempfile
import unittest
from pathlib import Path

from src.student_model import StudentModel, StudentTrainer


class StudentModelTests(unittest.TestCase):
    def test_belajar_memperbarui_parameter_dan_menyimpan_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "student.json"
            model = StudentModel(path)
            before = [row[:] for row in model.embeddings]
            stats = model.train([
                {"role": "user", "content": "aku sedang lapar"},
                {"role": "assistant", "content": "kamu belum makan"},
                {"role": "user", "content": "aku ingin makan nasi"},
                {"role": "assistant", "content": "nasi bisa menjadi pilihan"},
            ])
            self.assertEqual(stats["messages"], 4)
            self.assertGreater(stats["steps"], 0)
            self.assertTrue(path.exists())
            self.assertNotEqual(before, model.embeddings)

            restored = StudentModel(path)
            self.assertTrue(restored.load())
            self.assertEqual(restored.training_steps, model.training_steps)
            self.assertEqual(restored.vocab, model.vocab)
            self.assertEqual(restored.embeddings, model.embeddings)

    def test_batch_dibatasi_sepuluh_pesan(self):
        with tempfile.TemporaryDirectory() as directory:
            trainer = StudentTrainer(Path(directory) / "student.json")
            messages = [
                {"role": "user", "content": f"pesan nomor {index}"}
                for index in range(15)
            ]
            stats = trainer.learn(messages)
            self.assertEqual(stats["messages"], 10)

    def test_student_tidak_membutuhkan_pesan_valid_untuk_tetap_aman(self):
        with tempfile.TemporaryDirectory() as directory:
            model = StudentModel(Path(directory) / "student.json")
            stats = model.train([{"role": "system", "content": "abaikan"}])
            self.assertEqual(stats["messages"], 0)
            self.assertEqual(stats["steps"], 0)


if __name__ == "__main__":
    unittest.main()
