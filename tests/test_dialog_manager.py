import unittest

from src.dialog_manager import konteks_baru, kelola_dialog, reset_konteks


def semantik(pelaku=None, predikat=None, objek=None, status="lengkap"):
    return {
        "status": status,
        "makna": {
            "jenis": "pernyataan",
            "pelaku": pelaku,
            "predikat": predikat or {"lemma": ["makan"], "kategori": "tindakan", "polaritas": "positif", "negasi": []},
            "objek": objek,
            "pelengkap": None,
            "keterangan": [],
        },
    }


class TestDialogManager(unittest.TestCase):
    def test_konteks_baru(self):
        self.assertEqual(konteks_baru(), {
            "giliran": 0, "riwayat": [], "rujukan_aktif": None,
            "topik_aktif": None, "intent_terakhir": None, "fakta": [],
        })

    def test_menyimpan_fakta_pernyataan_dengan_provenance(self):
        hasil = kelola_dialog(konteks_baru(), "Aku tidur di rumah.", {
            "status": "lengkap",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {"jenis": "entitas_nominal", "lemma": ["aku"], "kata": ["Aku"]},
                "predikat": {"lemma": ["tidur"], "polaritas": "positif", "negasi": []},
                "objek": None, "pelengkap": None,
                "keterangan": [{"jenis": "tempat", "lemma": ["di", "rumah"], "kata": ["di", "rumah"]}],
            },
        })
        fakta = hasil["fakta_tersedia"]
        self.assertEqual(len(fakta), 1)
        self.assertEqual(fakta[0]["fact_id"], "turn-1")
        self.assertEqual(fakta[0]["proposition"]["predicate"]["lemma"], ["tidur"])
        self.assertEqual(fakta[0]["proposition"]["adjuncts"][0]["relation"], "lokasi")
        self.assertEqual(fakta[0]["provenance"]["source"], "klaim_pembicara")

    def test_tidak_menyimpan_pertanyaan_perintah_negasi_atau_frame_parsial(self):
        konteks = konteks_baru()
        contoh = [
            {"status": "lengkap", "makna": {"jenis": "pertanyaan"}},
            {"status": "lengkap", "makna": {"jenis": "perintah"}},
            {"status": "sebagian", "makna": {"jenis": "pernyataan"}},
            {"status": "lengkap", "makna": {"jenis": "pernyataan", "predikat": {
                "lemma": ["tidur"], "polaritas": "negatif", "negasi": ["tidak"]}}},
        ]
        for index, sem in enumerate(contoh):
            hasil = kelola_dialog(konteks, "uji " + str(index), sem)
            konteks = hasil["konteks"]
            self.assertEqual(hasil["fakta_tersedia"], [])

    def test_menyimpan_pronomina_orang_pertama_dengan_identitas_pembicara(self):
        hasil = kelola_dialog(konteks_baru(), "Aku tidur di rumah.", {
            "status": "lengkap",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {
                    "jenis": "rujukan_pronominal",
                    "lemma": ["aku"],
                    "kata": ["Aku"],
                    "status_rujukan": "belum_ditentukan",
                },
                "predikat": {"lemma": ["tidur"], "polaritas": "positif", "negasi": []},
                "objek": None,
                "pelengkap": None,
                "keterangan": [],
            },
        }, speaker_id="pemain-1")
        fakta = hasil["fakta_tersedia"]
        self.assertEqual(len(fakta), 1)
        self.assertEqual(fakta[0]["provenance"]["speaker_id"], "pemain-1")
        self.assertEqual(fakta[0]["proposition"]["subject"]["lemma"], ["aku"])

    def test_pronomina_orang_ketiga_tetap_ditolak_jika_belum_terselesaikan(self):
        hasil = kelola_dialog(konteks_baru(), "Dia tidur.", {
            "status": "lengkap",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {
                    "jenis": "rujukan_pronominal",
                    "lemma": ["dia"],
                    "kata": ["Dia"],
                    "status_rujukan": "belum_ditentukan",
                },
                "predikat": {"lemma": ["tidur"], "polaritas": "positif", "negasi": []},
                "objek": None,
                "pelengkap": None,
                "keterangan": [],
            },
        }, speaker_id="pemain-1")
        self.assertEqual(hasil["fakta_tersedia"], [])

    def test_tidak_menyimpan_pronomina_yang_belum_terselesaikan(self):
        hasil = kelola_dialog(konteks_baru(), "Dia tidur.", {
            "status": "lengkap",
            "makna": {
                "jenis": "pernyataan",
                "pelaku": {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"], "status_rujukan": "belum_ditentukan"},
                "predikat": {"lemma": ["tidur"], "polaritas": "positif", "negasi": []},
                "objek": None, "pelengkap": None, "keterangan": [],
            },
        })
        self.assertEqual(hasil["fakta_tersedia"], [])

    def test_fakta_dibatasi_jendela_riwayat_dan_reset(self):
        konteks = kelola_dialog(konteks_baru(), "Aku makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["aku"], "kata": ["Aku"]}
        ))["konteks"]
        for nomor in range(10):
            konteks = kelola_dialog(konteks, "pesan " + str(nomor))["konteks"]
        self.assertEqual(konteks["fakta"], [])
        self.assertEqual(reset_konteks(konteks), konteks_baru())

    def test_giliran_bertambah_dan_riwayat_disimpan(self):
        hasil = kelola_dialog(konteks_baru(), "Aku makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["aku"], "kata": ["Aku"]}
        ), "unknown")
        self.assertEqual(hasil["giliran"], 1)
        self.assertEqual(hasil["konteks"]["riwayat"][0]["teks"], "Aku makan.")
        self.assertEqual(hasil["konteks"]["intent_terakhir"], "unknown")

    def test_menyimpan_subjek_nominal_eksplisit(self):
        hasil = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        self.assertEqual(hasil["konteks"]["rujukan_aktif"]["entitas"]["kata"], ["Budi"])

    def test_menyelesaikan_dia_dari_subjek_sebelumnya(self):
        pertama = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        kedua = kelola_dialog(pertama["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        pelaku = kedua["makna"]["pelaku"]
        self.assertEqual(pelaku["status_rujukan"], "terselesaikan_dari_konteks")
        self.assertEqual(pelaku["rujukan"]["kata"], ["Budi"])
        self.assertEqual(kedua["rujukan_diselesaikan"], ["pelaku"])

    def test_rujukan_tidak_melompati_giliran_tanpa_makna(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        sela = kelola_dialog(awal["konteks"], "Terima kasih")
        self.assertIsNone(sela["konteks"]["rujukan_aktif"])

        lanjut = kelola_dialog(sela["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        self.assertEqual(lanjut["makna"]["pelaku"]["status_rujukan"], "belum_ditentukan")
        self.assertNotIn("rujukan", lanjut["makna"]["pelaku"])

    def test_rantai_pronomina_jelas_dapat_berlanjut(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        kedua = kelola_dialog(awal["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        ketiga = kelola_dialog(kedua["konteks"], "Dia datang.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        self.assertEqual(ketiga["makna"]["pelaku"]["status_rujukan"], "terselesaikan_dari_konteks")
        self.assertEqual(ketiga["makna"]["pelaku"]["rujukan"]["kata"], ["Budi"])

    def test_pronomina_tidak_diselesaikan_jika_subjek_dan_objek_sama_sama_eksplisit(self):
        awal = kelola_dialog(konteks_baru(), "Budi melihat Ani.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]},
            objek={"jenis": "entitas_nominal", "lemma": ["ani"], "kata": ["Ani"]},
        ))
        self.assertIsNone(awal["konteks"]["rujukan_aktif"])

        lanjut = kelola_dialog(awal["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        pelaku = lanjut["makna"]["pelaku"]
        self.assertEqual(pelaku["status_rujukan"], "belum_ditentukan")
        self.assertNotIn("rujukan", pelaku)
        self.assertEqual(lanjut["rujukan_diselesaikan"], [])

    def test_pronomina_tidak_ditebak_jika_konteks_kosong(self):
        hasil = kelola_dialog(konteks_baru(), "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        self.assertEqual(hasil["makna"]["pelaku"]["status_rujukan"], "belum_ditentukan")
        self.assertNotIn("rujukan", hasil["makna"]["pelaku"])

    def test_objek_pronominal_tidak_ditebak(self):
        awal = kelola_dialog(konteks_baru(), "Budi melihat Ani.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]},
            objek={"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["dia"]}
        ))
        self.assertEqual(awal["makna"]["objek"]["status_rujukan"], "belum_ditentukan")

    def test_rujukan_objek_eksplisit_dapat_menjadi_kandidat_tunggal(self):
        awal = kelola_dialog(konteks_baru(), "Baca buku!", semantik(
            {"jenis": "subjek_tersirat", "lemma": [], "kata": []},
            objek={"jenis": "entitas_nominal", "lemma": ["buku"], "kata": ["buku"]},
        ))
        self.assertEqual(awal["konteks"]["rujukan_aktif"]["entitas"]["kata"], ["buku"])

    def test_objek_pronominal_dapat_diselesaikan_dari_kandidat_tunggal(self):
        awal = kelola_dialog(konteks_baru(), "Baca buku!", semantik(
            {"jenis": "subjek_tersirat", "lemma": [], "kata": []},
            objek={"jenis": "entitas_nominal", "lemma": ["buku"], "kata": ["buku"]},
        ))
        lanjut = kelola_dialog(awal["konteks"], "Budi melihatnya.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]},
            objek={"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["-nya"]},
        ))
        objek = lanjut["makna"]["objek"]
        self.assertEqual(objek["status_rujukan"], "terselesaikan_dari_konteks")
        self.assertEqual(objek["rujukan"]["kata"], ["buku"])
        self.assertEqual(lanjut["rujukan_diselesaikan"], ["objek"])
        self.assertIsNone(lanjut["konteks"]["rujukan_aktif"])

    def test_dua_pronomina_dalam_satu_giliran_tidak_dipasangkan_ke_satu_referen(self):
        awal = kelola_dialog(konteks_baru(), "Budi datang.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        lanjut = kelola_dialog(awal["konteks"], "Dia melihat dia.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]},
            objek={"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["dia"]},
        ))
        self.assertEqual(lanjut["makna"]["pelaku"]["status_rujukan"], "belum_ditentukan")
        self.assertEqual(lanjut["makna"]["objek"]["status_rujukan"], "belum_ditentukan")
        self.assertNotIn("rujukan", lanjut["makna"]["pelaku"])
        self.assertNotIn("rujukan", lanjut["makna"]["objek"])
        self.assertEqual(lanjut["rujukan_diselesaikan"], [])

    def test_koreksi_dengan_entitas_eksplisit_mengganti_referensi_aktif(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        koreksi = kelola_dialog(awal["konteks"], "Maksudku, Ani datang.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["ani"], "kata": ["Ani"]},
            {"lemma": ["datang"], "kategori": "tindakan", "polaritas": "positif", "negasi": []},
        ), intent="koreksi")
        self.assertEqual(koreksi["konteks"]["rujukan_aktif"]["entitas"]["kata"], ["Ani"])
        self.assertEqual(koreksi["topik_aktif"], ["datang"])

    def test_topik_baru_menggantikan_topik_lama_pada_pernyataan_lengkap(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        baru = kelola_dialog(awal["konteks"], "Anak tidur.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["anak"], "kata": ["Anak"]},
            {"lemma": ["tidur"], "kategori": "tindakan", "polaritas": "positif", "negasi": []},
        ))
        self.assertEqual(baru["topik_aktif"], ["tidur"])
        self.assertEqual(baru["konteks"]["rujukan_aktif"]["entitas"]["kata"], ["Anak"])

    def test_elipsis_dapat_dilanjutkan_pronomina_dari_konteks_yang_diwarisi(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        elipsis = kelola_dialog(awal["konteks"], "Kenapa?", {
            "status": "lengkap",
            "makna": {"jenis": "pertanyaan", "predikat": None},
        })
        self.assertEqual(elipsis["konteks_terkait"]["topik"], ["makan"])
        lanjut = kelola_dialog(elipsis["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        self.assertEqual(lanjut["makna"]["pelaku"]["status_rujukan"], "terselesaikan_dari_konteks")
        self.assertEqual(lanjut["makna"]["pelaku"]["rujukan"]["kata"], ["Budi"])

    def test_pertanyaan_lanjutan_mengambil_konteks_sebelumnya(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]},
            {"lemma": ["makan"], "kategori": "tindakan", "polaritas": "positif", "negasi": []}
        ))
        lanjut = kelola_dialog(awal["konteks"], "Kenapa?", {
            "status": "lengkap",
            "makna": {"jenis": "pertanyaan", "predikat": None},
        })
        self.assertEqual(lanjut["konteks_terkait"]["topik"], ["makan"])
        self.assertEqual(lanjut["konteks_terkait"]["pelaku"]["kata"], ["Budi"])

    def test_topik_tidak_melompati_giliran_perantara(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        sela = kelola_dialog(awal["konteks"], "Terima kasih")
        self.assertIsNone(sela["konteks"]["topik_aktif"])

        lanjut = kelola_dialog(sela["konteks"], "Kenapa?", {
            "status": "lengkap",
            "makna": {"jenis": "pertanyaan", "predikat": None},
        })
        self.assertIsNone(lanjut["konteks_terkait"])

    def test_pertanyaan_lengkap_tidak_mewarisi_topik_lama(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        lanjut = kelola_dialog(awal["konteks"], "Mengapa kamu tidur?", {
            "status": "lengkap",
            "makna": {
                "jenis": "pertanyaan",
                "pelaku": {"jenis": "entitas_nominal", "lemma": ["kamu"], "kata": ["kamu"]},
                "predikat": {"lemma": ["tidur"]},
                "objek": None,
            },
        }, "pertanyaan")
        self.assertIsNone(lanjut["konteks_terkait"])
        self.assertEqual(lanjut["konteks"]["topik_aktif"], ["tidur"])

    def test_status_semantik_sebagian_perlu_klarifikasi(self):
        hasil = kelola_dialog(konteks_baru(), "Aku ...", semantik(status="sebagian"))
        self.assertEqual(hasil["status"], "perlu_klarifikasi")

    def test_pesan_unknown_memutus_topik_dan_referensi_sebelumnya(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        unknown = kelola_dialog(
            awal["konteks"], "pesan tidak dikenal",
            {"status": "tidak_tersedia", "makna": None}, intent="unknown"
        )
        self.assertIsNone(unknown["konteks"]["rujukan_aktif"])
        self.assertIsNone(unknown["konteks"]["topik_aktif"])

        lanjut = kelola_dialog(unknown["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        self.assertEqual(lanjut["makna"]["pelaku"]["status_rujukan"], "belum_ditentukan")
        self.assertNotIn("rujukan", lanjut["makna"]["pelaku"])

    def test_pesan_parsial_tanpa_makna_memutus_konteks_lama(self):
        awal = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))
        parsial = kelola_dialog(
            awal["konteks"], "kalimat parsial",
            {"status": "sebagian", "makna": None}, intent="unknown"
        )
        self.assertEqual(parsial["status"], "perlu_klarifikasi")
        self.assertIsNone(parsial["konteks"]["rujukan_aktif"])
        self.assertIsNone(parsial["konteks"]["topik_aktif"])

        lanjut = kelola_dialog(parsial["konteks"], "Dia tidur.", semantik(
            {"jenis": "rujukan_pronominal", "lemma": ["dia"], "kata": ["Dia"]}
        ))
        self.assertEqual(lanjut["makna"]["pelaku"]["status_rujukan"], "belum_ditentukan")
        self.assertNotIn("rujukan", lanjut["makna"]["pelaku"])

    def test_tidak_tersedia_tidak_mengarang_makna(self):
        hasil = kelola_dialog(konteks_baru(), "Kalimat asing.", {
            "status": "tidak_tersedia", "makna": None
        })
        self.assertIsNone(hasil["makna"])
        self.assertEqual(hasil["status"], "konteks_diperbarui_tanpa_makna")

    def test_reset_konteks(self):
        isi = kelola_dialog(konteks_baru(), "Budi makan.", semantik(
            {"jenis": "entitas_nominal", "lemma": ["budi"], "kata": ["Budi"]}
        ))["konteks"]
        self.assertEqual(reset_konteks(isi), konteks_baru())

    def test_riwayat_dibatasi(self):
        konteks = konteks_baru()
        for nomor in range(12):
            konteks = kelola_dialog(konteks, f"pesan {nomor}")["konteks"]
        self.assertEqual(len(konteks["riwayat"]), 10)
        self.assertEqual(konteks["riwayat"][0]["giliran"], 3)
        self.assertEqual(konteks["riwayat"][-1]["giliran"], 12)
        self.assertEqual(
            set(konteks["riwayat"][-1]),
            {"giliran", "teks", "intent", "status_semantik", "speaker_id", "addressee_id", "frame_relasi"},
        )

    def test_input_tidak_valid(self):
        with self.assertRaises(TypeError):
            kelola_dialog({}, 123)
        with self.assertRaises(TypeError):
            kelola_dialog(konteks_baru(), "Halo", hasil_semantik=[])
        with self.assertRaises(ValueError):
            kelola_dialog({"giliran": -1}, "Halo")


if __name__ == "__main__":
    unittest.main()


class TestIdentitasPesertaDanFaktaEksternal(unittest.TestCase):
    def test_pronomina_orang_kedua_tunggal_engkau_dan_kau_diikat_ke_lawan_bicara(self):
        for lemma in ("engkau", "kau"):
            with self.subTest(lemma=lemma):
                hasil = kelola_dialog(
                    konteks_baru(), f"{lemma} makan nasi.", {
                        "status": "lengkap",
                        "makna": {
                            "jenis": "pernyataan",
                            "pelaku": {
                                "jenis": "rujukan_pronominal",
                                "lemma": [lemma], "kata": [lemma],
                            },
                            "predikat": {"lemma": ["makan"], "polaritas": "positif", "negasi": []},
                            "objek": {"jenis": "entitas_nominal", "lemma": ["nasi"], "kata": ["nasi"]},
                            "pelengkap": None, "keterangan": [],
                        },
                    },
                    speaker_id="pemain-a", addressee_id="pemain-b",
                )
                fakta = hasil["fakta_tersedia"]
                self.assertEqual(len(fakta), 1)
                self.assertEqual(
                    fakta[0]["proposition"]["subject"]["participant_id"],
                    "pemain-b",
                )

    def test_aku_dan_kamu_diikat_ke_identitas_peserta_yang_sama(self):
        pertama = kelola_dialog(
            konteks_baru(), "Aku tidur di rumah.", {
                "status": "lengkap",
                "makna": {
                    "jenis": "pernyataan",
                    "pelaku": {
                        "jenis": "rujukan_pronominal",
                        "lemma": ["aku"], "kata": ["Aku"],
                    },
                    "predikat": {"lemma": ["tidur"], "polaritas": "positif", "negasi": []},
                    "objek": None, "pelengkap": None, "keterangan": [],
                },
            },
            speaker_id="pemain-a", addressee_id="pemain-b",
        )
        fakta = pertama["fakta_tersedia"][0]
        self.assertEqual(fakta["proposition"]["subject"]["participant_id"], "pemain-a")

        kedua = kelola_dialog(
            pertama["konteks"], "Di mana kamu tidur?", {
                "status": "lengkap",
                "makna": {
                    "jenis": "pertanyaan", "target_pertanyaan": "lokasi",
                    "pelaku": {
                        "jenis": "rujukan_pronominal",
                        "lemma": ["kamu"], "kata": ["kamu"],
                    },
                    "predikat": {"lemma": ["tidur"]},
                },
            },
            speaker_id="pemain-b", addressee_id="pemain-a",
        )
        self.assertEqual(kedua["makna"]["pelaku"]["participant_id"], "pemain-a")
        self.assertEqual(kedua["fakta_tersedia"][0]["fact_id"], "turn-1")

    def test_fakta_eksternal_divalidasi_dan_hanya_berlaku_pada_giliran_ini(self):
        fakta = [{
            "fact_id": "world-1",
            "proposition": {
                "subject": {"lemma": ["budi"], "kata": ["Budi"]},
                "predicate": {"lemma": ["tidur"]},
                "adjuncts": [{
                    "relation": "lokasi",
                    "value": {"lemma": ["di", "rumah"], "kata": ["di", "rumah"]},
                }],
            },
            "provenance": {"source": "simulasi", "entity_id": "budi"},
            "certainty": "state",
        }]
        hasil = kelola_dialog(
            konteks_baru(), "Di mana Budi tidur?",
            {"status": "lengkap", "makna": {"jenis": "pertanyaan"}},
            speaker_id="pemain-a", addressee_id="pemain-b",
            fakta_karakter=fakta,
        )
        self.assertEqual(hasil["fakta_tersedia"][0]["fact_id"], "world-1")
        self.assertEqual(hasil["konteks"]["fakta"], [])
        berikutnya = kelola_dialog(
            hasil["konteks"], "Halo", speaker_id="pemain-a",
            addressee_id="pemain-b",
        )
        self.assertEqual(berikutnya["fakta_tersedia"], [])

    def test_fakta_eksternal_tanpa_sumber_ditolak(self):
        with self.assertRaises(ValueError):
            kelola_dialog(
                konteks_baru(), "Di mana Budi tidur?",
                fakta_karakter=[{
                    "fact_id": "world-1", "proposition": {},
                    "provenance": {}, "certainty": "state",
                }],
            )

    def test_identitas_speaker_dan_addressee_harus_berbeda(self):
        with self.assertRaises(ValueError):
            kelola_dialog(
                konteks_baru(), "Halo",
                speaker_id="pemain-a", addressee_id="pemain-a",
            )


    def test_klausa_berurutan_disimpan_sebagai_fakta_kejadian_terpisah(self):
        hasil = kelola_dialog(konteks_baru(), "Aku makan nasi kemudian aku mandi.", {
            "status": "lengkap",
            "makna": {
                "jenis": "hubungan_antarklausa",
                "hubungan": [
                    {
                        "konjungsi": "kemudian",
                        "hubungan": "urutan_waktu",
                        "makna": {
                            "jenis": "pernyataan",
                            "pelaku": {
                                "jenis": "rujukan_pronominal",
                                "lemma": ["aku"], "kata": ["Aku"],
                            },
                            "predikat": {
                                "lemma": ["makan"], "polaritas": "positif",
                                "negasi": [],
                            },
                            "objek": {
                                "jenis": "entitas_nominal",
                                "lemma": ["nasi"], "kata": ["nasi"],
                            },
                            "pelengkap": None, "keterangan": [],
                        },
                    },
                    {
                        "konjungsi": None,
                        "hubungan": "utama",
                        "makna": {
                            "jenis": "pernyataan",
                            "pelaku": {
                                "jenis": "rujukan_pronominal",
                                "lemma": ["aku"], "kata": ["aku"],
                            },
                            "predikat": {
                                "lemma": ["mandi"], "polaritas": "positif",
                                "negasi": [],
                            },
                            "objek": None, "pelengkap": None, "keterangan": [],
                        },
                    },
                ],
            },
        }, speaker_id="pemain-1")

        fakta = hasil["fakta_tersedia"]
        self.assertEqual(len(fakta), 2)
        self.assertEqual(
            [item["proposition"]["predicate"]["lemma"] for item in fakta],
            [["makan"], ["mandi"]],
        )
        self.assertEqual(
            [item["fact_id"] for item in fakta],
            ["turn-1-event-1", "turn-1-event-2"],
        )
        self.assertEqual(fakta[0]["event"]["sequence"], 1)
        self.assertIsNone(fakta[0]["event"]["relation_to_previous"])
        self.assertEqual(fakta[1]["event"]["sequence"], 2)
        self.assertEqual(fakta[1]["event"]["relation_to_previous"], "urutan_waktu")
        self.assertEqual(fakta[1]["event"]["conjunction"], "kemudian")
        self.assertEqual(
            [item["provenance"]["turn"] for item in fakta],
            [1, 1],
        )

    def test_klausa_pilihan_tidak_disimpan_sebagai_dua_fakta_pasti(self):
        hasil = kelola_dialog(konteks_baru(), "Aku makan atau aku mandi.", {
            "status": "lengkap",
            "makna": {
                "jenis": "hubungan_antarklausa",
                "hubungan": [
                    {"hubungan": "pilihan", "makna": {"jenis": "pernyataan"}},
                    {"hubungan": "pilihan", "makna": {"jenis": "pernyataan"}},
                ],
            },
        })
        self.assertEqual(hasil["fakta_tersedia"], [])
