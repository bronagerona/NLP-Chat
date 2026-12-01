"""Evaluasi lintas pipeline untuk variasi bahasa dan batas cakupan."""

import json
import unittest
from pathlib import Path

from src.chatbot import Chatbot
from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
KAMUS_PATH = ROOT / "data" / "kamus.json"
KORPUS_PATH = ROOT / "tests" / "data" / "kalimat_uji_pipeline.json"


class EvaluationCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with KAMUS_PATH.open("r", encoding="utf-8") as file:
            cls.kamus = json.load(file)
        with KORPUS_PATH.open("r", encoding="utf-8") as file:
            cls.korpus = json.load(file)

    def test_korpus_mencakup_kategori_uji_utama(self):
        kategori = {kasus["kategori"] for kasus in self.korpus}
        self.assertTrue({
            "deklaratif", "pipeline_morfologi", "negasi", "normalisasi",
            "pertanyaan", "perintah", "kalimat_majemuk", "batas_cakupan"
        }.issubset(kategori))

    def test_semua_kasus_korpus_memiliki_hasil_yang_diharapkan(self):
        for kasus in self.korpus:
            with self.subTest(kasus=kasus["id"]):
                hasil = parse_teks(kasus["teks"], self.kamus)
                self.assertEqual(hasil["status"], kasus["status"])
                self.assertEqual(hasil["pola"], kasus["pola"])
                self.assertEqual(hasil["jenis_kalimat"], kasus["jenis"])

    def test_variasi_negasi_informal_memiliki_analisis_setara(self):
        hasil = [
            parse_teks(f"Aku {variasi} makan.", self.kamus)
            for variasi in ("tidak", "nggak", "gak", "enggak", "ga")
        ]
        self.assertTrue(all(item["status"] == "cocok" for item in hasil))
        self.assertTrue(all(item["pola"] == "S-P" for item in hasil))
        self.assertTrue(all(
            item["unsur"][1]["lemma"] == ["tidak", "makan"]
            for item in hasil
        ))

    def test_salah_ketik_tidak_dikoreksi_menjadi_lemma_lain(self):
        hasil = parse_teks("Aku makn buku.", self.kamus)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertIn("makn", hasil["alasan"])

    def test_kata_di_luar_kamus_tidak_ditebak(self):
        hasil = parse_teks("Aku makan mayur.", self.kamus)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertIn("mayur", hasil["alasan"])

    def test_chatbot_menyapa_dan_menangani_pertanyaan_di_luar_kb(self):
        bot = Chatbot()
        sapaan = bot.kirim("Halo")
        pertanyaan = bot.kirim("Apa ibu kota Indonesia?")
        self.assertEqual(sapaan["intent"], "sapaan")
        self.assertIn("Halo!", sapaan["respons"])
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertTrue(
            "informasi" in pertanyaan["respons"].lower()
            or "jelaskan" in pertanyaan["respons"].lower()
        )


if __name__ == "__main__":
    unittest.main()
