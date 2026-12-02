import unittest

from main import muat_kamus
from src.intent_recognition import kenali_intent
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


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

    def test_fragmen_sosial_dikenali_dari_parser_dan_semantik(self):
        hasil = self.kenali("Terima kasih.")
        self.assertEqual(hasil["intent"], "fragmen_sosial")
        self.assertEqual(hasil["bukti"], ["terima", "kasih"])

    def test_jenis_pertanyaan_diteruskan_dari_semantic_interpreter(self):
        hasil = self.kenali("Kapan dia pergi?")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertIn("langsung dari Semantic Interpreter", hasil["alasan"])

    def test_jenis_perintah_diteruskan_tanpa_klasifikasi_permintaan_ulang(self):
        hasil = self.kenali("Tolong baca buku!")
        self.assertEqual(hasil["intent"], "perintah")
        self.assertIn("langsung dari Semantic Interpreter", hasil["alasan"])

    def test_tanda_tanya_tidak_menjadi_aturan_klasifikasi_terpisah(self):
        hasil = kenali_intent("Kamu siapa?")
        self.assertEqual(hasil["intent"], "unknown")
        self.assertEqual(hasil["status"], "unknown")

    def test_ujaran_tanpa_frame_semantik_menjadi_unknown(self):
        self.assertEqual(self.kenali("Buku itu bagus.")["intent"], "pernyataan")

    def test_prioritas_sapaan_pembuka(self):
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
