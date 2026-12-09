import unittest

from src.response_generator import realisasikan_response_plan


class ResponseGeneratorTests(unittest.TestCase):
    def test_merealisasikan_jawaban_faktual_dari_nilai_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "jawaban_berdasarkan_fakta",
            "content": {
                "jenis": "jawaban",
                "relasi": "objek",
                "nilai": {"kata": ["nasi"], "lemma": ["nasi"]},
            },
        }
        self.assertEqual(realisasikan_response_plan(plan), "Nasi.")

    def test_menyusun_klausa_dari_peran_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "frame_semantik",
            "content": {
                "jenis": "pernyataan",
                "pelaku": {"kata": ["aku"], "lemma": ["aku"]},
                "predikat": {"kata": ["makan"], "lemma": ["makan"]},
                "objek": {"kata": ["nasi"], "lemma": ["nasi"]},
                "pelengkap": None,
                "keterangan": [],
            },
        }
        self.assertEqual(realisasikan_response_plan(plan), "Aku makan nasi.")

    def test_merealisasikan_pertanyaan_tujuan_dari_struktur_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "pertanyaan_tujuan",
            "content": {
                "jenis": "pertanyaan_tujuan",
                "pelaku": {"kata": ["kamu"], "lemma": ["kamu"]},
                "predikat": {"kata": ["pergi"], "lemma": ["pergi"]},
                "tujuan": {"kata": ["ke", "gunung"], "lemma": ["ke", "gunung"]},
            },
        }
        self.assertEqual(
            realisasikan_response_plan(plan),
            "Apa tujuan kamu pergi ke gunung?",
        )

    def test_tidak_mengarang_untuk_konten_yang_belum_didukung(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "batas_pengetahuan",
            "content": {"jenis": "pertanyaan"},
        }
        self.assertIsNone(realisasikan_response_plan(plan))

    def test_menyusun_beberapa_proposisi_dari_frame_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "kumpulan_proposisi",
            "content": [
                {
                    "jenis": "pernyataan",
                    "pelaku": {"kata": ["joni"], "lemma": ["joni"]},
                    "predikat": {"kata": ["suka"], "lemma": ["suka"]},
                    "objek": {"kata": ["kopi"], "lemma": ["kopi"]},
                    "keterangan": [],
                },
                {
                    "jenis": "pernyataan",
                    "pelaku": {"kata": ["joni"], "lemma": ["joni"]},
                    "predikat": {"kata": ["minum"], "lemma": ["minum"]},
                    "objek": {"kata": ["air"], "lemma": ["air"]},
                    "keterangan": [],
                },
            ],
        }
        self.assertEqual(
            realisasikan_response_plan(plan),
            "Joni suka kopi. Joni minum air.",
        )

    def test_kumpulan_tidak_direalisasikan_sebagian_jika_satu_frame_tidak_didukung(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "kumpulan_proposisi",
            "content": [
                {
                    "jenis": "pernyataan",
                    "pelaku": {"kata": ["aku"], "lemma": ["aku"]},
                    "predikat": {"kata": ["makan"], "lemma": ["makan"]},
                    "objek": {"kata": ["nasi"], "lemma": ["nasi"]},
                    "keterangan": [],
                },
                {"jenis": "pertanyaan"},
            ],
        }
        self.assertIsNone(realisasikan_response_plan(plan))


    def test_menyusun_hubungan_antarklausa_dari_relasi_semantik(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "frame_semantik",
            "content": {
                "jenis": "hubungan_antarklausa",
                "hubungan": [
                    {
                        "hubungan": "penambahan", "konjungsi": "dan",
                        "makna": {
                            "jenis": "pernyataan",
                            "pelaku": {"kata": ["aku"]},
                            "predikat": {"kata": ["makan"]},
                            "objek": {"kata": ["nasi"]},
                            "keterangan": [],
                        },
                    },
                    {
                        "hubungan": "utama", "konjungsi": None,
                        "subjek_tersirat": True,
                        "makna": {
                            "jenis": "pernyataan",
                            "predikat": {"kata": ["minum"]},
                            "objek": {"kata": ["air"]},
                            "keterangan": [],
                        },
                    },
                ],
            },
        }
        self.assertEqual(realisasikan_response_plan(plan), "Aku makan nasi dan minum air.")

    def test_hubungan_antarklausa_dengan_relasi_tidak_cocok_ditolak(self):
        plan = {
            "status": "siap_direalisasikan",
            "content_type": "frame_semantik",
            "content": {
                "jenis": "hubungan_antarklausa",
                "hubungan": [
                    {"hubungan": "sebab", "konjungsi": "dan", "makna": {
                        "jenis": "pernyataan", "predikat": {"kata": ["makan"]},
                    }},
                    {"hubungan": "utama", "konjungsi": None, "makna": {
                        "jenis": "pernyataan", "predikat": {"kata": ["minum"]},
                    }},
                ],
            },
        }
        self.assertIsNone(realisasikan_response_plan(plan))

    def test_rencana_kosong_tidak_menghasilkan_kalimat(self):
        self.assertIsNone(realisasikan_response_plan({
            "status": "tidak_ada_rencana",
            "content_type": None,
            "content": None,
        }))


if __name__ == "__main__":
    unittest.main()
