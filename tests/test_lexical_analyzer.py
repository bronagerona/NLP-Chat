import unittest

from src.lexical_analyzer import analisis_leksikal, analisis_token


class LexicalAnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.kamus = {
            "aku": "pronomina",
            "makan": "verba",
            "rumah": "nomina",
            "tidak": "adverbia",
        }

    def test_kata_ditemukan_dengan_satu_pos(self):
        hasil = analisis_token("AKU", "aku", self.kamus)
        self.assertEqual(hasil, {
            "kata": "AKU",
            "token_normal": "aku",
            "lemma": "aku",
            "pos": "pronomina",
            "status": "ditemukan",
        })

    def test_kata_tidak_ditemukan_menjadi_unknown(self):
        hasil = analisis_token("berlari", "berlari", self.kamus)
        self.assertIsNone(hasil["lemma"])
        self.assertEqual(hasil["pos"], "unknown")
        self.assertEqual(hasil["status"], "tidak_ditemukan")

    def test_tanda_baca_dibedakan_dari_kata(self):
        hasil = analisis_token("!", "!", self.kamus)
        self.assertEqual(hasil["pos"], "tanda_baca")
        self.assertEqual(hasil["status"], "bukan_kata")
        self.assertIsNone(hasil["lemma"])

    def test_kata_normalisasi_dicocokkan_ke_kamus(self):
        hasil = analisis_token("NGGAK", "tidak", self.kamus)
        self.assertEqual(hasil["lemma"], "tidak")
        self.assertEqual(hasil["pos"], "adverbia")

    def test_analisis_urutan_token(self):
        hasil = analisis_leksikal(
            ["Aku", "makan", "."],
            ["aku", "makan", "."],
            self.kamus,
        )
        self.assertEqual([item["pos"] for item in hasil],
                         ["pronomina", "verba", "tanda_baca"])

    def test_jumlah_token_harus_sama(self):
        with self.assertRaises(ValueError):
            analisis_leksikal(["aku"], [], self.kamus)

    def test_token_harus_string(self):
        with self.assertRaises(TypeError):
            analisis_token(123, "123", self.kamus)

    def test_kamus_harus_mapping(self):
        with self.assertRaises(TypeError):
            analisis_token("aku", "aku", [])

    def test_kamus_tidak_diubah(self):
        salinan = dict(self.kamus)
        analisis_token("berlari", "berlari", self.kamus)
        self.assertEqual(self.kamus, salinan)


if __name__ == "__main__":
    unittest.main()
