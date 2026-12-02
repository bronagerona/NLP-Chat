import unittest

from src.tokenizer import tokenisasi


class TokenizerTests(unittest.TestCase):
    def test_kalimat_sederhana(self):
        self.assertEqual(
            tokenisasi("Aku makan nasi"),
            ["Aku", "makan", "nasi"],
        )

    def test_tanda_baca_menjadi_token_tersendiri(self):
        self.assertEqual(
            tokenisasi("Halo, apa kabar?"),
            ["Halo", ",", "apa", "kabar", "?"],
        )

    def test_spasi_berulang_dan_baris_baru(self):
        self.assertEqual(
            tokenisasi("Aku   suka\nbelajar"),
            ["Aku", "suka", "belajar"],
        )

    def test_input_kosong(self):
        self.assertEqual(tokenisasi(""), [])

    def test_angka_dan_desimal(self):
        self.assertEqual(
            tokenisasi("Ada 2 buku seharga 12,5 rupiah."),
            ["Ada", "2", "buku", "seharga", "12,5", "rupiah", "."],
        )

    def test_preposisi_dan_mana_yang_ditulis_gabung_dipisah(self):
        contoh = {
            "dimana": ["di", "mana"],
            "kemana": ["ke", "mana"],
            "darimana": ["dari", "mana"],
        }
        for bentuk, hasil in contoh.items():
            with self.subTest(bentuk=bentuk):
                self.assertEqual(tokenisasi(bentuk), hasil)

    def test_pemisahan_bentuk_gabung_mempertahankan_kapitalisasi(self):
        self.assertEqual(tokenisasi("Dimana"), ["Di", "mana"])

    def test_tanda_hubung_dipisah(self):
        self.assertEqual(
            tokenisasi("anak-anak"),
            ["anak", "-", "anak"],
        )

    def test_singkatan_diperlakukan_sebagai_kata_dan_tanda_baca(self):
        self.assertEqual(
            tokenisasi("Dr. Budi datang."),
            ["Dr", ".", "Budi", "datang", "."],
        )

    def test_kapitalisasi_dipertahankan(self):
        self.assertEqual(
            tokenisasi("SAYA suka NLP"),
            ["SAYA", "suka", "NLP"],
        )

    def test_input_bukan_string_ditolak(self):
        with self.assertRaises(TypeError):
            tokenisasi(None)


if __name__ == "__main__":
    unittest.main()
