"""Audit terarah untuk kalimat kompleks dan ketepatan frame semantik.

Kasus positif memeriksa pola yang memang sudah dinyatakan didukung.
Kasus batas memastikan parser tidak menganggap rangkaian di luar cakupan
sebagai kalimat yang berhasil dipahami.
"""

import unittest

from main import muat_kamus, muat_record_kamus
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


KAMUS = muat_kamus()
RECORD_KAMUS = muat_record_kamus()


def makna(teks):
    hasil_parser = parse_teks(teks, KAMUS)
    return hasil_parser, interpretasi_semantik(hasil_parser, RECORD_KAMUS)


class ComplexRecognitionAuditTests(unittest.TestCase):
    def test_pasif_beragen_memetakan_pasien_dan_pelaku_dengan_benar(self):
        parser, semantik = makna("Surat ditulis oleh aku.")
        self.assertEqual(parser["status"], "cocok")
        self.assertEqual(parser["suara"], "pasif")
        self.assertEqual(semantik["status"], "lengkap")
        frame = semantik["makna"]
        self.assertEqual(frame["pelaku"]["lemma"], ["aku"])
        self.assertEqual(frame["predikat"]["lemma"], ["tulis"])
        self.assertEqual(frame["objek"]["lemma"], ["surat"])

    def test_keterangan_waktu_di_depan_masuk_ke_frame_waktu(self):
        parser, semantik = makna("Besok aku tidur.")
        self.assertEqual(parser["status"], "cocok")
        self.assertEqual(parser["pola"], "K-S-P")
        self.assertEqual(semantik["status"], "lengkap")
        frame = semantik["makna"]
        self.assertEqual(frame["pelaku"]["lemma"], ["aku"])
        self.assertEqual(frame["predikat"]["lemma"], ["tidur"])
        self.assertEqual(frame["keterangan"][0]["jenis"], "waktu")
        self.assertEqual(frame["keterangan"][0]["lemma"], ["besok"])

    def test_klausa_sebab_menyimpan_kedua_frame_semantik(self):
        parser, semantik = makna("Aku tidur karena aku sakit.")
        self.assertEqual(parser["status"], "cocok")
        self.assertEqual(parser["jenis_kalimat"], "majemuk_bertingkat")
        self.assertEqual(semantik["status"], "lengkap")
        hubungan = semantik["makna"]["hubungan"]
        self.assertEqual(hubungan[0]["hubungan"], "sebab")
        self.assertEqual(hubungan[0]["makna"]["predikat"]["lemma"], ["tidur"])
        self.assertEqual(hubungan[1]["hubungan"], "utama")
        self.assertEqual(hubungan[1]["makna"]["predikat"]["lemma"], ["sakit"])

    def test_pertanyaan_objek_dalam_pelengkap_modal_mempertahankan_peran(self):
        parser, semantik = makna("Kamu mau makan apa?")
        self.assertEqual(parser["status"], "cocok")
        self.assertEqual(parser["jenis_kalimat"], "pertanyaan_objek")
        self.assertEqual(semantik["status"], "lengkap")
        frame = semantik["makna"]
        self.assertEqual(frame["target_pertanyaan"], "objek")
        self.assertEqual(frame["pelaku"]["lemma"], ["kamu"])
        self.assertEqual(frame["predikat"]["lemma"], ["makan"])
        self.assertEqual(frame["objek"]["lemma"], ["apa"])
        self.assertEqual(frame["modal"]["lemma"], ["mau"])

    def test_tiga_klausa_dengan_dua_konjungsi_tidak_dipaksakan_cocok(self):
        parser = parse_teks(
            "Aku makan dan dia minum tetapi mereka tidur.",
            KAMUS,
        )
        self.assertNotEqual(parser["status"], "cocok")
        self.assertIsNone(parser["pola"])


if __name__ == "__main__":
    unittest.main()
