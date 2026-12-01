import unittest

from src.response_generator import buat_respons


class TestResponseGenerator(unittest.TestCase):
    def hasil(self, intent, status="dikenali"):
        return {"status": status, "intent": intent, "bukti": [], "alasan": "test"}

    def test_template_sapaan(self):
        hasil = buat_respons(self.hasil("sapaan"))
        self.assertEqual(hasil["respons"], "Halo! Ada yang bisa saya bantu?")
        self.assertEqual(hasil["status"], "dihasilkan")

    def test_template_perkenalan(self):
        self.assertIn("Salam kenal", buat_respons(self.hasil("perkenalan"))["respons"])

    def test_template_pertanyaan_tidak_mengarang_jawaban(self):
        hasil = buat_respons(self.hasil("pertanyaan"))
        self.assertIn("belum memiliki informasi", hasil["respons"])

    def test_template_permintaan(self):
        self.assertEqual(buat_respons(self.hasil("permintaan"))["respons"], "Baik, saya akan mencoba membantu.")

    def test_template_terima_kasih(self):
        self.assertIn("Sama-sama", buat_respons(self.hasil("ucapan_terima_kasih"))["respons"])

    def test_template_permintaan_maaf(self):
        self.assertEqual(buat_respons(self.hasil("permintaan_maaf"))["respons"], "Tidak apa-apa.")

    def test_template_perpisahan(self):
        self.assertIn("Sampai jumpa", buat_respons(self.hasil("perpisahan"))["respons"])

    def test_fallback_unknown(self):
        hasil = buat_respons(self.hasil("unknown", "unknown"))
        self.assertEqual(hasil["status"], "fallback")
        self.assertIn("belum memahami", hasil["respons"])

    def test_semantik_sebagian_meminta_klarifikasi(self):
        hasil = buat_respons(self.hasil("pertanyaan"), {"status": "sebagian"})
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIn("jelaskan", hasil["respons"])

    def test_dialog_meminta_klarifikasi(self):
        hasil = buat_respons(
            self.hasil("permintaan"),
            hasil_dialog={"status": "perlu_klarifikasi"}
        )
        self.assertEqual(hasil["status"], "perlu_klarifikasi")

    def test_semantik_tidak_tersedia_tidak_membuat_jawaban_fakta(self):
        hasil = buat_respons(
            self.hasil("pertanyaan"),
            {"status": "tidak_tersedia", "makna": None}
        )
        self.assertIn("belum memiliki informasi", hasil["respons"])

    def test_konteks_tidak_diperlukan_untuk_sapaan(self):
        hasil = buat_respons(self.hasil("sapaan"), hasil_dialog={
            "status": "konteks_diperbarui", "konteks_terkait": None
        })
        self.assertEqual(hasil["status"], "dihasilkan")

    def test_konteks_pertanyaan_tidak_dijadikan_fakta(self):
        hasil = buat_respons(self.hasil("pertanyaan"), hasil_dialog={
            "status": "konteks_diperbarui",
            "konteks_terkait": {"topik": ["makan"], "pelaku": {"kata": ["Budi"]}}
        })
        self.assertIn("belum memiliki informasi", hasil["respons"])

    def test_input_intent_tidak_valid(self):
        with self.assertRaises(TypeError):
            buat_respons("sapaan")

    def test_label_intent_tidak_valid(self):
        with self.assertRaises(ValueError):
            buat_respons({"intent": None})

    def test_status_semantik_tidak_valid(self):
        with self.assertRaises(ValueError):
            buat_respons(self.hasil("sapaan"), {"status": "aneh"})

    def test_status_dialog_tidak_valid(self):
        with self.assertRaises(ValueError):
            buat_respons(self.hasil("sapaan"), hasil_dialog={"status": "aneh"})


if __name__ == "__main__":
    unittest.main()
