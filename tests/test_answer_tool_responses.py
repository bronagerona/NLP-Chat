import unittest

from src.answer_tool import bentuk_respons, realisasikan_proposisi


class TestResponseGenerator(unittest.TestCase):
    def hasil(self, intent="unknown"):
        bukti = ["halo"] if intent == "sapaan" else []
        return {"status": "unknown", "intent": intent, "bukti": bukti, "alasan": "test"}

    def test_realisasi_jawaban_lokasi_diambil_dari_nilai_proposisi(self):
        hasil = realisasikan_proposisi({
            "status": "jawaban_lengkap",
            "proposition": {
                "jenis": "jawaban", "relasi": "lokasi",
                "predikat": {"lemma": ["tidur"]},
                "nilai": {"jenis": "tempat", "lemma": ["di", "rumah"], "kata": ["di", "rumah"]},
            },
            "evidence": [{"fact_id": "turn-1", "provenance": {"source": "klaim_pengguna"}}],
            "reason": None,
        })
        self.assertEqual(hasil["respons"], "Di rumah.")
        self.assertEqual(hasil["fungsi_ujaran"], "jawaban")
        self.assertEqual(hasil["evidence"][0]["fact_id"], "turn-1")

    def test_realisasi_jawaban_objek_tidak_menambah_predikat(self):
        hasil = realisasikan_proposisi({
            "status": "jawaban_lengkap",
            "proposition": {
                "jenis": "jawaban", "relasi": "objek",
                "predikat": {"lemma": ["makan"]},
                "nilai": {"lemma": ["nasi"], "kata": ["nasi"]},
            },
            "evidence": [],
        })
        self.assertEqual(hasil["respons"], "Nasi.")
        self.assertNotIn("makan", hasil["respons"].lower())

    def test_hasil_nonjawaban_hanya_metadata_tanpa_ujaran(self):
        for status in ("informasi_tidak_tersedia", "perlu_klarifikasi", "belum_dipahami"):
            hasil = realisasikan_proposisi({
                "status": status, "proposition": None,
                "evidence": [], "reason": "fakta_tidak_cukup",
            })
            self.assertEqual(hasil["status"], status)
            self.assertIsNone(hasil["respons"])
            self.assertIsNone(hasil["fungsi_ujaran"])

    def test_realisasi_jawaban_menolak_proposisi_tidak_valid(self):
        with self.assertRaises(ValueError):
            realisasikan_proposisi({
                "status": "jawaban_lengkap",
                "proposition": {"jenis": "pernyataan", "nilai": {"kata": ["rumah"]}},
                "evidence": [],
            })

    def test_realisasi_jawaban_tidak_mengarang_jika_nilai_kosong(self):
        hasil = realisasikan_proposisi({
            "status": "jawaban_lengkap",
            "proposition": {"jenis": "jawaban", "relasi": "lokasi", "nilai": None},
            "evidence": [],
        })
        self.assertEqual(hasil["status"], "gagal_realisasi")
        self.assertIsNone(hasil["respons"])

    def test_sapaan_pembuka(self):
        hasil = bentuk_respons(self.hasil("sapaan"))
        self.assertEqual(hasil["respons"], "Halo.")

    def test_pernyataan_disusun_dari_frame(self):
        makna = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Budi"]},
            "predikat": {"lemma": ["makan"], "polaritas": "positif"},
            "objek": {"kata": ["nasi"]},
            "pelengkap": None,
            "keterangan": [],
        }
        hasil = bentuk_respons(self.hasil(), {"status": "lengkap", "makna": makna})
        self.assertEqual(hasil["respons"], "Saya menangkap informasi berikut: Budi makan nasi.")
        self.assertEqual(hasil["status"], "dihasilkan")

    def test_sapaan_dibentuk_dari_bukti_bukan_template_intent(self):
        halo = bentuk_respons({
            "status": "dikenali", "intent": "sapaan",
            "bukti": ["halo"], "alasan": "test",
        })
        pagi = bentuk_respons({
            "status": "dikenali", "intent": "sapaan",
            "bukti": ["selamat", "pagi"], "alasan": "test",
        })
        self.assertEqual(halo["respons"], "Halo.")
        self.assertEqual(pagi["respons"], "Selamat pagi.")
        self.assertNotEqual(halo["respons"], pagi["respons"])

    def test_label_intent_tidak_mengubah_realisasi_frame(self):
        makna = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Ani"]},
            "predikat": {"lemma": ["tidur"], "polaritas": "positif"},
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        semantik = {"status": "lengkap", "makna": makna}
        a = bentuk_respons(self.hasil("pertanyaan"), semantik)
        b = bentuk_respons(self.hasil("permintaan"), semantik)
        self.assertEqual(a["respons"], b["respons"])

    def test_perintah_direalisasikan_dari_frame_tanpa_pembuka_template(self):
        makna = {
            "jenis": "perintah",
            "jenis_perintah": "perintah_langsung",
            "pelaku": {"jenis": "subjek_tersirat", "kata": []},
            "predikat": {"lemma": ["ambil"], "polaritas": "positif", "negasi": []},
            "objek": {"kata": ["buku"]},
            "pelengkap": None,
            "keterangan": [],
        }
        hasil = bentuk_respons(
            self.hasil("unknown"), {"status": "lengkap", "makna": makna}
        )
        self.assertEqual(hasil["respons"], "ambil buku.")
        self.assertEqual(hasil["fungsi_ujaran"], "perintah_langsung")

    def test_larangan_mempertahankan_negasi_dari_frame(self):
        makna = {
            "jenis": "perintah",
            "jenis_perintah": "larangan",
            "pelaku": {"jenis": "subjek_tersirat", "kata": []},
            "predikat": {
                "lemma": ["makan"], "polaritas": "larangan",
                "negasi": ["jangan"],
            },
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        hasil = bentuk_respons(
            self.hasil("unknown"), {"status": "lengkap", "makna": makna}
        )
        self.assertEqual(hasil["respons"], "jangan makan.")
        self.assertEqual(hasil["fungsi_ujaran"], "larangan")

    def test_fungsi_perintah_tidak_diambil_dari_label_intent(self):
        makna = {
            "jenis": "perintah",
            "jenis_perintah": "permohonan",
            "pelaku": {"jenis": "subjek_tersirat", "kata": []},
            "predikat": {"lemma": ["buka"], "polaritas": "positif", "negasi": []},
            "objek": {"kata": ["pintu"]},
            "pelengkap": None, "keterangan": [],
        }
        semantik = {"status": "lengkap", "makna": makna}
        a = bentuk_respons(self.hasil("unknown"), semantik)
        b = bentuk_respons(self.hasil("pertanyaan"), semantik)
        self.assertEqual(a["respons"], b["respons"])
        self.assertEqual(a["fungsi_ujaran"], "permohonan")
        self.assertEqual(b["fungsi_ujaran"], "permohonan")

    def test_frame_berbeda_menghasilkan_isi_berbeda_pada_intent_sama(self):
        semantik_a = {"status": "lengkap", "makna": {
            "jenis": "pernyataan", "pelaku": {"kata": ["Ani"]},
            "predikat": {"lemma": ["tidur"], "polaritas": "positif"},
            "objek": None, "pelengkap": None, "keterangan": [],
        }}
        semantik_b = {"status": "lengkap", "makna": {
            "jenis": "pernyataan", "pelaku": {"kata": ["Ani"]},
            "predikat": {"lemma": ["makan"], "polaritas": "positif"},
            "objek": {"kata": ["nasi"]}, "pelengkap": None, "keterangan": [],
        }}
        a = bentuk_respons(self.hasil("unknown"), semantik_a)
        b = bentuk_respons(self.hasil("unknown"), semantik_b)
        self.assertIn("Ani tidur", a["respons"])
        self.assertIn("Ani makan nasi", b["respons"])
        self.assertNotEqual(a["respons"], b["respons"])

    def test_pertanyaan_eliptis_dapat_memakai_topik_konteks_yang_disediakan(self):
        makna = {
            "jenis": "pertanyaan", "target_pertanyaan": "alasan",
            "pelaku": None, "predikat": None, "objek": None,
        }
        dialog = {
            "status": "konteks_diperbarui",
            "makna": makna,
            "konteks_terkait": {"topik": ["makan"], "pelaku": None},
        }
        hasil = bentuk_respons(
            self.hasil("pertanyaan"),
            {"status": "sebagian", "makna": makna},
            dialog,
        )
        self.assertIn("target yang ditanyakan alasan terkait makan", hasil["respons"].lower())
        self.assertIn("informasi untuk menjawabnya belum tersedia", hasil["respons"].lower())

    def test_pertanyaan_tidak_mengarang_fakta(self):
        makna = {
            "jenis": "pertanyaan", "target_pertanyaan": "pelaku",
            "pelaku": None,
            "predikat": {"lemma": ["makan"], "polaritas": "positif"},
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        hasil = bentuk_respons(self.hasil("pertanyaan"), {"status": "lengkap", "makna": makna})
        self.assertIn("informasi untuk menjawabnya belum tersedia", hasil["respons"].lower())

    def test_klarifikasi_menyebut_unsur_yang_kurang(self):
        makna = {
            "jenis": "pernyataan", "pelaku": None,
            "predikat": {"lemma": ["makan"]},
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        hasil = bentuk_respons(self.hasil(), {"status": "sebagian", "makna": makna})
        self.assertIn("pelaku", hasil["respons"])
        self.assertIn("tindakan makan", hasil["respons"])
        self.assertIn("Siapa pelakunya?", hasil["respons"])
        self.assertEqual(hasil["status"], "perlu_klarifikasi")

    def test_klarifikasi_predikat_hilang_menyebut_pelaku_yang_sudah_diketahui(self):
        makna = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Aku"]},
            "predikat": None,
            "objek": None,
            "pelengkap": None,
            "keterangan": [],
        }
        hasil = bentuk_respons(self.hasil(), {"status": "sebagian", "makna": makna})
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIn("untuk pelaku Aku", hasil["respons"])
        self.assertIn("Tindakan atau keadaan apa", hasil["respons"])

    def test_pertanyaan_eliptis_tanpa_topik_meminta_topik_spesifik(self):
        makna = {
            "jenis": "pertanyaan",
            "target_pertanyaan": "alasan",
            "pelaku": None,
            "predikat": None,
            "objek": None,
            "pelengkap": None,
            "keterangan": [],
        }
        hasil = bentuk_respons(
            self.hasil("pertanyaan"),
            {"status": "sebagian", "makna": makna},
        )
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIn("pertanyaan tentang alasan", hasil["respons"].lower())
        self.assertIn("topik yang jelas", hasil["respons"])
        self.assertNotIn("terkait makan", hasil["respons"])

    def test_pertanyaan_tidak_mengarang_fakta_dari_topik_konteks(self):
        makna = {
            "jenis": "pertanyaan",
            "target_pertanyaan": "alasan",
            "pelaku": None,
            "predikat": None,
            "objek": None,
        }
        dialog = {
            "status": "konteks_diperbarui",
            "konteks_terkait": {"topik": ["tidur"], "pelaku": None},
        }
        hasil = bentuk_respons(
            self.hasil("pertanyaan"),
            {"status": "sebagian", "makna": makna},
            dialog,
        )
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertIn("alasan terkait tidur", hasil["respons"])
        self.assertIn("belum tersedia", hasil["respons"])
        self.assertIn("tidak dapat dipastikan", hasil["respons"])
        self.assertNotIn("karena", hasil["respons"])

    def test_frame_tidak_tersedia_meminta_perumusan_ulang(self):
        hasil = bentuk_respons(self.hasil(), {"status": "tidak_tersedia", "makna": None})
        self.assertIn("jelaskan", hasil["respons"])

    def test_generator_memakai_referen_yang_sudah_diselesaikan_dialog_manager(self):
        makna_awal = {
            "jenis": "pernyataan",
            "pelaku": {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]},
            "predikat": {"lemma": ["tidur"], "polaritas": "positif"},
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        makna_dialog = {
            **makna_awal,
            "pelaku": {
                **makna_awal["pelaku"],
                "status_rujukan": "terselesaikan_dari_konteks",
                "rujukan": {
                    "lemma": ["budi"], "kata": ["Budi"], "dari_giliran": 1,
                },
            },
        }
        dialog = {
            "status": "konteks_diperbarui",
            "makna": makna_dialog,
            "konteks_terkait": None,
        }
        hasil = bentuk_respons(
            self.hasil(), {"status": "lengkap", "makna": makna_awal}, dialog
        )
        self.assertIn("Budi tidur", hasil["respons"])
        self.assertNotIn("Dia tidur", hasil["respons"])

    def test_konteks_membantu_menentukan_topik_pertanyaan(self):
        makna = {
            "jenis": "pertanyaan", "target_pertanyaan": "pelaku",
            "predikat": {"lemma": ["melakukannya"]},
        }
        dialog = {"status": "konteks_diperbarui", "konteks_terkait": {"topik": ["makan"]}}
        hasil = bentuk_respons(self.hasil("unknown"), {"status": "lengkap", "makna": makna}, dialog)
        self.assertIn("terkait makan", hasil["respons"])

    def test_variasi_memindahkan_keterangan_tanpa_mengubah_makna_frame(self):
        makna = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Aku"]},
            "predikat": {
                "lemma": ["makan"],
                "polaritas": "negatif",
                "negasi": ["tidak"],
            },
            "objek": {"kata": ["nasi"]},
            "pelengkap": None,
            "keterangan": [{"kata": ["Di", "rumah"]}],
        }
        semantik = {"status": "lengkap", "makna": makna}
        akhir = bentuk_respons(self.hasil(), semantik, variasi_realisasi=0)
        depan = bentuk_respons(self.hasil(), semantik, variasi_realisasi=1)

        self.assertEqual(
            akhir["respons"],
            "Saya menangkap informasi negatif: Aku tidak makan nasi di rumah.",
        )
        self.assertEqual(
            depan["respons"],
            "Saya menangkap informasi negatif: Di rumah, Aku tidak makan nasi.",
        )
        for token in ("Aku", "tidak", "makan", "nasi", "rumah"):
            self.assertIn(token.lower(), akhir["respons"].lower())
            self.assertIn(token.lower(), depan["respons"].lower())
        self.assertEqual(akhir["fungsi_ujaran"], depan["fungsi_ujaran"])

    def test_variasi_realisasi_menolak_indeks_di_luar_strategi_yang_didukung(self):
        with self.assertRaises(ValueError):
            bentuk_respons(self.hasil(), variasi_realisasi=2)
        with self.assertRaises(ValueError):
            bentuk_respons(self.hasil(), variasi_realisasi=True)

    def test_input_tidak_valid(self):
        with self.assertRaises(TypeError):
            bentuk_respons("unknown")

    def test_label_intent_tidak_valid(self):
        with self.assertRaises(ValueError):
            bentuk_respons({"intent": None})

    def test_status_semantik_tidak_valid(self):
        with self.assertRaises(ValueError):
            bentuk_respons(self.hasil(), {"status": "aneh"})

    def test_status_dialog_tidak_valid(self):
        with self.assertRaises(ValueError):
            bentuk_respons(self.hasil(), hasil_dialog={"status": "aneh"})


    def test_keterangan_depan_direalisasikan_dengan_kapitalisasi_internal(self):
        makna = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Aku"]},
            "predikat": {"lemma": ["tidur"], "polaritas": "positif"},
            "objek": None,
            "pelengkap": None,
            "keterangan": [{"kata": ["Di", "rumah"]}],
        }
        hasil = bentuk_respons(self.hasil(), {"status": "lengkap", "makna": makna})
        self.assertEqual(
            hasil["respons"],
            "Saya menangkap informasi berikut: Aku tidur di rumah.",
        )


    def test_hubungan_antarklausa_disusun_dari_frame_semantik(self):
        klausa_awal = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Aku"]},
            "predikat": {"lemma": ["makan"], "polaritas": "positif", "negasi": []},
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        klausa_akhir = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["dia"]},
            "predikat": {"lemma": ["tidur"], "polaritas": "positif", "negasi": []},
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        makna = {
            "jenis": "hubungan_antarklausa",
            "hubungan": [
                {"konjungsi": "tetapi", "hubungan": "pertentangan", "makna": klausa_awal},
                {"konjungsi": None, "hubungan": "utama", "makna": klausa_akhir},
            ],
        }
        semantik = {"status": "lengkap", "makna": makna}
        a = bentuk_respons(self.hasil("pertanyaan"), semantik)
        b = bentuk_respons(self.hasil("permintaan"), semantik)
        self.assertEqual(
            a["respons"],
            "Saya menangkap informasi berikut: Aku makan tetapi dia tidur.",
        )
        self.assertEqual(a["respons"], b["respons"])


    def test_realisasi_negasi_mempertahankan_penanda_dalam_kalimat(self):
        makna = {
            "jenis": "pernyataan",
            "pelaku": {"kata": ["Aku"]},
            "predikat": {
                "lemma": ["makan"],
                "polaritas": "negatif",
                "negasi": ["tidak"],
            },
            "objek": None, "pelengkap": None, "keterangan": [],
        }
        hasil = bentuk_respons(self.hasil(), {"status": "lengkap", "makna": makna})
        self.assertIn("informasi negatif", hasil["respons"])
        self.assertIn("Aku tidak makan", hasil["respons"])


if __name__ == "__main__":
    unittest.main()
