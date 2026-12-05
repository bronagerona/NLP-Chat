import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

from src.gemma_direct_chat import GemmaDirectChat, jalankan


class GemmaDirectChatTests(unittest.TestCase):
    def _response(self, text):
        return BytesIO(json.dumps({"choices": [{"message": {"content": text}}]}).encode())

    def test_chat_langsung_tidak_menggunakan_pipeline_joni(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
            )
            with patch.object(bot, "_request", return_value="Hai, ada cerita apa?") as request:
                answer = bot.chat("Halo")
            self.assertEqual(answer, "Hai, ada cerita apa?")
            messages = request.call_args.args[0]
            self.assertEqual([m["role"] for m in messages], ["system", "user"])
            self.assertNotIn("parser", messages[0]["content"].lower())

    def test_belajar_menyimpan_fakta_dan_topik_bukan_transkrip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=path,
            )
            bot.history = [
                {"role": "user", "content": "Aku sedang mengembangkan NLP-Chat."},
                {"role": "assistant", "content": "Menarik, apa targetnya?"},
            ]
            learned = {
                "facts": [{
                    "content": "Pengguna mengembangkan proyek NLP-Chat.",
                    "category": "proyek",
                    "source": "user",
                    "confidence": "high",
                }],
                "topics": ["pengembangan chatbot"],
            }
            with patch.object(bot, "_request", return_value=json.dumps(learned)):
                self.assertEqual(bot.learn(), 2)
            self.assertEqual(bot.last_learning_stats, {"facts": 1, "topics": 1})
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(len(saved["facts"]), 1)
            self.assertEqual(saved["topics"], ["pengembangan chatbot"])
            self.assertNotIn("Aku sedang mengembangkan", path.read_text(encoding="utf-8"))
            self.assertEqual(bot.history, [])

    def test_duplikasi_fakta_dan_topik_ditolak(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=path,
            )
            fact = {
                "content": "Pengguna mengembangkan NLP-Chat.",
                "category": "proyek",
                "source": "user",
                "confidence": "high",
            }
            bot.memory["topics"] = ["chatbot"]
            learned = {
                "facts": [fact, fact],
                "topics": ["Chatbot", "pemrosesan bahasa"],
            }
            bot.history = [{"role": "user", "content": "Aku mengembangkan NLP-Chat."}]
            with patch.object(bot, "_request", return_value=json.dumps(learned)):
                self.assertEqual(bot.learn(), 2)
            self.assertEqual(bot.last_learning_stats, {"facts": 1, "topics": 1})

    def test_topik_tetap_dihitung_meski_tidak_ada_fakta_baru(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=path,
            )
            bot.session_transcript = [
                {"role": "user", "content": "Apa bedanya banyak bicara dan memahami?"},
                {"role": "assistant", "content": "Memahami berarti menangkap maksud dan perspektif."},
            ]
            learned = {"facts": [], "topics": ["pemahaman dalam percakapan"]}
            with patch.object(bot, "_request", return_value=json.dumps(learned)):
                self.assertEqual(bot.learn(), 1)
            self.assertEqual(bot.last_learning_stats, {"facts": 0, "topics": 1})
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["topics"], ["pemahaman dalam percakapan"])

    def test_riwayat_chat_dibatasi_agar_prompt_tetap_ringan(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
            )
            with patch.object(bot, "_request", return_value="Jawaban") as request:
                for index in range(5):
                    bot.chat(f"Pesan {index}")
            self.assertEqual(len(bot.history), 6)
            self.assertEqual(len(request.call_args.args[0]), 8)

    def test_pembelajaran_memproses_transkrip_dalam_beberapa_bagian(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=path,
            )
            bot.session_transcript = [
                {"role": "user", "content": f"Fakta {i}"}
                for i in range(13)
            ]
            learned = {
                "facts": [{
                    "content": "Pengguna sedang mengembangkan chatbot.",
                    "category": "proyek",
                    "source": "user",
                    "confidence": "high",
                }],
                "topics": ["chatbot"],
            }
            with patch.object(bot, "_request", return_value=json.dumps(learned)) as request:
                self.assertEqual(bot.learn(), 2)
            self.assertEqual(request.call_count, 4)
            self.assertEqual(len(json.loads(path.read_text())["facts"]), 1)
            self.assertEqual(len(json.loads(path.read_text())["topics"]), 1)
            self.assertEqual(bot.session_transcript, [])

    def test_json_tidak_valid_dicoba_ulang_sebelum_gagal(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
            )
            bot.session_transcript = [
                {"role": "user", "content": "Apa arti memahami orang lain?"},
                {"role": "assistant", "content": "Memahami berarti menangkap maksud."},
            ]
            learned = {"facts": [], "topics": ["pemahaman orang lain"]}
            with patch.object(
                bot, "_request",
                side_effect=["JSON rusak", json.dumps(learned)],
            ) as request:
                self.assertEqual(bot.learn(), 1)
            self.assertEqual(request.call_count, 2)
            self.assertEqual(bot.memory["topics"], ["pemahaman orang lain"])
            self.assertEqual(bot.session_transcript, [])

    def test_hasil_bagian_pertama_tetap_tersimpan_jika_bagian_kedua_gagal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=path,
            )
            bot.session_transcript = [
                {"role": "user", "content": f"Pesan {i}"}
                for i in range(7)
            ]
            learned = {
                "facts": [{
                    "content": "Tujuan pengguna adalah membuat chatbot alami.",
                    "category": "tujuan",
                    "source": "user",
                    "confidence": "high",
                }],
                "topics": ["percakapan alami"],
            }
            with patch.object(
                bot, "_request",
                side_effect=[json.dumps(learned), ValueError("HTTP 400")]
            ):
                with self.assertRaisesRegex(ValueError, "HTTP 400"):
                    bot.learn()
            saved = json.loads(path.read_text())
            self.assertEqual(len(saved["facts"]), 1)
            self.assertEqual(saved["topics"], ["percakapan alami"])
            self.assertEqual(len(bot.session_transcript), 7)


    def test_permintaan_belajar_tidak_memiliki_batas_waktu(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
                timeout=120,
            )
            bot.session_transcript = [
                {"role": "user", "content": "Apa makna memahami?"},
                {"role": "assistant", "content": "Memahami berarti menangkap maksud."},
            ]
            learned = {"facts": [], "topics": ["pemahaman makna"]}
            with patch.object(
                bot, "_request", return_value=json.dumps(learned)
            ) as request:
                self.assertEqual(bot.learn(), 1)
            self.assertIsNone(request.call_args.kwargs["timeout"])
            self.assertEqual(request.call_args.kwargs["max_tokens"], 128)

    def test_pembelajaran_menyelesaikan_semua_bagian_tanpa_deadline(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
            )
            bot.session_transcript = [
                {"role": "user", "content": f"Pesan {i}"}
                for i in range(9)
            ]
            learned = {"facts": [], "topics": []}
            with patch.object(
                bot, "_request", return_value=json.dumps(learned)
            ) as request:
                self.assertEqual(bot.learn(), 0)
            self.assertEqual(request.call_count, 3)
            self.assertTrue(all(
                call.kwargs["timeout"] is None
                for call in request.call_args_list
            ))
            self.assertEqual(bot.session_transcript, [])

    def test_request_default_timeout_tetap_dipakai_untuk_chat(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
                timeout=37,
            )
            with patch(
                "src.gemma_direct_chat.urlopen",
                return_value=self._response("Jawaban"),
            ) as urlopen_mock:
                bot._request([{"role": "user", "content": "Halo"}])
            self.assertEqual(urlopen_mock.call_args.kwargs["timeout"], 37)

    def test_request_none_berarti_tanpa_timeout(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
                timeout=37,
            )
            with patch(
                "src.gemma_direct_chat.urlopen",
                return_value=self._response("Hasil"),
            ) as urlopen_mock:
                bot._request(
                    [{"role": "user", "content": "Belajar"}],
                    timeout=None,
                )
            self.assertIsNone(urlopen_mock.call_args.kwargs["timeout"])

    def test_pembelajaran_yang_dibatalkan_tidak_menghapus_transkrip(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
            )
            original = [
                {"role": "user", "content": "Ajari aku memahami pertanyaan."},
                {"role": "assistant", "content": "Mulailah dengan mengenali maksud."},
            ]
            bot.session_transcript = list(original)
            with patch.object(bot, "_request", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    bot.learn()
            self.assertEqual(bot.session_transcript, original)


    def test_perintah_belajar_memulai_pembelajaran_dan_menampilkan_progres(self):
        class FakeChat:
            def __init__(self):
                self.session_transcript = [{"role": "user", "content": "Halo"}]
                self.learn_called = False
                self.received_progress = None

            def learn(self, progress_fn=None):
                self.learn_called = True
                self.received_progress = progress_fn
                progress_fn("Pembelajaran dimulai.")
                self.session_transcript.clear()
                return 1

            def chat(self, message):
                return "Jawaban"

            def reset_session(self):
                self.session_transcript.clear()

        bot = FakeChat()
        prompts = iter(["belajar", ""])
        output = []

        def input_fn(_prompt):
            value = next(prompts)
            if value == "":
                raise KeyboardInterrupt
            return value

        jalankan(input_fn=input_fn, output_fn=output.append, chat=bot)
        self.assertTrue(bot.learn_called)
        self.assertIs(bot.received_progress, output.append)
        self.assertIn("Pembelajaran dimulai.", output)
        self.assertTrue(any("ketik 'belajar'" in line for line in output))

    def test_ctrl_c_keluar_tanpa_memulai_pembelajaran_otomatis(self):
        class FakeChat:
            def __init__(self):
                self.session_transcript = [{"role": "user", "content": "Halo"}]
                self.learn_called = False

            def learn(self, progress_fn=None):
                self.learn_called = True
                return 0

        bot = FakeChat()
        output = []
        jalankan(
            input_fn=lambda _prompt: (_ for _ in ()).throw(KeyboardInterrupt),
            output_fn=output.append,
            chat=bot,
        )
        self.assertFalse(bot.learn_called)
        self.assertTrue(any("ketik 'belajar'" in line for line in output))

    def test_learn_melaporkan_awal_setiap_bagian_dan_selesai(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = GemmaDirectChat(
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                memory_path=Path(directory) / "memory.json",
            )
            bot.session_transcript = [
                {"role": "user", "content": f"Pesan {i}"} for i in range(5)
            ]
            learned = {"facts": [], "topics": ["topik belajar"]}
            progress = []
            with patch.object(bot, "_request", return_value=json.dumps(learned)):
                self.assertEqual(bot.learn(progress_fn=progress.append), 1)
            self.assertTrue(any("Pembelajaran dimulai" in line for line in progress))
            self.assertTrue(any("Bagian 1/3" in line for line in progress))
            self.assertTrue(any("Bagian 3/3 selesai" in line for line in progress))
            self.assertTrue(any("Pembelajaran selesai" in line for line in progress))


if __name__ == "__main__":
    unittest.main()
