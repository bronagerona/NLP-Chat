import unittest
from unittest.mock import patch

from src.chatbot import Chatbot


class ChatbotNeuralIntegrationTests(unittest.TestCase):
    @patch("src.chatbot.LocalNeuralGenerator")
    def test_neural_generator_menggantikan_realisasi_bahasa_dengan_jawaban_model(self, generator_class):
        generator = generator_class.return_value
        generator.generate.return_value = "Halo juga! Ada cerita apa hari ini?"
        bot = Chatbot(neural_endpoint="http://127.0.0.1:8080/v1/chat/completions")

        result = bot.kirim("Halo", addressee_id="joni")

        self.assertEqual(
            result["respons"],
            "Halo juga! Ada cerita apa hari ini?",
        )
        self.assertEqual(result["generator"], "neural")
        generator.generate.assert_called_once()
        context = generator.generate.call_args.args[1]
        self.assertEqual(context["persona"]["nama"], "Joni")
        self.assertIn("semantic_interpretation", context)


    @patch("src.chatbot.LocalNeuralGenerator")
    def test_memori_dialog_diteruskan_sebagai_konteks_bukan_jawaban_tetap(self, generator_class):
        generator = generator_class.return_value
        generator.generate.return_value = "Aku paham. Ceritakan lebih lanjut."
        bot = Chatbot(neural_endpoint="http://127.0.0.1:8080/v1/chat/completions")
        learned_context = {
            "examples": [{
                "score": 0.8,
                "instruction": "Tetangga memutar musik keras.",
                "response": "Bicarakan dengan sopan.",
            }],
            "conversations": [],
        }
        bot.dialog_retriever = type(
            "FakeRetriever", (), {
                "context_for": lambda self, query: learned_context
            }
        )()

        bot.kirim("Tetanggaku memutar musik keras.", addressee_id="joni")

        context = generator.generate.call_args.args[1]
        self.assertEqual(context["learned_dialog_context"], learned_context)

    @patch("src.chatbot.LocalNeuralGenerator")
    def test_answer_tool_tetap_menjadi_fallback_jika_server_neural_gagal(self, generator_class):
        generator = generator_class.return_value
        generator.generate.return_value = None
        bot = Chatbot(neural_endpoint="http://127.0.0.1:8080/v1/chat/completions")

        result = bot.kirim("Halo", addressee_id="joni")

        self.assertEqual(result["respons"], "Halo.")
        self.assertEqual(result["generator"], "answer_tool")

    @patch("src.chatbot.LocalNeuralGenerator")
    def test_reset_chatbot_juga_mereset_riwayat_model(self, generator_class):
        bot = Chatbot(neural_endpoint="http://127.0.0.1:8080/v1/chat/completions")
        bot.reset()
        generator_class.return_value.reset.assert_called_once()


if __name__ == "__main__":
    unittest.main()
