import json
import unittest
from pathlib import Path

from main import muat_kamus
from src.intent_recognition import kenali_intent
from main import muat_kamus
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


ROOT = Path(__file__).resolve().parents[1]
KAMUS = muat_kamus()


class IntentRecognitionTests(unittest.TestCase):
    def kenali(self, teks, giliran=0):
        parser = parse_teks(teks, KAMUS)
        semantik = interpretasi_semantik(parser)
        return kenali_intent(teks, parser, semantik, giliran=giliran)

    def test_sapaan_halo(self):
        self.assertEqual(self.kenali("Halo!")["intent"], "sapaan")

    def test_sapaan_selamat_pagi(self):
        hasil = self.kenali("Selamat pagi.")
        self.assertEqual(hasil["intent"], "sapaan")
        self.assertEqual(hasil["bukti"], ["selamat", "pagi"])

    def test_sapaan_hanya_dikenali_pada_pembuka_awal(self):
        self.assertEqual(self.kenali("Halo", giliran=0)["intent"], "sapaan")
        self.assertEqual(self.kenali("Halo", giliran=1)["intent"], "unknown")

    def test_ungkapan_sosial_lain_tetap_unknown(self):
        for teks in (
            "Nama saya Budi.",
            "Maaf.",
            "Minta maaf.",
            "Sampai jumpa.",
            "Selamat tinggal.",
        ):
            with self.subTest(teks=teks):
                self.assertEqual(self.kenali(teks)["intent"], "unknown")

    def test_terima_kasih_dikenali_sebagai_tanggapan_sosial(self):
        hasil = self.kenali("Terima kasih.")
        self.assertEqual(hasil["intent"], "tanggapan_sosial")
        self.assertEqual(hasil["bukti"], ["terima", "kasih"])

    def test_pertanyaan_dari_parser(self):
        hasil = self.kenali("Kapan dia pergi?")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertEqual(hasil["bukti"], ["pertanyaan_waktu"])

    def test_pertanyaan_tanda_tanya_meski_parser_tidak_cocok(self):
        hasil = kenali_intent("Kamu siapa?")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertEqual(hasil["status"], "dikenali")

    def test_permintaan_tolong(self):
        self.assertEqual(self.kenali("Tolong baca buku!")["intent"], "permintaan")

    def test_permintaan_mohon(self):
        self.assertEqual(self.kenali("Mohon tunggu!")["intent"], "permintaan")

    def test_predikat_minta_dari_semantik(self):
        hasil = self.kenali("Aku minta buku.")
        self.assertEqual(hasil["intent"], "permintaan")

    def test_kata_tolong_sebagai_predikat_bukan_request(self):
        hasil = self.kenali("Aku tolong dia.")
        self.assertEqual(hasil["intent"], "unknown")

    def test_ujaran_tanpa_pola_menjadi_unknown(self):
        self.assertEqual(self.kenali("Buku itu bagus.")["intent"], "unknown")

    def test_prioritas_sapaan_dibanding_tanda_tanya(self):
        self.assertEqual(self.kenali("Halo?")["intent"], "sapaan")

    def test_input_tidak_valid_ditolak(self):
        with self.assertRaises(TypeError):
            kenali_intent(123)

    def test_giliran_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            kenali_intent("Halo", giliran=-1)

    def test_hasil_parser_invalid_ditolak(self):
        with self.assertRaises(TypeError):
            kenali_intent("Halo", hasil_parser=[])


if __name__ == "__main__":
    unittest.main()
