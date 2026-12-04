import unittest

from src.response_generator import realisasikan_response_plan


class ResponseGeneratorTests(unittest.TestCase):
    def test_merealisasikan_jawaban_faktual_dari_nilai_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "jawaban_berdasarkan_fakta",
            "content": {
                "jenis": "jawaban",
                "relasi": "objek",
                "nilai": {"kata": ["nasi"], "lemma": ["nasi"]},
            },
        }
        self.assertEqual(realisasikan_response_plan(plan), "Nasi.")

    def test_menyusun_klausa_dari_peran_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "frame_semantik",
            "content": {
                "jenis": "pernyataan",
                "pelaku": {"kata": ["aku"], "lemma": ["aku"]},
                "predikat": {"kata": ["makan"], "lemma": ["makan"]},
                "objek": {"kata": ["nasi"], "lemma": ["nasi"]},
                "pelengkap": None,
                "keterangan": [],
            },
        }
        self.assertEqual(realisasikan_response_plan(plan), "Aku makan nasi.")

    def test_tidak_mengarang_untuk_konten_yang_belum_didukung(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "batas_pengetahuan",
            "content": {"jenis": "pertanyaan"},
        }
        self.assertIsNone(realisasikan_response_plan(plan))

    def test_rencana_kosong_tidak_menghasilkan_kalimat(self):
        self.assertIsNone(realisasikan_response_plan({
            "status": "tidak_ada_rencana",
            "content_type": None,
            "content": None,
        }))


if __name__ == "__main__":
    unittest.main()
