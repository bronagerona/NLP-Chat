import json
import unittest
from pathlib import Path

from scripts.validate_lexical_semantics import validasi_dataset
from src.lexical_semantics_v2 import ambil_makna_utama


ROOT = Path(__file__).resolve().parents[1]


def sense(gloss="Memasukkan makanan ke dalam tubuh untuk memperoleh energi."):
    return {
        "sense_id": "makan#verba#1:s1",
        "gloss": gloss,
        "semantic_class": [],
        "argument_frames": [],
        "usage_constraints": [],
        "lexical_relations": [],
        "examples": []
    }


class LexicalSemanticsV2Tests(unittest.TestCase):
    def setUp(self):
        self.kamus = {"makan": "verba", "buku": "nomina"}
        self.valid = {
            "schema_version": 2,
            "lexemes": [{
                "lexeme_id": "makan#verba#1",
                "lemma": "makan",
                "pos": "verba",
                "sense": sense()
            }]
        }

    def test_dataset_repository_schema_v2_batch_pertama_valid(self):
        data = json.loads((ROOT / "data" / "semantik_leksikal_v2.json").read_text(encoding="utf-8"))
        kamus = json.loads((ROOT / "data" / "kamus.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 2)
        self.assertEqual(len(data["lexemes"]), 30)
        self.assertEqual(validasi_dataset(data, kamus), [])

    def test_dataset_satu_sense_utama_valid(self):
        self.assertEqual(validasi_dataset(self.valid, self.kamus), [])

    def test_menolak_array_multi_sense(self):
        item = dict(self.valid["lexemes"][0])
        item["senses"] = [sense(), sense("Makna kedua.")]
        del item["sense"]
        data = {"schema_version": 2, "lexemes": [item]}
        self.assertTrue(any("senses dilarang" in error for error in validasi_dataset(data, self.kamus)))

    def test_menolak_lemma_duplikat(self):
        data = {"schema_version": 2, "lexemes": [self.valid["lexemes"][0], self.valid["lexemes"][0]]}
        self.assertTrue(any("Lemma duplikat" in error for error in validasi_dataset(data, self.kamus)))

    def test_menolak_pos_kedua_atau_pos_tidak_kanonis(self):
        item = dict(self.valid["lexemes"][0])
        item["pos"] = "nomina"
        data = {"schema_version": 2, "lexemes": [item]}
        self.assertTrue(any("tidak cocok dengan POS" in error for error in validasi_dataset(data, self.kamus)))

    def test_menolak_lemma_di_luar_kamus(self):
        item = dict(self.valid["lexemes"][0])
        item["lemma"] = "tidakada"
        item["lexeme_id"] = "tidakada#verba#1"
        item["sense"] = dict(sense())
        item["sense"]["sense_id"] = "tidakada#verba#1:s1"
        data = {"schema_version": 2, "lexemes": [item]}
        self.assertTrue(any("tidak ada di kamus" in error for error in validasi_dataset(data, self.kamus)))

    def test_gloss_wajib_nonempty(self):
        item = dict(self.valid["lexemes"][0])
        item["sense"] = sense(" ")
        data = {"schema_version": 2, "lexemes": [item]}
        self.assertTrue(any("gloss wajib" in error for error in validasi_dataset(data, self.kamus)))

    def test_require_complete_menolak_cakupan_parsial(self):
        self.assertTrue(any("Cakupan harus 100%" in error for error in
                            validasi_dataset({"schema_version": 2, "lexemes": []},
                                             self.kamus, require_complete=True)))

    def test_kamus_proyek_tetap_550_lemma_dan_12_pos(self):
        kamus = json.loads((ROOT / "data" / "kamus.json").read_text(encoding="utf-8"))
        self.assertEqual(len(kamus), 550)
        self.assertEqual(len(set(kamus.values())), 12)
    def test_lookup_mengembalikan_satu_makna_utama(self):
        result = ambil_makna_utama(self.valid, "makan", "verba")
        self.assertEqual(result["sense_id"], "makan#verba#1:s1")
        self.assertIn("makanan", result["gloss"])

    def test_lookup_tidak_membuat_ambiguitas_antar_sense(self):
        self.assertIsNone(ambil_makna_utama(self.valid, "buku", "nomina"))

    def test_lookup_menolak_duplikasi_lemma(self):
        data = {"schema_version": 2, "lexemes": [
            self.valid["lexemes"][0], self.valid["lexemes"][0]
        ]}
        with self.assertRaises(ValueError):
            ambil_makna_utama(data, "makan", "verba")

    def test_schema_mengunci_satu_objek_sense_tanpa_array_atau_verifikasi(self):
        schema = json.loads((ROOT / "schemas" / "semantik_leksikal_v2.schema.json").read_text(encoding="utf-8"))
        lexeme = schema["$defs"]["lexeme"]
        self.assertIn("sense", lexeme["required"])
        self.assertNotIn("senses", lexeme["properties"])
        self.assertNotIn("sources", schema["properties"])
        self.assertEqual(schema["properties"]["schema_version"]["const"], 2)

    def test_lookup_pos_tidak_kanonis_tidak_memilih_makna(self):
        self.assertIsNone(ambil_makna_utama(self.valid, "makan", "nomina"))

    def test_batch_pertama_memuat_30_lemma_kanonis_dengan_satu_makna(self):
        data = json.loads((ROOT / "data" / "semantik_leksikal_v2.json").read_text(encoding="utf-8"))
        kamus = json.loads((ROOT / "data" / "kamus.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["lexemes"]), 30)
        self.assertEqual([item["lemma"] for item in data["lexemes"]], list(kamus)[:30])
        self.assertEqual(validasi_dataset(data, kamus), [])
        self.assertTrue(all(isinstance(item.get("sense"), dict) for item in data["lexemes"]))
        self.assertTrue(all("senses" not in item for item in data["lexemes"]))


if __name__ == "__main__":
    unittest.main()
