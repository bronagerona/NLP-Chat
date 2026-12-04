import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

from src.gemma_direct_chat import GemmaDirectChat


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

    def test_belajar_menyimpan_hanya_memori_terstruktur_bukan_transkrip(self):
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
                self.assertEqual(bot.learn(), 1)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(len(saved["facts"]), 1)
            self.assertNotIn("Aku sedang mengembangkan", path.read_text(encoding="utf-8"))
            self.assertEqual(bot.history, [])

    def test_duplikasi_fakta_ditolak(self):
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
            learned = {"facts": [fact, fact], "topics": []}
            bot.history = [{"role": "user", "content": "Aku mengembangkan NLP-Chat."}]
            with patch.object(bot, "_request", return_value=json.dumps(learned)):
                self.assertEqual(bot.learn(), 1)


if __name__ == "__main__":
    unittest.main()
