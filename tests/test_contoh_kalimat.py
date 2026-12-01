import unittest

from scripts.validate_contoh import validasi_contoh


class ValidasiContohTests(unittest.TestCase):
    def test_contoh_valid_diterima(self):
        masalah = validasi_contoh(
            {"saya": "pronomina"},
            {"saya": ["Saya sedang belajar."]},
        )
        self.assertEqual(masalah, [])

    def test_kata_yang_tidak_ada_di_kamus_ditolak(self):
        masalah = validasi_contoh({}, {"saya": ["Saya datang."]})
        self.assertTrue(any("tidak ditemukan di kamus" in item for item in masalah))

    def test_kata_harus_muncul_sebagai_token_utuh(self):
        masalah = validasi_contoh(
            {"dia": "pronomina"},
            {"dia": ["Hadiah itu untuk adiknya."]},
        )
        self.assertTrue(any("tidak ditemukan sebagai token" in item for item in masalah))

    def test_daftar_contoh_tidak_boleh_kosong(self):
        masalah = validasi_contoh({"rumah": "nomina"}, {"rumah": []})
        self.assertTrue(any("tidak kosong" in item for item in masalah))

    def test_teks_contoh_tidak_boleh_kosong(self):
        masalah = validasi_contoh({"rumah": "nomina"}, {"rumah": [" "]})
        self.assertTrue(any("tidak kosong" in item for item in masalah))


if __name__ == "__main__":
    unittest.main()
