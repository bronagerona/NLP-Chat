"""Uji resolusi konteks untuk pertanyaan eliptis 'Apa akibatnya?'."""

import unittest
from copy import deepcopy

from src.chatbot import Chatbot


class EllipticalConsequenceQuestionTests(unittest.TestCase):
    def test_akibat_diambil_dari_giliran_tepat_sebelumnya(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku sakit, jadi aku istirahat.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        jawaban = bot.kirim("Apa akibatnya?")
        self.assertEqual(jawaban["parser"], "cocok")
        self.assertEqual(jawaban["semantik"], "lengkap")
        self.assertEqual(jawaban["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(jawaban["jawaban"]["proposition"]["relasi"], "akibat")
        self.assertEqual(jawaban["jawaban"]["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(jawaban["respons"], "Akibatnya, aku istirahat.")

    def test_tidak_melompati_giliran_yang_tidak_memiliki_akibat(self):
        bot = Chatbot()
        bot.kirim("Aku sakit, jadi aku istirahat.")
        bot.kirim("Aku lapar.")

        jawaban = bot.kirim("Apa akibatnya?")
        self.assertEqual(jawaban["parser"], "cocok")
        self.assertEqual(
            jawaban["jawaban"]["status"], "informasi_tidak_tersedia"
        )

    def test_meminta_klarifikasi_jika_ada_dua_acuan_akibat(self):
        bot = Chatbot()
        bot.kirim("Aku sakit, jadi aku istirahat.")
        fakta_kedua = deepcopy(bot.konteks["fakta"][0])
        fakta_kedua["fact_id"] = "turn-1-alternatif"
        fakta_kedua["proposition"]["adjuncts"][0]["value"]["predikat"] = {
            "lemma": ["menangis"],
            "kata": ["menangis"],
            "kategori": "tindakan",
            "polaritas": "positif",
            "negasi": [],
            "aspek": [],
            "makna": [],
        }
        bot.konteks["fakta"].append(fakta_kedua)

        jawaban = bot.kirim("Apa akibatnya?")
        self.assertEqual(
            jawaban["jawaban"]["status"], "perlu_klarifikasi"
        )


if __name__ == "__main__":
    unittest.main()
