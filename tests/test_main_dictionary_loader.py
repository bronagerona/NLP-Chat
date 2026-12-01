import unittest

from main import muat_kamus, muat_record_kamus
from src.lexical_analyzer import analisis_leksikal
from src.normalizer import normalisasi
from src.tokenizer import tokenisasi


class MainDictionaryLoaderTests(unittest.TestCase):
    def test_loader_menghasilkan_550_record_dengan_tiga_field(self):
        records = muat_record_kamus()
        self.assertEqual(len(records), 550)
        for lemma, record in records.items():
            with self.subTest(lemma=lemma):
                self.assertEqual(set(record), {"lemma", "pos", "makna"})
                self.assertEqual(record["lemma"], lemma)
                self.assertTrue(record["makna"] is None or (isinstance(record["makna"], str) and record["makna"].strip()))

    def test_migrasi_mempertahankan_30_gloss_dan_menyisakan_520_null(self):
        records = muat_record_kamus()
        self.assertEqual(sum(record["makna"] is not None for record in records.values()), 30)
        self.assertEqual(sum(record["makna"] is None for record in records.values()), 520)
        self.assertEqual(records["saya"]["makna"], "Kata ganti untuk menyebut diri orang yang sedang berbicara.")
        self.assertEqual(records["aku"]["makna"], "Kata ganti diri orang pertama tunggal dalam percakapan akrab.")
        self.assertEqual(records["apabila"]["makna"], "Kata penghubung yang menyatakan syarat atau kemungkinan terjadinya sesuatu.")

    def test_pipeline_menerima_proyeksi_lemma_pos_saja(self):
        kamus = muat_kamus()
        self.assertEqual(len(kamus), 550)
        self.assertTrue(all(isinstance(pos, str) for pos in kamus.values()))
        self.assertNotIn("makna", kamus)
        self.assertEqual(len(set(kamus.values())), 12)

    def test_kata_yang_hanya_muncul_di_gloss_tidak_menjadi_lemma(self):
        kamus = muat_kamus()
        self.assertNotIn("tunggal", kamus)  # muncul di gloss lemma "aku"
        tokens = tokenisasi("tunggal")
        leksikal = analisis_leksikal(tokens, normalisasi(tokens), kamus)
        self.assertEqual(leksikal[0]["status"], "tidak_ditemukan")
        self.assertEqual(leksikal[0]["token_normal"], "tunggal")

    def test_proyeksi_mempertahankan_pos_kanonis(self):
        kamus = muat_kamus()
        self.assertEqual(kamus["makan"], "verba")
        self.assertEqual(kamus["saya"], "pronomina")


if __name__ == "__main__":
    unittest.main()
