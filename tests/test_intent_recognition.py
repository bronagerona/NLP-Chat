import json
import unittest
from pathlib import Path

from src.intent_recognition import kenali_intent
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "data" / "kamus.json").open("r", encoding="utf-8") as file:
    KAMUS = json.load(file)


class IntentRecognitionTests(unittest.TestCase):
    def kenali(self, teks):
        parser = parse_teks(teks, KAMUS)
        semantik = interpretasi_semantik(parser)
        return kenali_intent(teks, parser, semantik)

    def test_sapaan_halo(self):
        self.assertEqual(self.kenali("Halo!")["intent"], "sapaan")

    def test_sapaan_selamat_pagi(self):
        hasil = self.kenali("Selamat pagi.")
        self.assertEqual(hasil["intent"], "sapaan")
        self.assertEqual(hasil["bukti"], ["selamat", "pagi"])

    def test_perkenalan_nama_saya(self):
        hasil = self.kenali("Nama saya Budi.")
        self.assertEqual(hasil["intent"], "perkenalan")

    def test_ucapan_terima_kasih(self):
        self.assertEqual(self.kenali("Terima kasih.")["intent"], "ucapan_terima_kasih")

    def test_permintaan_maaf(self):
        self.assertEqual(self.kenali("Maaf.")["intent"], "permintaan_maaf")

    def test_frasa_minta_maaf_didahulukan_dari_request(self):
        self.assertEqual(self.kenali("Minta maaf.")["intent"], "permintaan_maaf")

    def test_perpisahan_sampai_jumpa(self):
        self.assertEqual(self.kenali("Sampai jumpa.")["intent"], "perpisahan")

    def test_perpisahan_selamat_tinggal(self):
        self.assertEqual(self.kenali("Selamat tinggal.")["intent"], "perpisahan")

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

    def test_hasil_parser_invalid_ditolak(self):
        with self.assertRaises(TypeError):
            kenali_intent("Halo", hasil_parser=[])


if __name__ == "__main__":
    unittest.main()
