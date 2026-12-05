import json
import unittest
from unittest.mock import patch

from src.python_session_learner import belajar_dari_sesi


class PythonSessionLearnerTests(unittest.TestCase):
    def _semantic(self):
        return {
            "status": "lengkap",
            "jenis_kalimat": "deklaratif",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {
                    "lemma": ["aku"],
                    "kata": ["Aku"],
                    "jenis": "rujukan_pronominal",
                    "status_rujukan": "belum_ditentukan",
                },
                "predikat": {
                    "lemma": ["makan"],
                    "kata": ["makan"],
                    "polaritas": "positif",
                    "negasi": [],
                },
                "objek": {
                    "lemma": ["nasi"],
                    "kata": ["nasi"],
                    "jenis": "entitas_nominal",
                },
                "pelengkap": None,
                "keterangan": [],
            },
        }

    def test_hanya_klaim_pengguna_yang_dipelajari_tanpa_teks_asli(self):
        parser_result = {
            "status": "cocok",
            "jenis_kalimat": "deklaratif",
            "pola": "S-P-O",
            "unsur": [],
        }
        with patch(
            "src.python_session_learner.parse_teks",
            return_value=parser_result,
        ) as parser, patch(
            "src.python_session_learner.interpretasi_semantik",
            return_value=self._semantic(),
        ):
            result = belajar_dari_sesi(
                [
                    {"role": "user", "content": "Aku makan nasi."},
                    {"role": "assistant", "content": "Aku suka hujan."},
                ],
                {},
                {},
            )

        self.assertEqual(parser.call_count, 1)
        self.assertEqual(result["stats"]["user_messages"], 1)
        self.assertEqual(result["stats"]["facts"], 1)
        self.assertEqual(result["topics"], ["makan nasi"])
        self.assertEqual(len(result["facts"]), 1)
        fact = result["facts"][0]
        self.assertEqual(fact["proposition"]["predicate"]["lemma"], ["makan"])
        self.assertEqual(fact["provenance"]["source"], "parser_semantik_pengguna")
        self.assertNotIn("text", fact["provenance"])
        self.assertNotIn("Aku makan nasi", json.dumps(result, ensure_ascii=False))

    def test_pesan_asisten_tidak_diproses_sebagai_fakta_pengguna(self):
        with patch("src.python_session_learner.parse_teks") as parser:
            result = belajar_dari_sesi(
                [{"role": "assistant", "content": "Aku makan nasi."}],
                {},
                {},
            )
        parser.assert_not_called()
        self.assertEqual(result["facts"], [])
        self.assertEqual(result["topics"], [])
        self.assertEqual(result["stats"]["user_messages"], 0)


if __name__ == "__main__":
    unittest.main()
