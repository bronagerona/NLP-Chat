"""Uji integrasi hubungan sebab-akibat sampai jawaban berbukti."""

import unittest

from src.chatbot import Chatbot


class ReasonRelationAnsweringTests(unittest.TestCase):
    def test_mengapa_dijawab_dari_klausa_sebab(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku pergi karena hujan turun.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)

        fakta = bot.konteks["fakta"][0]
        alasan = [
            item for item in fakta["proposition"]["adjuncts"]
            if item["relation"] == "alasan"
        ]
        self.assertEqual(len(alasan), 1)
        self.assertEqual(alasan[0]["value"]["jenis"], "pernyataan")
        self.assertEqual(alasan[0]["value"]["pelaku"]["lemma"], ["hujan"])
        self.assertEqual(alasan[0]["value"]["predikat"]["lemma"], ["turun"])

        pertanyaan = bot.kirim("Mengapa aku pergi?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(pertanyaan["jawaban"]["proposition"]["relasi"], "alasan")
        self.assertEqual(pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(pertanyaan["respons"], "Karena hujan turun.")

    def test_mengapa_abstain_jika_alasan_tidak_dicatat(self):
        bot = Chatbot()
        bot.kirim("Aku pergi.")
        pertanyaan = bot.kirim("Mengapa aku pergi?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["jawaban"]["status"], "informasi_tidak_tersedia")
        self.assertNotEqual(pertanyaan["respons"], "Karena hujan turun.")


if __name__ == "__main__":
    unittest.main()
