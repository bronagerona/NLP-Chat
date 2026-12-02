"""Skenario end-to-end lintas morfologi, sintaksis, semantik, konteks, dan respons."""

import unittest

from src.chatbot import Chatbot


class PipelineEndToEndV2Tests(unittest.TestCase):
    def test_bentuk_berimbuhan_negasi_dan_objek_melewati_pipeline(self):
        hasil = Chatbot().kirim("Aku nggak membaca buku!")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertIn("tidak", hasil["respons"])
        self.assertIn("buku", hasil["respons"])

    def test_frasa_objek_berpewatas_direalisasikan(self):
        hasil = Chatbot().kirim("Aku beli buku baru.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertIn("buku baru", hasil["respons"])

    def test_permintaan_dan_pertanyaan_tidak_mengarang_fakta(self):
        permintaan = Chatbot().kirim("Tolong baca buku!")
        self.assertEqual(permintaan["fungsi_ujaran"], "permintaan")
        self.assertEqual(permintaan["status"], "dihasilkan")
        self.assertIn("tolong baca buku", permintaan["respons"])

        pertanyaan = Chatbot().kirim("Mengapa kamu tidur?")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "informasi_tidak_tersedia")
        self.assertIn("alasan terkait tidur", pertanyaan["respons"])
        self.assertIn("belum tersedia", pertanyaan["respons"])
        self.assertIn("tidak dapat dipastikan", pertanyaan["respons"])

    def test_fragmen_sosial_dikenali_tanpa_dialog_fallback(self):
        hasil = Chatbot().kirim("Maaf.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["intent"], "fragmen_sosial")
        self.assertEqual(hasil["fungsi_ujaran"], "ungkapan_permintaan_maaf")
        self.assertEqual(hasil["status"], "dikenali_tanpa_respons")
        self.assertIsNone(hasil["respons"])

    def test_oov_dan_hasil_parsial_tidak_dianggap_sukses(self):
        hasil = Chatbot().kirim("Aku makan mayur.")
        self.assertEqual(hasil["parser"], "sebagian")
        self.assertEqual(hasil["semantik"], "sebagian")
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIsInstance(hasil["respons"], str)
        self.assertNotIn("mayur adalah", hasil["respons"].lower())

    def test_rujukan_tunggal_dan_pemutusan_konteks_sosial(self):
        bot = Chatbot()
        pertama = bot.kirim("Anak makan.")
        kedua = bot.kirim("Dia tidur.")
        self.assertEqual(pertama["parser"], "cocok")
        self.assertIn("Anak tidur", kedua["respons"])
        self.assertIsNotNone(bot.konteks["rujukan_aktif"])

        sosial = bot.kirim("Terima kasih.")
        self.assertIsNone(sosial["respons"])
        self.assertIsNone(bot.konteks["rujukan_aktif"])
        setelah = bot.kirim("Dia tidur.")
        self.assertIn("Dia tidur", setelah["respons"])
        self.assertNotIn("Anak tidur", setelah["respons"])

    def test_sesi_baru_tidak_mewarisi_konteks_sesi_lain(self):
        sesi_satu = Chatbot()
        sesi_satu.kirim("Anak makan.")
        sesi_dua = Chatbot()
        hasil = sesi_dua.kirim("Dia tidur.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertIsNone(sesi_dua.konteks["rujukan_aktif"])
        self.assertIn("Dia tidur", hasil["respons"])
        self.assertNotIn("Anak tidur", hasil["respons"])


if __name__ == "__main__":
    unittest.main()
