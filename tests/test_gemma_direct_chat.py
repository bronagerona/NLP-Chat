import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

from src.gemma_direct_chat import GemmaDirectChat, jalankan


class GemmaDirectChatTests(unittest.TestCase):
    def _response(self, text):
        return BytesIO(json.dumps({
            "choices": [{"message": {"content": text}}]
        }).encode())

    def _bot(self, directory):
        return GemmaDirectChat(
            endpoint="http://127.0.0.1:8080/v1/chat/completions",
            memory_path=Path(directory) / "memory.json",
        )

    def test_chat_menggunakan_pipeline_parser_dan_gemma(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = self._bot(directory)
            with patch.object(
                bot.chatbot, "kirim", return_value={"respons": "Hai, ada cerita apa?"}
            ) as pipeline:
                answer = bot.chat("Halo")
            self.assertEqual(answer, "Hai, ada cerita apa?")
            pipeline.assert_called_once_with(
                "Halo", speaker_id="pengguna", addressee_id="joni"
            )
            self.assertEqual(bot.session_transcript[0]["content"], "Halo")

    def test_request_menerima_timeout_tanpa_batas(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = self._bot(directory)
            with patch("src.gemma_direct_chat.urlopen", return_value=self._response("Hasil")) as mocked:
                bot._request([{"role": "user", "content": "Belajar"}], timeout=None)
            self.assertIsNone(mocked.call_args.kwargs["timeout"])

    def test_belajar_python_tidak_memanggil_gemma_dan_tidak_menyimpan_transkrip(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = self._bot(directory)
            bot.session_transcript = [
                {"role": "user", "content": "Aku makan nasi."},
                {"role": "assistant", "content": "Baik."},
            ]
            fact = {
                "fact_id": "python-fakta-1",
                "proposition": {"predicate": {"lemma": ["makan"]}},
                "provenance": {"source": "parser_semantik_pengguna", "turn": 1},
                "certainty": "dinyatakan_pembicara",
            }
            result = {
                "facts": [fact],
                "topics": ["makan nasi"],
                "stats": {
                    "user_messages": 1,
                    "recognized_messages": 1,
                    "facts": 1,
                    "topics": 1,
                },
            }
            progress = []
            with patch("src.gemma_direct_chat.belajar_dari_sesi", return_value=result), \
                 patch.object(bot, "_request", side_effect=AssertionError("Gemma tidak boleh dipanggil")):
                self.assertEqual(bot.learn(progress.append), 3)

            saved_text = bot.memory_path.read_text(encoding="utf-8")
            saved = json.loads(saved_text)
            self.assertEqual(saved["semantic_facts"], [fact])
            self.assertEqual(saved["topics"], ["makan nasi"])
            self.assertEqual(len(saved["conversation_examples"]), 1)
            self.assertEqual(saved["conversation_examples"][0]["messages"], [
                {"role": "user", "content": "Aku makan nasi."},
                {"role": "assistant", "content": "Baik."},
            ])
            self.assertIn("Aku makan nasi", saved_text)
            self.assertEqual(bot.session_transcript, [])
            self.assertGreater(bot.student.model.training_steps, 0)
            self.assertTrue(bot.student_path.exists())
            self.assertTrue(any("Student CPU diperbarui" in item for item in progress))
            self.assertTrue(any("Python memeriksa" in item for item in progress))

    def test_belajar_hanya_mengarsipkan_maksimal_sepuluh_baris(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = self._bot(directory)
            bot.session_transcript = [
                {"role": "user" if index % 2 == 0 else "assistant",
                 "content": f"Pesan {index + 1}"}
                for index in range(14)
            ]
            result = {
                "facts": [], "topics": [],
                "stats": {"user_messages": 7, "recognized_messages": 0,
                          "facts": 0, "topics": 0},
            }
            with patch("src.gemma_direct_chat.belajar_dari_sesi", return_value=result):
                self.assertEqual(bot.learn(), 1)
            saved = json.loads(bot.memory_path.read_text(encoding="utf-8"))
            messages = saved["conversation_examples"][0]["messages"]
            self.assertEqual(len(messages), 10)
            self.assertEqual(messages[0]["content"], "Pesan 5")
            self.assertEqual(messages[-1]["content"], "Pesan 14")

    def test_duplikasi_fakta_dan_topik_tidak_disimpan_ulang(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = self._bot(directory)
            fact = {
                "fact_id": "python-fakta-1",
                "proposition": {"predicate": {"lemma": ["makan"]}},
                "provenance": {"source": "parser_semantik_pengguna"},
            }
            bot.memory["semantic_facts"] = [fact]
            bot.memory["topics"] = ["makan nasi"]
            bot.session_transcript = [{"role": "user", "content": "Aku makan nasi."}]
            result = {
                "facts": [fact],
                "topics": ["Makan nasi"],
                "stats": {
                    "user_messages": 1,
                    "recognized_messages": 1,
                    "facts": 1,
                    "topics": 1,
                },
            }
            with patch("src.gemma_direct_chat.belajar_dari_sesi", return_value=result):
                self.assertEqual(bot.learn(), 1)
            self.assertEqual(len(bot.memory["semantic_facts"]), 1)
            self.assertEqual(bot.memory["topics"], ["makan nasi"])
            self.assertEqual(len(bot.memory["conversation_examples"]), 1)

    def test_memori_lama_dipertahankan_saat_migrasi(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            path.write_text(json.dumps({
                "version": 1,
                "facts": [{"content": "Fakta lama"}],
                "topics": ["topik lama"],
            }), encoding="utf-8")
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=path,
            )
            self.assertEqual(bot.memory["facts"], [{"content": "Fakta lama"}])
            self.assertEqual(bot.memory["topics"], ["topik lama"])
            self.assertEqual(bot.memory["semantic_facts"], [])
            self.assertEqual(bot.memory["conversation_examples"], [])

    def test_ctrl_c_keluar_tanpa_memulai_pembelajaran(self):
        class FakeChat:
            def __init__(self):
                self.session_transcript = [{"role": "user", "content": "Halo"}]
                self.learn_called = False

            def learn(self, progress_fn=None):
                self.learn_called = True

        bot = FakeChat()
        output = []
        jalankan(
            input_fn=lambda _prompt: (_ for _ in ()).throw(KeyboardInterrupt),
            output_fn=output.append,
            chat=bot,
        )
        self.assertFalse(bot.learn_called)


if __name__ == "__main__":
    unittest.main()
