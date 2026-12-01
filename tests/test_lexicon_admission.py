import json
import unittest
from scripts.lexicon_admission import evaluasi_calon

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

if __name__ == "__main__":
    unittest.main()
