"""Validasi integritas anotasi gold v2 dan kesesuaian sintaksis dengan Parser."""

import json
import unittest
from pathlib import Path

from main import muat_kamus
from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
KAMUS = muat_kamus()
with (ROOT / "tests" / "data" / "anotasi_gold_v2.json").open("r", encoding="utf-8") as file:
    GOLD = json.load(file)
with (ROOT / "tests" / "data" / "percakapan_bebas.json").open("r", encoding="utf-8") as file:
    KORPUS = json.load(file)


class GoldAnnotationIntegrityTests(unittest.TestCase):
    def test_dataset_memiliki_versi_status_dan_id_unik(self):
        self.assertEqual(GOLD["schema_version"], 2)
        self.assertEqual(GOLD["status"], "ditinjau_2_3_belum_gold_final")
        self.assertEqual(len(GOLD["records"]), 22)
        ids = [record["id"] for record in GOLD["records"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_setiap_record_cocok_dengan_sesi_giliran_dan_riwayat_sumber(self):
        pairs = set()
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                sesi = next(item for item in KORPUS["sesi"] if item["id"] == record["session_id"])
                nomor = record["turn_id"]
                self.assertGreaterEqual(nomor, 1)
                self.assertLessEqual(nomor, len(sesi["giliran"]))
                self.assertEqual(record["text"], sesi["giliran"][nomor - 1]["teks"])
                self.assertEqual(record["history"], [item["teks"] for item in sesi["giliran"][:nomor - 1]])
                pair = (record["session_id"], nomor)
                self.assertNotIn(pair, pairs)
                pairs.add(pair)
        expected_pairs = {
            (sesi["id"], nomor)
            for sesi in KORPUS["sesi"]
            for nomor, _ in enumerate(sesi["giliran"], start=1)
        }
        self.assertEqual(pairs, expected_pairs)

    def test_status_dan_fungsi_sintaksis_gold_cocok_dengan_parser(self):
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                if not record["parser_observation"].get("verified_by_parser_test"):
                    self.assertIsNone(record["parser_observation"]["functions"])
                    continue
                hasil = parse_teks(record["text"], KAMUS)
                expected = record["expected"]
                self.assertEqual(hasil["status"], expected["parser_status"])
                klausa_list = expected["syntax"].get("clauses", [])
                fungsi_gold = set()
                for klausa in klausa_list:
                    fungsi_gold.update(
                        item["syntactic_function"]
                        for item in klausa.get("constituents", [])
                    )
                    if klausa.get("predicate") is not None:
                        fungsi_gold.add(
                            klausa["predicate"]["syntactic_function"]
                        )
                fungsi_aktual = {
                    item["fungsi"] for item in hasil.get("unsur", [])
                }
                self.assertEqual(fungsi_aktual, fungsi_gold)

    def test_peran_semantik_yang_belum_didukung_tidak_dijadikan_gold(self):
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                for clause in record["target_frame_v2"]["clauses"]:
                    for mention in clause["arguments"] + clause["adjuncts"]:
                        self.assertIsNone(mention["semantic_role"])
                        self.assertEqual(mention["semantic_role_status"], "undetermined")
                if "expected" in record:
                    unsur = [
                        item
                        for klausa in record["expected"]["syntax"].get("clauses", [])
                        for item in klausa.get("constituents", [])
                    ]
                    argumen = [
                        item
                        for klausa in record["expected"]["semantic"].get("clauses", [])
                        for item in klausa.get("arguments", [])
                    ]
                    for item in unsur + argumen:
                        self.assertIsNone(item["semantic_role_candidate"])
                        self.assertEqual(item["role_status"], "belum_ditentukan")

    def test_negasi_dipisahkan_dari_predikat_leksikal(self):
        record = next(
            item for item in GOLD["records"] if item["id"] == "gold_003"
        )
        klausa = record["expected"]["syntax"]["clauses"][0]
        self.assertEqual(klausa["predicate"]["surface"], "minum")
        self.assertEqual(klausa["predicate"]["syntactic_function"], "P")
        self.assertEqual(klausa["negation_markers"], ["tidak"])
        makna = record["expected"]["semantic"]["clauses"][0]
        self.assertEqual(makna["polarity"], "negatif")
        self.assertEqual(makna["negation_marker"], "tidak")

    def test_unknown_dan_rujukan_ambigu_tetap_tidak_dipaksakan(self):
        unknown = next(
            item for item in GOLD["records"] if item["id"] == "gold_004"
        )
        self.assertEqual(unknown["expected"]["syntax"]["clauses"], [])
        unresolved = unknown["expected"]["syntax"]["unresolved_tokens"][0]
        self.assertEqual(unresolved["surface"], "mayur")
        self.assertEqual(unresolved["status"], "unknown_leksikal")
        self.assertEqual(
            unresolved["expected_function"], "kandidat_O_tidak_ditetapkan"
        )

        ambiguous = next(
            item for item in GOLD["records"] if item["id"] == "gold_006"
        )
        context = ambiguous["expected"]["context"]
        self.assertEqual(context["reference_expectation"], "ambigu")
        self.assertIsNone(context["resolved_reference_candidate"])
        self.assertEqual(context["resolution_policy"], "jangan_memilih_referen")


    def test_seluruh_target_frame_v2_mengikuti_kontrak_dan_status_parser(self):
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                frame = record["target_frame_v2"]
                self.assertEqual(frame["schema_version"], 2)
                self.assertNotIn("context_target_v2", frame)
                self.assertIn("context_target_v2", record)
                status_map = {
                    "cocok": "complete",
                    "sebagian": "partial",
                    "tidak_cocok": "unavailable",
                }
                self.assertEqual(frame["parse_status"], status_map[record["parser_observation"]["status"]])
                self.assertEqual(frame["provenance"]["parser_functions"], record["parser_observation"]["functions"])
                if frame["parse_status"] == "unavailable" or record["id"] == "gold_004":
                    self.assertEqual(frame["clauses"], [])
                for clause in frame["clauses"]:
                    self.assertIn("predicate", clause)
                    self.assertIsInstance(clause["arguments"], list)
                    for mention in clause["arguments"]:
                        self.assertIsNone(mention["semantic_role"])
                        self.assertEqual(mention["semantic_role_status"], "undetermined")
                    self.assertEqual(clause["predicate"]["sense_status"], "undetermined")

    def test_target_frame_v2_membedakan_unknown_negasi_dan_rujukan(self):
        by_id = {record["id"]: record["target_frame_v2"] for record in GOLD["records"]}
        unknown = by_id["gold_004"]
        self.assertEqual(unknown["semantic_status"], "unavailable")
        self.assertEqual(unknown["unknown_tokens"][0]["surface"], "mayur")

        negated = by_id["gold_003"]["clauses"][0]["predicate"]
        self.assertEqual(negated["surface"], "tidak minum")
        self.assertEqual(negated["lemma"], "minum")
        self.assertEqual(negated["polarity"], "negative")
        self.assertEqual(negated["negation"][0]["operator"], "tidak")

        resolved = by_id["gold_005"]["clauses"][0]["arguments"][0]["reference"]
        ambiguous = by_id["gold_006"]["clauses"][0]["arguments"][0]["reference"]
        self.assertEqual(resolved, {"status": "resolved", "entity_id": "e1"})
        self.assertEqual(ambiguous, {"status": "ambiguous", "entity_id": None})
        self.assertEqual(len(by_id["gold_006"]["uncertainty"][-3]["candidates"]), 2)


    def test_perluasan_gold_mencakup_seluruh_22_giliran_korpus(self):
        self.assertEqual(len(KORPUS["sesi"]), 9)
        self.assertEqual(sum(len(s["giliran"]) for s in KORPUS["sesi"]), 22)
        self.assertEqual(len(GOLD["records"]), 22)
        self.assertEqual(GOLD["coverage_summary"]["not_yet_annotated_pairs"], [])

    def test_record_perluasan_tidak_mengklaim_struktur_parser_yang_belum_diverifikasi(self):
        for record in GOLD["records"]:
            observation = record["parser_observation"]
            if not observation.get("verified_by_parser_test"):
                self.assertIsNone(observation["functions"])
                self.assertIsNone(record["target_frame_v2"]["provenance"]["parser_functions"])
                self.assertIn("belum diverifikasi", observation["verification"])
            self.assertIsInstance(record["response_criteria"], list)
            self.assertTrue(record["response_criteria"])
            self.assertFalse(any("jawaban baku" in item or "template" in item for item in record["response_criteria"]))


    def test_struktur_frame_dan_relasi_klausa_valid(self):
        for record in GOLD["records"]:
            frame = record["target_frame_v2"]
            with self.subTest(record=record["id"]):
                for key in ("schema_version", "parse_status", "semantic_status", "utterance",
                            "clauses", "clause_relations", "unknown_tokens", "uncertainty", "provenance"):
                    self.assertIn(key, frame)
                clause_ids = [clause["clause_id"] for clause in frame["clauses"]]
                self.assertEqual(len(clause_ids), len(set(clause_ids)))
                for relation in frame["clause_relations"]:
                    self.assertIn(relation["from_clause_id"], clause_ids)
                    self.assertIn(relation["to_clause_id"], clause_ids)
                for token in frame["unknown_tokens"]:
                    self.assertIsInstance(token["surface"], str)
                    self.assertTrue(token["surface"])


    def test_ekspektasi_rujukan_konsisten_dengan_anafora_dan_entitas(self):
        for record in GOLD["records"]:
            frame = record["target_frame_v2"]
            context = record["context_target_v2"]
            refs = [
                mention["reference"]
                for clause in frame["clauses"]
                for mention in clause["arguments"] + clause["adjuncts"]
            ]
            anaphoric = [
                ref for ref in refs
                if ref["status"] in ("resolved", "ambiguous", "unresolved")
            ]
            with self.subTest(record=record["id"]):
                if not anaphoric:
                    self.assertEqual(context["reference_expectation"], "not_required")
                else:
                    statuses = {ref["status"] for ref in anaphoric}
                    self.assertEqual(len(statuses), 1)
                    self.assertEqual(context["reference_expectation"], next(iter(statuses)))

                entity_ids = {
                    entity["entity_id"] for entity in context.get("entities", [])
                }
                for ref in refs:
                    if ref["status"] == "explicit":
                        self.assertIsNone(ref["entity_id"])
                    elif ref["status"] == "resolved":
                        self.assertIsNotNone(ref["entity_id"])
                        self.assertIn(ref["entity_id"], entity_ids)
                    else:
                        self.assertIsNone(ref["entity_id"])

                if context["reference_expectation"] == "ambiguous":
                    self.assertGreaterEqual(len(entity_ids), 2)
                    candidate_sets = [
                        item["candidates"]
                        for item in frame["uncertainty"]
                        if item["scope"].endswith(".reference")
                    ]
                    self.assertTrue(candidate_sets)
                    candidate_ids = {
                        candidate["entity_id"]
                        for candidates in candidate_sets
                        for candidate in candidates
                    }
                    self.assertTrue(candidate_ids.issubset(entity_ids))

    def test_policy_anotasi_gold_konsisten_di_seluruh_record(self):
        self.assertEqual(GOLD["annotation_policy"]["guideline_version"], "2.3")
        self.assertIn("not_required", GOLD["annotation_policy"]["reference_expectation"])
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                self.assertTrue(record["response_criteria"])
                self.assertEqual(record["target_frame_v2"]["schema_version"], 2)
                for clause in record["target_frame_v2"]["clauses"]:
                    self.assertEqual(clause["predicate"]["sense_status"], "undetermined")
                    for mention in clause["arguments"] + clause["adjuncts"]:
                        self.assertIsNone(mention["semantic_role"])
                        self.assertEqual(mention["semantic_role_status"], "undetermined")


    def test_kriteria_respons_dipetakan_lengkap_ke_empat_dimensi(self):
        dimensi = {"isi", "relevansi", "kesinambungan", "ketidakpastian"}
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                pemetaan = record["response_criteria_by_dimension"]
                self.assertTrue(set(pemetaan).issubset(dimensi))
                dipetakan = [
                    kriteria
                    for daftar in pemetaan.values()
                    for kriteria in daftar
                ]
                self.assertEqual(len(dipetakan), len(set(dipetakan)))
                self.assertEqual(set(dipetakan), set(record["response_criteria"]))


if __name__ == "__main__":
    unittest.main()
