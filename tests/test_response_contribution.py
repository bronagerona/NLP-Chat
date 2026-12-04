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

    def test_kandidat_dengan_kontribusi_mengalahkan_pengulangan_setara(self):
        from src.answer_tool import _pilih_rencana_respons

        kandidat = [
            {
                "arah": "tanggapi_berdasarkan_makna",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
                "contribution": "repeat_or_restate_input_meaning",
            },
            {
                "arah": "mengembangkan_percakapan",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
                "contribution": "continue_shared_topic",
            },
        ]
        terpilih = _pilih_rencana_respons(kandidat)
        self.assertEqual(terpilih["arah"], "mengembangkan_percakapan")

    def test_bukti_lebih_kuat_mengalahkan_kandidat_setara_tanpa_bukti(self):
        from src.answer_tool import _pilih_rencana_respons

        kandidat = [
            {
                "arah": "konteks_tanpa_bukti",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
                "contribution": "add_grounded_information",
                "decision_basis": {"evidence_ids": []},
            },
            {
                "arah": "konteks_dengan_bukti",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
                "contribution": "add_grounded_information",
                "decision_basis": {"evidence_ids": ["f1"]},
            },
        ]
        terpilih = _pilih_rencana_respons(kandidat)
        self.assertEqual(terpilih["arah"], "konteks_dengan_bukti")

    def test_pengulangan_tetap_menjadi_fallback_jika_hanya_kandidat(self):
        from src.answer_tool import _pilih_rencana_respons

        kandidat = [{
            "arah": "tanggapi_berdasarkan_makna",
            "tujuan_percakapan": "menanggapi_pernyataan",
            "peran_kandidat": "menanggapi_pernyataan",
            "contribution": "repeat_or_restate_input_meaning",
        }]
        terpilih = _pilih_rencana_respons(kandidat)
        self.assertEqual(terpilih["arah"], "tanggapi_berdasarkan_makna")

    def test_jawaban_negatif_dapat_dilengkapi_fakta_persona_terkait(self):
        from src.answer_tool import _buat_kandidat_respons

        def fakta(fact_id, predicate, complement=None, negative=False):
            predikat = {"lemma": [predicate], "kata": [predicate]}
            if negative:
                predikat.update({"negasi": ["tidak"], "polaritas": "negatif"})
            return {
                "fact_id": fact_id,
                "proposition": {
                    "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                    "predicate": predikat,
                    "object": None,
                    "complement": complement,
                    "adjuncts": [],
                },
                "provenance": {"source": "persona", "entity_id": "joni"},
                "certainty": "state",
            }

        fakta_makan = fakta("joni-tidak-makan", "makan", negative=True)
        fakta_minum = fakta(
            "joni-mau-minum", "mau",
            {"lemma": ["minum"], "kata": ["minum"]},
        )
        makna = {
            "jenis": "pertanyaan",
            "target_pertanyaan": "predikat",
            "pelaku": {"lemma": ["kamu"], "kata": ["kamu"]},
            "predikat": {"lemma": ["mau"], "kata": ["mau"]},
            "objek": None,
            "pelengkap": {"lemma": ["makan"], "kata": ["makan"]},
            "keterangan": [],
        }
        snapshot = {
            "persona": {"nama": "Joni", "wujud": "perangkat_lunak"},
            "available_facts": [fakta_makan, fakta_minum],
        }
        hasil = _buat_kandidat_respons(
            snapshot,
            {"intent": "pertanyaan"},
            {"status": "lengkap", "makna": makna},
            {"makna": makna},
            {
                "status": "jawaban_negatif_berdasarkan_fakta",
                "evidence": [{"fact_id": "joni-tidak-makan"}],
            },
        )

        self.assertEqual(len(hasil), 1)
        self.assertEqual(
            hasil[0]["arah"], "jawab_dengan_beberapa_fakta_persona"
        )
        self.assertEqual(
            hasil[0]["contribution"], "provide_requested_information"
        )
        self.assertEqual(len(hasil[0]["isi"]), 2)
        self.assertEqual(
            [item["fact_id"] for item in hasil[0]["bukti"]],
            ["joni-tidak-makan", "joni-mau-minum"],
        )
        self.assertTrue(
            all(frame["pelaku"]["lemma"] == ["aku"] for frame in hasil[0]["isi"])
        )

    def test_jawaban_positif_persona_dapat_menggabungkan_fakta_terkait(self):
        from src.answer_tool import _buat_kandidat_respons

        def fakta(fact_id, objek):
            return {
                "fact_id": fact_id,
                "proposition": {
                    "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                    "predicate": {"lemma": ["suka"], "kata": ["suka"]},
                    "object": {"lemma": [objek], "kata": [objek]},
                    "complement": None,
                    "adjuncts": [],
                },
                "provenance": {"source": "persona", "entity_id": "joni"},
                "certainty": "state",
            }

        fakta_nasi = fakta("joni-suka-nasi", "nasi")
        fakta_bubur = fakta("joni-suka-bubur", "bubur")
        makna = {
            "jenis": "pertanyaan",
            "target_pertanyaan": "konfirmasi",
            "pelaku": {"lemma": ["kamu"], "kata": ["kamu"]},
            "predikat": {"lemma": ["suka"], "kata": ["suka"]},
            "objek": {"lemma": ["nasi"], "kata": ["nasi"]},
            "pelengkap": None,
            "keterangan": [],
        }
        snapshot = {
            "turn": {"speaker": "pengguna", "addressee": "joni"},
            "persona": {"nama": "Joni", "wujud": "perangkat_lunak"},
            "available_facts": [fakta_nasi, fakta_bubur],
        }
        hasil = _buat_kandidat_respons(
            snapshot,
            {"intent": "pertanyaan"},
            {"status": "lengkap", "makna": makna},
            {"makna": makna},
            {
                "status": "jawaban_lengkap",
                "proposition": {
                    "jenis": "jawaban",
                    "relasi": "konfirmasi",
                    "nilai": {"lemma": ["benar"], "kata": ["benar"]},
                },
                "evidence": [{"fact_id": "joni-suka-nasi"}],
            },
        )

        self.assertEqual(len(hasil), 1)
        self.assertEqual(
            hasil[0]["arah"], "jawab_dengan_beberapa_fakta_persona"
        )
        self.assertEqual(
            hasil[0]["contribution"], "provide_requested_information"
        )
        self.assertEqual(
            [item["fact_id"] for item in hasil[0]["bukti"]],
            ["joni-suka-nasi", "joni-suka-bubur"],
        )
        self.assertTrue(
            all(frame["pelaku"]["lemma"] == ["aku"] for frame in hasil[0]["isi"])
        )

    def test_komposisi_fakta_positif_hanya_untuk_pertanyaan_kepada_joni(self):
        from src.answer_tool import _buat_kandidat_respons

        fakta_persona = {
            "fact_id": "joni-suka-nasi",
            "proposition": {
                "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                "predicate": {"lemma": ["suka"], "kata": ["suka"]},
                "object": {"lemma": ["nasi"], "kata": ["nasi"]},
                "complement": None,
                "adjuncts": [],
            },
            "provenance": {"source": "persona", "entity_id": "joni"},
            "certainty": "state",
        }
        makna = {
            "jenis": "pertanyaan",
            "target_pertanyaan": "konfirmasi",
            "pelaku": {"lemma": ["kamu"], "kata": ["kamu"]},
            "predikat": {"lemma": ["suka"], "kata": ["suka"]},
            "objek": {"lemma": ["nasi"], "kata": ["nasi"]},
            "pelengkap": None,
            "keterangan": [],
        }
        hasil = _buat_kandidat_respons(
            {
                "turn": {"speaker": "pengguna", "addressee": "orang_lain"},
                "persona": {"nama": "Joni"},
                "available_facts": [fakta_persona],
            },
            {"intent": "pertanyaan"},
            {"status": "lengkap", "makna": makna},
            {"makna": makna},
            {
                "status": "jawaban_lengkap",
                "proposition": {"jenis": "jawaban", "nilai": {"lemma": ["benar"]}},
                "evidence": [{"fact_id": "joni-suka-nasi"}],
            },
        )
        self.assertEqual(hasil[0]["arah"], "jawab_dengan_fakta")

    def test_relevansi_fakta_memerlukan_kecocokan_peran_predikat(self):
        from src.answer_tool import _frame_terkait_semantik

        pertanyaan = {
            "predikat": {"lemma": ["suka"]},
            "objek": {"lemma": ["nasi"]},
            "pelengkap": None,
            "keterangan": [],
        }
        fakta_hanya_berbagi_kata_lintas_peran = {
            "predikat": {"lemma": ["nasi"]},
            "objek": None,
            "pelengkap": None,
            "keterangan": [],
        }
        fakta_dengan_predikat_sama = {
            "predikat": {"lemma": ["suka"]},
            "objek": {"lemma": ["bubur"]},
            "pelengkap": None,
            "keterangan": [],
        }

        self.assertFalse(
            _frame_terkait_semantik(pertanyaan, fakta_hanya_berbagi_kata_lintas_peran)
        )
        self.assertTrue(
            _frame_terkait_semantik(pertanyaan, fakta_dengan_predikat_sama)
        )

    def test_relevansi_fakta_mengenali_tindakan_dalam_pelengkap_modal(self):
        from src.answer_tool import _frame_terkait_semantik

        pertanyaan = {
            "predikat": {"lemma": ["mau"]},
            "objek": None,
            "pelengkap": {"lemma": ["makan"]},
            "keterangan": [],
        }
        fakta_tindakan = {
            "predikat": {"lemma": ["makan"]},
            "objek": None,
            "pelengkap": None,
            "keterangan": [],
        }
        self.assertTrue(_frame_terkait_semantik(pertanyaan, fakta_tindakan))

    def test_rencana_kosong_tidak_menciptakan_kontribusi(self):
        plan = buat_response_plan(None)
        self.assertIsNone(plan["contribution"])
        self.assertIsNone(plan["decision_basis"])


if __name__ == "__main__":
    unittest.main()
