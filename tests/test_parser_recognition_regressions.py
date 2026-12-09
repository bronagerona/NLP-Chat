"""Regresi pengenalan turunan terdaftar dan prioritas metadata valensi."""

import unittest

from main import muat_kamus
from src.parser import _analisis_kamus_langsung, parse_teks


class ParserRecognitionRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kamus = muat_kamus()

    def test_turunan_berhubung_terdaftar_tidak_dipecah_sebagai_preposisi(self):
        hasil_kata = _analisis_kamus_langsung("kebarat-baratan", self.kamus)
        self.assertEqual(len(hasil_kata), 1)
        self.assertEqual(hasil_kata[0]["lemma"], "barat")
        self.assertEqual(hasil_kata[0]["pos"], "adjektiva")

        hasil_kalimat = parse_teks("Dia kebarat-baratan.", self.kamus)
        self.assertEqual(hasil_kalimat["status"], "cocok")
        self.assertEqual(hasil_kalimat["pola"], "S-P")

    def test_valensi_transitif_turunan_mengalahkan_perilaku_lemma_modal(self):
        kalimat = (
            "Aku menginginkan buku.",
            "Aku memerlukan buku.",
            "Aku membolehkan anak.",
            "Aku mengharuskan aturan.",
            "Aku menjadikan patung.",
        )
        for teks in kalimat:
            with self.subTest(teks=teks):
                hasil = parse_teks(teks, self.kamus)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")


if __name__ == "__main__":
    unittest.main()
