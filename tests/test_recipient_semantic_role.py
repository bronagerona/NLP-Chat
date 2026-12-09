import unittest

from main import muat_kamus, muat_record_kamus
from src.chatbot import Chatbot
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


KAMUS = muat_kamus()
RECORD_KAMUS = muat_record_kamus()


class RecipientSemanticRoleTests(unittest.TestCase):
    def test_kepada_nomina_diangkat_menjadi_slot_penerima(self):
        parser = parse_teks("Ibu memberikan buku kepada anak.", KAMUS)
        self.assertEqual(parser["status"], "cocok")
        makna = interpretasi_semantik(parser, RECORD_KAMUS)["makna"]
        self.assertEqual(makna["pelaku"]["lemma"], ["ibu"])
        self.assertEqual(makna["predikat"]["lemma"], ["beri"])
        self.assertEqual(makna["objek"]["lemma"], ["buku"])
        self.assertEqual(makna["penerima"]["lemma"], ["anak"])
        self.assertEqual(makna["keterangan"], [])

    def test_pertanyaan_kepada_siapa_menargetkan_penerima(self):
        parser = parse_teks("Kepada siapa Ibu memberikan buku?", KAMUS)
        self.assertEqual(parser["status"], "cocok")
        self.assertEqual(parser["jenis_kalimat"], "pertanyaan_penerima")
        makna = interpretasi_semantik(parser, RECORD_KAMUS)["makna"]
        self.assertEqual(makna["target_pertanyaan"], "penerima")
        self.assertEqual(makna["pelaku"]["lemma"], ["ibu"])
        self.assertEqual(makna["predikat"]["lemma"], ["beri"])
        self.assertEqual(makna["objek"]["lemma"], ["buku"])

    def test_chatbot_menjawab_penerima_dari_fakta_dan_menyertakan_bukti(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Ibu memberikan buku kepada anak.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        fakta = bot.konteks["fakta"][0]["proposition"]
        self.assertEqual(fakta["recipient"]["lemma"], ["anak"])

        pertanyaan = bot.kirim("Kepada siapa Ibu memberikan buku?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(pertanyaan["jawaban"]["proposition"]["relasi"], "penerima")
        self.assertEqual(pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"], ["anak"])
        self.assertEqual(pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(pertanyaan["respons"], "Kepada anak.")

    def test_sistem_tidak_mengarang_penerima_yang_tidak_disebut(self):
        bot = Chatbot()
        bot.kirim("Ibu membaca buku.")
        pertanyaan = bot.kirim("Kepada siapa Ibu membaca buku?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["jawaban"]["status"], "informasi_tidak_tersedia")
        self.assertIsNone(pertanyaan["jawaban"]["proposition"])

    def test_penerima_berbeda_meminta_klarifikasi(self):
        bot = Chatbot()
        bot.kirim("Ibu memberikan buku kepada anak.")
        bot.kirim("Ibu memberikan buku kepada guru.")
        pertanyaan = bot.kirim("Kepada siapa Ibu memberikan buku?")
        self.assertEqual(pertanyaan["jawaban"]["status"], "perlu_klarifikasi")
        self.assertIsNone(pertanyaan["jawaban"]["proposition"])
        self.assertEqual(
            {item["fact_id"] for item in pertanyaan["jawaban"]["evidence"]},
            {"turn-1", "turn-2"},
        )

    def test_keterangan_preposisional_lain_tetap_menjadi_adjunct(self):
        parser = parse_teks("Ibu memberikan buku di rumah.", KAMUS)
        self.assertEqual(parser["status"], "cocok")
        makna = interpretasi_semantik(parser, RECORD_KAMUS)["makna"]
        self.assertIsNone(makna["penerima"])
        self.assertEqual(makna["keterangan"][0]["jenis"], "tempat")


if __name__ == "__main__":
    unittest.main()
