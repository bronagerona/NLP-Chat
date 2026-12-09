"""Audit integrasi peran keterangan dari pernyataan sampai jawaban."""

import unittest

from src.chatbot import Chatbot


class AdjunctRoleAnsweringTests(unittest.TestCase):
    def _uji_peran(self, pernyataan, pertanyaan, relasi, nilai, respons):
        bot = Chatbot()
        hasil_pernyataan = bot.kirim(pernyataan)
        self.assertEqual(hasil_pernyataan["parser"], "cocok", pernyataan)
        self.assertEqual(hasil_pernyataan["semantik"], "lengkap", pernyataan)
        self.assertEqual(len(bot.konteks["fakta"]), 1)
        fakta = bot.konteks["fakta"][0]["proposition"]
        self.assertTrue(
            any(item["relation"] == relasi for item in fakta["adjuncts"]),
            fakta["adjuncts"],
        )

        hasil_pertanyaan = bot.kirim(pertanyaan)
        self.assertEqual(hasil_pertanyaan["parser"], "cocok", pertanyaan)
        self.assertEqual(hasil_pertanyaan["semantik"], "lengkap", pertanyaan)
        self.assertEqual(hasil_pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        jawaban = hasil_pertanyaan["jawaban"]["proposition"]
        self.assertEqual(jawaban["relasi"], relasi)
        self.assertEqual(jawaban["nilai"]["lemma"], nilai)
        self.assertEqual(hasil_pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(hasil_pertanyaan["respons"], respons)

    def test_lokasi_dari_fakta_pernyataan(self):
        self._uji_peran(
            "Aku tidur di rumah.",
            "Di mana aku tidur?",
            "lokasi",
            ["di", "rumah"],
            "Di rumah.",
        )

    def test_waktu_dari_fakta_pernyataan(self):
        self._uji_peran(
            "Aku pergi kemarin.",
            "Kapan aku pergi?",
            "waktu",
            ["kemarin"],
            "Kemarin.",
        )

    def test_tujuan_dari_fakta_pernyataan(self):
        self._uji_peran(
            "Aku pergi ke sekolah.",
            "Ke mana aku pergi?",
            "tujuan",
            ["ke", "sekolah"],
            "Ke sekolah.",
        )

    def test_asal_dari_fakta_pernyataan(self):
        self._uji_peran(
            "Aku datang dari rumah.",
            "Dari mana aku datang?",
            "asal",
            ["dari", "rumah"],
            "Dari rumah.",
        )


if __name__ == "__main__":
    unittest.main()
