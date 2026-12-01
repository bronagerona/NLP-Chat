import unittest

from main import muat_kamus, muat_record_kamus
from src.lexical_analyzer import analisis_leksikal
from src.morphological_analyzer import analisis_morfologi
from src.normalizer import normalisasi
from src.parser import parse, parse_teks
from src.dialog_manager import konteks_baru, kelola_dialog
from src.semantic_interpreter import interpretasi_semantik
from src.tokenizer import tokenisasi




class PipelineIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kamus = muat_kamus()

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

    def test_banyak_entitas_di_luar_pola_didukung_tetap_parsial_dan_tidak_memilih_referen(self):
        teks = "Budi melihat Ani dan Siti."
        parser = parse_teks(teks, self.kamus)
        self.assertEqual(parser["status"], "sebagian")

        semantik = interpretasi_semantik(parser, muat_record_kamus())
        dialog = kelola_dialog(konteks_baru(), teks, semantik, intent="unknown")
        self.assertIsNone(dialog["konteks"]["rujukan_aktif"])
        self.assertIsNone(dialog["konteks"]["topik_aktif"])

    def test_klausa_majemuk_dengan_banyak_entitas_tidak_diratakan_jadi_satu_referen(self):
        teks = "Anak melihat ibu, dan ayah tidur."
        parser = parse_teks(teks, self.kamus)
        self.assertEqual(parser["status"], "cocok")
        self.assertEqual(parser["pola"], "MAJEMUK")
        self.assertEqual(len(parser["klausa"]), 2)

        semantik = interpretasi_semantik(parser, muat_record_kamus())
        self.assertEqual(semantik["makna"]["jenis"], "hubungan_antarklausa")
        self.assertEqual(len(semantik["makna"]["hubungan"]), 2)

        dialog = kelola_dialog(konteks_baru(), teks, semantik, intent="unknown")
        self.assertIsNone(dialog["konteks"]["rujukan_aktif"])
        self.assertIsNone(dialog["konteks"]["topik_aktif"])

    def test_kalimat_lengkap_dengan_entitas_baru_mengganti_kandidat_sebelumnya(self):
        pertama = parse_teks("Anak tidur.", self.kamus)
        semantik_pertama = interpretasi_semantik(pertama, muat_record_kamus())
        awal = kelola_dialog(konteks_baru(), "Anak tidur.", semantik_pertama, intent="unknown")

        kedua = parse_teks("Ibu datang.", self.kamus)
        semantik_kedua = interpretasi_semantik(kedua, muat_record_kamus())
        lanjut = kelola_dialog(awal["konteks"], "Ibu datang.", semantik_kedua, intent="unknown")

        self.assertEqual(lanjut["konteks"]["rujukan_aktif"]["entitas"]["kata"], ["Ibu"])
        self.assertEqual(lanjut["topik_aktif"], ["datang"])
        self.assertIsNone(lanjut["konteks_terkait"])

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
