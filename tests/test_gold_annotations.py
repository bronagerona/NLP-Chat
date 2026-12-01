"""Validasi integritas anotasi gold v2 dan kesesuaian sintaksis dengan Parser."""

import json
import unittest
from pathlib import Path

from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "data" / "kamus.json").open("r", encoding="utf-8") as file:
    KAMUS = json.load(file)
with (ROOT / "tests" / "data" / "anotasi_gold_v2.json").open("r", encoding="utf-8") as file:
    GOLD = json.load(file)
with (ROOT / "tests" / "data" / "percakapan_bebas.json").open("r", encoding="utf-8") as file:
    KORPUS = json.load(file)


class GoldAnnotationIntegrityTests(unittest.TestCase):
    def test_dataset_memiliki_versi_status_dan_id_unik(self):
        self.assertEqual(GOLD["schema_version"], 2)
        self.assertEqual(GOLD["status"], "draf_perlu_tinjauan")
        self.assertEqual(len(GOLD["records"]), 6)
        ids = [record["id"] for record in GOLD["records"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_setiap_teks_gold_berasal_dari_korpus_percakapan(self):
        teks_korpus = {
            giliran["teks"]
            for sesi in KORPUS["sesi"]
            for giliran in sesi["giliran"]
        }
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                self.assertIn(record["text"], teks_korpus)

    def test_status_dan_fungsi_sintaksis_gold_cocok_dengan_parser(self):
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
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

    def test_peran_semantik_yang_belum_disepakati_tidak_dijadikan_gold(self):
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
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


if __name__ == "__main__":
    unittest.main()
