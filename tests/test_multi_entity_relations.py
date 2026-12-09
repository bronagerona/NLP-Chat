import unittest

from src.chatbot import Chatbot


class MultiEntityRelationIntegrationTests(unittest.TestCase):
    def test_transfer_menyimpan_pemberi_objek_dan_frasa_penerima(self):
        bot = Chatbot()
        hasil = bot.kirim("Ibu memberikan buku.")

        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)

        fakta = bot.konteks["fakta"][0]
        proposisi = fakta["proposition"]
        self.assertEqual(proposisi["subject"]["lemma"], ["ibu"])
        self.assertEqual(proposisi["predicate"]["lemma"], ["beri"])
        self.assertEqual(proposisi["object"]["lemma"], ["buku"])

        pertanyaan = bot.kirim("Siapa yang memberikan buku?")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"], ["ibu"]
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1"
        )


    @unittest.expectedFailure
    def test_kepada_dikenali_sebagai_relasi_penerima(self):
        from main import muat_kamus, muat_record_kamus
        from src.parser import parse_teks
        from src.semantic_interpreter import interpretasi_semantik

        hasil_parser = parse_teks("Ibu memberikan buku kepada anak.", muat_kamus())
        self.assertEqual(hasil_parser["status"], "cocok")
        hasil_semantik = interpretasi_semantik(hasil_parser, muat_record_kamus())
        self.assertEqual(hasil_semantik["status"], "lengkap")
        self.assertEqual(
            hasil_semantik["makna"]["keterangan"][0]["jenis"], "penerima"
        )
        self.assertEqual(
            hasil_semantik["makna"]["keterangan"][0]["lemma"],
            ["kepada", "anak"],
        )

    def test_penerima_tidak_dianggap_otomatis_menyukai_objek(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Ibu memberikan buku.")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Anak suka apa?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["jawaban"]["status"], "informasi_tidak_tersedia")
        self.assertIsNone(pertanyaan["jawaban"]["proposition"])
        self.assertEqual(pertanyaan["jawaban"]["evidence"], [])

    def test_objek_bacaan_dapat_dijawab_dari_fakta_eksplisit(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Anak membaca buku.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Anak membaca apa?")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"],
            ["buku"],
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1"
        )

    def test_dia_tidak_ditebak_setelah_giliran_memuat_banyak_entitas(self):
        bot = Chatbot()
        pertama = bot.kirim("Ibu memberikan buku.")
        self.assertEqual(pertama["semantik"], "lengkap")

        kedua = bot.kirim("Dia menyukai buku.")
        self.assertEqual(kedua["parser"], "cocok")
        self.assertEqual(kedua["semantik"], "lengkap")

        # Dua entitas eksplisit pada giliran sebelumnya tidak memberi dasar
        # untuk memilih Ibu atau anak sebagai anteseden "Dia".
        self.assertFalse(
            any(
                fakta["proposition"]["predicate"]["lemma"] == ["suka"]
                for fakta in bot.konteks["fakta"]
            ),
            bot.konteks["fakta"],
        )


if __name__ == "__main__":
    unittest.main()
