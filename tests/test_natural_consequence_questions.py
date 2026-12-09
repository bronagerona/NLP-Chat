"""Uji pertanyaan akibat alami melalui Parser, Semantik, dan Answer Tool."""

import unittest

from src.chatbot import Chatbot


class NaturalConsequenceQuestionTests(unittest.TestCase):
    def test_apa_akibat_dari_klausa_penyebab(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku sakit, jadi aku istirahat.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Apa akibat dari aku sakit?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(
            pertanyaan["makna"]["target_pertanyaan"], "akibat"
        )
        self.assertEqual(
            pertanyaan["jawaban"]["status"], "jawaban_lengkap"
        )
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["relasi"], "akibat"
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1"
        )
        self.assertEqual(
            pertanyaan["respons"], "Akibatnya, aku istirahat."
        )

    def test_apa_akibat_tanpa_preposisi_dari(self):
        bot = Chatbot()
        bot.kirim("Aku sakit, jadi aku istirahat.")
        pertanyaan = bot.kirim("Apa akibat aku sakit?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(
            pertanyaan["respons"], "Akibatnya, aku istirahat."
        )

    def test_abstain_jika_fakta_penyebab_tidak_memiliki_akibat(self):
        bot = Chatbot()
        bot.kirim("Aku sakit.")
        pertanyaan = bot.kirim("Apa akibat dari aku sakit?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(
            pertanyaan["jawaban"]["status"], "informasi_tidak_tersedia"
        )


if __name__ == "__main__":
    unittest.main()
