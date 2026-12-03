import unittest

from main import muat_kamus

from src.morphological_analyzer import (
    analisis_morfologi,
    analisis_token_morfologi,
)
from src.normalizer import normalisasi
from src.tokenizer import tokenisasi



class MorphologicalAnalyzerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kamus = muat_kamus()

    def test_kata_dasar_tetap(self):
        hasil = analisis_token_morfologi("baca", self.kamus)
        self.assertEqual(hasil["lemma"], "baca")
        self.assertEqual(hasil["pos"], "verba")
        self.assertEqual(hasil["jenis"], "kata_dasar")

    def test_seluruh_lemma_kamus_dipertahankan_sebagai_kata_dasar(self):
        for kata, pos in self.kamus.items():
            with self.subTest(kata=kata):
                hasil = analisis_token_morfologi(kata, self.kamus)
                self.assertEqual(hasil["lemma"], kata)
                self.assertEqual(hasil["pos"], pos)
                self.assertEqual(hasil["jenis"], "kata_dasar")
                self.assertEqual(hasil["imbuhan"], [])

    def test_kata_mandiri_yang_mirip_bentuk_berimbuhan_tidak_dipotong(self):
        kasus = {
            "sehingga": "sehingga",
            "sebelum": "sebelum",
            "mengapa": "mengapa",
            "berapa": "berapa",
            "selama": "selama",
            "sepuluh": "sepuluh",
            "sebelas": "sebelas",
            "seratus": "seratus",
            "selalu": "selalu",
            "perlahan": "perlahan",
            "bersih": "bersih",
            "tuai": "tuai",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["jenis"], "kata_dasar")
                self.assertEqual(hasil["imbuhan"], [])

    def test_bentuk_palsu_tidak_dipaksakan_menjadi_lemma(self):
        for bentuk in ("sexyz", "memxyz", "bukuanxyz", "berxyzkan"):
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertIsNone(hasil["lemma"])
                self.assertEqual(hasil["pos"], "unknown")

    def test_bentuk_turunan_tidak_disimpan_di_kamus_dan_dikembalikan_ke_lemma(self):
        self.assertNotIn("membaca", self.kamus)
        hasil = analisis_token_morfologi("membaca", self.kamus)
        self.assertEqual(hasil["lemma"], "baca")
        self.assertEqual(hasil["jenis"], "kata_berimbuhan")

    def test_bentuk_turunan_diambil_dari_kamus_gabungan_dengan_pos_permukaan(self):
        kasus = {
            "memakan": ("makan", "verba"),
            "makanan": ("makan", "nomina"),
            "pemakan": ("makan", "nomina"),
            "pelajaran": ("ajar", "nomina"),
            "pemohon": ("mohon", "nomina"),
            "memulangkan": ("pulang", "verba"),
        }
        for bentuk, (lemma, pos) in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["pos"], pos)
                self.assertEqual(hasil["jenis"], "kata_berimbuhan")

    def test_seluruh_bentuk_turunan_terdaftar_dikenali_tepat(self):
        self.assertTrue(self.kamus.turunan)
        for bentuk, data in self.kamus.turunan.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], data["lemma"])
                self.assertEqual(hasil["pos"], data["pos"])
                self.assertEqual(hasil["status"], "ditemukan")

    def test_beberapa_bentuk_turunan_tidak_menjadi_entri_kamus(self):
        bentuk_turunan = (
            "membaca", "menulis", "bermain", "mengikuti",
            "makanan", "minuman", "pakaian", "menerima",
        )
        for bentuk in bentuk_turunan:
            with self.subTest(bentuk=bentuk):
                self.assertNotIn(bentuk, self.kamus)

    def test_prefiks_mem_dengan_konsonan_dasar_tetap(self):
        hasil = analisis_token_morfologi("membaca", self.kamus)
        self.assertEqual(hasil["lemma"], "baca")
        self.assertIn("prefiks mem-", hasil["imbuhan"][0])
        self.assertNotIn("peluluhan", hasil["imbuhan"][0])

    def test_prefiks_men_dengan_peluluhan(self):
        hasil = analisis_token_morfologi("menulis", self.kamus)
        self.assertEqual(hasil["lemma"], "tulis")

    def test_morfofonemik_peluluhan_nasal_p_t_k_s(self):
        kasus = {
            "memukul": "pukul",
            "menari": "tari",
            "mengirim": "kirim",
            "menyiram": "siram",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertIn("peluluhan", hasil["imbuhan"][0])

    def test_prefiks_meny_pada_dasar_berawalan_ny(self):
        for bentuk in ("menyanyi", "menyanyikan"):
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], "nyanyi")
                self.assertEqual(hasil["pos"], "verba")

    def test_morfofonemik_nasal_tanpa_peluluhan(self):
        kasus = {
            "mengambil": "ambil",
            "mengukur": "ukur",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertNotIn("peluluhan", hasil["imbuhan"][0])

    def test_kandidat_peluluhan_harus_cocok_dengan_kamus(self):
        hasil = analisis_token_morfologi("mengxabc", self.kamus)
        self.assertEqual(hasil["pos"], "unknown")
        self.assertIsNone(hasil["lemma"])

    def test_prefiks_ber(self):
        hasil = analisis_token_morfologi("berlari", self.kamus)
        self.assertEqual(hasil["lemma"], "lari")

    def test_prefiks_di(self):
        hasil = analisis_token_morfologi("dibaca", self.kamus)
        self.assertEqual(hasil["lemma"], "baca")

    def test_proklitik_ku_dan_kau(self):
        kasus = {"kubaca": "baca", "kaubaca": "baca"}
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["jenis"], "kata_berklitik")
                self.assertIn("proklitik", hasil["imbuhan"][0])

    def test_enklitik_ku_mu_dan_nya_pada_nomina(self):
        kasus = {"bukuku": "buku", "rumahmu": "rumah", "bukunya": "buku"}
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["jenis"], "kata_berklitik")
                self.assertIn("enklitik", hasil["imbuhan"][0])

    def test_enklitik_ku_pada_verba_berprefiks_menjemputku(self):
        hasil = analisis_token_morfologi("menjemputku", self.kamus)
        self.assertEqual(hasil["lemma"], "jemput")
        self.assertEqual(hasil["pos"], "verba")
        self.assertEqual(hasil["jenis"], "kata_berklitik")
        self.assertTrue(any("enklitik -ku" in aturan for aturan in hasil["imbuhan"]))

    def test_enklitik_setelah_bentuk_berimbuhan(self):
        kasus = {"membacaku": "baca", "membacanya": "baca"}
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["jenis"], "kata_berklitik")
                self.assertIn("enklitik", hasil["imbuhan"][0])

    def test_kombinasi_imbuhan_berlapis(self):
        kasus = {
            "memperbaiki": "baik",
            "mempermainkan": "main",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["jenis"], "kata_berimbuhan")
                self.assertGreaterEqual(len(hasil["imbuhan"]), 2)

    def test_klitik_di_luar_kombinasi_imbuhan_berlapis(self):
        hasil = analisis_token_morfologi("memperbaikinya", self.kamus)
        self.assertEqual(hasil["lemma"], "baik")
        self.assertEqual(hasil["jenis"], "kata_berklitik")
        self.assertGreaterEqual(len(hasil["imbuhan"]), 3)

    def test_klitik_palsu_tidak_ditebak(self):
        for bentuk in ("kuxyz", "kauxyz", "xyzku", "xyzmu", "xyznnya"):
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertIsNone(hasil["lemma"])
                self.assertEqual(hasil["pos"], "unknown")

    def test_entri_ku_kau_mu_tetap_kata_dasar(self):
        for bentuk in ("ku", "kau", "mu"):
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], bentuk)
                self.assertEqual(hasil["jenis"], "kata_dasar")

    def test_sufiks_an(self):
        hasil = analisis_token_morfologi("bacaan", self.kamus)
        self.assertEqual(hasil["lemma"], "baca")

    def test_konfiks_ke_an(self):
        hasil = analisis_token_morfologi("kebaikan", self.kamus)
        self.assertEqual(hasil["lemma"], "baik")
        # POS mengikuti bentuk turunan eksplisit pada kamus: kebaikan adalah nomina.
        self.assertEqual(hasil["pos"], "nomina")

    def test_kombinasi_prefiks_dan_sufiks(self):
        hasil = analisis_token_morfologi("pembacaan", self.kamus)
        self.assertEqual(hasil["lemma"], "baca")

    def test_reduplikasi_penuh_dikenali_dari_tiga_token(self):
        asli = tokenisasi("buku-buku")
        normal = normalisasi(asli)
        hasil = analisis_morfologi(asli, normal, self.kamus)
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0]["kata"], "buku-buku")
        self.assertEqual(hasil[0]["lemma"], "buku")
        self.assertEqual(hasil[0]["pos"], self.kamus["buku"])
        self.assertEqual(hasil[0]["jenis_morfologi"], "reduplikasi_penuh")

    def test_reduplikasi_penuh_dengan_imbuhan(self):
        kasus = {
            "berjalan-jalan": "jalan",
            "membaca-baca": "baca",
            "buku-bukunya": "buku",
        }
        for kalimat, lemma in kasus.items():
            with self.subTest(kalimat=kalimat):
                asli = tokenisasi(kalimat)
                normal = normalisasi(asli)
                hasil = analisis_morfologi(asli, normal, self.kamus)
                self.assertEqual(len(hasil), 1)
                self.assertEqual(hasil[0]["lemma"], lemma)
                self.assertEqual(hasil[0]["jenis_morfologi"], "reduplikasi_penuh_berimbuhan")
                self.assertEqual(hasil[0]["pos"], self.kamus[lemma])

    def test_reduplikasi_berimbuhan_tidak_menggabungkan_lemma_berbeda(self):
        asli = tokenisasi("berjalan-membaca")
        normal = normalisasi(asli)
        hasil = analisis_morfologi(asli, normal, self.kamus)
        self.assertEqual(len(hasil), 3)
        self.assertNotEqual(hasil[0]["lemma"], hasil[2]["lemma"])

    def test_variasi_prefiks_nasal_tanpa_peluluhan(self):
        kasus = {
            "mencari": "cari",
            "menjadi": "jadi",
            "mendengar": "dengar",
            "menggali": "gali",
            "menggoreng": "goreng",
            "menghitung": "hitung",
            "mengangkat": "angkat",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)

    def test_prefiks_nasal_peluluhan_di_dalam_bentuk_bertingkat(self):
        kasus = {
            "penulisan": "tulis",
            "pemukulan": "pukul",
            "penyusunan": "susun",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["status"], "ditemukan")

    def test_reduplikasi_sebagian_pola_c_e_c(self):
        kasus = {
            "dedaun": "daun",
            "pepohonan": "pohon",
        }
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["pos"], self.kamus[lemma])
                self.assertEqual(hasil["status"], "ditemukan")
                self.assertIn("reduplikasi sebagian", hasil["imbuhan"][-1])

    def test_reduplikasi_sebagian_tidak_menebak_lemma(self):
        hasil = analisis_token_morfologi("xexyz", self.kamus)
        self.assertIsNone(hasil["lemma"])
        self.assertEqual(hasil["pos"], "unknown")

    def test_bentuk_mem_dengan_dasar_m_tidak_dibaca_sebagai_reduplikasi(self):
        kasus = {"memakan": "makan", "memasak": "masak"}
        for bentuk, lemma in kasus.items():
            with self.subTest(bentuk=bentuk):
                hasil = analisis_token_morfologi(bentuk, self.kamus)
                self.assertEqual(hasil["lemma"], lemma)
                self.assertEqual(hasil["pos"], "verba")
                self.assertTrue(hasil["imbuhan"])
                self.assertIn("prefiks mem-", hasil["imbuhan"][0])
                self.assertNotIn("reduplikasi sebagian", hasil["imbuhan"][0])

    def test_meninggal_tidak_dipotong_menjadi_tinggal(self):
        hasil = analisis_token_morfologi("meninggal", self.kamus)
        self.assertIsNone(hasil["lemma"])
        self.assertEqual(hasil["pos"], "unknown")
        self.assertEqual(hasil["status"], "tidak_ditemukan")

    def test_reduplikasi_tidak_dipaksakan_jika_lemma_tidak_ada(self):
        hasil = analisis_morfologi(["xyz", "-", "xyz"], ["xyz", "-", "xyz"], self.kamus)
        self.assertEqual(len(hasil), 3)
        self.assertEqual(hasil[0]["pos"], "unknown")

    def test_reduplikasi_dengan_kata_berbeda_tidak_digabung(self):
        asli = tokenisasi("sayur-mayur")
        normal = normalisasi(asli)
        hasil = analisis_morfologi(asli, normal, self.kamus)
        self.assertEqual(len(hasil), 3)
        self.assertEqual(hasil[0]["lemma"], "sayur")
        self.assertIsNone(hasil[2]["lemma"])
        self.assertNotEqual(hasil[0]["jenis_morfologi"], "reduplikasi_penuh")

    def test_kata_tidak_dikenali_tetap_unknown(self):
        hasil = analisis_token_morfologi("xyzabc", self.kamus)
        self.assertIsNone(hasil["lemma"])
        self.assertEqual(hasil["pos"], "unknown")

    def test_pipeline_menggabungkan_pencocokan_kamus_dan_morfologi(self):
        hasil = analisis_morfologi(
            ["AKU", "NGGAK", "membaca", "xyzabc", "!"],
            ["aku", "tidak", "membaca", "xyzabc", "!"],
            self.kamus,
        )
        self.assertEqual(hasil[0]["kata"], "AKU")
        self.assertEqual(hasil[0]["token_normal"], "aku")
        self.assertEqual(hasil[0]["lemma"], "aku")
        self.assertEqual(hasil[0]["pos"], "pronomina")
        self.assertEqual(hasil[1]["lemma"], "tidak")
        self.assertEqual(hasil[2]["lemma"], "baca")
        self.assertEqual(hasil[3]["pos"], "unknown")
        self.assertEqual(hasil[4]["pos"], "tanda_baca")

    def test_pipeline_menolak_jumlah_token_asli_dan_normal_berbeda(self):
        with self.assertRaises(ValueError):
            analisis_morfologi(["aku"], [], self.kamus)

    def test_pipeline_menolak_token_non_string(self):
        with self.assertRaises(TypeError):
            analisis_morfologi(["aku", 7], ["aku", "7"], self.kamus)

    def test_tanda_baca_tidak_diperlakukan_sebagai_kata(self):
        hasil = analisis_token_morfologi("?", self.kamus)
        self.assertEqual(hasil["jenis"], "tanda_baca")

    def test_pipeline_menerima_token_asli_dan_normal_langsung(self):
        asli = tokenisasi("Aku membaca buku.")
        normal = normalisasi(asli)
        hasil = analisis_morfologi(asli, normal, self.kamus)
        membaca = next(item for item in hasil if item["kata"].lower() == "membaca")
        self.assertEqual(membaca["lemma"], "baca")
        self.assertEqual(membaca["pos"], "verba")

    def test_input_token_bukan_string_ditolak(self):
        with self.assertRaises(TypeError):
            analisis_token_morfologi(None, self.kamus)

    def test_kamus_bukan_mapping_ditolak(self):
        with self.assertRaises(TypeError):
            analisis_token_morfologi("membaca", [])

    def test_kamus_tidak_diubah(self):
        salinan = dict(self.kamus)
        analisis_token_morfologi("membaca", self.kamus)
        self.assertEqual(self.kamus, salinan)


    def test_yang_dikenali_sebagai_penanda_struktural_tanpa_menambah_kamus(self):
        hasil = analisis_token_morfologi("yang", self.kamus)
        self.assertNotIn("yang", self.kamus)
        self.assertIsNone(hasil["lemma"])
        self.assertEqual(hasil["pos"], "partikel")
        self.assertEqual(hasil["status"], "ditemukan")
        self.assertEqual(hasil["jenis"], "penanda_struktural")

if __name__ == "__main__":
    unittest.main()
