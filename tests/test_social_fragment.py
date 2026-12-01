"""Regresi pengenalan fragmen sosial tanpa klausa atau dialog tetap."""

import unittest

from main import muat_kamus
from src.chatbot import Chatbot
from src.intent_recognition import kenali_intent
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


KAMUS = muat_kamus()


class SocialFragmentTests(unittest.TestCase):
    def test_parser_mengenali_terima_kasih_sebagai_fragmen_tanpa_klausa(self):
        for teks in ("Terima kasih.", "Terima kasih", "Terima kasih!"):
            with self.subTest(teks=teks):
                hasil = parse_teks(teks, KAMUS)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "FRAGMEN-SOSIAL")
                self.assertEqual(hasil["jenis_kalimat"], "fragmen_sosial")
                self.assertEqual(hasil["unsur"], [])
                self.assertNotIn("klausa", hasil)

    def test_parser_tidak_menggeneralisasi_konstruksi_lain(self):
        for teks in ("Terima kasih buku.", "Terima kasih?", "Terima x kasih."):
            with self.subTest(teks=teks):
                hasil = parse_teks(teks, KAMUS)
                self.assertNotEqual(hasil.get("jenis_kalimat"), "fragmen_sosial")

    def test_semantik_meneruskan_fungsi_sosial_tanpa_peran_rekaan(self):
        parser = parse_teks("Terima kasih.", KAMUS)
        hasil = interpretasi_semantik(parser)
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["jenis_kalimat"], "fragmen_sosial")
        self.assertEqual(hasil["makna"]["jenis"], "tindakan_sosial")
        self.assertEqual(hasil["makna"]["fungsi_sosial"], "ungkapan_terima_kasih")
        self.assertEqual(hasil["makna"]["bukti_lemma"], ["terima", "kasih"])
        self.assertIsNone(hasil["makna"]["pelaku"])
        self.assertIsNone(hasil["makna"]["objek"])

    def test_intent_dikenali_dari_parser_dan_semantik(self):
        parser = parse_teks("Terima kasih.", KAMUS)
        semantik = interpretasi_semantik(parser)
        hasil = kenali_intent("Terima kasih.", parser, semantik)
        self.assertEqual(hasil["intent"], "tanggapan_sosial")
        self.assertEqual(hasil["bukti"], ["terima", "kasih"])

    def test_pipeline_mengenali_tanpa_menghasilkan_dialog_tetap(self):
        hasil = Chatbot().kirim("Terima kasih.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["intent"], "tanggapan_sosial")
        self.assertEqual(hasil["fungsi_ujaran"], "ungkapan_terima_kasih")
        self.assertEqual(hasil["status"], "dikenali_tanpa_respons")
        self.assertIsNone(hasil["respons"])

    def test_regresi_klausa_pertanyaan_perintah_dan_permintaan(self):
        cases = (
            ("Aku tidur.", "cocok", "lengkap", "unknown"),
            ("Mengapa kamu tidur?", "cocok", "lengkap", "pertanyaan"),
            ("Ambil buku!", "cocok", "lengkap", "unknown"),
            ("Tolong ambil buku!", "cocok", "lengkap", "permintaan"),
        )
        for teks, parser_status, semantic_status, intent in cases:
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], parser_status)
                self.assertEqual(hasil["semantik"], semantic_status)
                self.assertEqual(hasil["intent"], intent)
                self.assertIsInstance(hasil["respons"], str)


if __name__ == "__main__":
    unittest.main()
