"""Regresi integrasi untuk rujukan identitas lintas pembicara."""

import unittest

from src.chatbot import Chatbot


class CrossTurnParticipantReferenceTests(unittest.TestCase):
    def test_dia_dapat_mewarisi_entitas_jelas_meski_pembicara_berganti(self):
        bot = Chatbot()

        pertama = bot.kirim(
            "Anak makan.",
            speaker_id="pemain-a",
            addressee_id="pemain-b",
        )
        kedua = bot.kirim(
            "Dia tidur.",
            speaker_id="pemain-b",
            addressee_id="pemain-a",
        )
        ketiga = bot.kirim(
            "Dia datang.",
            speaker_id="pemain-c",
            addressee_id="pemain-a",
        )

        self.assertEqual(pertama["parser"], "cocok")
        self.assertEqual(kedua["semantik"], "lengkap")
        self.assertIn("Anak tidur", kedua["respons"])
        self.assertIn("Anak datang", ketiga["respons"])
        self.assertEqual(
            bot.konteks["rujukan_aktif"]["entitas"]["lemma"],
            ["anak"],
        )

    def test_kamu_mengambil_fakta_pembicara_yang_tepat(self):
        bot = Chatbot()

        pernyataan = bot.kirim(
            "Aku tidur di rumah.",
            speaker_id="pemain-a",
            addressee_id="pemain-b",
        )
        pertanyaan = bot.kirim(
            "Di mana kamu tidur?",
            speaker_id="pemain-b",
            addressee_id="pemain-a",
        )

        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Di rumah.")
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"],
            "turn-1",
        )

    def test_kamu_tidak_mengambil_fakta_milik_peserta_lain(self):
        bot = Chatbot()

        bot.kirim(
            "Aku tidur di rumah.",
            speaker_id="pemain-a",
            addressee_id="pemain-b",
        )
        pertanyaan = bot.kirim(
            "Di mana kamu tidur?",
            speaker_id="pemain-b",
            addressee_id="pemain-c",
        )

        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["status"], "informasi_tidak_tersedia")
        self.assertIsNone(pertanyaan["jawaban"]["proposition"])
        self.assertEqual(pertanyaan["jawaban"]["evidence"], [])

    def test_aku_tidak_dijadikan_referen_dia_hanya_karena_identitas_pembicara(self):
        bot = Chatbot()

        pertama = bot.kirim(
            "Aku makan nasi.",
            speaker_id="pemain-a",
            addressee_id="pemain-b",
        )
        kedua = bot.kirim(
            "Dia tidur.",
            speaker_id="pemain-b",
            addressee_id="pemain-a",
        )

        self.assertEqual(pertama["semantik"], "lengkap")
        self.assertNotIn("Aku tidur", kedua["respons"])
        self.assertNotIn("pemain-a tidur", kedua["respons"])
        self.assertIsNone(bot.konteks["rujukan_aktif"])


if __name__ == "__main__":
    unittest.main()
