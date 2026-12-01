import unittest

from src.normalizer import normalisasi, normalisasi_token


class NormalizerTests(unittest.TestCase):
    def test_huruf_besar_menjadi_huruf_kecil(self):
        self.assertEqual(normalisasi(["AKU", "Suka", "NLP"]), ["aku", "suka", "nlp"])

    def test_variasi_informal_negasi_dinormalisasi(self):
        self.assertEqual(
            normalisasi(["nggak", "GAK", "Enggak", "ga"]),
            ["tidak", "tidak", "tidak", "tidak"],
        )

    def test_kata_lain_tidak_diubah_selain_huruf_kecil(self):
        self.assertEqual(
            normalisasi(["bukan", "belum", "takut", "makan"]),
            ["bukan", "belum", "takut", "makan"],
        )

    def test_tanda_baca_dipertahankan(self):
        self.assertEqual(normalisasi(["Halo", ",", "Apa", "?"]), ["halo", ",", "apa", "?"])

    def test_daftar_kosong(self):
        self.assertEqual(normalisasi([]), [])

    def test_bentuk_asli_tidak_berubah(self):
        token_asli = ["AKU", "NGGAK", "MAU", "."]
        hasil = normalisasi(token_asli)
        self.assertEqual(token_asli, ["AKU", "NGGAK", "MAU", "."])
        self.assertEqual(hasil, ["aku", "tidak", "mau", "."])

    def test_token_bukan_string_ditolak(self):
        with self.assertRaises(TypeError):
            normalisasi(["aku", 123])

    def test_input_bukan_urutan_token_ditolak(self):
        with self.assertRaises(TypeError):
            normalisasi("aku makan")

    def test_normalisasi_satu_token(self):
        self.assertEqual(normalisasi_token("NGGAK"), "tidak")
        self.assertEqual(normalisasi_token("?"), "?")

    def test_normalisasi_token_bukan_string_ditolak(self):
        with self.assertRaises(TypeError):
            normalisasi_token(None)


if __name__ == "__main__":
    unittest.main()
