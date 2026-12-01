import copy
import json
import unittest
from pathlib import Path

from scripts.validate_lexical_semantics import validasi_dataset
from src.lexical_semantics_v2 import pilih_sense


ROOT = Path(__file__).resolve().parents[1]


class LexicalSemanticsV2Tests(unittest.TestCase):
    def setUp(self):
        self.kamus = {"makan": "verba", "buku": "nomina"}
        self.dataset = {
            "schema_version": 1,
            "sources": [{
                "source_id": "src-test", "source_type": "test_fixture",
                "title": "Fixture pengujian", "publisher": None, "url": None,
                "version_or_edition": "fixture-1", "accessed_on": "2026-12-01",
                "locator": "record-test"
            }],
            "lexemes": [{
                "lexeme_id": "makan#verba#1", "lemma": "makan", "pos": "verba",
                "senses": [
                    self.sense("makan#verba#1:s1", "verified", "Gloss uji satu."),
                    self.sense("makan#verba#1:s2", "verified", "Gloss uji dua."),
                    self.sense("makan#verba#1:s3", "draft", None)
                ]
            }]
        }

    @staticmethod
    def sense(sense_id, status, gloss):
        return {
            "sense_id": sense_id, "gloss": gloss, "semantic_class": [],
            "argument_frames": [], "usage_constraints": [], "lexical_relations": [],
            "examples": [],
            "verification": {
                "status": status,
                "evidence_refs": ["src-test"] if status == "verified" else [],
                "review_note": None
            }
        }

    def test_file_dataset_repository_valid_dan_tidak_mengarang_sense(self):
        data = json.loads((ROOT / "data" / "semantik_leksikal_v2.json").read_text(encoding="utf-8"))
        kamus = json.loads((ROOT / "data" / "kamus.json").read_text(encoding="utf-8"))
        self.assertEqual(data, {"schema_version": 1, "lexemes": [], "sources": []})
        self.assertEqual(validasi_dataset(data, kamus), [])

    def test_dataset_multi_sense_verified_valid(self):
        self.assertEqual(validasi_dataset(self.dataset, self.kamus), [])

    def test_menolak_lema_yang_tidak_ada_di_kamus(self):
        data = copy.deepcopy(self.dataset)
        data["lexemes"][0]["lemma"] = "tidakada"
        data["lexemes"][0]["lexeme_id"] = "tidakada#verba#1"
        for sense in data["lexemes"][0]["senses"]:
            sense["sense_id"] = sense["sense_id"].replace("makan#verba#1", "tidakada#verba#1")
        self.assertTrue(any("tidak ada di kamus" in e for e in validasi_dataset(data, self.kamus)))

    def test_menolak_pos_yang_tidak_cocok_dengan_kamus(self):
        data = copy.deepcopy(self.dataset)
        data["lexemes"][0]["pos"] = "nomina"
        data["lexemes"][0]["lexeme_id"] = "makan#nomina#1"
        for sense in data["lexemes"][0]["senses"]:
            sense["sense_id"] = sense["sense_id"].replace("makan#verba#1", "makan#nomina#1")
        self.assertTrue(any("tidak cocok dengan POS" in e for e in validasi_dataset(data, self.kamus)))

    def test_verified_wajib_memiliki_gloss_dan_evidence_valid(self):
        data = copy.deepcopy(self.dataset)
        data["lexemes"][0]["senses"][0]["gloss"] = None
        data["lexemes"][0]["senses"][0]["verification"]["evidence_refs"] = ["missing"]
        errors = validasi_dataset(data, self.kamus)
        self.assertTrue(any("gloss nonkosong" in e for e in errors))
        self.assertTrue(any("source_id terdaftar" in e for e in errors))

    def test_menolak_id_sense_duplikat(self):
        data = copy.deepcopy(self.dataset)
        data["lexemes"][0]["senses"][1]["sense_id"] = data["lexemes"][0]["senses"][0]["sense_id"]
        self.assertTrue(any("sense_id duplikat" in e for e in validasi_dataset(data, self.kamus)))

    def test_menolak_peran_di_luar_taksonomi(self):
        data = copy.deepcopy(self.dataset)
        data["lexemes"][0]["senses"][0]["argument_frames"] = [{
            "frame_id": "f1",
            "roles": [{"role": "actor", "required": True, "syntactic_realizations": ["S"]}],
            "constraints": []
        }]
        self.assertTrue(any("taksonomi resmi" in e for e in validasi_dataset(data, self.kamus)))

    def test_menolak_source_ref_contoh_tidak_terdaftar(self):
        data = copy.deepcopy(self.dataset)
        data["lexemes"][0]["senses"][0]["examples"] = [{
            "example_id": "ex1", "text": "Kalimat contoh", "example_type": "corpus",
            "source_ref": "missing", "note": None
        }]
        self.assertTrue(any("source_ref harus menunjuk" in e for e in validasi_dataset(data, self.kamus)))

    def test_satu_sense_tidak_dipilih_tanpa_bukti_pembeda(self):
        result = pilih_sense(self.dataset, "makan#verba#1", ["makan#verba#1:s1"],
                             ["src-test"], bukti_membedakan=False)
        self.assertEqual(result["sense_status"], "undetermined")
        self.assertIsNone(result["sense_id"])

    def test_satu_sense_verified_dipilih_dengan_bukti_pembeda(self):
        result = pilih_sense(self.dataset, "makan#verba#1", ["makan#verba#1:s1"],
                             ["src-test"], bukti_membedakan=True)
        self.assertEqual(result["sense_status"], "selected")
        self.assertEqual(result["sense_id"], "makan#verba#1:s1")

    def test_beberapa_sense_verified_tetap_ambigu(self):
        result = pilih_sense(self.dataset, "makan#verba#1",
                             ["makan#verba#1:s1", "makan#verba#1:s2"],
                             ["src-test"], bukti_membedakan=True)
        self.assertEqual(result["sense_status"], "ambiguous")
        self.assertIsNone(result["sense_id"])
        self.assertEqual(result["sense_candidates"],
                         ["makan#verba#1:s1", "makan#verba#1:s2"])

    def test_sense_draft_tidak_dapat_dipilih(self):
        result = pilih_sense(self.dataset, "makan#verba#1", ["makan#verba#1:s3"],
                             ["src-test"], bukti_membedakan=True)
        self.assertEqual(result["sense_status"], "undetermined")
        self.assertIsNone(result["sense_id"])

    def test_tanpa_bukti_tetap_undetermined(self):
        result = pilih_sense(self.dataset, "makan#verba#1", ["makan#verba#1:s1"],
                             [], bukti_membedakan=True)
        self.assertEqual(result["sense_status"], "undetermined")

    def test_kandidat_sense_milik_lexeme_lain_ditolak(self):
        with self.assertRaises(ValueError):
            pilih_sense(self.dataset, "makan#verba#1", ["buku#nomina#1:s1"])

    def test_referensi_bukti_tidak_terdaftar_ditolak(self):
        with self.assertRaises(ValueError):
            pilih_sense(self.dataset, "makan#verba#1", ["makan#verba#1:s1"],
                        ["missing"], bukti_membedakan=True)

    def test_pemilihan_tidak_memutasi_dataset(self):
        before = copy.deepcopy(self.dataset)
        pilih_sense(self.dataset, "makan#verba#1", ["makan#verba#1:s1"],
                    ["src-test"], bukti_membedakan=True)
        self.assertEqual(self.dataset, before)


if __name__ == "__main__":
    unittest.main()
