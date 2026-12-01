import json
import tempfile
import unittest
from pathlib import Path

from src.knowledge_base import muat_knowledge_base, validasi_knowledge_base
from src.knowledge_retrieval import cari_pengetahuan


class TestKnowledgeBase(unittest.TestCase):
    def test_memuat_basis_pengetahuan_proyek(self):
        knowledge_base = muat_knowledge_base()
        self.assertEqual(len(knowledge_base["records"]), 3)
        self.assertTrue(validasi_knowledge_base(knowledge_base))

    def test_record_memiliki_sumber(self):
        for record in muat_knowledge_base()["records"]:
            self.assertIn("path", record["source"])
            self.assertTrue(record["source"]["path"])

    def test_kategori_wajib_diisi(self):
        data = {
            "version": 1,
            "records": [
                {"id": "tanpa-kategori", "title": "A", "keywords": ["a"],
                 "answer": "A",
                 "source": {"type": "repository", "path": "a", "description": "A"}},
            ],
        }
        with self.assertRaises(ValueError):
            validasi_knowledge_base(data)

    def test_id_duplikat_ditolak(self):
        data = {
            "version": 1,
            "records": [
                {"id": "sama", "title": "A", "category": "uji", "keywords": ["a"], "answer": "A",
                 "source": {"type": "repository", "path": "a", "description": "A"}},
                {"id": "sama", "title": "B", "category": "uji", "keywords": ["b"], "answer": "B",
                 "source": {"type": "repository", "path": "b", "description": "B"}},
            ],
        }
        with self.assertRaises(ValueError):
            validasi_knowledge_base(data)

    def test_struktur_tidak_valid_ditolak(self):
        with self.assertRaises(TypeError):
            validasi_knowledge_base([])


class TestKnowledgeRetrieval(unittest.TestCase):
    def setUp(self):
        self.kb = muat_knowledge_base()

    def test_menemukan_definisi_nlp_chat(self):
        hasil = cari_pengetahuan("Apa itu NLP-Chat?", self.kb)
        self.assertEqual(hasil["status"], "ditemukan")
        self.assertEqual(hasil["hasil"]["id"], "nlpchat-001")

    def test_menemukan_jumlah_lema(self):
        hasil = cari_pengetahuan("Berapa jumlah lema dalam kamus?", self.kb)
        self.assertEqual(hasil["status"], "ditemukan")
        self.assertEqual(hasil["hasil"]["id"], "nlpchat-002")

    def test_menemukan_cara_menjalankan_chatbot(self):
        hasil = cari_pengetahuan("Bagaimana menjalankan chatbot di terminal?", self.kb)
        self.assertEqual(hasil["status"], "ditemukan")
        self.assertEqual(hasil["hasil"]["id"], "nlpchat-003")

    def test_tidak_mengarang_jika_tidak_ada_hasil(self):
        hasil = cari_pengetahuan("Apa ibu kota Indonesia?", self.kb)
        self.assertEqual(hasil["status"], "tidak_ditemukan")
        self.assertIsNone(hasil["hasil"])

    def test_satu_kata_umum_tidak_memicu_jawaban_proyek(self):
        hasil = cari_pengetahuan("Siapa presiden Indonesia?", self.kb)
        self.assertEqual(hasil["status"], "tidak_ditemukan")
        self.assertIsNone(hasil["hasil"])

    def test_hasil_imbang_dinyatakan_ambigu(self):
        kb = {
            "records": [
                {"id": "a", "keywords": ["nlp"], "answer": "A", "source": {}},
                {"id": "b", "keywords": ["nlp"], "answer": "B", "source": {}},
            ]
        }
        hasil = cari_pengetahuan("NLP?", kb)
        self.assertEqual(hasil["status"], "ambigu")
        self.assertEqual(hasil["kandidat"], ["a", "b"])

    def test_skor_di_bawah_ambang_tidak_ditemukan(self):
        hasil = cari_pengetahuan("NLP proyek", self.kb, ambang=0.9)
        self.assertEqual(hasil["status"], "tidak_ditemukan")

    def test_input_tidak_valid_ditolak(self):
        with self.assertRaises(TypeError):
            cari_pengetahuan(None, self.kb)

    def test_ambang_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            cari_pengetahuan("NLP Chat", self.kb, ambang=0)


if __name__ == "__main__":
    unittest.main()
