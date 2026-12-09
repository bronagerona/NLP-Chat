"""Uji integrasi arah sebab-akibat dari penyimpanan sampai jawaban berbukti."""

import unittest

from src.answer_tool import bentuk_jawaban, realisasikan_proposisi
from src.chatbot import Chatbot


def pertanyaan_akibat(predikat="sakit"):
    return {
        "status": "lengkap",
        "makna": {
            "jenis": "pertanyaan",
            "target_pertanyaan": "akibat",
            "pelaku": {"lemma": ["aku"], "kata": ["aku"]},
            "predikat": {"lemma": [predikat], "kata": [predikat]},
            "objek": None,
            "pelengkap": None,
            "keterangan": [],
        },
    }


class ConsequenceRelationAnsweringTests(unittest.TestCase):
    def test_akibat_disimpan_dan_dijawab_dari_klausa_sebab(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku sakit, jadi aku istirahat.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)

        fakta = bot.konteks["fakta"][0]
        akibat = [
            item for item in fakta["proposition"]["adjuncts"]
            if item["relation"] == "akibat"
        ]
        self.assertEqual(len(akibat), 1)
        self.assertEqual(akibat[0]["value"]["jenis"], "pernyataan")
        self.assertEqual(akibat[0]["value"]["pelaku"]["lemma"], ["aku"])
        self.assertEqual(akibat[0]["value"]["predikat"]["lemma"], ["istirahat"])
        self.assertFalse(any(
            item["relation"] == "alasan"
            for item in fakta["proposition"]["adjuncts"]
        ))

        hasil = bentuk_jawaban({
            "semantic_interpretation": pertanyaan_akibat(),
            "available_facts": bot.konteks["fakta"],
        })
        self.assertEqual(hasil["status"], "jawaban_lengkap")
        self.assertEqual(hasil["proposition"]["relasi"], "akibat")
        self.assertEqual(hasil["proposition"]["nilai"]["predikat"]["lemma"], ["istirahat"])
        self.assertEqual(hasil["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(
            realisasikan_proposisi(hasil)["respons"],
            "Akibatnya, aku istirahat.",
        )

    def test_akibat_tidak_dibalik_menjadi_hubungan_sebaliknya(self):
        bot = Chatbot()
        bot.kirim("Aku sakit, jadi aku istirahat.")
        hasil = bentuk_jawaban({
            "semantic_interpretation": pertanyaan_akibat("istirahat"),
            "available_facts": bot.konteks["fakta"],
        })
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])

    def test_abstain_jika_fakta_tidak_mencatat_akibat(self):
        bot = Chatbot()
        bot.kirim("Aku sakit.")
        hasil = bentuk_jawaban({
            "semantic_interpretation": pertanyaan_akibat(),
            "available_facts": bot.konteks["fakta"],
        })
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])


if __name__ == "__main__":
    unittest.main()
