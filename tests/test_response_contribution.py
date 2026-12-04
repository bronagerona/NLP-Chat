import unittest

from src.answer_tool import _beri_tujuan_kandidat
from src.response_plan import buat_response_plan


class ResponseContributionTests(unittest.TestCase):
    def test_frame_semantik_dikenali_sebagai_pengulangan_makna_masukan(self):
        kandidat = [{
            "aksi": "realisasikan_frame_semantik",
            "isi": {"jenis": "pernyataan", "predikat": {"lemma": ["tidur"]}},
        }]
        hasil = _beri_tujuan_kandidat(kandidat, "menanggapi_pernyataan")
        self.assertEqual(
            hasil[0]["contribution"], "repeat_or_restate_input_meaning"
        )
        self.assertEqual(
            hasil[0]["decision_basis"]["kind"], "current_semantic_frame_only"
        )
        self.assertEqual(hasil[0]["decision_basis"]["evidence_ids"], [])

    def test_jawaban_faktual_membawa_identitas_bukti_ke_response_plan(self):
        kandidat = [{
            "aksi": "realisasikan_proposisi",
            "isi": {"jenis": "jawaban", "nilai": {"lemma": ["rumah"]}},
            "bukti": [{"fact_id": "fact-1"}],
        }]
        hasil = _beri_tujuan_kandidat(kandidat, "memenuhi_kebutuhan_informasi")
        plan = buat_response_plan(hasil[0])
        self.assertEqual(plan["contribution"], "provide_requested_information")
        self.assertEqual(
            plan["decision_basis"]["kind"], "matched_fact_evidence"
        )
        self.assertEqual(plan["decision_basis"]["evidence_ids"], ["fact-1"])

    def test_pertanyaan_lanjutan_mencatat_relasi_semantik_sebagai_dasar(self):
        kandidat = [{
            "aksi": "ajukan_pertanyaan_lanjutan",
            "isi": {"jenis": "pertanyaan_tujuan"},
        }]
        hasil = _beri_tujuan_kandidat(kandidat, "menanggapi_pernyataan")
        plan = buat_response_plan(hasil[0])
        self.assertEqual(plan["contribution"], "continue_shared_topic")
        self.assertEqual(
            plan["decision_basis"]["kind"], "semantic_relation_or_goal"
        )

    def test_perintah_diklasifikasikan_sebagai_tanggapan_instruksi(self):
        kandidat = [{
            "aksi": "realisasikan_frame_semantik",
            "isi": {"jenis": "perintah", "predikat": {"lemma": ["baca"]}},
        }]
        hasil = _beri_tujuan_kandidat(kandidat, "menanggapi_perintah")
        self.assertEqual(hasil[0]["contribution"], "respond_to_instruction")
        self.assertEqual(
            hasil[0]["decision_basis"]["kind"], "recognized_instruction_frame"
        )

    def test_rencana_kosong_tidak_menciptakan_kontribusi(self):
        plan = buat_response_plan(None)
        self.assertIsNone(plan["contribution"])
        self.assertIsNone(plan["decision_basis"])


if __name__ == "__main__":
    unittest.main()
