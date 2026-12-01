import json
import unittest
from pathlib import Path

from scripts.validate_lexical_semantics import validasi_dataset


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

    def test_dataset_repository_schema_v2_kosong_valid(self):
        data = json.loads((ROOT / "data" / "semantik_leksikal_v2.json").read_text(encoding="utf-8"))
        kamus = json.loads((ROOT / "data" / "kamus.json").read_text(encoding="utf-8"))
        self.assertEqual(data, {"schema_version": 2, "lexemes": []})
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


if __str__ in globals() else False:
    pass


if __name__ == "__main__":
    unittest.main()
