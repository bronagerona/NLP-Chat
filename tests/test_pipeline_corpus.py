import json
import unittest
from pathlib import Path

from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
KAMUS_PATH = ROOT / "data" / "kamus.json"
KORPUS_PATH = ROOT / "tests" / "data" / "kalimat_uji_pipeline.json"


class PipelineCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with KAMUS_PATH.open("r", encoding="utf-8") as file:
            cls.kamus = json.load(file)
        with KORPUS_PATH.open("r", encoding="utf-8") as file:
            cls.korpus = json.load(file)

    def test_korpus_memiliki_id_unik(self):
        ids = [kasus["id"] for kasus in self.korpus]
        self.assertEqual(len(ids), len(set(ids)))

    def test_seluruh_kalimat_uji_melalui_pipeline(self):
        for kasus in self.korpus:
            with self.subTest(kasus=kasus["id"], teks=kasus["teks"]):
                hasil = parse_teks(kasus["teks"], self.kamus)
                self.assertEqual(hasil["status"], kasus["status"])
                self.assertEqual(hasil["pola"], kasus["pola"])
                self.assertEqual(hasil["jenis_kalimat"], kasus["jenis"])

    def test_korpus_tidak_menjadi_sumber_entri_kamus(self):
        # Kata dalam korpus hanya bahan uji; kamus tetap sumber lema/POS.
        self.assertEqual(len(self.kamus), 500)
        self.assertNotIn("membaca", self.kamus)
        self.assertNotIn("nggak", self.kamus)
        self.assertNotIn("mayur", self.kamus)


if __name__ == "__main__":
    unittest.main()
