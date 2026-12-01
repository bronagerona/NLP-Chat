"""Validasi struktur korpus percakapan bebas multi-giliran."""

import json
import unittest
from pathlib import Path

from src.chatbot import Chatbot


ROOT = Path(__file__).resolve().parents[1]
KORPUS_PATH = ROOT / "tests" / "data" / "percakapan_bebas.json"


class FreeConversationCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with KORPUS_PATH.open("r", encoding="utf-8") as file:
            cls.korpus = json.load(file)

    def test_korpus_berisi_sesi_multi_giliran_tanpa_template_respons(self):
        self.assertEqual(self.korpus["versi"], 1)
        sesi = self.korpus["sesi"]
        self.assertGreaterEqual(len(sesi), 2)
        id_sesi = [item["id"] for item in sesi]
        self.assertEqual(len(id_sesi), len(set(id_sesi)))

        for percakapan in sesi:
            giliran = percakapan["giliran"]
            self.assertGreaterEqual(len(giliran), 2)
            teks_sesi = []
            for pesan in giliran:
                self.assertIsInstance(pesan["teks"], str)
                self.assertTrue(pesan["teks"].strip())
                self.assertIn(pesan["parser"], {"cocok", "sebagian", "tidak_cocok"})
                self.assertIn(pesan["semantik"], {"lengkap", "sebagian", "tidak_tersedia"})
                self.assertNotIn("respons", pesan)
                teks_sesi.append(pesan["teks"])

            self.assertEqual(len(teks_sesi), len(set(teks_sesi)))

    def test_variasi_kalimat_dalam_korpus_diproses_pipeline(self):
        for percakapan in self.korpus["sesi"]:
            bot = Chatbot()
            for nomor, pesan in enumerate(percakapan["giliran"], start=1):
                with self.subTest(sesi=percakapan["id"], giliran=nomor):
                    hasil = bot.kirim(pesan["teks"])
                    self.assertEqual(hasil["parser"], pesan["parser"])
                    self.assertEqual(hasil["semantik"], pesan["semantik"])
                    if pesan["teks"] == "Terima kasih.":
                        self.assertIsNone(hasil["respons"])
                        self.assertEqual(hasil["fungsi_ujaran"], "ungkapan_terima_kasih")
                    else:
                        self.assertIsInstance(hasil["respons"], str)
                        self.assertTrue(hasil["respons"].strip())


    def test_korpus_menguji_batas_rujukan_pronominal(self):
        sesi_ambigu = next(
            sesi for sesi in self.korpus["sesi"]
            if sesi["id"] == "rujukan_ambigu_subjek_objek"
        )
        bot_ambigu = Chatbot()
        bot_ambigu.kirim(sesi_ambigu["giliran"][0]["teks"])
        ambigu = bot_ambigu.kirim(sesi_ambigu["giliran"][1]["teks"])
        self.assertIn("Dia tidur", ambigu["respons"])
        self.assertNotIn("Anak tidur", ambigu["respons"])
        self.assertNotIn("Ibu tidur", ambigu["respons"])

        sesi_rantai = next(
            sesi for sesi in self.korpus["sesi"]
            if sesi["id"] == "rantai_rujukan_pronominal"
        )
        bot_rantai = Chatbot()
        bot_rantai.kirim(sesi_rantai["giliran"][0]["teks"])
        kedua = bot_rantai.kirim(sesi_rantai["giliran"][1]["teks"])
        ketiga = bot_rantai.kirim(sesi_rantai["giliran"][2]["teks"])
        self.assertIn("Anak tidur", kedua["respons"])
        self.assertIn("Anak datang", ketiga["respons"])

        sesi_putus = next(
            sesi for sesi in self.korpus["sesi"]
            if sesi["id"] == "rujukan_terputus_pesan_perantara"
        )
        bot_putus = Chatbot()
        bot_putus.kirim(sesi_putus["giliran"][0]["teks"])
        sela = bot_putus.kirim(sesi_putus["giliran"][1]["teks"])
        self.assertEqual(sela["parser"], "cocok")
        self.assertEqual(sela["semantik"], "lengkap")
        self.assertEqual(sela["intent"], "tanggapan_sosial")
        self.assertIsNone(sela["respons"])
        akhir = bot_putus.kirim(sesi_putus["giliran"][2]["teks"])
        self.assertIn("Dia tidur", akhir["respons"])
        self.assertNotIn("Anak tidur", akhir["respons"])

    def test_korpus_pertanyaan_lengkap_memakai_topik_sendiri(self):
        sesi = next(
            sesi for sesi in self.korpus["sesi"]
            if sesi["id"] == "pertanyaan_lengkap_topik_baru"
        )
        bot = Chatbot()
        bot.kirim(sesi["giliran"][0]["teks"])
        pertama = bot.kirim(sesi["giliran"][1]["teks"])
        kedua = bot.kirim(sesi["giliran"][2]["teks"])
        self.assertIn("terkait tidur", pertama["respons"])
        self.assertNotIn("terkait makan", pertama["respons"])
        self.assertIn("terkait datang", kedua["respons"])
        self.assertNotIn("terkait tidur", kedua["respons"])

    def test_pernyataan_tanggapan_pertanyaan_negasi_permintaan_dan_klarifikasi(self):
        pernyataan = Chatbot().kirim("Aku baca buku.")
        self.assertIn("Aku baca buku", pernyataan["respons"])

        bot_tanggapan = Chatbot()
        bot_tanggapan.kirim("Aku makan nasi.")
        tanggapan = bot_tanggapan.kirim("Aku setuju.")
        self.assertIn("Aku setuju", tanggapan["respons"])

        bot_pertanyaan = Chatbot()
        bot_pertanyaan.kirim("Aku baca buku.")
        pertanyaan = bot_pertanyaan.kirim("Kamu baca apa?")
        self.assertIn("terkait baca", pertanyaan["respons"])
        self.assertIn("belum tersedia", pertanyaan["respons"])

        negasi = Chatbot().kirim("Aku tidak makan.")
        self.assertIn("Aku tidak makan", negasi["respons"])

        permintaan = Chatbot().kirim("Tolong baca buku!")
        self.assertIn("tolong baca buku", permintaan["respons"])

        klarifikasi = Chatbot().kirim("Aku makan mayur.")
        self.assertEqual(klarifikasi["status"], "perlu_klarifikasi")
        self.assertIn("pelaku dan tindakan atau keadaan", klarifikasi["respons"])
        self.assertIn("pelaku", klarifikasi["respons"])


    def test_rujukan_pronominal_dan_topik_berlanjut_antargiliran(self):
        sesi_rujukan = next(
            sesi for sesi in self.korpus["sesi"]
            if sesi["id"] == "rujukan_pelaku_dan_keterangan_depan"
        )
        bot_rujukan = Chatbot()
        bot_rujukan.kirim(sesi_rujukan["giliran"][0]["teks"])
        lanjutan = bot_rujukan.kirim(sesi_rujukan["giliran"][1]["teks"])
        self.assertIn("Anak tidur di rumah", lanjutan["respons"])
        self.assertNotIn("Dia tidur", lanjutan["respons"])

        sesi_tanya = next(
            sesi for sesi in self.korpus["sesi"]
            if sesi["id"] == "pernyataan_dan_pertanyaan_lanjutan"
        )
        bot_tanya = Chatbot()
        bot_tanya.kirim(sesi_tanya["giliran"][0]["teks"])
        pertanyaan = bot_tanya.kirim(sesi_tanya["giliran"][1]["teks"])
        self.assertIn("terkait baca", pertanyaan["respons"])
        self.assertIn("belum tersedia", pertanyaan["respons"])



if __name__ == "__main__":
    unittest.main()
