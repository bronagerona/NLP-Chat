import unittest

from main import muat_kamus, muat_record_kamus


class MainDictionaryLoaderTests(unittest.TestCase):
    def test_loader_menghasilkan_550_record_dengan_tiga_field(self):
        records = muat_record_kamus()
        self.assertEqual(len(records), 550)
        for lemma, record in records.items():
            with self.subTest(lemma=lemma):
                self.assertEqual(set(record), {"lemma", "pos", "makna"})
                self.assertEqual(record["lemma"], lemma)
                self.assertIsNone(record["makna"])

    def test_pipeline_menerima_proyeksi_lemma_pos_saja(self):
        kamus = muat_kamus()
        self.assertEqual(len(kamus), 550)
        self.assertTrue(all(isinstance(pos, str) for pos in kamus.values()))
        self.assertNotIn("makna", kamus)
        self.assertEqual(len(set(kamus.values())), 12)

    def test_proyeksi_mempertahankan_pos_kanonis(self):
        kamus = muat_kamus()
        self.assertEqual(kamus["makan"], "verba")
        self.assertEqual(kamus["saya"], "pronomina")


if __name__ == "__main__":
    unittest.main()
