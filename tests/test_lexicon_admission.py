import json
import unittest
from pathlib import Path
from scripts.lexicon_admission import ROOT, buat_laporan_markdown, evaluasi_calon, deteksi_bentuk_turunan_dicurigai, tinjau_status_lema


class LexiconAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.kamus = {"rumah":"nomina","makan":"verba"}
        self.calon = {"status":"calon","jumlah":2,"calon_lema":[
            {"lema":"bola","pos":"nomina"},{"lema":"terbang","pos":"verba"}]}

    def test_daftar_valid_perlu_tinjauan_manusia(self):
        hasil=evaluasi_calon(self.calon,self.kamus)
        self.assertEqual(hasil["status"],"PERLU_TINJAUAN")
        self.assertEqual(hasil["jumlah_perlu_tinjauan"],2)
        self.assertEqual(hasil["jumlah_ditolak"],0)

    def test_menolak_duplikasi_dengan_kamus(self):
        data={"status":"calon","jumlah":1,"calon_lema":[{"lema":"rumah","pos":"nomina"}]}
        hasil=evaluasi_calon(data,self.kamus)
        self.assertEqual(hasil["status"],"DITOLAK")
        self.assertIn("sudah ada",hasil["hasil"][0]["alasan"][0])

    def test_menolak_duplikasi_di_daftar(self):
        data={"status":"calon","jumlah":2,"calon_lema":[{"lema":"bola","pos":"nomina"},{"lema":"bola","pos":"nomina"}]}
        hasil=evaluasi_calon(data,self.kamus)
        self.assertEqual(hasil["jumlah_ditolak"],1)
        self.assertIn("duplikat",hasil["hasil"][1]["alasan"][0])

    def test_menolak_pos_tidak_valid(self):
        data={"status":"calon","jumlah":1,"calon_lema":[{"lema":"bola","pos":"kata_benda"}]}
        self.assertEqual(evaluasi_calon(data,self.kamus)["status"],"DITOLAK")

    def test_menolak_bentuk_bukan_satu_token_huruf_kecil(self):
        for lema in ("rumah sakit","Bola","bola-"):
            with self.subTest(lema=lema):
                data={"status":"calon","jumlah":1,"calon_lema":[{"lema":lema,"pos":"nomina"}]}
                self.assertEqual(evaluasi_calon(data,self.kamus)["status"],"DITOLAK")

    def test_mendeteksi_jumlah_tidak_cocok(self):
        data={"status":"calon","jumlah":9,"calon_lema":[{"lema":"bola","pos":"nomina"}]}
        self.assertEqual(evaluasi_calon(data,self.kamus)["status"],"DITOLAK")

    def test_menolak_struktur_daftar_tidak_valid(self):
        self.assertEqual(evaluasi_calon({"calon_lema":{}},self.kamus)["status"],"DITOLAK")

    def test_tidak_mengubah_data_masukan(self):
        kamus_awal=dict(self.kamus); calon_awal=json.loads(json.dumps(self.calon))
        evaluasi_calon(self.calon,self.kamus)
        self.assertEqual(self.kamus,kamus_awal)
        self.assertEqual(self.calon,calon_awal)

    def test_batch_50_calon_diproses_sekaligus(self):
        calon=json.loads((ROOT/"kamus"/"kandidat_lema.json").read_text(encoding="utf-8"))
        kamus=json.loads((ROOT/"data"/"kamus.json").read_text(encoding="utf-8"))
        hasil=evaluasi_calon(calon,kamus)
        self.assertEqual(hasil["jumlah_diperiksa"],50)
        self.assertEqual(hasil["jumlah_ditolak"],0)
        self.assertEqual(hasil["jumlah_perlu_tinjauan"],50)
        self.assertEqual(sum(hasil["distribusi_pos"].values()),50)
        status_screening = {x["lema"]: x["tinjauan_lema_dasar"]["status_screening"] for x in hasil["hasil"]}
        self.assertEqual(status_screening["melainkan"], "INDIKASI_TURUNAN_TERKONFIRMASI")
        self.assertEqual(status_screening["sekalipun"], "LEKSIKALISASI_SERANGKAI_PERLU_TINJAUAN")
        self.assertEqual(sum(v == "TIDAK_ADA_INDIKASI_OTOMATIS" for v in status_screening.values()), 48)

    def test_laporan_markdown_memuat_semua_lema(self):
        hasil=evaluasi_calon(self.calon,self.kamus)
        laporan=buat_laporan_markdown(hasil)
        self.assertIn("Laporan Batch Lexicon Admission",laporan)
        self.assertIn("| bola | nomina |",laporan)
        self.assertIn("| terbang | verba |",laporan)



    def test_menandai_melainkan_sebagai_dugaan_bentuk_turunan_me_kan(self):
        hasil = deteksi_bentuk_turunan_dicurigai("melainkan", self.kamus)
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0]["pola"], "konfiks me-...-kan")
        self.assertEqual(hasil[0]["dugaan_dasar"], "lain")
        self.assertEqual(hasil[0]["dasar_ada_di_kamus"], "tidak")

    def test_sekalipun_tidak_ditandai_dengan_heuristik_me_kan(self):
        self.assertEqual(deteksi_bentuk_turunan_dicurigai("sekalipun", self.kamus)[0]["tingkat_bukti"], "pengecualian_leksikal")


    def test_mendeteksi_pola_prefiks_dan_sufiks_dengan_dasar_di_kamus(self):
        kamus = {"baca": "verba"}
        prefiks = deteksi_bentuk_turunan_dicurigai("membaca", kamus)
        sufiks = deteksi_bentuk_turunan_dicurigai("bacaan", kamus)
        self.assertTrue(any(x["dugaan_dasar"] == "baca" for x in prefiks))
        self.assertTrue(any(x["dugaan_dasar"] == "baca" for x in sufiks))

    def test_melainkan_direkomendasikan_keluar_dari_calon(self):
        hasil = tinjau_status_lema("melainkan", self.kamus)
        self.assertEqual(hasil["status_screening"], "INDIKASI_TURUNAN_TERKONFIRMASI")
        self.assertEqual(hasil["peringatan"][0]["rekomendasi"], "keluarkan_dari_daftar_calon_kamus")

    def test_sekalipun_dipertahankan_sebagai_bentuk_leksikal_serangkai(self):
        hasil = tinjau_status_lema("sekalipun", self.kamus)
        self.assertEqual(hasil["status_screening"], "LEKSIKALISASI_SERANGKAI_PERLU_TINJAUAN")

if __name__ == "__main__":
    unittest.main()
