import unittest

from scripts.evaluate_answer_tool import diagnostik_pengulangan


class TestDiagnostikPengulangan(unittest.TestCase):
    def test_mendeteksi_salinan_persis_tanpa_memperhatikan_kapitalisasi_tanda_baca(self):
        hasil = diagnostik_pengulangan("Alpha beta gamma.", "alpha beta gamma")
        self.assertTrue(hasil["exact_echo"])
        self.assertEqual(hasil["response_token_overlap_ratio"], 1.0)
        self.assertTrue(hasil["high_overlap_surface_signal"])

    def test_membedakan_jawaban_ringkas_dari_salinan_penuh(self):
        hasil = diagnostik_pengulangan("alpha beta gamma delta", "delta")
        self.assertFalse(hasil["exact_echo"])
        self.assertEqual(hasil["response_token_overlap_ratio"], 1.0)
        self.assertFalse(hasil["high_overlap_surface_signal"])

    def test_tidak_menghitung_respons_kosong_sebagai_pengulangan(self):
        hasil = diagnostik_pengulangan("alpha beta", None)
        self.assertFalse(hasil["exact_echo"])
        self.assertEqual(hasil["response_token_overlap_ratio"], 0.0)
        self.assertFalse(hasil["high_overlap_surface_signal"])

    def test_mendeteksi_overlap_tinggi_sebagai_sinyal_bukan_salinan_persis(self):
        hasil = diagnostik_pengulangan(
            "alpha beta gamma delta", "alpha beta gamma"
        )
        self.assertFalse(hasil["exact_echo"])
        self.assertEqual(hasil["response_token_overlap_ratio"], 1.0)
        self.assertTrue(hasil["high_overlap_surface_signal"])


if __name__ == "__main__":
    unittest.main()
