import unittest

from main import muat_kamus

from src.parser import (
    _VERBA_INTRANSITIF_DASAR,
    _VERBA_TRANSITIF_DASAR,
    parse,
    parse_teks,
)



class ParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kamus = muat_kamus()

    def analisis(self, teks):
        return parse_teks(teks, self.kamus)

    def test_pertanyaan_ya_tidak_dengan_objek_nominal_dikenali(self):
        hasil = parse_teks("Kamu suka nasi?", muat_kamus())
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_ya_tidak")

    def test_pola_sp(self):
        hasil = self.analisis("Aku tidur.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P"])
        hasil_bermain = self.analisis("Aku bermain.")
        self.assertEqual(hasil_bermain["status"], "cocok")
        self.assertEqual(hasil_bermain["pola"], "S-P")
        self.assertEqual(hasil_bermain["unsur"][1]["lemma"], ["main"])

    def test_klitik_pronominal_produktif_pada_berbagai_posisi(self):
        contoh = (
            ("Bukuku bagus.", "S-P", "buku"),
            ("Aku membaca bukumu.", "S-P-O", "buku"),
            ("Aku melihat temannya.", "S-P-O", "teman"),
            ("Aku menyimpan makanannya.", "S-P-O", "makan"),
            ("Aku tinggal di rumahmu.", "S-P-K", "rumah"),
        )
        for teks, pola, lemma_dasar in contoh:
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], pola)
                unsur = next(
                    bagian for bagian in hasil["unsur"]
                    if bagian["fungsi"] in {"S", "O", "K"}
                    and lemma_dasar in bagian["lemma"]
                )
                self.assertIn(lemma_dasar, unsur["lemma"])

    def test_modal_penglihatan_dengan_bentuk_kepemilikan_sekitarmu(self):
        hasil = self.analisis("Kamu bisa melihat benda di sekitarmu?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_ya_tidak")
        self.assertEqual(hasil["pola"], "S-P-Pel-O-K")
        unsur = {item["fungsi"]: item for item in hasil["unsur"]}
        self.assertEqual(unsur["Pel"]["lemma"], ["lihat"])
        self.assertEqual(unsur["K"]["lemma"], ["di", "sekitar"])
    def test_penanda_aspek_sebelum_predikat_verbal(self):
        contoh = {
            "Ibu sedang makan.": ["sedang", "makan"],
            "Ibu sedang tidur.": ["sedang", "tidur"],
            "Ibu tidak sedang makan.": ["tidak", "sedang", "makan"],
        }
        for teks, lemma_predikat in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["fungsi"], "P")
                self.assertEqual(hasil["unsur"][1]["lemma"], lemma_predikat)

    def test_pertanyaan_predikat_dengan_penanda_aspek(self):
        hasil = self.analisis("Ibu sedang apa?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_predikat")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["ibu"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["sedang", "apa"])


    def test_pola_sp_dengan_predikat_adjektiva_dan_penunjuk(self):
        hasil = self.analisis("Buku itu bagus.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["buku", "itu"])

    def test_pola_spo(self):
        hasil = self.analisis("Aku baca buku.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P", "O"])

    def test_valensi_transitif_tambahan_dengan_objek(self):
        contoh = {
            "Aku lihat buku.": "lihat",
            "Aku tulis nama.": "tulis",
            "Aku beli buku.": "beli",
            "Aku ambil buku.": "ambil",
            "Aku buka pintu.": "buka",
            "Aku cari buku.": "cari",
            "Aku buat kopi.": "buat",
            "Aku masak nasi.": "masak",
            "Aku kirim uang.": "kirim",
            "Aku pilih buku.": "pilih",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

    def test_verba_ambitransitif_nyanyi(self):
        contoh = {
            "Aku nyanyi.": ("S-P", "nyanyi"),
            "Aku nyanyi lagu.": ("S-P-O", "nyanyi"),
            "Aku menyanyi.": ("S-P", "nyanyi"),
            "Aku menyanyi lagu.": ("S-P-O", "nyanyi"),
            "Aku menyanyikan lagu.": ("S-P-O", "nyanyi"),
        }
        for teks, (pola, lemma) in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], pola)
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])
                if pola == "S-P-O":
                    self.assertEqual(hasil["unsur"][2]["lemma"], ["lagu"])

    def test_verba_ambitransitif_main(self):
        contoh = {
            "Aku main.": "S-P",
            "Aku main bola.": "S-P-O",
            "Aku bermain.": "S-P",
            "Aku bermain bola.": "S-P-O",
            "Aku mempermainkan orang.": "S-P-O",
        }
        for teks, pola in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], pola)
                self.assertEqual(hasil["unsur"][1]["lemma"], ["main"])

    def test_verba_ambitransitif_percaya(self):
        tanpa_objek = self.analisis("Aku percaya.")
        self.assertEqual(tanpa_objek["status"], "cocok")
        self.assertEqual(tanpa_objek["pola"], "S-P")
        self.assertEqual(tanpa_objek["unsur"][1]["lemma"], ["percaya"])

        dengan_objek = self.analisis("Aku percaya dia.")
        self.assertEqual(dengan_objek["status"], "cocok")
        self.assertEqual(dengan_objek["pola"], "S-P-O")
        self.assertEqual(dengan_objek["unsur"][1]["lemma"], ["percaya"])
        self.assertEqual(dengan_objek["unsur"][2]["fungsi"], "O")

    def test_verba_ambitransitif_makan_dan_minum_dengan_objek(self):
        contoh = {
            "Aku makan nasi.": "makan",
            "Aku minum air.": "minum",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

    def test_verba_intransitif_tetap_tidak_menerima_objek_langsung(self):
        for teks in ("Aku tidur buku.", "Dia pergi rumah.", "Mereka datang nasi."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "sebagian")
                self.assertIsNone(hasil["pola"])
                self.assertNotIn("O", [x["fungsi"] for x in hasil["unsur"]])

    def test_verba_intransitif_dapat_membentuk_pola_sp(self):
        for teks in ("Aku tidur.", "Dia datang.", "Mereka pulang."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")

    def test_verba_intransitif_batch_pertama(self):
        contoh = {
            "Aku jalan.": "jalan",
            "Dia mandi.": "mandi",
            "Mereka hidup.": "hidup",
            "Dia mati.": "mati",
            "Dia belok.": "belok",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])

    def test_verba_intransitif_batch_kedua(self):
        contoh = {
            "Aku setuju.": "setuju",
            "Dia pindah.": "pindah",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])

        for verba in ("setuju", "pindah"):
            with self.subTest(verba_tidak_menerima_objek=verba):
                hasil = parse([
                    {"kata": "aku", "lemma": "aku", "pos": "pronomina"},
                    {"kata": verba, "lemma": verba, "pos": "verba"},
                    {"kata": "buku", "lemma": "buku", "pos": "nomina"},
                ])
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_verba_intransitif_batch_ketiga(self):
        contoh = {
            "Dia kembali.": "kembali",
            "Mereka kumpul.": "kumpul",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])

        for verba in ("kembali", "kumpul"):
            with self.subTest(verba_tidak_menerima_objek=verba):
                hasil = parse([
                    {"kata": "aku", "lemma": "aku", "pos": "pronomina"},
                    {"kata": verba, "lemma": verba, "pos": "verba"},
                    {"kata": "buku", "lemma": "buku", "pos": "nomina"},
                ])
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_verba_intransitif_batch_keempat(self):
        contoh = {
            "Dia berbicara.": "bicara",
            "Dia menari.": "tari",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])

        for verba in ("bicara", "tari"):
            with self.subTest(verba_tidak_menerima_objek=verba):
                hasil = parse([
                    {"kata": "aku", "lemma": "aku", "pos": "pronomina"},
                    {"kata": verba, "lemma": verba, "pos": "verba"},
                    {"kata": "buku", "lemma": "buku", "pos": "nomina"},
                ])
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_valensi_parkir_ambitransitif_dengan_contoh_kamus(self):
        contoh = {
            "Dia parkir mobil.": ("parkir", "S-P-O"),
            "Dia parkir di rumah.": ("parkir", "S-P-K"),
            "Dia memarkir mobil.": ("parkir", "S-P-O"),
        }
        for teks, (verba, pola) in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], pola)
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])

    def test_batch_a1_valensi_transitif_dengan_pipeline_morfologi(self):
        contoh = {
            "Aku memburu orang.": "buru",
            "Aku membuang barang.": "buang",
            "Aku menggulung baju.": "gulung",
            "Aku menghapus nama.": "hapus",
            "Aku menghubungi teman.": "hubung",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

                # S-P tetap merupakan pola umum yang didukung; penerimaan
                # pola ini sendiri bukan bukti bahwa verba bersifat ambitransitif.
                tanpa_objek = self.analisis(teks.rsplit(" ", 1)[0] + ".")
                self.assertEqual(tanpa_objek["status"], "cocok")
                self.assertEqual(tanpa_objek["pola"], "S-P")

                objek_unknown = self.analisis(teks.rsplit(" ", 1)[0] + " xyz.")
                self.assertEqual(objek_unknown["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in objek_unknown["unsur"]])

    def test_batch_a2_valensi_transitif_dengan_pipeline(self):
        contoh = {
            "Aku ketik nama.": "ketik",
            "Anak kejar bola.": "kejar",
            "Aku melipat baju.": "lipat",
            "Aku memanjat pohon.": "panjat",
            "Guru memeriksa buku.": "periksa",
            "Aku merancang rumah.": "rancang",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")
                tanpa_objek = self.analisis(teks.rsplit(" ", 1)[0] + ".")
                self.assertEqual(tanpa_objek["status"], "cocok")
                self.assertEqual(tanpa_objek["pola"], "S-P")
                objek_unknown = self.analisis(teks.rsplit(" ", 1)[0] + " xyz.")
                self.assertEqual(objek_unknown["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in objek_unknown["unsur"]])

    def test_batch_a3_valensi_transitif_dengan_pipeline_morfologi(self):
        contoh = {
            "Aku menyusul teman.": "susul",
            "Aku menukar buku.": "tukar",
            "Aku mengucap nama.": "ucap",
            "Aku mengunduh buku.": "unduh",
            "Aku mengunggah surat.": "unggah",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")
                tanpa_objek = self.analisis(teks.rsplit(" ", 1)[0] + ".")
                self.assertEqual(tanpa_objek["status"], "cocok")
                self.assertEqual(tanpa_objek["pola"], "S-P")
                objek_unknown = self.analisis(teks.rsplit(" ", 1)[0] + " xyz.")
                self.assertEqual(objek_unknown["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in objek_unknown["unsur"]])

    def test_valensi_berubah_karena_derivasi_imbuhan(self):
        terbang = self.analisis("Dia terbang.")
        self.assertEqual(terbang["status"], "cocok")
        self.assertEqual(terbang["pola"], "S-P")

        menerbangkan = self.analisis("Aku menerbangkan orang.")
        self.assertEqual(menerbangkan["status"], "cocok")
        self.assertEqual(menerbangkan["pola"], "S-P-O")
        self.assertEqual(menerbangkan["unsur"][1]["lemma"], ["terbang"])

        pasif = self.analisis("Orang diterbangkan oleh aku.")
        self.assertEqual(pasif["status"], "cocok")
        self.assertEqual(pasif["pola"], "S-P-A")
        self.assertEqual(pasif.get("suara"), "pasif")

        terbang_objek = self.analisis("Aku terbang buku.")
        self.assertEqual(terbang_objek["status"], "sebagian")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in terbang_objek["unsur"]])

        jumpa_objek = self.analisis("Aku jumpa teman.")
        self.assertEqual(jumpa_objek["status"], "cocok")
        self.assertEqual(jumpa_objek["pola"], "S-P-O")

        berjumpa = self.analisis("Aku berjumpa dengan teman.")
        self.assertEqual(berjumpa["status"], "cocok")
        self.assertEqual(berjumpa["pola"], "S-P-K")

        berjumpa_objek = self.analisis("Aku berjumpa teman.")
        self.assertEqual(berjumpa_objek["status"], "sebagian")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in berjumpa_objek["unsur"]])

    def test_batch_c1_konstruksi_eksistensial_ada(self):
        tanpa_keterangan = self.analisis("Ada buku.")
        self.assertEqual(tanpa_keterangan["status"], "cocok")
        self.assertEqual(tanpa_keterangan["pola"], "P-S")
        self.assertEqual(tanpa_keterangan["jenis_kalimat"], "eksistensial")

        dengan_keterangan = self.analisis("Ada buku di meja.")
        self.assertEqual(dengan_keterangan["status"], "cocok")
        self.assertEqual(dengan_keterangan["pola"], "P-S-K")
        self.assertEqual([bagian["fungsi"] for bagian in dengan_keterangan["unsur"]], ["P", "S", "K"])

        tanpa_nomina = self.analisis("Ada di meja.")
        self.assertEqual(tanpa_nomina["status"], "sebagian")

    def test_batch_c1_naik_turun_intransitif_dengan_keterangan(self):
        contoh = {
            "Aku naik.": ("S-P", "naik"),
            "Aku naik ke rumah.": ("S-P-K", "naik"),
            "Aku turun.": ("S-P", "turun"),
            "Aku turun ke rumah.": ("S-P-K", "turun"),
        }
        for teks, (pola, lemma) in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], pola)
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])

        # NP jalur seperti 'tangga' belum diputuskan sebagai objek langsung.
        self.assertEqual(self.analisis("Aku naik tangga.")["status"], "sebagian")
        self.assertEqual(self.analisis("Aku turun tangga.")["status"], "sebagian")

    def test_batch_c1_tinggal_dan_selesai_dengan_valensi_turunan(self):
        contoh_intransitif = {
            "Aku tinggal.": ("S-P", "tinggal"),
            "Aku tinggal di rumah.": ("S-P-K", "tinggal"),
            "Kerja selesai.": ("S-P", "selesai"),
        }
        for teks, (pola, lemma) in contoh_intransitif.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], pola)
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])

        turunan = {
            "Aku meninggalkan rumah.": "tinggal",
            "Aku menyelesaikan kerja.": "selesai",
        }
        for teks, lemma in turunan.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

        pasif = {
            "Rumah ditinggalkan oleh aku.": "tinggal",
            "Kerja diselesaikan oleh aku.": "selesai",
        }
        for teks, lemma in pasif.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-A")
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])
                self.assertEqual(hasil.get("suara"), "pasif")

        self.assertEqual(self.analisis("Aku tinggal rumah.")["status"], "sebagian")
        objek_unknown = self.analisis("Aku menyelesaikan xyz.")
        self.assertEqual(objek_unknown["status"], "sebagian")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in objek_unknown["unsur"]])

    def test_batch_c1_dapat_makna_memperoleh_vs_modal(self):
        contoh = {
            "Aku dapat uang.": "dapat",
            "Aku mendapat uang.": "dapat",
        }
        for teks, lemma in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

        modal = self.analisis("Aku dapat tidur.")
        self.assertEqual(modal["status"], "sebagian")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in modal["unsur"]])

    def test_batch_c2_pikir_harap_mohon_bilang_dengan_isi_nominal(self):
        contoh = {
            "Aku pikir masalah.": "pikir",
            "Aku memikirkan masalah.": "pikir",
            "Aku harap uang.": "harap",
            "Aku mengharapkan uang.": "harap",
            "Aku mohon uang.": "mohon",
            "Aku bilang nama.": "bilang",
        }
        for teks, lemma in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [lemma])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

        # Klausa isi setelah bahwa belum didukung sebagai objek klausal.
        for teks in (
            "Aku pikir bahwa kamu datang.",
            "Aku harap bahwa kamu datang.",
            "Aku bilang bahwa kamu datang.",
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

        for teks in (
            "Aku pikir xyz.",
            "Aku harap xyz.",
            "Aku mohon xyz.",
            "Aku bilang xyz.",
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_batch_c2_mohon_tetap_penanda_permintaan(self):
        hasil = self.analisis("Mohon tunggu!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "permohonan")
        self.assertEqual(hasil["pola"], "P")

    def test_valensi_seluruh_daftar_transitif_dan_intransitif(self):
        def token(kata, pos):
            return {"kata": kata, "lemma": kata, "pos": pos}

        for verba in sorted(_VERBA_TRANSITIF_DASAR):
            with self.subTest(valensi="transitif", verba=verba):
                hasil = parse([
                    token("aku", "pronomina"),
                    token(verba, "verba"),
                    token("buku", "nomina"),
                ])
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")

        for verba in sorted(_VERBA_INTRANSITIF_DASAR):
            with self.subTest(valensi="intransitif", verba=verba):
                hasil = parse([
                    token("aku", "pronomina"),
                    token(verba, "verba"),
                    token("buku", "nomina"),
                ])
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_daftar_valensi_hanya_berisi_verba_kamus_dan_tidak_tumpang_tindih(self):
        self.assertTrue(_VERBA_TRANSITIF_DASAR.isdisjoint(_VERBA_INTRANSITIF_DASAR))
        for verba in _VERBA_TRANSITIF_DASAR | _VERBA_INTRANSITIF_DASAR:
            with self.subTest(verba=verba):
                self.assertEqual(self.kamus.get(verba), "verba")

    def test_verba_transitif_tambahan_dengan_contoh_kamus(self):
        contoh = {
            "Aku terima uang.": "terima",
            "Aku tolong dia.": "tolong",
            "Aku jawab dia.": "jawab",
            "Aku tunggu dia.": "tunggu",
            "Aku tahu nama.": "tahu",
            "Aku kenal dia.": "kenal",
            "Aku suka kopi.": "suka",
            "Aku cinta dia.": "cinta",
            "Aku benci dia.": "benci",
            "Aku mulai kerja.": "mulai",
            "Aku ingat nama.": "ingat",
            "Aku lupa nama.": "lupa",
            "Aku coba kopi.": "coba",
            "Aku ganti barang.": "ganti",
            "Aku minta uang.": "minta",
            "Aku tolak barang.": "tolak",
            "Aku punya rumah.": "punya",
            "Aku paham masalah.": "paham",
            "Aku ajak dia.": "ajak",
            "Aku undang teman.": "undang",
            "Aku panggil dia.": "panggil",
            "Aku tanya dia.": "tanya",
            "Aku ikut dia.": "ikut",
            "Aku sebut nama.": "sebut",
            "Aku catat nama.": "catat",
            "Aku simpan uang.": "simpan",
            "Aku ajar anak.": "ajar",
            "Aku gosok meja.": "gosok",
            "Aku cicip kopi.": "cicip",
            "Aku kunyah roti.": "kunyah",
            "Aku telan nasi.": "telan",
            "Aku korek tanah.": "korek",
            "Aku bangun rumah.": "bangun",
        }
        for teks, verba in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], [verba])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")

    def test_verba_ambitransitif_bangun_tanpa_objek(self):
        hasil = self.analisis("Aku bangun.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")

    def test_verba_yang_belum_diklasifikasikan_tidak_diberi_objek_otomatis(self):
        for teks in ("Aku bicara buku.", "Aku tinggal rumah."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

        belum_diklasifikasikan = {
            kata for kata, pos in self.kamus.items()
            if pos == "verba"
            and kata not in _VERBA_TRANSITIF_DASAR
            and kata not in _VERBA_INTRANSITIF_DASAR
            and kata != "jadi"
            and kata not in {"ingin", "mau", "bisa", "harus", "perlu", "boleh", "hendak"}
        }
        for verba in sorted(belum_diklasifikasikan):
            with self.subTest(verba_belum_diklasifikasikan=verba):
                hasil = parse([
                    {"kata": "aku", "lemma": "aku", "pos": "pronomina"},
                    {"kata": verba, "lemma": verba, "pos": "verba"},
                    {"kata": "buku", "lemma": "buku", "pos": "nomina"},
                ])
                self.assertEqual(hasil["status"], "sebagian")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_keterangan_kuantitas_numeralia_setelah_predikat(self):
        for kata in ("sedikit", "banyak"):
            with self.subTest(kata=kata):
                hasil = self.analisis(f"Aku makan {kata}.")
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-K")
                self.assertEqual(
                    [bagian["fungsi"] for bagian in hasil["unsur"]],
                    ["S", "P", "K"],
                )
                self.assertEqual(hasil["unsur"][-1]["lemma"], [kata])
                self.assertEqual(hasil["unsur"][-1]["pos"], ["numeralia"])

    def test_frasa_objek_dengan_pewatas_numeralia(self):
        for teks, lemmas in (
            ("Mereka makan sedikit nasi.", ["sedikit", "nasi"]),
            ("Mereka makan dua buku.", ["dua", "buku"]),
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(
                    [bagian["fungsi"] for bagian in hasil["unsur"]],
                    ["S", "P", "O"],
                )
                self.assertEqual(hasil["unsur"][-1]["lemma"], lemmas)
                self.assertEqual(hasil["unsur"][-1]["pos"], ["numeralia", "nomina"])

    def test_pola_spk(self):
        hasil = self.analisis("Dia pergi sekarang.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-K")
        self.assertEqual(hasil["unsur"][-1]["fungsi"], "K")

    def test_pola_sppel(self):
        hasil = self.analisis("Dia jadi guru.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-Pel")
        self.assertEqual(hasil["unsur"][-1]["fungsi"], "Pel")

    def test_pola_spok(self):
        hasil = self.analisis("Aku bawa buku ke rumah.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O-K")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P", "O", "K"])

    def test_negasi_tidak_dan_belum_menjadi_bagian_predikat(self):
        for teks in ("Aku tidak makan.", "Aku belum makan."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"][0] in {"tidak", "belum"}, True)

    def test_negasi_tidak_pada_predikat_adjektival(self):
        hasil = self.analisis("Buku itu tidak bagus.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["tidak", "bagus"])

    def test_negasi_tak_setara_dengan_tidak(self):
        for teks in ("Aku tak makan.", "Buku itu tak bagus."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P")
                self.assertEqual(hasil["unsur"][1]["lemma"][0], "tak")

    def test_negasi_bukan_hanya_untuk_predikat_nominal(self):
        hasil = self.analisis("Dia bukan guru.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["bukan", "guru"])

    def test_bukan_tidak_dipertukarkan_dengan_negasi_verbal(self):
        hasil = self.analisis("Aku bukan makan.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_negator_tidak_boleh_mengikuti_predikat(self):
        hasil = self.analisis("Aku makan tidak.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_negasi_ganda_belum_didukung(self):
        hasil = self.analisis("Aku tidak belum makan.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_belum_tanpa_predikat_tidak_cocok(self):
        hasil = self.analisis("Aku belum.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_bukan_tanpa_nomina_tidak_cocok(self):
        hasil = self.analisis("Dia bukan.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_unknown_tidak_ditebak(self):
        hasil = self.analisis("Aku makan mayur.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertIn("Token tidak dikenal", hasil["alasan"])

    def test_predikat_hilang_dilaporkan_sebagian(self):
        hasil = self.analisis("Aku.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIn("Predikat tidak ditemukan", hasil["alasan"])

    def test_tidak_menganggap_nomina_setelah_sembarang_verba_sebagai_objek(self):
        hasil = self.analisis("Aku tidur buku.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertNotIn("O", [x["fungsi"] for x in hasil["unsur"]])

    def test_tanda_baca_akhir_diabaikan_dalam_fungsi_sintaksis(self):
        hasil = self.analisis("Aku tidur!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")

    def test_unknown_tidak_dapat_dilewati(self):
        token_parser = [
            {"kata": "Aku", "lemma": "aku", "pos": "pronomina"},
            {"kata": "xyz", "lemma": None, "pos": "unknown",
             "status_morfologi": "tidak_ditemukan"},
            {"kata": "tidur", "lemma": "tidur", "pos": "verba"},
        ]
        hasil = parse(token_parser)
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_pertanyaan_subjek_siapa(self):
        hasil = self.analisis("Siapa datang?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_subjek")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P"])
        self.assertEqual(hasil["unsur"][0]["lemma"], ["siapa"])

    def test_pertanyaan_subjek_siapa_yang_dengan_objek(self):
        hasil = self.analisis("Siapa yang baca buku?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_subjek")
        self.assertEqual(hasil["pola"], "S-P-O")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P", "O"])
        self.assertEqual(hasil["unsur"][0]["lemma"], ["siapa"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["baca"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["buku"])

    def test_pertanyaan_objek_apa(self):
        hasil = self.analisis("Kamu baca apa?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_objek")
        self.assertEqual(hasil["pola"], "S-P-O")
        self.assertEqual(hasil["unsur"][-1]["fungsi"], "O")
        self.assertEqual(hasil["unsur"][-1]["lemma"], ["apa"])

    def test_pertanyaan_jumlah_berapa_dengan_frasa_objek(self):
        for teks, nomina in (
            ("Kamu punya berapa buku?", "buku"),
            ("Dia membeli berapa roti?", "roti"),
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_jumlah")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][-1]["fungsi"], "O")
                self.assertEqual(hasil["unsur"][-1]["lemma"], ["berapa", nomina])

    def test_pertanyaan_jumlah_berapa_menolak_frasa_tidak_lengkap(self):
        for teks in (
            "Kamu punya berapa?",
            "Berapa buku?",
            "Kamu tidur berapa buku?",
            "Kamu punya berapa bagus?",
        ):
            with self.subTest(teks=teks):
                self.assertNotEqual(self.analisis(teks)["status"], "cocok")

    def test_pertanyaan_waktu_kapan(self):
        hasil = self.analisis("Kapan dia pergi?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_waktu")
        self.assertEqual(hasil["pola"], "K-S-P")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["K", "S", "P"])

    def test_pertanyaan_waktu_kapan_di_akhir(self):
        hasil = self.analisis("Aku datang kapan?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_waktu")
        self.assertEqual(hasil["pola"], "S-P-K")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["S", "P", "K"])
        self.assertEqual(hasil["unsur"][-1]["lemma"], ["kapan"])

    def test_pertanyaan_waktu_bila(self):
        hasil = self.analisis("Bila kamu datang?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_waktu")
        self.assertEqual(hasil["pola"], "K-S-P")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["bila"])

    def test_pertanyaan_alasan_mengapa_dan_kenapa(self):
        for teks, kata in (("Mengapa kamu tidur?", "mengapa"), ("Kenapa kamu tidur?", "kenapa")):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_alasan")
                self.assertEqual(hasil["pola"], "K-S-P")
                self.assertEqual(hasil["unsur"][0]["lemma"], [kata])

    def test_pertanyaan_cara_bagaimana(self):
        hasil = self.analisis("Bagaimana kamu pergi?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_cara")
        self.assertEqual(hasil["pola"], "K-S-P")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["bagaimana"])

    def test_pertanyaan_cara_bagaimana_di_akhir(self):
        hasil = self.analisis("Mereka makan bagaimana?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_cara")
        self.assertEqual(hasil["pola"], "S-P-K")
        self.assertEqual(
            [bagian["fungsi"] for bagian in hasil["unsur"]],
            ["S", "P", "K"],
        )
        self.assertEqual(hasil["unsur"][-1]["lemma"], ["bagaimana"])

    def test_pertanyaan_lokasi_tujuan_dan_asal_dengan_mana(self):
        contoh = (
            ("Di mana kamu tidur?", "pertanyaan_lokasi", ["di", "mana"]),
            ("Ke mana kamu pergi?", "pertanyaan_tujuan", ["ke", "mana"]),
            ("Dari mana kamu datang?", "pertanyaan_asal", ["dari", "mana"]),
        )
        for teks, jenis, lemma in contoh:
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["jenis_kalimat"], jenis)
                self.assertEqual(hasil["pola"], "K-S-P")
                self.assertEqual(hasil["unsur"][0]["lemma"], lemma)

    def test_pertanyaan_preposisional_mana_dengan_penulisan_gabung(self):
        contoh = (
            ("Dimana kamu tidur?", "pertanyaan_lokasi", ["di", "mana"]),
            ("Kemana kamu pergi?", "pertanyaan_tujuan", ["ke", "mana"]),
            ("Darimana kamu datang?", "pertanyaan_asal", ["dari", "mana"]),
        )
        for teks, jenis, lemma in contoh:
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["jenis_kalimat"], jenis)
                self.assertEqual(hasil["unsur"][0]["lemma"], lemma)

    def test_pertanyaan_kata_tanya_depan_tidak_menerima_klausa_tidak_lengkap(self):
        for teks in ("Mengapa kamu?", "Bila kamu?", "Di mana tidur?"):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertNotEqual(hasil["status"], "cocok")

    def test_pertanyaan_alasan_di_akhir_belum_didukung(self):
        hasil = self.analisis("Kamu tidur mengapa?")
        self.assertNotEqual(hasil["status"], "cocok")

    def test_pertanyaan_ya_tidak_dengan_tanda_tanya(self):
        hasil = self.analisis("Kamu makan?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_ya_tidak")
        self.assertEqual(hasil["pola"], "S-P")

    def test_tanda_tanya_tidak_mengubah_kalimat_yang_tidak_lengkap_menjadi_cocok(self):
        hasil = self.analisis("Kamu baca apa")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])

    def test_perintah_langsung_dengan_objek(self):
        hasil = self.analisis("Baca buku!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "perintah_langsung")
        self.assertEqual(hasil["pola"], "P-O")
        self.assertEqual([x["fungsi"] for x in hasil["unsur"]], ["P", "O"])

    def test_larangan_jangan(self):
        hasil = self.analisis("Jangan makan!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "larangan")
        self.assertEqual(hasil["pola"], "P")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["jangan", "makan"])

    def test_permintaan_tolong(self):
        hasil = self.analisis("Tolong baca buku!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "permintaan")
        self.assertEqual(hasil["pola"], "P-O")

    def test_permintaan_tolong_dengan_objek_dan_lokasi_tanpa_tanda_seru(self):
        hasil = self.analisis("tolong jemput aku di rumah")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "permintaan")
        self.assertEqual(hasil["pola"], "P-O-K")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["tolong", "jemput"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["aku"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["di", "rumah"])

    def test_permohonan_mohon(self):
        hasil = self.analisis("Mohon tunggu!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "permohonan")
        self.assertEqual(hasil["pola"], "P")

    def test_ajakan_ayo(self):
        hasil = self.analisis("Ayo pergi!")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "ajakan")
        self.assertEqual(hasil["pola"], "P")

    def test_perintah_tanpa_tanda_seru_tidak_dikenali_sebagai_perintah(self):
        hasil = self.analisis("Baca buku.")
        self.assertNotEqual(hasil["jenis_kalimat"], "perintah_langsung")
        self.assertNotEqual(hasil["status"], "cocok")

    def test_majemuk_setara_dan(self):
        hasil = self.analisis("Aku makan dan dia minum.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "MAJEMUK")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_setara")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "penambahan")
        self.assertEqual([k["pola"] for k in hasil["klausa"]], ["S-P", "S-P"])

    def test_majemuk_dan_mewarisi_subjek_yang_dilesapkan(self):
        hasil = self.analisis("Aku naik ke gunung dan makan daging.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "MAJEMUK")
        self.assertEqual(hasil["klausa"][0]["unsur"][0]["lemma"], ["aku"])
        self.assertEqual(hasil["klausa"][1]["unsur"][0]["lemma"], ["aku"])
        self.assertTrue(hasil["klausa"][1]["subjek_tersirat"])
        self.assertEqual(hasil["klausa"][1]["unsur"][1]["lemma"], ["makan"])
        self.assertEqual(hasil["klausa"][1]["unsur"][2]["lemma"], ["daging"])

    def test_majemuk_urutan_waktu_dengan_lalu_dan_kemudian(self):
        contoh = {
            "Saya makan nasi lalu saya mandi.": "lalu",
            "Saya makan nasi kemudian saya mandi.": "kemudian",
        }
        for teks, konjungsi in contoh.items():
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "MAJEMUK")
                self.assertEqual(hasil["jenis_kalimat"], "majemuk_setara")
                self.assertEqual(hasil["klausa"][0]["konjungsi"], konjungsi)
                self.assertEqual(hasil["klausa"][0]["hubungan"], "urutan_waktu")
                self.assertEqual([klausa["pola"] for klausa in hasil["klausa"]], ["S-P-O", "S-P"])

    def test_majemuk_urutan_waktu_mewarisi_subjek_yang_dilesapkan(self):
        hasil = self.analisis("Mereka minum air kemudian makan nasi.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["klausa"][0]["unsur"][0]["lemma"], ["mereka"])
        klausa_kedua = hasil["klausa"][1]
        self.assertTrue(klausa_kedua["subjek_tersirat"])
        self.assertEqual(
            next(u for u in klausa_kedua["unsur"] if u["fungsi"] == "S")["lemma"],
            ["mereka"],
        )
        self.assertEqual(
            next(u for u in klausa_kedua["unsur"] if u["fungsi"] == "P")["lemma"],
            ["makan"],
        )

    def test_majemuk_setara_atau(self):
        hasil = self.analisis("Aku makan atau dia minum?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_setara")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "pilihan")

    def test_majemuk_setara_tetapi_dengan_koma(self):
        hasil = self.analisis("Aku makan, tetapi dia tidur.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_setara")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "pertentangan")

    def test_koma_majemuk_hanya_diizinkan_sebelum_konjungsi(self):
        diterima = self.analisis("Aku makan, dan dia tidur.")
        self.assertEqual(diterima["status"], "cocok")
        self.assertEqual(diterima["pola"], "MAJEMUK")

        for teks in (
            "Aku, makan dan dia tidur.",
            "Aku makan dan, dia tidur.",
            "Aku makan dan dia, tidur.",
            "Aku tidur, karena aku sakit,.",
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertNotEqual(hasil["status"], "cocok")
                self.assertIsNone(hasil["pola"])

    def test_majemuk_bertingkat_sebab(self):
        hasil = self.analisis("Aku tidur karena aku sakit.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_bertingkat")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "utama")
        self.assertEqual(hasil["klausa"][1]["hubungan"], "sebab")

    def test_majemuk_bertingkat_syarat_jika(self):
        hasil = self.analisis("Jika kamu datang, aku pergi.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_bertingkat")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "syarat")

    def test_majemuk_bertingkat_syarat_kalau(self):
        hasil = self.analisis("Kalau kamu datang, aku pergi.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_bertingkat")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "syarat")

    def test_konjungsi_tanpa_dua_klausa_tidak_dipaksakan_cocok(self):
        hasil = self.analisis("Aku makan dan.")
        self.assertNotEqual(hasil["status"], "cocok")
        self.assertIsNone(hasil["pola"])

    def test_input_bukan_urutan_ditolak(self):
        with self.assertRaises(TypeError):
            parse("Aku tidur.")

    def test_item_bukan_mapping_ditolak(self):
        with self.assertRaises(TypeError):
            parse([None])


    def test_konstruksi_pasif_dengan_agen_eksplisit(self):
        hasil = self.analisis("Surat ditulis oleh aku.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-A")
        self.assertEqual(hasil["suara"], "pasif")
        self.assertEqual([bagian["fungsi"] for bagian in hasil["unsur"]], ["S", "P", "A"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["tulis"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["aku"])

    def test_konstruksi_pasif_tanpa_agen_belum_didukung_penuh(self):
        hasil = self.analisis("Surat ditulis.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNone(hasil["pola"])
        self.assertIn("agen eksplisit", hasil["alasan"])

    def test_pola_ksp_dengan_keterangan_depan(self):
        hasil = self.analisis("Di rumah aku tidur.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "K-S-P")
        self.assertEqual([bagian["fungsi"] for bagian in hasil["unsur"]], ["K", "S", "P"])
        self.assertEqual(hasil["unsur"][0]["lemma"], ["di", "rumah"])

        batas = self.analisis("Di rumah aku tidur buku.")
        self.assertEqual(batas["status"], "sebagian")
        self.assertIsNone(batas["pola"])
        self.assertNotIn("O", [bagian["fungsi"] for bagian in batas["unsur"]])


    def test_verba_modal_dengan_pelengkap_verbal(self):
        contoh = (
            "Aku ingin tidur.",
            "Aku mau makan.",
            "Aku bisa membaca.",
            "Aku harus pergi.",
            "Kamu boleh pergi.",
            "Aku hendak pergi.",
            "Aku perlu tidur.",
        )
        for teks in contoh:
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-Pel")
                self.assertEqual(hasil["unsur"][1]["fungsi"], "P")
                self.assertEqual(hasil["unsur"][2]["fungsi"], "Pel")
                self.assertEqual(hasil["unsur"][2]["pos"], ["verba"])

    def test_verba_modal_dengan_pelengkap_verbal_dan_objek(self):
        hasil = self.analisis("Aku ingin menyampaikan sesuatu.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-Pel-O")
        self.assertEqual([bagian["fungsi"] for bagian in hasil["unsur"]], ["S", "P", "Pel", "O"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["sampai"])
        self.assertEqual(hasil["unsur"][2]["kata"], ["menyampaikan"])
        self.assertEqual(hasil["unsur"][3]["lemma"], ["suatu"])
        self.assertEqual(hasil["unsur"][3]["kata"], ["sesuatu"])
        self.assertEqual(hasil["unsur"][3]["pos"], ["pronomina"])

    def test_verba_suka_dengan_pelengkap_verbal(self):
        for teks in ("Aku suka menyendiri.", "Aku tidak suka menyendiri."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-Pel")
                self.assertEqual(hasil["unsur"][1]["lemma"][-1], "suka")
                self.assertEqual(hasil["unsur"][2]["fungsi"], "Pel")
                self.assertEqual(hasil["unsur"][2]["lemma"], ["sendiri"])
                self.assertEqual(hasil["unsur"][2]["kata"], ["menyendiri"])

        nominal = self.analisis("Aku suka kopi.")
        self.assertEqual(nominal["status"], "cocok")
        self.assertEqual(nominal["pola"], "S-P-O")

    def test_verba_modal_dengan_pelengkap_verbal_dan_keterangan(self):
        hasil = self.analisis("anda harus menjemputku di rumah")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-Pel-K")
        self.assertEqual([bagian["fungsi"] for bagian in hasil["unsur"]], ["S", "P", "Pel", "K"])
        self.assertEqual(hasil["unsur"][0]["lemma"], ["anda"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["harus"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["jemput"])
        self.assertEqual(hasil["unsur"][2]["kata"], ["menjemputku"])
        self.assertEqual(hasil["unsur"][3]["lemma"], ["di", "rumah"])

    def test_verba_modal_dengan_pelengkap_nominal_yang_didukung(self):
        for teks, modal in (
            ("Aku ingin buku.", "ingin"),
            ("Aku mau buku.", "mau"),
            ("Aku perlu buku.", "perlu"),
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-Pel")
                self.assertEqual(hasil["unsur"][1]["lemma"], [modal])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "Pel")
                self.assertEqual(hasil["unsur"][2]["pos"], ["nomina"])

    def test_verba_modal_tidak_dipaksakan_menjadi_objek(self):
        for teks in (
            "Aku ingin.", "Aku mau.", "Aku bisa.", "Aku harus.",
            "Aku perlu.", "Aku boleh.", "Aku hendak.",
            "Aku bisa buku.", "Aku harus xyz.",
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertNotEqual(hasil["status"], "cocok")
                self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_negasi_modal_tetap_menjadi_bagian_predikat(self):
        hasil = self.analisis("Aku tidak bisa membaca.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-Pel")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["tidak", "bisa"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["baca"])


    def test_hirup_transitif_dengan_objek_nomina_kamus(self):
        for teks in ("Aku hirup angin.", "Aku menghirup angin."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-O")
                self.assertEqual(hasil["unsur"][1]["lemma"], ["hirup"])
                self.assertEqual(hasil["unsur"][2]["fungsi"], "O")
                self.assertEqual(hasil["unsur"][2]["lemma"], ["angin"])

    def test_hirup_tidak_menerima_objek_unknown(self):
        hasil = self.analisis("Aku menghirup xyz.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_hirup_tanpa_objek_tetap_hanya_pola_sp(self):
        hasil = self.analisis("Aku menghirup.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])


    def test_pertanyaan_objek_depan_apa_yang_subjek_predikat(self):
        hasil = self.analisis("Apa yang aku minum?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_objek")
        self.assertEqual(hasil["pola"], "O-S-P")
        self.assertEqual([bagian["fungsi"] for bagian in hasil["unsur"]], ["O", "S", "P"])
        self.assertEqual(hasil["unsur"][0]["lemma"], ["apa"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["aku"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["minum"])

    def test_pertanyaan_objek_depan_tidak_mengizinkan_predikat_intransitif(self):
        hasil = self.analisis("Apa yang aku tidur?")
        self.assertNotEqual(hasil["status"], "cocok")
        self.assertNotIn("O", [bagian["fungsi"] for bagian in hasil["unsur"]])

    def test_pertanyaan_objek_bentuk_apa_di_belakang_tetap_didukung(self):
        hasil = self.analisis("Kamu baca apa?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_objek")
        self.assertEqual(hasil["pola"], "S-P-O")
        self.assertEqual(hasil["unsur"][-1]["lemma"], ["apa"])

    def test_pertanyaan_objek_di_dalam_pelengkap_verba_modal(self):
        hasil = self.analisis("Kamu mau makan apa?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_objek")
        self.assertEqual(hasil["pola"], "S-P-Pel-O")
        self.assertEqual(
            [bagian["fungsi"] for bagian in hasil["unsur"]],
            ["S", "P", "Pel", "O"],
        )
        self.assertEqual(hasil["unsur"][0]["lemma"], ["kamu"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["mau"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["makan"])
        self.assertEqual(hasil["unsur"][3]["lemma"], ["apa"])

    def test_pertanyaan_pelengkap_verba_modal(self):
        hasil = self.analisis("Aku ingin apa?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_pelengkap")
        self.assertEqual(hasil["pola"], "S-P-Pel")
        self.assertEqual(
            [bagian["fungsi"] for bagian in hasil["unsur"]],
            ["S", "P", "Pel"],
        )
        self.assertEqual(hasil["unsur"][1]["lemma"], ["ingin"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["apa"])

    def test_klausa_syarat_di_belakang_klausa_utama(self):
        for teks in (
            "Aku percaya kamu kalau kau makan nasi.",
            "Aku percaya kamu, kalau kau makan nasi.",
        ):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["jenis_kalimat"], "majemuk_bertingkat")
                self.assertEqual(hasil["klausa"][0]["hubungan"], "syarat")
                self.assertEqual(hasil["klausa"][0]["unsur"][0]["lemma"], ["kau"])
                self.assertEqual(hasil["klausa"][0]["unsur"][1]["lemma"], ["makan"])
                self.assertEqual(hasil["klausa"][0]["unsur"][2]["lemma"], ["nasi"])
                self.assertEqual(hasil["klausa"][1]["hubungan"], "utama")
                self.assertEqual(hasil["klausa"][1]["unsur"][0]["lemma"], ["aku"])
                self.assertEqual(hasil["klausa"][1]["unsur"][1]["lemma"], ["percaya"])
                self.assertEqual(hasil["klausa"][1]["unsur"][2]["lemma"], ["kamu"])

    def test_larangan_dengan_frasa_preposisional_bertingkat(self):
        hasil = self.analisis("jangan menyanyi di dekat ku")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "larangan")
        self.assertEqual(hasil["pola"], "P-K")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["jangan", "nyanyi"])
        self.assertEqual(hasil["unsur"][1]["fungsi"], "K")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["di", "dekat", "ku"])

    def test_larangan_dengan_interjeksi_pembuka_dan_keterangan_tujuan(self):
        hasil = self.analisis("hei jangan main ke hutan")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "larangan")
        self.assertEqual(hasil["pola"], "P-K")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["jangan", "main"])
        self.assertEqual(hasil["unsur"][1]["fungsi"], "K")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["ke", "hutan"])



    def test_hubungan_hasil_jadi_dengan_larangan_keadaan(self):
        hasil = self.analisis("aku cinta kamu, jadi jangan sedih ya")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "majemuk_bertingkat")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "akibat")
        self.assertEqual(hasil["klausa"][0]["unsur"][0]["lemma"], ["aku"])
        self.assertEqual(hasil["klausa"][0]["unsur"][1]["lemma"], ["cinta"])
        self.assertEqual(hasil["klausa"][0]["unsur"][2]["lemma"], ["kamu"])
        self.assertEqual(hasil["klausa"][1]["jenis_kalimat"], "larangan")
        self.assertEqual(hasil["klausa"][1]["unsur"][0]["lemma"], ["jangan", "sedih", "ya"])


    def test_perbandingan_pilihan_daripada_lebih_baik(self):
        hasil = self.analisis("daripada makan, lebih baik minum")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "PERBANDINGAN-PILIHAN")
        self.assertEqual(hasil["klausa"][0]["hubungan"], "perbandingan")
        self.assertEqual(hasil["klausa"][0]["unsur"][0]["lemma"], ["makan"])
        self.assertEqual(hasil["klausa"][1]["unsur"][0]["lemma"], ["lebih", "baik", "minum"])

    def test_metadata_sintaksis_turunan_tidak_diambil_dari_pola(self):
        aktif = self.analisis("Aku menerbangkan orang.")
        self.assertEqual(aktif["status"], "cocok")
        self.assertEqual(aktif["pola"], "S-P-O")
        pasif = self.analisis("Orang diterbangkan oleh aku.")
        self.assertEqual(pasif["status"], "cocok")
        self.assertEqual(pasif["suara"], "pasif")
        berjumpa = self.analisis("Aku berjumpa dengan teman.")
        self.assertEqual(berjumpa["status"], "cocok")
        self.assertEqual(berjumpa["pola"], "S-P-K")

    def test_frasa_subjek_dengan_nomina_berurutan_dan_predikat_adjektiva(self):
        hasil = self.analisis("Hasil iklan membingungkan.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual(hasil["unsur"][0]["fungsi"], "S")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["hasil", "iklan"])
        self.assertEqual(hasil["unsur"][1]["fungsi"], "P")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["bingung"])

    def test_frasa_nominal_berurutan_dengan_penunjuk(self):
        hasil = self.analisis("Buku cerita itu bagus.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P")
        self.assertEqual(hasil["unsur"][0]["lemma"], ["buku", "cerita", "itu"])


    def test_pertanyaan_tindakan_dengan_batasan_setelah_dan_objek_acuan(self):
        hasil = self.analisis("Apa yang aku lakukan setelah makan nasi?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_predikat_setelah")
        keterangan = hasil["unsur"][2]
        self.assertEqual(keterangan["lemma"], ["setelah", "makan", "nasi"])
        self.assertEqual(keterangan["pos"], ["konjungsi", "verba", "nomina"])

    def test_pertanyaan_tindakan_dengan_batasan_setelah(self):
        hasil = self.analisis("Apa yang aku lakukan setelah makan?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_predikat_setelah")
        self.assertEqual(hasil["pola"], "S-P-K")
        self.assertEqual(
            [unsur["fungsi"] for unsur in hasil["unsur"]],
            ["S", "P", "K"],
        )
        self.assertEqual(hasil["unsur"][0]["lemma"], ["aku"])
        self.assertEqual(hasil["unsur"][1]["lemma"], ["laku"])
        self.assertEqual(hasil["unsur"][2]["lemma"], ["setelah", "makan"])

    def test_pertanyaan_tindakan_dengan_batasan_sebelum(self):
        hasil = self.analisis("Apa yang aku lakukan sebelum mandi?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_predikat_sebelum")
        self.assertEqual(hasil["pola"], "S-P-K")
        self.assertEqual(hasil["unsur"][2]["lemma"], ["sebelum", "mandi"])

    def test_pertanyaan_apa_kabar_dikenali_sebagai_pertanyaan_keadaan(self):
        hasil = self.analisis("Apa kabar?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_kabar")

    def test_pertanyaan_siapa_namamu_dikenali_dengan_klitik_mu(self):
        hasil = self.analisis("Siapa namamu?")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["jenis_kalimat"], "pertanyaan_identitas")
        self.assertEqual(hasil["unsur"][1]["lemma"], ["nama"])

    def test_preposisi_dan_nomina_yang_ditulis_menempel_dikenali(self):
        for teks in ("Aku tidur dirumah.", "Aku tidur di rumah."):
            with self.subTest(teks=teks):
                hasil = self.analisis(teks)
                self.assertEqual(hasil["status"], "cocok")
                self.assertEqual(hasil["pola"], "S-P-K")
                self.assertEqual(hasil["unsur"][2]["lemma"], ["di", "rumah"])



    def test_kepada_dikenali_sebagai_preposisi_utuh(self):
        hasil = self.analisis("Ibu memberikan buku kepada anak.")
        self.assertEqual(hasil["status"], "cocok")
        self.assertEqual(hasil["pola"], "S-P-O-K")
        unsur = {bagian["fungsi"]: bagian for bagian in hasil["unsur"]}
        self.assertEqual(unsur["K"]["lemma"][0], "kepada")
        self.assertEqual(unsur["K"]["pos"][0], "preposisi")


if __name__ == "__main__":
    unittest.main()
