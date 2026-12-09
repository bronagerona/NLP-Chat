"""Tes integrasi pengenalan dan jawaban untuk peran cara."""

import unittest

from src.chatbot import Chatbot


class MannerRoleAnsweringTests(unittest.TestCase):
    def test_adverbia_perlahan_disimpan_dan_dijawab_sebagai_cara(self):
        bot = Chatbot()

        pernyataan = bot.kirim("Aku berjalan perlahan.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(
            pernyataan["semantik_detail"]["makna"]["keterangan"][0]["jenis"],
            "cara",
        )

        fakta = bot.konteks["fakta"][0]["proposition"]
        self.assertTrue(
            any(item["relation"] == "cara" for item in fakta["adjuncts"]),
            fakta["adjuncts"],
        )

        jawaban = bot.kirim("Bagaimana aku berjalan?")
        self.assertEqual(jawaban["parser"], "cocok")
        self.assertEqual(jawaban["semantik"], "lengkap")
        self.assertEqual(jawaban["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(jawaban["jawaban"]["proposition"]["relasi"], "cara")
        self.assertEqual(
            jawaban["jawaban"]["proposition"]["nilai"]["lemma"],
            ["perlahan"],
        )
        self.assertEqual(jawaban["respons"], "Perlahan.")
        self.assertEqual(
            jawaban["jawaban"]["evidence"][0]["fact_id"],
            "turn-1",
        )

    def test_perlahan_lahan_dikenali_sebagai_cara(self):
        bot = Chatbot()
        hasil = bot.kirim("Aku berjalan perlahan-lahan.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(
            hasil["semantik_detail"]["makna"]["keterangan"][0]["jenis"],
            "cara",
        )


if __name__ == "__main__":
    unittest.main()
