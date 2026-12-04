import unittest

from src.dialog_relation import (
    analisis_relasi_antargiliran,
    frame_relasi_dari_semantik,
)
from src.dialog_manager import konteks_baru, kelola_dialog
from src.answer_tool import hasilkan_respons


class DialogRelationRuntimeTests(unittest.TestCase):
    def _turn(self, meaning, status="lengkap", sentence_type="pernyataan", parser_status="cocok"):
        semantic = {
            "status": status,
            "jenis_kalimat": sentence_type,
            "makna": meaning,
        }
        return frame_relasi_dari_semantik(semantic, parser_status, sentence_type)

    def test_social_relation_is_context_dependent_and_not_a_reply_template(self):
        first = self._turn({
            "jenis": "pernyataan",
            "pelaku": {"lemma": ["aku"]},
            "predikat": {"lemma": ["bantu"], "polaritas": "positif"},
            "objek": {"lemma": ["kamu"]},
        })
        second = self._turn({
            "jenis": "tindakan_sosial",
            "fungsi_sosial": "ungkapan_terima_kasih",
        }, sentence_type="fragmen_sosial")
        relation = analisis_relasi_antargiliran(first, second)
        self.assertEqual(relation["status"], "context_dependent")
        self.assertEqual(relation["candidates"][0]["relation_type"], "responding")

    def test_ambiguous_refusal_or_denial_is_preserved(self):
        first = self._turn({
            "jenis": "perintah",
            "predikat": {"lemma": ["baca"], "polaritas": "positif"},
            "objek": {"lemma": ["buku"]},
        }, sentence_type="permintaan")
        second = self._turn({
            "jenis": "pernyataan",
            "predikat": {"lemma": ["baca"], "polaritas": "negatif"},
            "objek": {"lemma": ["buku"]},
        })
        relation = analisis_relasi_antargiliran(first, second)
        self.assertEqual(relation["status"], "ambiguous_structure")
        self.assertEqual(relation["candidates"][0]["relation_type"], "refusing_or_denying")

    def test_dialog_manager_stores_previous_frame_and_returns_relation(self):
        first_semantic = {
            "status": "lengkap",
            "jenis_kalimat": "pernyataan",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {"lemma": ["aku"], "kata": ["Aku"], "jenis": "rujukan_pronominal"},
                "predikat": {"lemma": ["bantu"], "kata": ["bantu"], "polaritas": "positif", "negasi": []},
                "objek": {"lemma": ["kamu"], "kata": ["kamu"], "jenis": "rujukan_pronominal"},
                "pelengkap": None,
                "keterangan": [],
            },
        }
        first = kelola_dialog(
            konteks_baru(), "Aku bantu kamu.", first_semantic, "pernyataan",
            speaker_id="pengguna", addressee_id="joni", parser_status="cocok",
        )
        second_semantic = {
            "status": "lengkap",
            "jenis_kalimat": "fragmen_sosial",
            "makna": {
                "jenis": "tindakan_sosial",
                "fungsi_sosial": "ungkapan_terima_kasih",
                "bukti_lemma": ["terima", "kasih"],
            },
        }
        second = kelola_dialog(
            first["konteks"], "Terima kasih.", second_semantic, "fragmen_sosial",
            speaker_id="pengguna", addressee_id="joni", parser_status="cocok",
        )
        self.assertEqual(
            second["relasi_dengan_giliran_sebelumnya"]["status"],
            "context_dependent",
        )
        self.assertIn("frame_relasi", second["konteks"]["riwayat"][-1])

    def test_answer_tool_carries_relation_evidence_into_existing_response_plan(self):
        first_semantic = {
            "status": "lengkap",
            "jenis_kalimat": "pernyataan",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {"lemma": ["aku"], "kata": ["Aku"], "jenis": "rujukan_pronominal"},
                "predikat": {"lemma": ["bantu"], "kata": ["bantu"], "polaritas": "positif", "negasi": []},
                "objek": {"lemma": ["kamu"], "kata": ["kamu"], "jenis": "rujukan_pronominal"},
                "pelengkap": None,
                "keterangan": [],
            },
        }
        first = kelola_dialog(
            konteks_baru(), "Aku bantu kamu.", first_semantic, "pernyataan",
            speaker_id="pengguna", addressee_id="joni", parser_status="cocok",
        )
        social_semantic = {
            "status": "lengkap",
            "jenis_kalimat": "fragmen_sosial",
            "makna": {
                "jenis": "tindakan_sosial",
                "fungsi_sosial": "ungkapan_terima_kasih",
                "bukti_lemma": ["terima", "kasih"],
            },
        }
        dialog = kelola_dialog(
            first["konteks"], "Terima kasih.", social_semantic, "fragmen_sosial",
            speaker_id="pengguna", addressee_id="joni", parser_status="cocok",
        )
        result = hasilkan_respons(
            {"turn": {"text": "Terima kasih.", "speaker": "pengguna", "addressee": "joni"},
             "persona": {"nama": "Joni"}},
            {"intent": "fragmen_sosial", "bukti": ["Terima", "kasih"]},
            social_semantic,
            dialog,
        )
        relation = result["response_plan"]["decision_basis"]["dialog_relation"]
        self.assertEqual(relation["status"], "context_dependent")
        self.assertEqual(
            relation["candidates"][0]["knowledge_source"],
            "dialog_relation_catalog",
        )
        self.assertEqual(
            relation["candidates"][0]["knowledge_rule"]["decision_policy"],
            "abstain_on_conflict",
        )
        self.assertIsNone(result["respons"])
        self.assertEqual(result["status"], "dikenali_tanpa_respons")


    def test_answering_matches_requested_subject_slot(self):
        first = self._turn({
            "jenis": "pertanyaan",
            "target_pertanyaan": "pelaku",
            "predikat": {"lemma": ["baca"], "polaritas": "positif"},
            "objek": {"lemma": ["buku"]},
        }, sentence_type="pertanyaan_subjek")
        second = self._turn({
            "jenis": "pernyataan",
            "pelaku": {"lemma": ["ibu"]},
            "predikat": {"lemma": ["baca"], "polaritas": "positif"},
            "objek": {"lemma": ["buku"]},
        })
        relation = analisis_relasi_antargiliran(first, second)
        self.assertEqual(relation["status"], "candidate_structure")
        self.assertEqual(relation["candidates"][0]["relation_type"], "answering")
        self.assertIn("supplied_subject", relation["candidates"][0]["evidence_kinds"])

    def test_answering_matches_complement_and_adjunct_slots(self):
        cases = (
            (
                {"jenis": "pertanyaan", "target_pertanyaan": "pelengkap",
                 "predikat": {"lemma": ["memberi"]}},
                {"jenis": "pernyataan", "predikat": {"lemma": ["memberi"]},
                 "pelengkap": {"lemma": ["teman"]}},
                "supplied_complement",
            ),
            (
                {"jenis": "pertanyaan", "target_pertanyaan": "waktu",
                 "predikat": {"lemma": ["pergi"]}},
                {"jenis": "pernyataan", "predikat": {"lemma": ["pergi"]},
                 "keterangan": [{"jenis": "waktu", "lemma": ["besok"]}]},
                "supplied_adjunct_waktu",
            ),
        )
        for question, answer, evidence in cases:
            with self.subTest(target=question["target_pertanyaan"]):
                relation = analisis_relasi_antargiliran(
                    self._turn(question, sentence_type="pertanyaan"),
                    self._turn(answer),
                )
                self.assertEqual(relation["status"], "candidate_structure")
                self.assertIn(evidence, relation["candidates"][0]["evidence_kinds"])

    def test_answering_rejects_slot_without_contextual_alignment(self):
        first = self._turn({
            "jenis": "pertanyaan",
            "target_pertanyaan": "objek",
            "predikat": {"lemma": ["makan"]},
        }, sentence_type="pertanyaan_objek")
        second = self._turn({
            "jenis": "pernyataan",
            "pelaku": {"lemma": ["ibu"]},
            "predikat": {"lemma": ["membaca"]},
            "objek": {"lemma": ["buku"]},
        })
        relation = analisis_relasi_antargiliran(first, second)
        self.assertEqual(relation["status"], "insufficient_evidence")
        self.assertEqual(relation["candidates"], [])

    def test_frame_projection_preserves_nonlexical_semantic_roles(self):
        frame = self._turn({
            "jenis": "pernyataan",
            "pelengkap": {"lemma": ["teman"]},
            "keterangan": [{"jenis": "tempat", "lemma": ["rumah"]}],
        })
        self.assertEqual(frame["complement"], ["teman"])
        self.assertEqual(frame["adjuncts"], [{"type": "tempat", "lemmas": ["rumah"]}])

if __name__ == "__main__":
    unittest.main()
