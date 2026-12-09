import unittest

from scripts.candidate_linguistic_integration import evaluasi_integrasi


class CandidateLinguisticIntegrationTests(unittest.TestCase):
    def test_daftar_kosong_dapat_diproses_tanpa_korpus_kandidat(self):
        laporan = evaluasi_integrasi({"calon_lema": []}, {"aku": "pronomina"})
        self.assertEqual(laporan["status"], "LULUS")
        self.assertEqual(laporan["jumlah_diperiksa"], 0)
        self.assertEqual(laporan["gagal"], [])

    def test_pos_di_luar_cakupan_parser_dilaporkan_tanpa_dibuat_gagal(self):
        calon = {"calon_lema": [{"lema": "eh", "pos": "interjeksi"}]}
        laporan = evaluasi_integrasi(calon, {})
        self.assertEqual(laporan["status"], "LULUS")
        self.assertEqual(laporan["hasil"][0]["kamus"], "LULUS")
        self.assertEqual(laporan["hasil"][0]["parser"], "TIDAK_DIUJI")

    def test_struktur_calon_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            evaluasi_integrasi({"calon_lema": "bukan-array"}, {})


if __name__ == "__main__":
    unittest.main()
