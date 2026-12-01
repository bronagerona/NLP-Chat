"""Regresi frasa objek nominal dengan satu pewatas adjektiva."""

import unittest

from main import muat_kamus
from src.chatbot import Chatbot
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


KAMUS = muat_kamus()


class NominalObjectModifierTests(unittest.TestCase):
    def test_objek_nominal_dengan_satu_adjektiva(self):
        hasil = parse_teks("Aku beli buku baru.", KAMUS)
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O")
        objek = next(item for item in hasil["unsur"] if item["fungsi"] == "O")
        self.assertEqual(objek["lemma"], ["buku", "baru"])
        self.assertEqual(objek["pos"], ["nomina", "adjektiva"])

    def test_objek_nominal_berpewatas_dalam_perintah(self):
        hasil = parse_teks("Beli buku baru!", KAMUS)
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "P-O")
        self.assertEqual(hasil["unsur"][1]["fungsi"], "O")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["buku", "baru"])

    def test_semantik_mempertahankan_frasa_dalam_satu_peran_objek(self):
        parser = parse_teks("Aku beli buku baru.", KAMUS)
        hasil = interpretasi_semantik(parser)
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["objek"]["lemma"], ["buku", "baru"])
        self.assertEqual(hasil["makna"]["objek"]["jenis"], "entitas_nominal")

    def test_chatbot_merealisasikan_seluruh_frasa_objek(self):
        hasil = Chatbot().kirim("Aku beli buku baru.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertIn("Aku beli buku baru", hasil["respons"])

    def test_predikat_adjektiva_tetap_menjadi_P_bukan_pewatas_subjek(self):
        hasil = parse_teks("Buku bagus.", KAMUS)
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual([item["fungsi"] for item in hasil["unsur"]], ["S", "P"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["bagus"])

    def test_verba_intransitif_tidak_menerima_objek_berpewatas(self):
        hasil = parse_teks("Aku tidur baru.", KAMUS)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertNotIn("O", [item["fungsi"] for item in hasil["unsur"]])

    def test_unknown_tidak_dilewati_dalam_frasa_objek(self):
        hasil = parse_teks("Aku beli buku mayur.", KAMUS)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertNotEqual(hasil["status"], "cocok")


if __name__ == "__main__":
    unittest.main()
