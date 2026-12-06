import json
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import URLError

from src.neural_generator import LocalNeuralGenerator


class LocalNeuralGeneratorTests(unittest.TestCase):
    def _response(self, text):
        payload = {
            "choices": [{"message": {"content": text}}],
        }
        return BytesIO(json.dumps(payload).encode("utf-8"))

    def test_endpoint_nonaktif_tidak_memanggil_server(self):
        generator = LocalNeuralGenerator(endpoint=None)
        with patch("src.neural_generator.urlopen") as urlopen:
            self.assertIsNone(generator.generate("Halo"))
        urlopen.assert_not_called()

    def test_mengirim_konteks_dan_menyimpan_riwayat_percakapan(self):
        generator = LocalNeuralGenerator(
            endpoint="http://127.0.0.1:8080/v1/chat/completions"
        )
        context = {
            "persona": {"nama": "Joni", "peran": "Jagoan Parser"},
            "intent": "pernyataan",
            "semantic_interpretation": {"status": "lengkap"},
            "available_facts": [{
                "proposition": {"object": {"lemma": ["sepeda"]}},
                "provenance": {"source": "klaim_pembicara"},
                "certainty": "dinyatakan_pembicara",
            }],
            "dialog_history": [],
        }
        with patch(
            "src.neural_generator.urlopen",
            side_effect=[self._response("Wah, sepeda baru!"), self._response("Merah, ya?")],
        ) as urlopen:
            first = generator.generate("Aku membeli sepeda.", context)
            second = generator.generate("Warnanya merah.", context)

        self.assertEqual(first, "Wah, sepeda baru!")
        self.assertEqual(second, "Merah, ya?")
        first_request = urlopen.call_args_list[0].args[0]
        second_request = urlopen.call_args_list[1].args[0]
        first_payload = json.loads(first_request.data.decode("utf-8"))
        second_payload = json.loads(second_request.data.decode("utf-8"))
        self.assertEqual(first_request.full_url, "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(first_payload["messages"][-1]["content"], "Aku membeli sepeda.")
        self.assertEqual(
            [message["role"] for message in first_payload["messages"]],
            ["system", "user"],
        )
        self.assertIn("verified_facts", first_payload["messages"][0]["content"])
        self.assertIn("Joni, Jagoan Parser", first_payload["messages"][0]["content"])
        self.assertNotIn('"answer_tool"', first_payload["messages"][0]["content"])
        self.assertNotIn('"response_plan"', first_payload["messages"][0]["content"])
        self.assertEqual(
            [message["role"] for message in second_payload["messages"]],
            ["system", "user", "assistant", "user"],
        )
        self.assertEqual(second_payload["messages"][-3]["content"], "Aku membeli sepeda.")
        self.assertEqual(second_payload["messages"][-2]["content"], "Wah, sepeda baru!")


    def test_memori_dialog_dikirim_sebagai_konteks_yang_tidak_boleh_disalin(self):
        generator = LocalNeuralGenerator(
            endpoint="http://127.0.0.1:8080/v1/chat/completions"
        )
        context = {
            "learned_dialog_context": {
                "examples": [{
                    "instruction": "Tetangga memutar musik keras.",
                    "response": "Bicarakan dengan sopan.",
                }],
                "conversations": [{
                    "title": "Membahas tetangga",
                    "turns": [{"speaker": "Warga", "text": "Mari bicara baik-baik."}],
                }],
            }
        }
        with patch(
            "src.neural_generator.urlopen",
            return_value=self._response("Sampaikan keberatan dengan tenang."),
        ) as urlopen:
            generator.generate("Tetanggaku berisik.", context)
        request = urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        system_prompt = payload["messages"][0]["content"]
        self.assertIn("response_example", system_prompt)
        self.assertIn("Membahas tetangga", system_prompt)
        self.assertIn("bukan bank jawaban", system_prompt)

    def test_kegagalan_server_mengembalikan_fallback_tanpa_memutus_chatbot(self):
        generator = LocalNeuralGenerator(endpoint="http://127.0.0.1:8080/v1/chat/completions")
        with patch(
            "src.neural_generator.urlopen",
            side_effect=[URLError("server tidak aktif"), self._response("Halo kembali.")],
        ):
            self.assertIsNone(
                generator.generate("Halo", fallback_response="Halo.")
            )
            self.assertIn("URLError", generator.last_error)
            self.assertEqual(
                generator.generate("Apa kabar?"),
                "Halo kembali.",
            )

    def test_reset_menghapus_riwayat_neural(self):
        generator = LocalNeuralGenerator(endpoint="http://127.0.0.1:8080/v1/chat/completions")
        with patch("src.neural_generator.urlopen", return_value=self._response("Hai.")):
            generator.generate("Halo")
        generator.reset()
        self.assertEqual(generator._history, [])


if __name__ == "__main__":
    unittest.main()
