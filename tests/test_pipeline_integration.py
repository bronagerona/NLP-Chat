import json
import unittest
from pathlib import Path

from src.lexical_analyzer import analisis_leksikal
from src.morphological_analyzer import analisis_morfologi
from src.normalizer import normalisasi
from src.parser import parse, parse_teks
from src.tokenizer import tokenisasi


ROOT = Path(__file__).resolve().parents[1]
KAMUS_PATH = ROOT / "data" / "kamus.json"


class PipelineIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with KAMUS_PATH.open("r", encoding="utf-8") as file:
            cls.kamus = json.load(file)

    def test_alur_tahap_per_tahap_setara_dengan_parse_teks(self):
        teks = "AKU nggak membaca buku!"

        tokens = tokenisasi(teks)
        self.assertEqual(tokens, ["AKU", "nggak", "membaca", "buku", "!"])

        tokens_normal = normalisasi(tokens)
        self.assertEqual(tokens_normal, ["aku", "tidak", "membaca", "buku", "!"])

        leksikal = analisis_leksikal(tokens, tokens_normal, self.kamus)
        self.assertEqual(leksikal[2]["status"], "tidak_ditemukan")
        self.assertEqual(leksikal[2]["token_normal"], "membaca")

        morfologi = analisis_morfologi(leksikal, self.kamus)
        self.assertEqual(morfologi[2]["lemma"], "baca")
        self.assertEqual(morfologi[2]["pos"], self.kamus["baca"])
        self.assertEqual(morfologi[2]["status_morfologi"], "ditemukan")

        hasil_manual = parse(morfologi)
        hasil_publik = parse_teks(teks, self.kamus)
        self.assertEqual(hasil_publik, hasil_manual)
        self.assertEqual(hasil_publik["status"], "cocok")
        self.assertEqual(hasil_publik["pola"], "S-P-O")
        self.assertEqual(hasil_publik["unsur"][1]["lemma"], ["tidak", "baca"])

    def test_kata_tidak_dikenal_tidak_dilewati_atau_ditebak(self):
        tokens = tokenisasi("Aku makan mayur.")
        normal = normalisasi(tokens)
        leksikal = analisis_leksikal(tokens, normal, self.kamus)
        morfologi = analisis_morfologi(leksikal, self.kamus)

        self.assertEqual(morfologi[2]["kata"], "mayur")
        self.assertIsNone(morfologi[2]["lemma"])
        self.assertEqual(morfologi[2]["pos"], "unknown")

        hasil = parse(morfologi)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertIn("mayur", hasil["alasan"])

    def test_tanda_baca_akhir_tidak_masuk_unsur_sintaksis(self):
        hasil = parse_teks("Aku tidur!", self.kamus)

        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        semua_token_unsur = [
            token
            for unsur in hasil["unsur"]
            for token in unsur["kata"]
        ]
        self.assertNotIn("!", semua_token_unsur)

    def test_kalimat_majemuk_menyimpan_analisis_kedua_klausa(self):
        hasil = parse_teks("Aku makan, tetapi dia tidur.", self.kamus)

        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "MAJEMUK")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_setara")
        self.assertEqual(len(hasil["klausa"]), 2)
        self.assertEqual(hasil["klausa"][0]["pola"], "S-P")
        self.assertEqual(hasil["klausa"][1]["pola"], "S-P")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "pertentangan")

    def test_input_kosong_dan_tanda_baca_saja_tidak_cocok(self):
        for teks in ("", "   \n\t", "!!!"):
            with self.subTest(teks=teks):
                hasil = parse_teks(teks, self.kamus)
                self.assertEqual(hasil["status"], "tidak_cocok")
                self.assertIsNone(hasil["pola"])

    def test_pipeline_tidak_mengubah_kamus(self):
        kamus_sebelum = dict(self.kamus)

        parse_teks("Aku membaca buku.", self.kamus)

        self.assertEqual(self.kamus, kamus_sebelum)
        self.assertEqual(len(self.kamus), 550)
        self.assertNotIn("membaca", self.kamus)
        self.assertNotIn("mayur", self.kamus)


if __name__ == "__main__":
    unittest.main()
