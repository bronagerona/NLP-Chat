import unittest

from main import muat_kamus, muat_record_kamus
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


KAMUS = muat_kamus()
RECORD_KAMUS = muat_record_kamus()


class SemanticInterpreterTests(unittest.TestCase):
    def makna(self, teks):
        return interpretasi_semantik(parse_teks(teks, KAMUS), RECORD_KAMUS)

    def test_pernyataan_transitif_menghasilkan_pelaku_tindakan_objek(self):
        hasil = self.makna("Aku baca buku.")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["pelaku"]["lemma"], ["aku"])
        self.assertEqual(makna["pelaku"]["makna"], ["Kata ganti diri orang pertama tunggal dalam percakapan akrab."])
        self.assertEqual(makna["predikat"]["lemma"], ["baca"])
        self.assertEqual(makna["predikat"]["kata"], ["baca"])
        self.assertEqual(makna["predikat"]["kategori"], "tindakan")
        self.assertEqual(makna["predikat"]["makna"], ["Melihat dan memahami tulisan atau teks."])
        self.assertEqual(makna["objek"]["lemma"], ["buku"])

    def test_predikat_turunan_mempertahankan_bentuk_asli_dan_lemma(self):
        hasil = self.makna("Aku membaca buku.")
        self.assertEqual(hasil["status"], "lengkap")
        predikat = hasil["makna"]["predikat"]
        self.assertEqual(predikat["lemma"], ["baca"])
        self.assertEqual(predikat["kata"], ["membaca"])

    def test_predikat_adjektiva_diklasifikasikan_sebagai_keadaan(self):
        hasil = self.makna("Buku itu bagus.")
        self.assertEqual(hasil["makna"]["predikat"]["kategori"], "keadaan")
        self.assertEqual(hasil["makna"]["pelaku"]["lemma"], ["buku", "itu"])

    def test_penanda_aspek_dipisahkan_dari_inti_predikat(self):
        for teks, aspek, lemma in (
            ("Ibu sedang makan.", ["sedang"], ["makan"]),
            ("Ibu sedang tidur.", ["sedang"], ["tidur"]),
        ):
            with self.subTest(teks=teks):
                predikat = self.makna(teks)["makna"]["predikat"]
                self.assertEqual(predikat["lemma"], lemma)
                self.assertEqual(predikat["aspek"], aspek)
                self.assertEqual(predikat["kategori"], "tindakan")

    def test_negasi_dan_aspek_dicatat_terpisah(self):
        predikat = self.makna("Ibu tidak sedang makan.")["makna"]["predikat"]
        self.assertEqual(predikat["lemma"], ["makan"])
        self.assertEqual(predikat["negasi"], ["tidak"])
        self.assertEqual(predikat["aspek"], ["sedang"])
        self.assertEqual(predikat["polaritas"], "negatif")

    def test_pertanyaan_predikat_menandai_target_predikat(self):
        hasil = self.makna("Ibu sedang apa?")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["jenis"], "pertanyaan")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "predikat")
        self.assertEqual(hasil["makna"]["predikat"]["aspek"], ["sedang"])
        self.assertEqual(hasil["makna"]["predikat"]["lemma"], [])


    def test_negasi_tidak_dicatat_eksplisit(self):
        hasil = self.makna("Aku tidak makan.")
        predikat = hasil["makna"]["predikat"]
        self.assertEqual(predikat["lemma"], ["makan"])
        self.assertEqual(predikat["polaritas"], "negatif")
        self.assertEqual(predikat["negasi"], ["tidak"])

    def test_negasi_belum_dicatat_eksplisit(self):
        predikat = self.makna("Aku belum makan.")["makna"]["predikat"]
        self.assertEqual(predikat["polaritas"], "negatif")
        self.assertEqual(predikat["negasi"], ["belum"])

    def test_negasi_nominal_bukan(self):
        predikat = self.makna("Dia bukan guru.")["makna"]["predikat"]
        self.assertEqual(predikat["kategori"], "identitas")
        self.assertEqual(predikat["negasi"], ["bukan"])

    def test_keterangan_tempat(self):
        hasil = self.makna("Aku tidur di rumah.")
        self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "tempat")
        self.assertEqual(hasil["makna"]["keterangan"][0]["lemma"], ["di", "rumah"])

    def test_keterangan_waktu(self):
        hasil = self.makna("Aku pergi sekarang.")
        self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "waktu")

    def test_pronomina_tidak_ditebak_rujukannya(self):
        hasil = self.makna("Dia tidur.")
        pelaku = hasil["makna"]["pelaku"]
        self.assertEqual(pelaku["jenis"], "rujukan_pronominal")
        self.assertEqual(pelaku["status_rujukan"], "belum_ditentukan")

    def test_pertanyaan_subjek_yang_menandai_target_pelaku_dan_frame(self):
        hasil = self.makna("Siapa yang baca buku?")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "pertanyaan")
        self.assertEqual(makna["target_pertanyaan"], "pelaku")
        self.assertEqual(makna["pelaku"]["lemma"], ["siapa"])
        self.assertEqual(makna["predikat"]["lemma"], ["baca"])
        self.assertEqual(makna["objek"]["lemma"], ["buku"])

    def test_pertanyaan_objek_menandai_target(self):
        hasil = self.makna("Kamu baca apa?")
        self.assertEqual(hasil["makna"]["jenis"], "pertanyaan")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "objek")
        self.assertEqual(hasil["makna"]["objek"]["lemma"], ["apa"])

    def test_pertanyaan_berapa_menandai_target_jumlah(self):
        hasil = self.makna("Kamu punya berapa buku?")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "jumlah")
        self.assertEqual(hasil["makna"]["kuantitas"], {
            "penanda": "berapa", "nomina": ["buku"]
        })
        self.assertEqual(hasil["makna"]["objek"]["lemma"], ["berapa", "buku"])

    def test_pertanyaan_bila_menandai_target_waktu(self):
        hasil = self.makna("Bila kamu datang?")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "waktu")
        self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "waktu")

    def test_pertanyaan_alasan_menandai_target_dan_jenis_keterangan(self):
        for teks in ("Mengapa kamu tidur?", "Kenapa kamu tidur?"):
            with self.subTest(teks=teks):
                hasil = self.makna(teks)
                self.assertEqual(hasil["status"], "lengkap")
                self.assertEqual(hasil["makna"]["target_pertanyaan"], "alasan")
                self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "alasan")

    def test_pertanyaan_cara_menandai_target(self):
        hasil = self.makna("Bagaimana kamu pergi?")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "cara")
        self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "cara")

    def test_pertanyaan_mana_menandai_lokasi_tujuan_dan_asal(self):
        contoh = (
            ("Di mana kamu tidur?", "lokasi", "tempat"),
            ("Ke mana kamu pergi?", "tujuan", "tujuan"),
            ("Dari mana kamu datang?", "asal", "asal"),
        )
        for teks, target, jenis in contoh:
            with self.subTest(teks=teks):
                hasil = self.makna(teks)
                self.assertEqual(hasil["status"], "lengkap")
                self.assertEqual(hasil["makna"]["target_pertanyaan"], target)
                self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], jenis)

    def test_pertanyaan_waktu_menandai_target(self):
        hasil = self.makna("Kapan dia pergi?")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "waktu")
        self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "waktu")

    def test_pertanyaan_waktu_kapan_di_akhir_menandai_target(self):
        hasil = self.makna("Aku datang kapan?")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["target_pertanyaan"], "waktu")
        self.assertEqual(hasil["makna"]["keterangan"][0]["jenis"], "waktu")
        self.assertEqual(hasil["makna"]["keterangan"][0]["lemma"], ["kapan"])

    def test_larangan_dicatat_sebagai_perintah(self):
        hasil = self.makna("Jangan makan!")
        self.assertEqual(hasil["makna"]["jenis"], "perintah")
        self.assertEqual(hasil["makna"]["jenis_perintah"], "larangan")
        self.assertEqual(hasil["makna"]["predikat"]["polaritas"], "larangan")

    def test_permintaan_tolong_tanpa_tanda_seru_mempertahankan_semua_peran(self):
        hasil = self.makna("tolong jemput aku di rumah")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "perintah")
        self.assertEqual(makna["jenis_perintah"], "permintaan")
        self.assertEqual(makna["objek"]["lemma"], ["aku"])
        self.assertEqual(makna["keterangan"][0]["jenis"], "tempat")
        self.assertEqual(makna["keterangan"][0]["lemma"], ["di", "rumah"])

    def test_perintah_menggunakan_subjek_tersirat(self):
        hasil = self.makna("Baca buku!")
        self.assertEqual(hasil["makna"]["pelaku"]["jenis"], "subjek_tersirat")
        self.assertEqual(hasil["makna"]["objek"]["lemma"], ["buku"])

    def test_kalimat_majemuk_mempertahankan_hubungan(self):
        hasil = self.makna("Aku makan, tetapi dia tidur.")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "hubungan_antarklausa")
        self.assertEqual(makna["hubungan"][0]["hubungan"], "pertentangan")
        self.assertEqual(makna["hubungan"][0]["makna"]["predikat"]["lemma"], ["makan"])
        self.assertEqual(makna["hubungan"][1]["makna"]["predikat"]["lemma"], ["tidur"])

    def test_majemuk_dan_mewarisi_pelaku_dalam_semantik(self):
        hasil = self.makna("Aku naik ke gunung dan makan daging.")
        self.assertEqual(hasil["status"], "lengkap")
        hubungan = hasil["makna"]["hubungan"]
        self.assertEqual(hubungan[0]["makna"]["pelaku"]["lemma"], ["aku"])
        self.assertEqual(hubungan[1]["makna"]["pelaku"]["lemma"], ["aku"])
        self.assertTrue(hubungan[1]["subjek_tersirat"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["lemma"], ["makan"])
        self.assertEqual(hubungan[1]["makna"]["objek"]["lemma"], ["daging"])

    def test_kalimat_majemuk_urutan_waktu_mempertahankan_kedua_tindakan(self):
        for konjungsi in ("lalu", "kemudian"):
            with self.subTest(konjungsi=konjungsi):
                hasil = self.makna(f"Saya makan nasi {konjungsi} saya mandi.")
                self.assertEqual(hasil["status"], "lengkap")
                makna = hasil["makna"]
                self.assertEqual(makna["jenis"], "hubungan_antarklausa")
                self.assertEqual(makna["hubungan"][0]["hubungan"], "urutan_waktu")
                self.assertEqual(makna["hubungan"][0]["makna"]["predikat"]["lemma"], ["makan"])
                self.assertEqual(makna["hubungan"][1]["makna"]["predikat"]["lemma"], ["mandi"])

    def test_kalimat_majemuk_urutan_waktu_mewarisi_subjek_tersirat(self):
        hasil = self.makna("Mereka minum air kemudian makan nasi.")
        self.assertEqual(hasil["status"], "lengkap")
        hubungan = hasil["makna"]["hubungan"]
        self.assertEqual(hubungan[0]["makna"]["pelaku"]["lemma"], ["mereka"])
        self.assertEqual(hubungan[1]["makna"]["pelaku"]["lemma"], ["mereka"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["lemma"], ["makan"])
        self.assertEqual(hubungan[1]["makna"]["objek"]["lemma"], ["nasi"])

    def test_klausa_syarat_di_belakang_dinormalisasi_ke_frame_kondisi_utama(self):
        hasil = self.makna("Aku percaya kamu kalau kau makan nasi.")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["jenis"], "hubungan_antarklausa")
        hubungan = hasil["makna"]["hubungan"]
        self.assertEqual(hubungan[0]["hubungan"], "syarat")
        self.assertEqual(hubungan[0]["makna"]["pelaku"]["lemma"], ["kau"])
        self.assertEqual(hubungan[0]["makna"]["predikat"]["lemma"], ["makan"])
        self.assertEqual(hubungan[0]["makna"]["objek"]["lemma"], ["nasi"])
        self.assertEqual(hubungan[1]["hubungan"], "utama")
        self.assertEqual(hubungan[1]["makna"]["pelaku"]["lemma"], ["aku"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["lemma"], ["percaya"])
        self.assertEqual(hubungan[1]["makna"]["objek"]["lemma"], ["kamu"])

    def test_parser_sebagian_tidak_dinaikkan_menjadi_lengkap(self):
        hasil = self.makna("Aku makan mayur.")
        self.assertEqual(hasil["status"], "sebagian")
        self.assertIsNotNone(hasil["alasan"])

    def test_parser_tidak_cocok_tidak_menghasilkan_makna(self):
        hasil = interpretasi_semantik({
            "status": "tidak_cocok", "pola": None,
            "jenis_kalimat": "deklaratif", "unsur": [],
            "alasan": "Tidak ada struktur.",
        })
        self.assertEqual(hasil["status"], "tidak_tersedia")
        self.assertIsNone(hasil["makna"])

    def test_gold_matrix_positif_negatif_parsial_unknown_dan_rujukan(self):
        kasus = (
            ("Aku baca buku.", "lengkap"),
            ("Aku tidak makan.", "lengkap"),
            ("Aku makan mayur.", "sebagian"),
            ("!!!", "tidak_tersedia"),
            ("Dia tidur.", "lengkap"),
        )
        for teks, status in kasus:
            with self.subTest(teks=teks):
                self.assertEqual(self.makna(teks)["status"], status)

        negatif = self.makna("Aku tidak makan.")["makna"]["predikat"]
        self.assertEqual(negatif["polaritas"], "negatif")
        self.assertEqual(negatif["makna"], ["Memasukkan makanan ke dalam tubuh melalui mulut untuk memperoleh tenaga."])

        parsial = self.makna("Aku makan mayur.")
        self.assertIn("mayur", str(parsial["alasan"]))

        rujukan = self.makna("Dia tidur.")["makna"]["pelaku"]
        self.assertEqual(rujukan["status_rujukan"], "belum_ditentukan")

    def test_makna_null_tidak_ditebak_oleh_semantic_interpreter(self):
        records = dict(RECORD_KAMUS)
        records["baca"] = {"lemma": "baca", "pos": "verba", "makna": None}
        parser = parse_teks("Aku baca buku.", KAMUS)
        hasil = interpretasi_semantik(parser, records)
        self.assertEqual(hasil["makna"]["predikat"]["makna"], [None])

    def test_input_invalid_ditolak(self):
        with self.assertRaises(TypeError):
            interpretasi_semantik("bukan mapping")


    def test_pasif_dinormalisasi_ke_peran_pelaku_dan_objek(self):
        hasil = self.makna("Surat ditulis oleh aku.")
        makna = hasil["makna"]
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(makna["suara"], "pasif")
        self.assertEqual(makna["pelaku"]["lemma"], ["aku"])
        self.assertEqual(makna["predikat"]["lemma"], ["tulis"])
        self.assertEqual(makna["objek"]["lemma"], ["surat"])

    def test_keterangan_depan_menghasilkan_frame_semantik_setara(self):
        awal = self.makna("Aku tidur di rumah.")
        depan = self.makna("Di rumah aku tidur.")
        self.assertEqual(awal["status"], "lengkap")
        self.assertEqual(depan["status"], "lengkap")
        self.assertEqual(depan["makna"]["pelaku"]["lemma"], ["aku"])
        self.assertEqual(depan["makna"]["predikat"]["lemma"], ["tidur"])
        self.assertEqual(depan["makna"]["keterangan"][0]["jenis"], "tempat")
        self.assertEqual(awal["makna"]["pelaku"]["lemma"], depan["makna"]["pelaku"]["lemma"])
        self.assertEqual(awal["makna"]["predikat"]["lemma"], depan["makna"]["predikat"]["lemma"])
        self.assertEqual(awal["makna"]["keterangan"][0]["lemma"], depan["makna"]["keterangan"][0]["lemma"])
        self.assertEqual(awal["makna"]["keterangan"][0]["jenis"], depan["makna"]["keterangan"][0]["jenis"])


    def test_modal_pelengkap_verbal_dengan_enklitik_dan_keterangan_tempat(self):
        hasil = self.makna("anda harus menjemputku di rumah")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["pelaku"]["lemma"], ["anda"])
        self.assertEqual(makna["predikat"]["lemma"], ["harus"])
        self.assertEqual(makna["pelengkap"]["lemma"], ["jemput"])
        self.assertEqual(makna["pelengkap"]["kata"], ["menjemputku"])
        self.assertEqual(makna["keterangan"][0]["jenis"], "tempat")
        self.assertEqual(makna["keterangan"][0]["lemma"], ["di", "rumah"])

    def test_pelengkap_verbal_modal_dibedakan_dari_entitas_nominal(self):
        hasil = self.makna("Aku ingin tidur.")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["predikat"]["lemma"], ["ingin"])
        self.assertEqual(makna["pelengkap"]["lemma"], ["tidur"])
        self.assertEqual(makna["pelengkap"]["jenis"], "pelengkap_verbal")
        self.assertEqual(makna["pelengkap"]["status_rujukan"], "bukan_rujukan")


    def test_pertanyaan_objek_depan_menghasilkan_frame_semantik_objek(self):
        hasil = self.makna("Apa yang aku minum?")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "pertanyaan")
        self.assertEqual(makna["target_pertanyaan"], "objek")
        self.assertEqual(makna["pelaku"]["lemma"], ["aku"])
        self.assertEqual(makna["predikat"]["lemma"], ["minum"])
        self.assertEqual(makna["objek"]["lemma"], ["apa"])

    def test_pertanyaan_pelengkap_menghasilkan_target_semantik_pelengkap(self):
        hasil = self.makna("Aku ingin apa?")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "pertanyaan")
        self.assertEqual(makna["target_pertanyaan"], "pelengkap")
        self.assertEqual(makna["pelaku"]["lemma"], ["aku"])
        self.assertEqual(makna["predikat"]["lemma"], ["ingin"])
        self.assertEqual(makna["pelengkap"]["lemma"], ["apa"])

    def test_larangan_dengan_frasa_preposisional_bertingkat_membentuk_lokasi(self):
        hasil = self.makna("jangan menyanyi di dekat ku")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis_perintah"], "larangan")
        self.assertEqual(makna["predikat"]["lemma"], ["nyanyi"])
        self.assertEqual(makna["keterangan"][0]["jenis"], "tempat")
        self.assertEqual(makna["keterangan"][0]["lemma"], ["di", "dekat", "ku"])

    def test_larangan_dengan_interjeksi_dan_tujuan_membentuk_frame_lengkap(self):
        hasil = self.makna("hei jangan main ke hutan")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "perintah")
        self.assertEqual(makna["jenis_perintah"], "larangan")
        self.assertEqual(makna["predikat"]["lemma"], ["main"])
        self.assertEqual(makna["predikat"]["polaritas"], "larangan")
        self.assertEqual(makna["pelaku"]["jenis"], "subjek_tersirat")
        self.assertEqual(makna["keterangan"][0]["jenis"], "tujuan")
        self.assertEqual(makna["keterangan"][0]["lemma"], ["ke", "hutan"])



    def test_jadi_menghubungkan_pernyataan_dengan_larangan_keadaan(self):
        hasil = self.makna("aku cinta kamu, jadi jangan sedih ya")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["jenis"], "hubungan_antarklausa")
        hubungan = hasil["makna"]["hubungan"]
        self.assertEqual(hubungan[0]["hubungan"], "akibat")
        self.assertEqual(hubungan[0]["makna"]["predikat"]["lemma"], ["cinta"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["lemma"], ["sedih", "ya"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["negasi"], ["jangan"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["polaritas"], "larangan")


    def test_perbandingan_pilihan_membentuk_hubungan_semantik(self):
        hasil = self.makna("daripada makan, lebih baik minum")
        self.assertEqual(hasil["status"], "lengkap")
        self.assertEqual(hasil["makna"]["jenis"], "hubungan_antarklausa")
        hubungan = hasil["makna"]["hubungan"]
        self.assertEqual(hubungan[0]["hubungan"], "perbandingan")
        self.assertEqual(hubungan[0]["makna"]["predikat"]["lemma"], ["makan"])
        self.assertEqual(hubungan[1]["makna"]["predikat"]["lemma"], ["lebih", "baik", "minum"])


    def test_pertanyaan_tindakan_setelah_membentuk_batasan_temporal(self):
        hasil = self.makna("Apa yang aku lakukan setelah makan?")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "pertanyaan")
        self.assertEqual(makna["target_pertanyaan"], "predikat")
        self.assertEqual(makna["pelaku"]["lemma"], ["aku"])
        self.assertEqual(
            makna["batasan_temporal"],
            {
                "relasi": "setelah",
                "acuan": {"lemma": ["makan"], "kata": ["makan"]},
            },
        )


    def test_pertanyaan_tindakan_sebelum_membentuk_batasan_temporal(self):
        hasil = self.makna("Apa yang aku lakukan sebelum mandi?")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "pertanyaan")
        self.assertEqual(makna["target_pertanyaan"], "predikat")
        self.assertEqual(
            makna["batasan_temporal"],
            {
                "relasi": "sebelum",
                "acuan": {"lemma": ["mandi"], "kata": ["mandi"]},
            },
        )
    def test_pertanyaan_objek_pada_pelengkap_modal_menargetkan_verba_pelengkap(self):
        hasil = self.makna("Kamu mau makan apa?")
        self.assertEqual(hasil["status"], "lengkap")
        makna = hasil["makna"]
        self.assertEqual(makna["jenis"], "pertanyaan")
        self.assertEqual(makna["target_pertanyaan"], "objek")
        self.assertEqual(makna["predikat"]["lemma"], ["makan"])
        self.assertEqual(makna["modal"]["lemma"], ["mau"])
        self.assertEqual(makna["pelengkap"]["lemma"], ["makan"])
        self.assertEqual(makna["objek"]["lemma"], ["apa"])



if __name__ == "__main__":
    unittest.main()
