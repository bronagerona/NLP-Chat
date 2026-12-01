import json
import unittest
from pathlib import Path

from src.parser import parse, parse_teks
from src.tokenizer import tokenisasi
from src.normalizer import normalisasi
from src.lexical_analyzer import analisis_leksikal
from src.morphological_analyzer import analisis_morfologi


KAMUS_PATH = Path(__file__).resolve().parents[1] / "data" / "kamus.json"


class ParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with KAMUS_PATH.open("r", encoding="utf-8") as file:
            cls.kamus = json.load(file)

    def analisis(self, teks):
        return parse_teks(teks, self.kamus)

    def test_pola_sp(self):
        hasil = self.analisis("Aku tidur.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P"])

    def test_pola_sp_dengan_predikat_adjektiva_dan_penunjuk(self):
        hasil = self.analisis("Buku itu bagus.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["buku", "itu"])

    def test_pola_spo(self):
        hasil = self.analisis("Aku baca buku.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P", "O"])

    def test_pola_spk(self):
        hasil = self.analisis("Dia pergi sekarang.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-K")
        self.assertEqual(hasil["unsur"][-1]["fungsi"], "K")

    def test_pola_sppel(self):
        hasil = self.analisis("Dia jadi guru.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-Pel")
        self.assertEqual(hasil["unsur"][-1]["fungsi"], "Pel")

    def test_pola_spok(self):
        hasil = self.analisis("Aku bawa buku ke rumah.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O-K")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P", "O", "K"])

    def test_negasi_tidak_dan_belum_menjadi_bagian_predikat(self):
        for teks in ("Aku tidak makan.", "Aku belum makan."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"][0] in {"tidak", "belum"}, True)

    def test_unknown_tidak_ditebak(self):
        hasil = self.analisis("Aku makan mayur.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertIn("Token tidak dikenal", hasil["alasan"])

    def test_predikat_hilang_dilaporkan_sebagian(self):
        hasil = self.analisis("Aku.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIn("Predikat tidak ditemukan", hasil["alasan"])

    def test_tidak_menganggap_nomina_setelah_sembarang_verba_sebagai_objek(self):
        hasil = self.analisis("Aku tidur buku.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertNotIn("O", [x["fungsi"] for x in hasil["unsur"]])

    def test_tanda_baca_akhir_diabaikan_dalam_fungsi_sintaksis(self):
        hasil = self.analisis("Aku tidur!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")

    def test_unknown_tidak_dapat_dilewati(self):
        tokens = tokenisasi("Aku tidur.")
        normal = normalisasi(tokens)
        leksikal = analisis_leksikal(tokens, normal, self.kamus)
        morfologi = analisis_morfologi(leksikal, self.kamus)
        morfologi.insert(1, {
            "kata": "xyz", "lemma": None, "pos": "unknown",
            "status_morfologi": "tidak_ditemukan",
        })
        hasil = parse(morfologi)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_input_bukan_urutan_ditolak(self):
        with self.assertRaises(TypeError):
            parse("Aku tidur.")

    def test_item_bukan_mapping_ditolak(self):
        with self.assertRaises(TypeError):
            parse([None])


if __name__ == "__main__":
    unittest.main()
