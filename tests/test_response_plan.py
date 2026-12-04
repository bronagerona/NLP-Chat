import unittest

from src.response_plan import buat_response_plan


class ResponsePlanTests(unittest.TestCase):
    def test_mengubah_fakta_menjadi_konten_semantik_dan_mempertahankan_bukti(self):
        kandidat = {
            "aksi": "realisasikan_proposisi",
            "tujuan_percakapan": "memenuhi_kebutuhan_informasi",
            "peran_kandidat": "menjawab_informasi",
            "isi": {"jenis": "jawaban", "relasi": "objek", "nilai": {"lemma": ["nasi"]}},
            "bukti": [{"fact_id": "turn-1"}],
            "persona": {"nama": "Joni"},
        }
        hasil = buat_response_plan(kandidat, jumlah_kandidat=2)
        self.assertEqual(hasil["speech_act"], "jawaban")
        self.assertEqual(hasil["content_type"], "jawaban_berdasarkan_fakta")
        self.assertEqual(hasil["content"], kandidat["isi"])
        self.assertEqual(hasil["evidence"], kandidat["bukti"])
        self.assertEqual(hasil["candidate_count"], 2)

    def test_rencana_frame_tidak_menghasilkan_kalimat_siapan(self):
        hasil = buat_response_plan({
            "aksi": "realisasikan_frame_semantik",
            "tujuan_percakapan": "menanggapi_pernyataan",
            "peran_kandidat": "menanggapi_pernyataan",
            "isi": {"jenis": "pernyataan", "predikat": {"lemma": ["makan"]}},
        }, jumlah_kandidat=1)
        self.assertEqual(hasil["content_type"], "frame_semantik")
        self.assertEqual(hasil["speech_act"], "mengikuti_jenis_frame")
        self.assertNotIn("respons", hasil)
        self.assertNotIn("kalimat", hasil)

    def test_tidak_ada_kandidat_menghasilkan_rencana_kosong_terstruktur(self):
        hasil = buat_response_plan(None, jumlah_kandidat=0)
        self.assertEqual(hasil["status"], "tidak_ada_rencana")
        self.assertIsNone(hasil["content"])
        self.assertEqual(hasil["evidence"], [])


if __name__ == "__main__":
    unittest.main()
