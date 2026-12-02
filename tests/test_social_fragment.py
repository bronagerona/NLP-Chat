"""Regresi fragmen sosial tanpa klausa atau dialog tetap."""

import unittest

from main import muat_kamus
from src.chatbot import Chatbot
from src.intent_recognition import kenali_intent
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


KAMUS = muat_kamus()


class SocialFragmentTests(unittest.TestCase):
    def test_parser_mengenali_fragmen_sosial_tanpa_klausa(self):
        cases = (
            ("Terima kasih.", ["terima", "kasih"]),
            ("Terima kasih", ["terima", "kasih"]),
            ("Terima kasih!", ["terima", "kasih"]),
            ("Maaf.", ["maaf"]),
            ("Permisi.", ["permisi"]),
            ("Sampai jumpa.", ["sampai", "jumpa"]),
            ("Selamat tinggal.", ["selamat", "tinggal"]),
        )
        for teks, lemmas in cases:
            with self.subTest(teks=teks):
                hasil = parse_teks(teks, KAMUS)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "FRAGMEN-SOSIAL")
                self.assertEqual(hasil["jenis_kalimat"], "fragmen_sosial")
                self.assertEqual(hasil["unsur"], [])
                self.assertNotIn("klausa", hasil)
                self.assertEqual([item["lemma"] for item in hasil["bukti_leksikal"]], lemmas)

    def test_parser_menolak_susunan_yang_tidak_cocok(self):
        for teks in (
            "Terima kasih buku.", "Terima kasih?", "Terima x kasih.",
            "Maaf buku.", "Permisi rumah.", "Jumpa sampai.",
            "Sampai jumpa rumah.", "Sampai jumpa?", "Selamat tinggal rumah.",
        ):
            with self.subTest(teks=teks):
                hasil = parse_teks(teks, KAMUS)
                self.assertNotEqual(hasil.get("jenis_kalimat"), "fragmen_sosial")

    def test_semantik_membedakan_fungsi_sosial_dari_bukti_leksikal(self):
        cases = (
            ("Terima kasih.", "ungkapan_terima_kasih", ["terima", "kasih"]),
            ("Maaf.", "ungkapan_permintaan_maaf", ["maaf"]),
            ("Permisi.", "ungkapan_permisi", ["permisi"]),
            ("Sampai jumpa.", "ungkapan_perpisahan", ["sampai", "jumpa"]),
            ("Selamat tinggal.", "ungkapan_perpisahan", ["selamat", "tinggal"]),
        )
        for teks, fungsi, lemmas in cases:
            with self.subTest(teks=teks):
                parser = parse_teks(teks, KAMUS)
                hasil = interpretasi_semantik(parser)
                self.assertEqual(hasil["status"], "lengkap")
                self.assertEqual(hasil["jenis_kalimat"], "fragmen_sosial")
                self.assertEqual(hasil["makna"]["jenis"], "tindakan_sosial")
                self.assertEqual(hasil["makna"]["fungsi_sosial"], fungsi)
                self.assertEqual(hasil["makna"]["bukti_lemma"], lemmas)
                self.assertIsNone(hasil["makna"]["pelaku"])
                self.assertIsNone(hasil["makna"]["objek"])

    def test_intent_menggunakan_kelas_fragmen_sosial_generik(self):
        for teks in ("Terima kasih.", "Maaf.", "Permisi.", "Sampai jumpa.", "Selamat tinggal."):
            with self.subTest(teks=teks):
                parser = parse_teks(teks, KAMUS)
                semantik = interpretasi_semantik(parser)
                hasil = kenali_intent(teks, parser, semantik)
                self.assertEqual(hasil["intent"], "fragmen_sosial")

    def test_pipeline_mengenali_tanpa_menghasilkan_dialog_tetap(self):
        cases = (
            ("Terima kasih.", "ungkapan_terima_kasih"),
            ("Maaf.", "ungkapan_permintaan_maaf"),
            ("Permisi.", "ungkapan_permisi"),
            ("Sampai jumpa.", "ungkapan_perpisahan"),
            ("Selamat tinggal.", "ungkapan_perpisahan"),
        )
        for teks, fungsi in cases:
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], "cocok")
                self.assertEqual(hasil["semantik"], "lengkap")
                self.assertEqual(hasil["intent"], "fragmen_sosial")
                self.assertEqual(hasil["fungsi_ujaran"], fungsi)
                self.assertEqual(hasil["status"], "dikenali_tanpa_respons")
                self.assertIsNone(hasil["respons"])

    def test_regresi_klausa_pertanyaan_perintah_dan_permintaan(self):
        cases = (
            ("Aku tidur.", "cocok", "lengkap", "pernyataan"),
            ("Mengapa kamu tidur?", "cocok", "lengkap", "pertanyaan"),
            ("Ambil buku!", "cocok", "lengkap", "perintah"),
            ("Tolong ambil buku!", "cocok", "lengkap", "perintah"),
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
