import json
import unittest

from scripts.candidate_linguistic_integration import (
    DEFAULT_CALON, DEFAULT_KAMUS, evaluasi_integrasi,
)


class CandidateLinguisticIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calon = json.loads(DEFAULT_CALON.read_text(encoding="utf-8"))
        cls.kamus = json.loads(DEFAULT_KAMUS.read_text(encoding="utf-8"))
        cls.kamus_awal = dict(cls.kamus)
        cls.laporan = evaluasi_integrasi(cls.calon, cls.kamus)

    def test_seluruh_50_kandidat_diproses(self):
        self.assertEqual(self.laporan["jumlah_diperiksa"], 50)
        self.assertEqual(self.laporan["status"], "LULUS")

    def test_seluruh_kandidat_dikenali_lexical_analyzer(self):
        self.assertEqual(self.laporan["leksikal_lulus"], 50)
        self.assertTrue(all(x["leksikal"] == "LULUS" for x in self.laporan["hasil"]))

    def test_seluruh_kandidat_dikenali_morphological_analyzer_sebagai_lema(self):
        self.assertEqual(self.laporan["morfologi_lulus"], 50)
        self.assertTrue(all(x["morfologi"] == "LULUS" for x in self.laporan["hasil"]))

    def test_parser_menguji_kategori_yang_didukung_dan_menandai_batasannya(self):
        self.assertEqual(self.laporan["parser_lulus"], 48)
        self.assertEqual(self.laporan["parser_dikenali_pola_belum_didukung"], 2)
        self.assertTrue(all(
            x["parser"] != "GAGAL" for x in self.laporan["hasil"]
        ))

    def test_seluruh_kandidat_sudah_terintegrasi_dengan_pos_yang_sesuai(self):
        self.assertEqual(len(self.kamus), 550)
        for item in self.calon["calon_lema"]:
            self.assertEqual(self.kamus[item["lema"]], item["pos"])
        self.assertEqual(self.kamus, self.kamus_awal)


if __name__ == "__main__":
    unittest.main()
