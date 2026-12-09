import unittest

from src.chatbot import Chatbot


class MultiEntityRelationIntegrationTests(unittest.TestCase):
    def test_transfer_menyimpan_pemberi_objek_dan_frasa_penerima(self):
        bot = Chatbot()
        hasil = bot.kirim("Budi memberikan buku kepada Ani.")

        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)

        fakta = bot.konteks["fakta"][0]
        proposisi = fakta["proposition"]
        self.assertEqual(proposisi["subject"]["lemma"], ["budi"])
        self.assertEqual(proposisi["predicate"]["lemma"], ["beri"])
        self.assertEqual(proposisi["object"]["lemma"], ["buku"])

        # Frasa "kepada Ani" tetap tersimpan, tetapi saat ini belum menjadi
        # slot penerima tersendiri dalam kontrak fakta.
        adjunct = proposisi["adjuncts"]
        self.assertTrue(
            any(
                item.get("value", {}).get("lemma") == ["kepada", "ani"]
                for item in adjunct
            ),
            adjunct,
        )

        pertanyaan = bot.kirim("Siapa yang memberikan buku?")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"], ["budi"]
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1"
        )

    def test_penerima_tidak_dianggap_otomatis_menyukai_objek(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Budi memberikan buku kepada Ani.")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Ani suka apa?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["jawaban"]["status"], "informasi_tidak_tersedia")
        self.assertIsNone(pertanyaan["jawaban"]["proposition"])
        self.assertEqual(pertanyaan["jawaban"]["evidence"], [])

    def test_objek_bacaan_dapat_dijawab_dari_fakta_eksplisit(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Ani membaca buku itu.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Ani membaca apa?")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"],
            ["buku", "itu"],
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1"
        )

    def test_dia_tidak_ditebak_setelah_giliran_memuat_banyak_entitas(self):
        bot = Chatbot()
        pertama = bot.kirim("Budi memberikan buku kepada Ani.")
        self.assertEqual(pertama["semantik"], "lengkap")

        kedua = bot.kirim("Dia menyukai buku.")
        self.assertEqual(kedua["parser"], "cocok")
        self.assertEqual(kedua["semantik"], "lengkap")

        # Dua entitas eksplisit pada giliran sebelumnya tidak memberi dasar
        # untuk memilih Budi atau Ani sebagai anteseden "Dia".
        self.assertFalse(
            any(
                fakta["proposition"]["predicate"]["lemma"] == ["suka"]
                for fakta in bot.konteks["fakta"]
            ),
            bot.konteks["fakta"],
        )


if __name__ == "__main__":
    unittest.main()
