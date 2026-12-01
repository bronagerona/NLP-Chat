import unittest

from src.parser import parse_teks
from src.semantic_frame_v2 import interpretasi_frame_v2
from src.semantic_interpreter import interpretasi_semantik


class SemanticFrameV2Tests(unittest.TestCase):
    def setUp(self):
        self.kamus = None
        from main import muat_kamus
        self.kamus = muat_kamus()

    def frame(self, teks):
        return interpretasi_frame_v2(parse_teks(teks, self.kamus))

    def test_fungsi_sintaksis_tetap_terpisah_dari_peran_semantik(self):
        frame = self.frame("Aku baca buku.")
        self.assertEqual(frame["schema_version"], 2)
        self.assertEqual(frame["parse_status"], "complete")
        self.assertEqual(frame["semantic_status"], "partial")
        klausa = frame["clauses"][0]
        self.assertEqual(klausa["arguments"][0]["syntax_function"], "S")
        self.assertIsNone(klausa["arguments"][0]["semantic_role"])
        self.assertEqual(klausa["arguments"][0]["semantic_role_status"], "undetermined")
        self.assertEqual(klausa["arguments"][1]["syntax_function"], "O")
        self.assertIsNone(klausa["arguments"][1]["semantic_role"])
        self.assertEqual(klausa["predicate"]["sense_status"], "undetermined")

    def test_rujukan_eksplisit_dan_pronominal_dipisahkan_dari_role(self):
        eksplisit = self.frame("Buku itu bagus.")
        mention = eksplisit["clauses"][0]["arguments"][0]
        self.assertEqual(mention["reference"], {"status": "explicit", "entity_id": None})
        self.assertIsNone(mention["semantic_role"])

        pronominal = self.frame("Dia tidur.")
        mention_pronomina = pronominal["clauses"][0]["arguments"][0]
        self.assertEqual(
            mention_pronomina["reference"],
            {"status": "unresolved", "entity_id": None},
        )
        self.assertEqual(mention_pronomina["semantic_role_status"], "undetermined")

    def test_konstruksi_eksistensial_memberi_role_existent_berdasarkan_bukti_parser(self):
        frame = self.frame("Ada buku.")
        self.assertEqual(frame["parse_status"], "complete")
        self.assertEqual(frame["semantic_status"], "partial")
        mention = frame["clauses"][0]["arguments"][0]
        self.assertEqual(frame["clauses"][0]["source"]["parser_pattern"], "P-S")
        self.assertEqual(mention["syntax_function"], "S")
        self.assertEqual(mention["semantic_role"], "existent")
        self.assertEqual(mention["semantic_role_status"], "assigned")

    def test_pasif_mempertahankan_fungsi_syntax_s_dan_a(self):
        frame = self.frame("Surat ditulis oleh aku.")
        klausa = frame["clauses"][0]
        self.assertEqual(klausa["voice"], "passive")
        self.assertEqual(
            [item["syntax_function"] for item in klausa["arguments"]],
            ["S", "A"],
        )
        self.assertTrue(all(item["semantic_role"] is None for item in klausa["arguments"]))

    def test_parse_partial_dengan_struktur_mempertahankan_ketidakpastian(self):
        frame = interpretasi_frame_v2({
            "status": "sebagian",
            "pola": "S-P",
            "jenis_kalimat": "deklaratif",
            "unsur": [
                {"fungsi": "S", "kata": ["aku"], "lemma": ["aku"], "pos": ["pronomina"]},
                {"fungsi": "P", "kata": ["tidur"], "lemma": ["tidur"], "pos": ["verba"]},
            ],
            "alasan": "Ada unsur lanjutan yang belum didukung.",
        })
        self.assertEqual(frame["parse_status"], "partial")
        self.assertEqual(frame["semantic_status"], "partial")
        self.assertEqual(len(frame["clauses"]), 1)
        self.assertTrue(any(item["scope"] == "utterance" for item in frame["uncertainty"]))

    def test_parse_partial_tanpa_struktur_tidak_mengarang_klausa_atau_unknown_token(self):
        frame = interpretasi_frame_v2({
            "status": "sebagian",
            "pola": None,
            "jenis_kalimat": "deklaratif",
            "unsur": [],
            "alasan": "Token tidak dikenal: xyz.",
        })
        self.assertEqual(frame["parse_status"], "partial")
        self.assertEqual(frame["semantic_status"], "unavailable")
        self.assertEqual(frame["clauses"], [])
        self.assertEqual(frame["unknown_tokens"], [])
        self.assertTrue(frame["uncertainty"])

    def test_klausa_majemuk_mempertahankan_id_dan_relasi_teramati(self):
        frame = self.frame("Aku makan, tetapi dia tidur.")
        self.assertEqual(
            [item["clause_id"] for item in frame["clauses"]],
            ["c1", "c2"],
        )
        self.assertEqual(frame["clause_relations"][0]["from_clause_id"], "c1")
        self.assertEqual(frame["clause_relations"][0]["to_clause_id"], "c2")
        self.assertEqual(frame["clause_relations"][0]["relation"], "pertentangan")
        self.assertEqual(frame["clause_relations"][0]["conjunction"], "tetapi")

    def test_klausa_majemuk_mempertahankan_metadata_lokal_pasif_dan_aktif(self):
        parser_result = parse_teks(
            "Surat ditulis oleh aku dan dia membaca buku.",
            self.kamus,
        )
        self.assertEqual(parser_result["status"], "cocok")
        self.assertEqual(
            [item["suara"] for item in parser_result["klausa"]],
            ["pasif", "aktif"],
        )
        frame = interpretasi_frame_v2(parser_result)
        self.assertEqual(
            [item["clause_id"] for item in frame["clauses"]],
            ["c1", "c2"],
        )
        self.assertEqual(
            [item["voice"] for item in frame["clauses"]],
            ["passive", "active"],
        )
        self.assertEqual(
            [item["source"]["parser_clause_index"] for item in frame["clauses"]],
            [0, 1],
        )
        self.assertEqual(
            [item["clause_kind"] for item in frame["clauses"]],
            ["declarative", "declarative"],
        )

    def test_relasi_bertingkat_mempertahankan_arah_klausa(self):
        frame = self.frame("Jika kamu datang, aku pergi.")
        self.assertEqual(
            frame["clause_relations"],
            [{
                "from_clause_id": "c1",
                "to_clause_id": "c2",
                "relation": "syarat",
                "conjunction": "jika",
                "status": "observed",
                "evidence": "parser_clause_relation",
                "source_clause_index": 0,
            }],
        )
        self.assertEqual(frame["utterance"]["kind"], "declarative")

    def test_relasi_tanpa_label_dan_metadata_klausa_tetap_unknown(self):
        frame = interpretasi_frame_v2({
            "status": "cocok",
            "pola": "MAJEMUK",
            "jenis_kalimat": "majemuk_setara",
            "unsur": [],
            "klausa": [
                {"pola": "S-P", "unsur": []},
                {"pola": "S-P", "unsur": []},
            ],
        })
        self.assertEqual(
            [(item["from_clause_id"], item["to_clause_id"], item["relation"], item["status"])
             for item in frame["clause_relations"]],
            [("c1", "c2", None, "unknown")],
        )
        self.assertEqual(
            [item["clause_kind"] for item in frame["clauses"]],
            ["unknown", "unknown"],
        )
        self.assertEqual(
            [item["voice"] for item in frame["clauses"]],
            ["unknown", "unknown"],
        )
        self.assertTrue(any(
            item.get("reason") == "parser_did_not_expose_relation_label"
            for item in frame["uncertainty"]
        ))

    def test_parse_tidak_cocok_menjadi_frame_unavailable(self):
        frame = interpretasi_frame_v2({
            "status": "tidak_cocok",
            "pola": None,
            "jenis_kalimat": "deklaratif",
            "unsur": [],
            "alasan": "Tidak ada struktur.",
        })
        self.assertEqual(frame["parse_status"], "unavailable")
        self.assertEqual(frame["semantic_status"], "unavailable")
        self.assertEqual(frame["clauses"], [])

    def test_negasi_menyimpan_operator_dan_scope_tetap_unknown(self):
        frame = self.frame("Aku tidak makan.")
        predicate = frame["clauses"][0]["predicate"]
        self.assertEqual(predicate["polarity"], "negative")
        self.assertEqual(
            [item["operator"] for item in predicate["negation"]],
            ["tidak"],
        )
        self.assertIsNone(predicate["negation"][0]["scope"])
        self.assertEqual(predicate["negation"][0]["scope_status"], "unknown")
        self.assertTrue(any(
            item.get("reason") == "negation_scope_not_exposed_by_parser"
            for item in frame["uncertainty"]
        ))

    def test_larangan_dipisahkan_dari_negasi_biasa(self):
        frame = self.frame("Jangan makan!")
        predicate = frame["clauses"][0]["predicate"]
        self.assertEqual(frame["utterance"]["command_type"], "larangan")
        self.assertEqual(predicate["polarity"], "prohibitive")
        self.assertEqual(predicate["negation"][0]["operator"], "jangan")

    def test_modalitas_mencatat_operator_tanpa_mengarang_scope(self):
        frame = self.frame("Aku tidak bisa membaca.")
        predicate = frame["clauses"][0]["predicate"]
        self.assertEqual(predicate["polarity"], "negative")
        self.assertEqual(
            [(item["operator"], item["kind"]) for item in predicate["modality"]],
            [("bisa", "ability")],
        )
        self.assertIsNone(predicate["modality"][0]["scope"])
        self.assertEqual(predicate["modality"][0]["scope_status"], "unknown")
        self.assertEqual(
            frame["clauses"][0]["features"]["modality"],
            predicate["modality"],
        )

    def test_modalitas_tidak_dibuat_jika_operator_tidak_teramati(self):
        frame = self.frame("Aku tidur.")
        self.assertEqual(frame["clauses"][0]["predicate"]["modality"], [])
        self.assertEqual(frame["clauses"][0]["features"]["modality"], [])

    def test_pertanyaan_waktu_tidak_dianggap_sebagai_tense_atau_aspek(self):
        frame = self.frame("Kapan kamu tidur?")
        clause = frame["clauses"][0]
        self.assertEqual(frame["utterance"]["question_target"], "time")
        self.assertEqual(clause["predicate"]["temporal"], [])
        self.assertEqual(clause["predicate"]["aspect"], [])
        self.assertEqual(clause["features"]["temporal"], [])
        self.assertEqual(clause["features"]["aspect"], [])

    def test_kuantifikasi_berapa_melekat_pada_mention_objek(self):
        frame = self.frame("Aku makan berapa buku?")
        clause = frame["clauses"][0]
        self.assertEqual(frame["utterance"]["question_target"], "quantity")
        quantifier = clause["arguments"][1]["quantification"]
        self.assertEqual(quantifier, {
            "operator": "berapa",
            "kind": "interrogative_quantity",
            "value": None,
            "scope": "mention",
            "scope_status": "observed",
        })

    def test_kuantifikasi_tidak_dibuat_pada_objek_tanpa_penanda(self):
        frame = self.frame("Aku makan buku.")
        self.assertIsNone(frame["clauses"][0]["arguments"][1]["quantification"])

    def test_adapter_v2_tidak_mengubah_kontrak_semantik_legacy(self):
        parser = parse_teks("Aku baca buku.", self.kamus)
        legacy = interpretasi_semantik(parser)
        frame = interpretasi_frame_v2(parser)
        self.assertIn("pelaku", legacy["makna"])
        self.assertEqual(frame["schema_version"], 2)
        self.assertNotIn("pelaku", frame["clauses"][0])

    def test_frame_mengambil_makna_utama_langsung_tanpa_kandidat(self):
        parser_result = parse_teks("Aku makan buku.", self.kamus)
        dataset = {
            "schema_version": 2,
            "lexemes": [{
                "lexeme_id": "makan#verba#1",
                "lemma": "makan",
                "pos": "verba",
                "sense": {
                    "sense_id": "makan#verba#1:s1",
                    "gloss": "Memasukkan makanan ke dalam tubuh.",
                    "semantic_class": [],
                    "argument_frames": [],
                    "usage_constraints": [],
                    "lexical_relations": [],
                    "examples": [],
                },
            }],
        }
        frame = interpretasi_frame_v2(parser_result, dataset_semantik=dataset)
        predicate = frame["clauses"][0]["predicate"]
        self.assertEqual(predicate["sense_id"], "makan#verba#1:s1")
        self.assertEqual(predicate["sense_status"], "selected")
        self.assertEqual(predicate["sense_gloss"], "Memasukkan makanan ke dalam tubuh.")
        self.assertNotIn("sense_candidates", predicate)

    def test_frame_tanpa_data_makna_tetap_undetermined_bukan_ambiguous(self):
        frame = self.frame("Aku makan buku.")
        predicate = frame["clauses"][0]["predicate"]
        self.assertIsNone(predicate["sense_id"])
        self.assertEqual(predicate["sense_status"], "undetermined")
        self.assertNotIn("sense_candidates", predicate)


if __name__ == "__main__":
    unittest.main()
