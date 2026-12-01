import json
import unittest
from pathlib import Path
from main import muat_kamus
from scripts.lexicon_admission import ROOT, buat_laporan_markdown, evaluasi_calon


class LexiconAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.kamus = {"rumah":"nomina","makan":"verba"}
        self.calon = {"status":"calon","jumlah":2,"calon_lema":[
            {"lema":"bola","pos":"nomina","makna":"Benda bulat yang digunakan dalam permainan."},{"lema":"terbang","pos":"verba","makna":"Bergerak di udara dengan sayap atau alat tertentu."}]}

    def test_daftar_valid_perlu_tinjauan_manusia(self):
        hasil=evaluasi_calon(self.calon,self.kamus)
        self.assertEqual(hasil["status"],"PERLU_TINJAUAN", hasil)
        self.assertEqual(hasil["jumlah_perlu_tinjauan"],2)
        self.assertEqual(hasil["jumlah_ditolak"],0)

    def test_lemma_baru_wajib_memiliki_makna_non_kosong(self):
        data = {"status":"calon","jumlah":1,"calon_lema":[{"lema":"bola","pos":"nomina"}]}
        hasil = evaluasi_calon(data, self.kamus)
        self.assertEqual(hasil["status"], "DITOLAK")
        self.assertTrue(any("Makna utama wajib" in alasan for alasan in hasil["hasil"][0]["alasan"]))

    def test_kamus_record_menjadi_sumber_makna_saat_memeriksa_kandidat(self):
        kamus = {"rumah":{"lemma":"rumah","pos":"nomina","makna":"Bangunan untuk tempat tinggal."}}
        sama = {"status":"calon","jumlah":1,"calon_lema":[{"lema":"rumah","pos":"nomina","makna":"Bangunan untuk tempat tinggal."}]}
        beda = {"status":"calon","jumlah":1,"calon_lema":[{"lema":"rumah","pos":"nomina","makna":"Bangunan untuk usaha."}]}
        self.assertEqual(evaluasi_calon(sama, kamus)["status"], "TERINTEGRASI")
        self.assertEqual(evaluasi_calon(beda, kamus)["status"], "DITOLAK")

    def test_menolak_duplikasi_dengan_kamus(self):
        data={"status":"calon","jumlah":1,"calon_lema":[{"lema":"rumah","pos":"nomina"}]}
        hasil=evaluasi_calon(data,self.kamus)
        self.assertEqual(hasil["status"],"TERINTEGRASI")
        self.assertEqual(hasil["jumlah_sudah_terintegrasi"],1)
        data["calon_lema"][0]["pos"]="verba"
        hasil_pos_berbeda=evaluasi_calon(data,self.kamus)
        self.assertEqual(hasil_pos_berbeda["status"],"DITOLAK")
        self.assertIn("POS berbeda",hasil_pos_berbeda["hasil"][0]["alasan"][0])

    def test_menolak_duplikasi_di_daftar(self):
        data={"status":"calon","jumlah":2,"calon_lema":[{"lema":"bola","pos":"nomina","makna":"Benda bulat untuk permainan."},{"lema":"bola","pos":"nomina","makna":"Benda bulat untuk permainan."}]}
        hasil=evaluasi_calon(data,self.kamus)
        self.assertEqual(hasil["jumlah_ditolak"],1,hasil)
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

    def test_teks_makna_kandidat_tidak_masuk_ke_inventaris_kamus(self):
        kamus = {"rumah":"nomina"}
        calon = {"status":"calon","jumlah":1,"calon_lema":[
            {"lema":"bola","pos":"nomina","makna":"Benda tunggal untuk permainan."}
        ]}
        hasil = evaluasi_calon(calon, kamus)
        self.assertEqual(hasil["status"], "PERLU_TINJAUAN")
        self.assertNotIn("tunggal", kamus)
        self.assertNotIn("tunggal", hasil)
        self.assertEqual(len(kamus), 1)

    def test_tidak_mengubah_data_masukan(self):
        kamus_awal=dict(self.kamus); calon_awal=json.loads(json.dumps(self.calon))
        evaluasi_calon(self.calon,self.kamus)
        self.assertEqual(self.kamus,kamus_awal)
        self.assertEqual(self.calon,calon_awal)

    def test_batch_50_calon_diproses_sekaligus(self):
        calon=json.loads((ROOT/"kamus"/"kandidat_lema.json").read_text(encoding="utf-8"))
        kamus=muat_kamus()
        hasil=evaluasi_calon(calon,kamus)
        self.assertEqual(hasil["jumlah_diperiksa"],50)
        self.assertEqual(hasil["jumlah_ditolak"],0)
        self.assertEqual(hasil["jumlah_sudah_terintegrasi"],50)
        self.assertEqual(hasil["status"],"TERINTEGRASI")
        self.assertEqual(sum(hasil["distribusi_pos"].values()),50)
        self.assertEqual(len(hasil["hasil"]), 50)
        self.assertTrue(all("tinjauan_lema_dasar" not in item for item in hasil["hasil"]))

    def test_laporan_markdown_memuat_semua_lema(self):
        hasil=evaluasi_calon(self.calon,self.kamus)
        laporan=buat_laporan_markdown(hasil)
        self.assertIn("Laporan Batch Lexicon Admission",laporan)
        self.assertIn("| bola | nomina |",laporan)
        self.assertIn("| terbang | verba |",laporan)



if __name__ == "__main__":
    unittest.main()
