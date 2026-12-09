import ast
import unittest
from unittest.mock import patch
from pathlib import Path

from src.chatbot import Chatbot
from src.chat_interface import jalankan


class ChatbotPipelineTests(unittest.TestCase):

    def test_pipeline_runtime_terisolasi_dari_knowledge_base_dan_retrieval(self):
        modul_runtime = (
            "main.py",
            "src/chatbot.py",
            "src/parser.py",
            "src/semantic_interpreter.py",
            "src/intent_recognition.py",
            "src/dialog_manager.py",
            "src/answer_tool.py",
        )
        modul_terlarang = {"knowledge_base", "knowledge_retrieval"}
        for nama_file in modul_runtime:
            with self.subTest(modul=nama_file):
                sumber = Path(nama_file).read_text(encoding="utf-8")
                pohon = ast.parse(sumber, filename=nama_file)
                impor = []
                for node in ast.walk(pohon):
                    if isinstance(node, ast.Import):
                        impor.extend(alias.name.split(".")[-1] for alias in node.names)
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        impor.append(node.module.split(".")[-1])
                self.assertTrue(
                    modul_terlarang.isdisjoint(impor),
                    f"{nama_file} tidak boleh mengimpor Knowledge Base/Retrieval",
                )

    def test_inisialisasi_memuat_record_kamus_satu_kali_dan_membuat_proyeksi_dari_record_yang_sama(self):
        records = {
            "aku": {
                "lemma": "aku",
                "pos": "pronomina",
                "makna": "Kata ganti diri orang pertama tunggal.",
            }
        }
        with patch("src.chatbot.muat_record_kamus", return_value=records) as muat:
            bot = Chatbot()
        muat.assert_called_once_with()
        self.assertIs(bot.record_kamus, records)
        self.assertEqual(bot.kamus, {"aku": "pronomina"})
        self.assertEqual(bot.kamus.turunan, {})


    def test_pertanyaan_pengguna_dijawab_dari_fakta_kemampuan_fisik_joni(self):
        bot = Chatbot()
        hasil = bot.kirim(
            "Aku mau makan nasi. Kamu mau makan apa?",
            addressee_id="joni",
        )
        self.assertEqual(hasil["jumlah_kalimat_diproses"], 2)
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Aku tidak makan.")
        self.assertEqual(
            hasil["jawaban"]["status"],
            "jawaban_negatif_berdasarkan_fakta",
        )
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-tidak-makan",
        )

    def test_pertanyaan_kemampuan_melihat_dijawab_dari_batas_fisik_joni(self):
        hasil = Chatbot().kirim(
            "Kamu bisa melihat benda di sekitarmu?", addressee_id="joni"
        )
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Aku tidak bisa melihat.")
        self.assertEqual(
            hasil["jawaban"]["status"], "jawaban_negatif_berdasarkan_fakta"
        )
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-tidak-bisa-lihat",
        )
    def test_satu_masukan_dapat_memproses_pernyataan_lalu_pertanyaan(self):
        bot = Chatbot()
        hasil = bot.kirim(
            "Aku mau makan nasi. Kamu mau makan apa?",
            addressee_id="joni",
        )
        self.assertEqual(hasil["jumlah_kalimat_diproses"], 2)
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertNotIn("belum mengenali pelaku dan tindakan", hasil["respons"])
        self.assertGreaterEqual(len(bot.konteks["fakta"]), 1)

    def test_answer_tool_memilih_tindakan_percakapan_dari_makna_kamus(self):
        from unittest.mock import patch
        bot = Chatbot()
        with patch("src.answer_tool.random.choice", side_effect=lambda items: items[0]):
            hasil = bot.kirim("Aku makan nasi.", addressee_id="joni")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["rencana_respons"]["arah"], "menanyakan_penilaian_rasa")
        self.assertEqual(hasil["respons"], "Enak tidak?")

    def test_answer_tool_dapat_memilih_tindakan_preferensi_tanpa_template_dialog(self):
        from unittest.mock import patch
        bot = Chatbot()
        with patch("src.answer_tool.random.choice", side_effect=lambda items: items[-1]):
            hasil = bot.kirim("Aku makan nasi.", addressee_id="joni")
        self.assertEqual(hasil["rencana_respons"]["arah"], "menanyakan_preferensi_objek")
        self.assertEqual(hasil["respons"], "Kamu suka nasi?")

    def test_persona_runtime_joni_dibawa_ke_snapshot_dan_rencana(self):
        bot = Chatbot()
        hasil = bot.kirim("Aku makan nasi.")
        self.assertEqual(bot.persona["nama"], "Joni")
        self.assertEqual(bot.persona["peran"], "Jagoan Parser")
        self.assertEqual(bot.persona["wujud"], "perangkat_lunak")
        self.assertFalse(bot.persona["memiliki_tubuh_fisik"])
        self.assertIn("memproses_bahasa", bot.persona["kemampuan"])
        self.assertIn(
            "tidak_melakukan_aktivitas_yang_memerlukan_tubuh_fisik",
            bot.persona["batasan"],
        )
        self.assertEqual(hasil["persona"], bot.persona)
        self.assertEqual(hasil["rencana_respons"]["arah"], "tanggapi_berdasarkan_makna")

    def test_pernyataan_dengan_tujuan_memicu_pertanyaan_lanjutan_relevan(self):
        hasil = Chatbot().kirim("Aku pergi ke pasar.", addressee_id="joni")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Apa tujuan kamu pergi ke pasar?")
        self.assertEqual(
            hasil["rencana_respons"]["peran_kandidat"],
            "mengembangkan_percakapan",
        )
        self.assertEqual(
            hasil["rencana_respons"]["arah"],
            "mengembangkan_percakapan_dari_tujuan",
        )

    def test_pernyataan_tanpa_tujuan_tidak_mengarang_pertanyaan_lanjutan(self):
        hasil = Chatbot().kirim("Aku makan nasi.", addressee_id="joni")
        self.assertNotEqual(
            hasil["rencana_respons"]["arah"],
            "mengembangkan_percakapan_dari_tujuan",
        )

    def test_pernyataan_dapat_ditanggapi_dengan_fakta_persona_yang_terkait(self):
        bot = Chatbot()
        fakta_jonI = {
            "fact_id": "joni-makan-1",
            "proposition": {
                "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                "predicate": {
                    "lemma": ["makan"], "kata": ["makan"],
                    "negasi": ["tidak"], "polaritas": "negatif",
                },
                "object": None,
                "complement": None,
                "adjuncts": [],
            },
            "provenance": {"source": "persona", "entity_id": "joni"},
            "certainty": "state",
        }
        hasil = bot.kirim("Aku makan nasi.", fakta_karakter=[fakta_jonI])
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Joni tidak makan.")
        self.assertEqual(
            hasil["rencana_respons"]["tujuan_percakapan"],
            "menanggapi_pernyataan",
        )
        self.assertEqual(
            hasil["rencana_respons"]["peran_kandidat"],
            "berbagi_fakta_persona",
        )
        self.assertEqual(
            hasil["rencana_respons"]["arah"],
            "berbagi_fakta_persona_terkait",
        )
        self.assertEqual(hasil["rencana_respons"]["jumlah_kandidat"], 2)

    def test_fakta_persona_dapat_terkait_melalui_objek_atau_pelengkap(self):
        bot = Chatbot()
        fakta_jonI = {
            "fact_id": "joni-suka-nasi",
            "proposition": {
                "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                "predicate": {"lemma": ["suka"], "kata": ["suka"]},
                "object": None,
                "complement": {"lemma": ["nasi"], "kata": ["nasi"]},
                "adjuncts": [],
            },
            "provenance": {"source": "persona", "entity_id": "joni"},
            "certainty": "state",
        }
        hasil = bot.kirim("Aku makan nasi.", fakta_karakter=[fakta_jonI])
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Joni suka nasi.")
        self.assertEqual(
            hasil["rencana_respons"]["arah"],
            "berbagi_fakta_persona_terkait",
        )

    def test_fakta_persona_tidak_dipakai_jika_topiknya_tidak_terkait(self):
        bot = Chatbot()
        fakta_jonI = {
            "fact_id": "joni-tidur-1",
            "proposition": {
                "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                "predicate": {"lemma": ["tidur"], "kata": ["tidur"]},
                "object": None,
                "complement": None,
                "adjuncts": [],
            },
            "provenance": {"source": "persona", "entity_id": "joni"},
            "certainty": "state",
        }
        hasil = bot.kirim("Aku makan nasi.", fakta_karakter=[fakta_jonI])
        self.assertEqual(hasil["rencana_respons"]["arah"], "tanggapi_berdasarkan_makna")

    def test_beberapa_fakta_persona_terkait_dapat_digabungkan(self):
        bot = Chatbot()

        def fakta(fact_id, aktivitas, negatif=False):
            predikat = {"lemma": ["mau"], "kata": ["mau"]}
            if negatif:
                predikat.update({"negasi": ["tidak"], "polaritas": "negatif"})
            else:
                predikat.update({"negasi": [], "polaritas": "positif"})
            return {
                "fact_id": fact_id,
                "proposition": {
                    "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                    "predicate": predikat,
                    "object": None,
                    "complement": {
                        "lemma": [aktivitas], "kata": [aktivitas],
                    },
                    "adjuncts": [],
                },
                "provenance": {"source": "persona", "entity_id": "joni"},
                "certainty": "state",
            }

        hasil = bot.kirim(
            "Aku mau makan nasi.",
            fakta_karakter=[
                fakta("joni-tidak-mau-makan", "makan", True),
                fakta("joni-mau-minum", "minum"),
            ],
        )
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(
            hasil["rencana_respons"]["arah"],
            "berbagi_beberapa_fakta_persona_terkait",
        )
        self.assertEqual(
            hasil["respons"],
            "Joni tidak mau makan. Joni mau minum.",
        )
        self.assertEqual(
            hasil["rencana_respons"]["peran_kandidat"],
            "berbagi_fakta_persona",
        )
        self.assertEqual(hasil["rencana_respons"]["jumlah_kandidat"], 2)

    def test_fakta_persona_yang_bertentangan_tidak_dipilih(self):
        bot = Chatbot()
        def fakta(fact_id, negasi):
            predikat = {"lemma": ["makan"], "kata": ["makan"]}
            if negasi:
                predikat.update({"negasi": ["tidak"], "polaritas": "negatif"})
            else:
                predikat.update({"negasi": [], "polaritas": "positif"})
            return {
                "fact_id": fact_id,
                "proposition": {
                    "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                    "predicate": predikat,
                    "object": None,
                    "complement": None,
                    "adjuncts": [],
                },
                "provenance": {"source": "persona", "entity_id": "joni"},
                "certainty": "state",
            }
        hasil = bot.kirim(
            "Aku makan nasi.",
            fakta_karakter=[fakta("joni-makan-negatif", True), fakta("joni-makan-positif", False)],
        )
        self.assertEqual(hasil["rencana_respons"]["arah"], "tanggapi_berdasarkan_makna")

    def test_runtime_mengenali_turunan_langsung_dari_kamus_tanpa_analyzer(self):
        hasil = Chatbot().kirim("Aku menyanyikan lagu.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")


    def test_runtime_mengenali_bentuk_turunan_terdaftar_tanpa_analyzer(self):
        contoh = (
            ("Aku membaca buku.", "cocok"),
            ("Aku menghubungi teman.", "cocok"),
            ("Aku mendapat uang.", "cocok"),
            ("Aku mempermainkan orang.", "cocok"),
            ("Anda harus menjemputku di rumah.", "cocok"),
        )
        for teks, status in contoh:
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], status)

    def test_larangan_menyanyi_di_dekat_ku_diproses_pipeline(self):
        hasil = Chatbot().kirim("jangan menyanyi di dekat ku")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "larangan")
        self.assertEqual(hasil["respons"], "jangan menyanyi di dekat ku.")
        self.assertEqual(
            hasil["rencana_respons"]["tujuan_percakapan"],
            "menanggapi_larangan",
        )
        self.assertEqual(
            hasil["rencana_respons"]["peran_kandidat"],
            "menanggapi_perintah",
        )

    def test_sapaan_menghasilkan_respons(self):
        bot = Chatbot()
        hasil = bot.kirim("Halo")
        self.assertEqual(hasil["intent"], "sapaan")
        self.assertEqual(hasil["respons"], "Halo.")
        self.assertEqual(hasil["giliran"], 1)

    def test_beberapa_pesan_menggunakan_satu_sesi(self):
        bot = Chatbot()
        pertama = bot.kirim("Halo")
        kedua = bot.kirim("Terima kasih")
        self.assertEqual(pertama["giliran"], 1)
        self.assertEqual(kedua["giliran"], 2)
        self.assertEqual(kedua["intent"], "fragmen_sosial")
        self.assertEqual(kedua["fungsi_ujaran"], "ungkapan_terima_kasih")
        self.assertIsNone(kedua["respons"])
        self.assertEqual(bot.konteks["giliran"], 2)

    def test_pertanyaan_lokasi_dimana_dengan_penulisan_gabung(self):
        bot = Chatbot()
        fakta = bot.kirim("Aku tidur di rumah.")
        jawaban = bot.kirim("dimana aku tidur?")

        self.assertEqual(fakta["parser"], "cocok")
        self.assertEqual(jawaban["parser"], "cocok")
        self.assertEqual(jawaban["semantik"], "lengkap")
        self.assertEqual(jawaban["status"], "dihasilkan")
        self.assertEqual(jawaban["respons"], "Di rumah.")
        self.assertEqual(
            jawaban["rencana_respons"]["tujuan_percakapan"],
            "memenuhi_kebutuhan_informasi",
        )
        self.assertEqual(
            jawaban["rencana_respons"]["peran_kandidat"],
            "menjawab_informasi",
        )
        self.assertEqual(jawaban["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(jawaban["jawaban"]["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(
            jawaban["jawaban"]["proposition"]["nilai"]["lemma"], ["di", "rumah"]
        )

    def test_variasi_realisasi_dapat_dipilih_melalui_pipeline_chatbot(self):
        akhir = Chatbot().kirim("Aku tidur di rumah.", variasi_realisasi=0)
        depan = Chatbot().kirim("Aku tidur di rumah.", variasi_realisasi=1)

        self.assertEqual(akhir["parser"], "cocok")
        self.assertEqual(depan["parser"], "cocok")
        self.assertEqual(akhir["semantik"], "lengkap")
        self.assertEqual(depan["semantik"], "lengkap")
        self.assertIn("Aku tidur di rumah", akhir["respons"])
        self.assertIn("Di rumah, Aku tidur", depan["respons"])
        self.assertNotEqual(akhir["respons"], depan["respons"])

    def test_bentuk_turunan_dipahami_tanpa_mengubah_bentuk_aslinya(self):
        contoh = (
            ("Aku nyanyi lagu.", "Aku nyanyi lagu."),
            ("Aku menyanyikan lagu.", "Aku menyanyikan lagu."),
            ("Aku main bola.", "Aku main bola."),
            ("Aku bermain bola.", "Aku bermain bola."),
            ("Aku membaca buku.", "Aku membaca buku."),
        )
        for teks, respons in contoh:
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], "cocok")
                self.assertEqual(hasil["semantik"], "lengkap")
                self.assertEqual(hasil["respons"], respons)

    def test_kalimat_dengan_kemudian_dipahami_dan_direalisasikan(self):
        bot = Chatbot()
        hasil = bot.kirim("Saya makan nasi kemudian saya mandi.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Saya makan nasi kemudian saya mandi.")

    def test_klausa_kedua_dengan_subjek_tersirat_direalisasikan(self):
        hasil = Chatbot().kirim("Mereka minum air kemudian makan nasi.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(
            hasil["respons"],
            "Mereka minum air kemudian makan nasi.",
        )

    def test_klausa_kedua_dengan_subjek_tersirat_setelah_dan_direalisasikan(self):
        hasil = Chatbot().kirim("Aku naik ke gunung dan makan daging.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(
            hasil["respons"],
            "Aku naik ke gunung dan makan daging.",
        )

    def test_rujukan_pronominal_dipakai_dalam_respons_lanjutan(self):
        bot = Chatbot()
        bot.kirim("Anak makan.")
        hasil = bot.kirim("Dia tidur.")
        self.assertIn("Anak tidur", hasil["respons"])

    def test_rujukan_dia_tidak_melompati_pesan_tanpa_makna(self):
        bot = Chatbot()
        bot.kirim("Anak makan.")
        bot.kirim("Terima kasih")
        hasil = bot.kirim("Dia tidur.")
        self.assertNotIn("Anak tidur", hasil["respons"])
        self.assertIn("Dia tidur", hasil["respons"])

    def test_rujukan_dia_tetap_berlanjut_dalam_rantai_jelas(self):
        bot = Chatbot()
        bot.kirim("Anak makan.")
        kedua = bot.kirim("Dia tidur.")
        ketiga = bot.kirim("Dia datang.")
        self.assertIn("Anak tidur", kedua["respons"])
        self.assertIn("Anak datang", ketiga["respons"])

    def test_rujukan_dia_tidak_ditebak_setelah_dua_entitas_nominal(self):
        bot = Chatbot()
        pertama = bot.kirim("Anak melihat ibu.")
        self.assertEqual(pertama["parser"], "cocok")
        kedua = bot.kirim("Dia tidur.")
        self.assertEqual(kedua["semantik"], "lengkap")
        self.assertNotIn("Anak tidur", kedua["respons"])
        self.assertNotIn("Ibu tidur", kedua["respons"])
        self.assertIn("Dia tidur", kedua["respons"])

    def test_pertanyaan_eliptis_tidak_mewarisi_topik_lama_setelah_pesan_perantara(self):
        bot = Chatbot()
        bot.kirim("Budi makan.")
        bot.kirim("Terima kasih")
        hasil = bot.kirim("Kenapa?")
        self.assertNotIn("terkait makan", hasil["respons"])

    def test_jawaban_lokasi_mencocokkan_entitas_yang_sama(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Anak tidur di rumah.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)

        pertanyaan = bot.kirim("Di mana anak tidur?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Di rumah.")
        self.assertEqual(pertanyaan["jawaban"]["status"], "jawaban_lengkap")
        self.assertEqual(pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"], ["di", "rumah"]
        )

    def test_engkau_diikat_ke_lawan_bicara_dan_faktanya_dapat_dijawab(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Engkau makan nasi.", addressee_id="sistem")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)
        self.assertEqual(
            bot.konteks["fakta"][0]["proposition"]["subject"]["participant_id"],
            "sistem",
        )

        pertanyaan = bot.kirim("Engkau makan apa?", addressee_id="sistem")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Nasi.")
        self.assertEqual(pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1")

    def test_fakta_aku_tidak_dipindahkan_ke_kamu(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku tidur di rumah.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 1)
        self.assertEqual(
            bot.konteks["fakta"][0]["provenance"]["speaker_id"], "pengguna"
        )

        pertanyaan = bot.kirim("Di mana kamu tidur?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "informasi_tidak_tersedia")
        self.assertIsNone(pertanyaan["jawaban"]["proposition"])
        self.assertEqual(pertanyaan["jawaban"]["evidence"], [])
        self.assertNotEqual(pertanyaan["respons"], "Di rumah.")

    def test_pertanyaan_tanpa_fakta_tetap_menyatakan_informasi_tidak_tersedia(self):
        hasil = Chatbot().kirim("Di mana aku tidur?")
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["jawaban"]["proposition"])
        self.assertIn("belum tersedia", hasil["respons"].lower())

    def test_fakta_dengan_predikat_berbeda_tidak_dipakai_untuk_menjawab(self):
        bot = Chatbot()
        bot.kirim("Aku makan di rumah.")
        hasil = bot.kirim("Di mana aku tidur?")
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["jawaban"]["proposition"])

    def test_pertanyaan_lengkap_menyebut_target_dan_topik_tanpa_mengarang(self):
        hasil = Chatbot().kirim("Mengapa kamu tidur?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertIn("target yang ditanyakan alasan terkait tidur", hasil["respons"].lower())
        self.assertIn("belum tersedia", hasil["respons"])
        self.assertIn("tidak dapat dipastikan", hasil["respons"])

    def test_pertanyaan_lengkap_tidak_diganti_topik_konteks_lama(self):
        bot = Chatbot()
        bot.kirim("Aku makan.")
        hasil = bot.kirim("Mengapa kamu tidur?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertIn("alasan terkait tidur", hasil["respons"])
        self.assertNotIn("terkait makan", hasil["respons"])
        self.assertIn("belum tersedia", hasil["respons"])

    def test_kenapa_eliptis_menjelaskan_batas_persona_dari_respons_sebelumnya(self):
        bot = Chatbot()
        hasil_awal = bot.kirim("Kamu suka nasi?", addressee_id="joni")
        self.assertEqual(hasil_awal["respons"], "Aku tidak bisa mencicipi nasi.")

        hasil = bot.kirim("Kenapa?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(
            hasil["respons"],
            "Karena aku perangkat lunak dan tidak memiliki tubuh fisik untuk mencicipi makanan.",
        )
        self.assertEqual(hasil["fungsi_ujaran"], "jawaban")

    def test_pertanyaan_eliptis_tanpa_konteks_tidak_menebak_topik(self):
        hasil = Chatbot().kirim("Kenapa?")
        self.assertNotIn("terkait makan", hasil["respons"])
        self.assertNotIn("terkait tidur", hasil["respons"])

    def test_pertanyaan_lengkap_memakai_predikatnya_sendiri(self):
        bot = Chatbot()
        bot.kirim("Budi makan.")
        hasil = bot.kirim("Mengapa kamu tidur?")
        self.assertIn("terkait tidur", hasil["respons"])
        self.assertNotIn("terkait makan", hasil["respons"])

    def test_ujaran_tanya_umum_tidak_mengaktifkan_retrieval_pengetahuan(self):
        hasil = Chatbot().kirim("Apa ibu kota Indonesia?")
        self.assertEqual(hasil["intent"], "pernyataan")
        self.assertNotIn("pengetahuan", hasil)
        self.assertNotIn("Jakarta", hasil["respons"])

    def test_ujaran_tanya_tentang_proyek_tidak_mengaktifkan_knowledge_base(self):
        hasil = Chatbot().kirim("Apa itu NLP-Chat?")
        self.assertEqual(hasil["intent"], "pernyataan")
        self.assertNotIn("pengetahuan", hasil)
        self.assertNotIn("rule-based", hasil["respons"])
        self.assertNotIn("Sumber: README.md", hasil["respons"])

    def test_perintah_langsung_direalisasikan_dari_frame(self):
        hasil = Chatbot().kirim("Ambil buku!")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "perintah_langsung")
        self.assertEqual(hasil["respons"], "ambil buku.")

    def test_permintaan_mempertahankan_penanda_dan_fungsi_ujaran(self):
        hasil = Chatbot().kirim("Tolong ambil buku!")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "permintaan")
        self.assertEqual(hasil["respons"], "tolong ambil buku.")

    def test_permintaan_tolong_tanpa_tanda_seru_dengan_objek_dan_lokasi(self):
        hasil = Chatbot().kirim("tolong jemput aku di rumah")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "permintaan")
        self.assertEqual(hasil["respons"], "tolong jemput aku di rumah.")

    def test_modal_harus_dengan_verba_berklitik_dan_keterangan_tempat(self):
        hasil = Chatbot().kirim("anda harus menjemputku di rumah")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["respons"], "Anda harus menjemputku di rumah.")

    def test_ajakan_mempertahankan_penanda_dan_fungsi_ujaran(self):
        hasil = Chatbot().kirim("Ayo makan!")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "ajakan")
        self.assertEqual(hasil["respons"], "ayo makan.")

    def test_pertanyaan_baru_direspons_tanpa_mengarang_fakta(self):
        contoh = (
            ("Kapan kamu datang?", "waktu"),
            ("Mengapa kamu tidur?", "alasan"),
            ("Kenapa kamu tidur?", "alasan"),
            ("Bagaimana kamu pergi?", "cara"),
            ("Di mana kamu tidur?", "lokasi"),
            ("Ke mana kamu pergi?", "tujuan"),
            ("Dari mana kamu datang?", "asal"),
        )
        for teks, target in contoh:
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], "cocok")
                self.assertEqual(hasil["semantik"], "lengkap")
                self.assertEqual(hasil["intent"], "pertanyaan")
                self.assertIn("target yang ditanyakan " + target, hasil["respons"].lower())
                self.assertIn("informasi untuk menjawabnya belum tersedia", hasil["respons"].lower())
                self.assertNotIn("Sumber:", hasil["respons"])

    def test_pertanyaan_jumlah_direspons_tanpa_mengarang_angka(self):
        hasil = Chatbot().kirim("Kamu punya berapa buku?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertIn("target yang ditanyakan jumlah terkait buku", hasil["respons"].lower())
        self.assertIn("informasi untuk menjawabnya belum tersedia", hasil["respons"].lower())
        self.assertNotIn("Sumber:", hasil["respons"])
        self.assertNotIn("pengetahuan", hasil)

    def test_pesan_kosong_memiliki_envelope_lengkap_dan_tidak_mengubah_konteks(self):
        from copy import deepcopy

        bot = Chatbot()
        bot.kirim("Anak makan.")
        konteks_sebelum = deepcopy(bot.konteks)
        hasil = bot.kirim("   ")
        self.assertEqual(
            set(hasil),
            {"respons", "status", "intent", "fungsi_ujaran", "jawaban", "parser", "semantik", "giliran"},
        )
        self.assertEqual(hasil["status"], "input_kosong")
        self.assertIsNone(hasil["intent"])
        self.assertIsNone(hasil["fungsi_ujaran"])
        self.assertIsNone(hasil["parser"])
        self.assertIsNone(hasil["semantik"])
        self.assertEqual(hasil["giliran"], konteks_sebelum["giliran"])
        self.assertEqual(bot.konteks, konteks_sebelum)

    def test_variasi_invalid_ditolak_sebelum_konteks_berubah(self):
        from copy import deepcopy

        bot = Chatbot()
        bot.kirim("Anak makan.")
        konteks_sebelum = deepcopy(bot.konteks)
        for variasi in (2, -1, True, "1"):
            with self.subTest(variasi=variasi):
                with self.assertRaises(ValueError):
                    bot.kirim("Dia tidur.", variasi_realisasi=variasi)
                self.assertEqual(bot.konteks, konteks_sebelum)

    def test_sesi_chatbot_terisolasi_tanpa_kebocoran_rujukan(self):
        sesi_satu = Chatbot()
        sesi_satu.kirim("Anak makan.")
        self.assertIsNotNone(sesi_satu.konteks["rujukan_aktif"])

        sesi_dua = Chatbot()
        hasil = sesi_dua.kirim("Dia tidur.")
        self.assertIsNone(sesi_dua.konteks["rujukan_aktif"])
        self.assertEqual(sesi_dua.konteks["giliran"], 1)
        self.assertNotIn("Anak", hasil["respons"])

    def test_sesi_baru_tidak_mewarisi_topik_dari_objek_lain(self):
        sesi_satu = Chatbot()
        sesi_satu.kirim("Budi makan.")

        sesi_dua = Chatbot()
        hasil = sesi_dua.kirim("Kenapa?")
        self.assertEqual(hasil["giliran"], 1)
        self.assertNotIn("terkait makan", hasil["respons"])
        self.assertIsNone(sesi_dua.konteks["topik_aktif"])
        self.assertIsNone(sesi_dua.konteks["rujukan_aktif"])

    def test_reset_setelah_konteks_terisi_menghapus_semua_konteks(self):
        bot = Chatbot()
        bot.kirim("Anak makan.")
        self.assertIsNotNone(bot.konteks["rujukan_aktif"])
        self.assertIsNotNone(bot.konteks["topik_aktif"])
        self.assertTrue(bot.konteks["riwayat"])
        self.assertTrue(bot.konteks["fakta"])

        bot.reset()
        self.assertEqual(bot.konteks, {
            "giliran": 0, "riwayat": [], "rujukan_aktif": None,
            "topik_aktif": None, "intent_terakhir": None, "fakta": [],
        })
        hasil = bot.kirim("Dia tidur.")
        self.assertNotIn("Anak tidur", hasil["respons"])
        self.assertEqual(hasil["giliran"], 1)

    def test_reset_mengawali_sesi_baru(self):
        bot = Chatbot()
        bot.kirim("Halo")
        bot.reset()
        self.assertEqual(bot.konteks["giliran"], 0)
        self.assertEqual(bot.konteks["riwayat"], [])

    def test_input_bukan_string_ditolak(self):
        with self.assertRaises(TypeError):
            Chatbot().kirim(None)


    def test_pertanyaan_waktu_di_akhir_mengambil_fakta_percakapan(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku datang besok.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Aku datang kapan?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Besok.")
        self.assertEqual(pertanyaan["jawaban"]["proposition"]["relasi"], "waktu")

    def test_pertanyaan_pelengkap_mengambil_fakta_percakapan(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku ingin makan.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertIsNone(pernyataan["jawaban"])
        self.assertEqual(
            bot.konteks["fakta"][0]["proposition"]["complement"]["lemma"],
            ["makan"],
        )

        pertanyaan = bot.kirim("Aku ingin apa?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Makan.")
        self.assertEqual(pertanyaan["jawaban"]["proposition"]["relasi"], "pelengkap")
        self.assertEqual(pertanyaan["jawaban"]["evidence"][0]["fact_id"], "turn-1")

        bot.reset()
        tanpa_fakta = bot.kirim("Aku ingin apa?")
        self.assertEqual(tanpa_fakta["status"], "informasi_tidak_tersedia")
        self.assertIsNone(tanpa_fakta["jawaban"]["proposition"])
        self.assertEqual(tanpa_fakta["jawaban"]["evidence"], [])

 
class ChatInterfaceTests(unittest.TestCase):
    def test_antarmuka_mengarahkan_pesan_pengguna_kepada_joni(self):
        class ChatbotPenerima:
            def __init__(self):
                self.panggilan = []

            def kirim(self, teks, addressee_id=None):
                self.panggilan.append((teks, addressee_id))
                return {"respons": "Baik.", "fungsi_ujaran": None}

            def reset(self):
                pass

        bot = ChatbotPenerima()
        masukan = iter(["Di mana kamu tidur?", "keluar"])
        jalankan(
            chatbot=bot,
            input_fn=lambda _: next(masukan),
            output_fn=lambda _: None,
        )
        self.assertEqual(bot.panggilan, [("Di mana kamu tidur?", "joni")])

    def test_antarmuka_menerima_beberapa_pesan_dan_keluar(self):
        masukan = iter(["Halo", "Terima kasih", "keluar"])
        keluaran = []
        jalankan(input_fn=lambda _: next(masukan), output_fn=keluaran.append)
        teks = "\n".join(keluaran)
        self.assertIn("Halo.", teks)
        self.assertNotIn("Sama-sama!", teks)
        self.assertIn("Sampai jumpa!", teks)

    def test_interface_menangani_kesalahan_input_yang_diharapkan(self):
        class ChatbotInvalid:
            def kirim(self, teks, addressee_id=None):
                raise ValueError("variasi tidak valid")

            def reset(self):
                pass

        masukan = iter(["pesan", "keluar"])
        keluaran = []
        jalankan(
            chatbot=ChatbotInvalid(),
            input_fn=lambda _: next(masukan),
            output_fn=keluaran.append,
        )
        self.assertTrue(any("Pesan tidak dapat diproses" in item for item in keluaran))

    def test_interface_tidak_menyembunyikan_key_error_internal(self):
        class ChatbotRusak:
            def kirim(self, teks, addressee_id=None):
                raise KeyError("field internal hilang")

            def reset(self):
                pass

        with self.assertRaises(KeyError):
            jalankan(
                chatbot=ChatbotRusak(),
                input_fn=lambda _: "pesan",
                output_fn=lambda _: None,
            )

    def test_perintah_reset_dan_eof(self):
        masukan = iter(["Halo", "reset"])
        keluaran = []
        def ambil(_):
            try:
                return next(masukan)
            except StopIteration:
                raise EOFError
        jalankan(input_fn=ambil, output_fn=keluaran.append)
        teks = "\n".join(keluaran)
        self.assertIn("Konteks percakapan sudah direset", teks)
        self.assertIn("Sampai jumpa!", teks)


    def test_kalimat_aktif_dan_pasif_setara_menghasilkan_respons_setara(self):
        aktif = Chatbot().kirim("Aku tulis surat.")
        pasif = Chatbot().kirim("Surat ditulis oleh aku.")
        self.assertEqual(aktif["parser"], "cocok")
        self.assertEqual(pasif["parser"], "cocok")
        self.assertEqual(aktif["semantik"], "lengkap")
        self.assertEqual(pasif["semantik"], "lengkap")
        self.assertEqual(aktif["respons"], pasif["respons"])

    def test_keterangan_depan_dan_belakang_menghasilkan_respons_setara(self):
        belakang = Chatbot().kirim("Aku tidur di rumah.")
        depan = Chatbot().kirim("Di rumah aku tidur.")
        self.assertEqual(belakang["parser"], "cocok")
        self.assertEqual(depan["parser"], "cocok")
        self.assertEqual(belakang["semantik"], "lengkap")
        self.assertEqual(depan["semantik"], "lengkap")
        self.assertEqual(belakang["respons"], depan["respons"])

    def test_keterangan_depan_dan_rujukan_multi_giliran(self):
        bot = Chatbot()
        bot.kirim("Anak makan.")
        hasil = bot.kirim("Di rumah dia tidur.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertIn("Anak tidur di rumah", hasil["respons"])


    def test_hubungan_antarklausa_direalisasikan_dari_semantik(self):
        contoh = {
            "Aku makan dan dia tidur.": "Aku makan dan dia tidur",
            "Aku makan atau dia tidur.": "Aku makan atau dia tidur",
            "Aku makan tetapi dia tidur.": "Aku makan tetapi dia tidur",
            "Aku tidur karena aku sakit.": "Aku tidur karena aku sakit",
            "Jika kamu datang, aku pergi.": "Jika kamu datang, aku pergi",
            "Kalau kamu datang, aku pergi.": "Kalau kamu datang, aku pergi",
            "Aku tidak makan, tetapi dia tidur.": "Aku tidak makan tetapi dia tidur",
        }
        for teks, isi in contoh.items():
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], "cocok")
                self.assertEqual(hasil["semantik"], "lengkap")
                self.assertIn(isi, hasil["respons"])


    def test_klausa_syarat_di_belakang_direalisasikan_dari_frame_semantik(self):
        hasil = Chatbot().kirim("Aku percaya kamu kalau kau makan nasi.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["respons"], "Kalau kau makan nasi, aku percaya kamu.")

    def test_larangan_dengan_interjeksi_dan_keterangan_tujuan_direalisasikan(self):
        hasil = Chatbot().kirim("hei jangan main ke hutan")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "larangan")
        self.assertEqual(hasil["respons"], "jangan main ke hutan.")


    def test_runtime_mengenali_suka_dengan_pelengkap_menyendiri(self):
        for teks, respons in (
            ("Aku suka menyendiri.", "Aku suka menyendiri."),
            ("Aku tidak suka menyendiri.", "Aku tidak suka menyendiri."),
        ):
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], "cocok")
                self.assertEqual(hasil["semantik"], "lengkap")
                self.assertEqual(hasil["respons"], respons)

    def test_runtime_mengenali_ingin_menyampaikan_sesuatu(self):
        hasil = Chatbot().kirim("Aku ingin menyampaikan sesuatu.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["respons"], "Aku ingin menyampaikan sesuatu.")

    def test_runtime_mengenali_kalimat_aku_berjalan_sendiri(self):
        hasil = Chatbot().kirim("Aku berjalan sendiri.")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")

    def test_runtime_mengenali_turunan_lemma_sendiri_tanpa_analyzer(self):
        contoh = ("Aku berjalan sendirian.", "Aku menyendiri.", "Aku hidup dalam kesendirian.")
        for teks in contoh:
            with self.subTest(teks=teks):
                hasil = Chatbot().kirim(teks)
                self.assertEqual(hasil["parser"], "cocok")
                self.assertEqual(hasil["semantik"], "lengkap")

    def test_preferensi_pengguna_diakui_dari_sudut_pandang_lawan_bicara(self):
        bot = Chatbot()
        pembuka = bot.kirim("Aku makan nasi.", addressee_id="joni")
        self.assertIn(pembuka["respons"], {"Enak tidak?", "Kamu suka nasi?"})

        hasil = bot.kirim("Ya. Aku suka nasi.", addressee_id="joni")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["respons"], "Berarti kamu suka nasi.")
        self.assertEqual(
            hasil["rencana_respons"]["arah"], "mengakui_fakta_pengguna"
        )
        self.assertEqual(
            hasil["rencana_respons"]["peran_kandidat"], "mengakui_fakta_pengguna"
        )


class PersonaQuestionRegressionTests(unittest.TestCase):
    def test_apa_kabar_dijawab_dari_fakta_status_operasional_persona(self):
        hasil = Chatbot().kirim("Apa kabar?", addressee_id="joni")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Berfungsi.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-berfungsi",
        )

    def test_siapa_namamu_memperkenalkan_nama_dan_peran_persona(self):
        hasil = Chatbot().kirim("Siapa namamu?", addressee_id="joni")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Aku Joni, Jagoan Parser.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-identitas-lengkap",
        )
        nilai = hasil["jawaban"]["proposition"]["nilai"]
        self.assertEqual(nilai["nama"]["lemma"], ["joni"])
        self.assertEqual(nilai["peran"]["lemma"], ["jagoan", "parser"])


if __name__ == "__main__":
    unittest.main()


    def test_seluruh_respons_dihasilkan_melalui_answer_tool(self):
        import ast
        from pathlib import Path
        sumber = Path("src/chatbot.py").read_text(encoding="utf-8")
        pohon = ast.parse(sumber)
        impor = [
            node.module for node in ast.walk(pohon)
            if isinstance(node, ast.ImportFrom) and node.module
        ]
        self.assertIn("src.answer_tool", impor)
        self.assertNotIn("src.response_generator", impor)


class ChatbotParticipantContractTests(unittest.TestCase):
    def test_aku_pada_giliran_pembicara_menjadi_kamu_pada_giliran_lawan_bicara(self):
        bot = Chatbot()
        pertama = bot.kirim(
            "Aku tidur di rumah.",
            speaker_id="pemain-a", addressee_id="pemain-b",
        )
        self.assertEqual(pertama["semantik"], "lengkap")
        kedua = bot.kirim(
            "Di mana kamu tidur?",
            speaker_id="pemain-b", addressee_id="pemain-a",
        )
        self.assertEqual(kedua["status"], "dihasilkan")
        self.assertEqual(kedua["respons"], "Di rumah.")
        self.assertEqual(kedua["jawaban"]["evidence"][0]["fact_id"], "turn-1")

    def test_kamu_merujuk_ke_joni_dan_fakta_personanya_dapat_menjawab(self):
        bot = Chatbot()
        hasil = bot.kirim(
            "Di mana kamu tidur?",
            addressee_id="joni",
            fakta_karakter=[{
                "fact_id": "joni-tidur-1",
                "proposition": {
                    "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                    "predicate": {"lemma": ["tidur"], "kata": ["tidur"]},
                    "object": None,
                    "complement": None,
                    "adjuncts": [{
                        "relation": "lokasi",
                        "value": {"lemma": ["di", "rumah"], "kata": ["di", "rumah"]},
                    }],
                },
                "provenance": {"source": "persona", "entity_id": "joni"},
                "certainty": "state",
            }],
        )
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Di rumah.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"], "joni-tidur-1"
        )

    def test_fakta_karakter_eksternal_dapat_menjawab_pertanyaan_dengan_provenance(self):
        bot = Chatbot()
        hasil = bot.kirim(
            "Di mana anak tidur?",
            fakta_karakter=[{
                "fact_id": "world-budi-1",
                "proposition": {
                    "subject": {"lemma": ["anak"], "kata": ["Anak"]},
                    "predicate": {"lemma": ["tidur"]},
                    "adjuncts": [{
                        "relation": "lokasi",
                        "value": {"lemma": ["di", "rumah"], "kata": ["di", "rumah"]},
                    }],
                },
                "provenance": {"source": "simulasi", "entity_id": "anak"},
                "certainty": "state",
            }],
        )
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Di rumah.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"], "world-budi-1"
        )
        self.assertEqual(bot.konteks["fakta"], [])

    def test_identitas_peserta_yang_sama_ditolak_sebelum_konteks_berubah(self):
        bot = Chatbot()
        with self.assertRaises(ValueError):
            bot.kirim(
                "Halo", speaker_id="pemain-a", addressee_id="pemain-a"
            )
        self.assertEqual(bot.konteks["giliran"], 0)

    def test_fakta_eksternal_tidak_valid_ditolak_sebelum_konteks_berubah(self):
        bot = Chatbot()
        with self.assertRaises(ValueError):
            bot.kirim(
                "Halo",
                fakta_karakter=[{
                    "fact_id": "world-1", "proposition": {},
                    "provenance": {}, "certainty": "state",
                }],
            )
        self.assertEqual(bot.konteks["giliran"], 0)


class ChatbotExternalFactConflictTests(unittest.TestCase):
    def test_fakta_karakter_yang_bertentangan_meminta_klarifikasi(self):
        def fakta(fact_id, lokasi):
            return {
                "fact_id": fact_id,
                "proposition": {
                    "subject": {"lemma": ["anak"], "kata": ["Anak"]},
                    "predicate": {"lemma": ["tidur"]},
                    "adjuncts": [{
                        "relation": "lokasi",
                        "value": {"lemma": ["di", lokasi], "kata": ["di", lokasi]},
                    }],
                },
                "provenance": {"source": "simulasi", "snapshot_id": fact_id},
                "certainty": "state",
            }

        hasil = Chatbot().kirim(
            "Di mana anak tidur?",
            fakta_karakter=[
                fakta("world-rumah", "rumah"),
                fakta("world-kantor", "kantor"),
            ],
        )
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertEqual(hasil["jawaban"]["status"], "perlu_klarifikasi")
        self.assertEqual(
            {item["fact_id"] for item in hasil["jawaban"]["evidence"]},
            {"world-rumah", "world-kantor"},
        )
        self.assertIsNone(hasil["jawaban"]["proposition"])



    def test_jadi_dan_larangan_keadaan_diproses_pipeline(self):
        hasil = Chatbot().kirim("aku cinta kamu, jadi jangan sedih ya")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(
            hasil["respons"],
            "Aku cinta kamu, jadi jangan sedih ya.",
        )


    def test_perbandingan_pilihan_daripada_lebih_baik_diproses_pipeline(self):
        hasil = Chatbot().kirim("daripada makan, lebih baik minum")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["respons"], "Daripada makan, lebih baik minum.")


class ChatInterfaceParticipantTests(unittest.TestCase):
    def test_cli_mengikat_pronomina_kamu_ke_lawan_bicara_sistem(self):
        masukan = iter(["Kamu baca buku", "Kamu baca apa?", "keluar"])
        keluaran = []
        jalankan(
            input_fn=lambda _prompt: next(masukan),
            output_fn=keluaran.append,
        )
        self.assertTrue(
            any(baris.strip() == "Joni: Buku." for baris in keluaran),
            keluaran,
        )


class ChatbotCompoundEventMemoryTests(unittest.TestCase):
    def test_pipeline_menyimpan_kedua_kejadian_dari_kalimat_berurutan(self):
        bot = Chatbot()
        hasil = bot.kirim("Aku makan nasi kemudian aku mandi.")

        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        fakta = bot.konteks["fakta"]
        self.assertEqual(len(fakta), 2)
        self.assertEqual(
            [item["proposition"]["predicate"]["lemma"] for item in fakta],
            [["makan"], ["mandi"]],
        )
        self.assertEqual(fakta[1]["event"]["relation_to_previous"], "urutan_waktu")
        self.assertEqual(fakta[1]["event"]["conjunction"], "kemudian")


    def test_pertanyaan_tindakan_setelah_mencocokkan_verba_dan_objek_acuan(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku makan nasi kemudian aku mandi.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Apa yang aku lakukan setelah makan nasi?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Mandi.")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"],
            ["mandi"],
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"],
            "turn-1-event-2",
        )

    def test_pertanyaan_tindakan_setelah_mengambil_kejadian_berikutnya(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku makan nasi kemudian aku mandi.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")
        self.assertEqual(len(bot.konteks["fakta"]), 2)
        self.assertEqual(
            [
                fakta["proposition"]["subject"]["participant_id"]
                for fakta in bot.konteks["fakta"]
            ],
            ["pengguna", "pengguna"],
        )

        pertanyaan = bot.kirim("Apa yang aku lakukan setelah makan?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Mandi.")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"],
            ["mandi"],
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"],
            "turn-1-event-2",
        )


    def test_pertanyaan_kemudian_mengambil_kejadian_berikutnya_tanpa_acuan(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku makan nasi kemudian aku mandi.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Apa yang aku lakukan kemudian?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Mandi.")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"],
            ["mandi"],
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"],
            "turn-1-event-2",
        )


    def test_pertanyaan_tindakan_sebelum_mengambil_kejadian_sebelumnya(self):
        bot = Chatbot()
        pernyataan = bot.kirim("Aku makan nasi kemudian aku mandi.")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("Apa yang aku lakukan sebelum mandi?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["intent"], "pertanyaan")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Makan nasi.")
        self.assertEqual(
            pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"],
            ["makan", "nasi"],
        )
        self.assertEqual(
            pertanyaan["jawaban"]["evidence"][0]["fact_id"],
            "turn-1-event-1",
        )


class ConversationRegressionTests(unittest.TestCase):
    def test_tidur_dirumah_dapat_disimpan_dan_dijawab(self):
        bot = Chatbot()
        pernyataan = bot.kirim("aku tidur dirumah")
        self.assertEqual(pernyataan["parser"], "cocok")
        self.assertEqual(pernyataan["semantik"], "lengkap")

        pertanyaan = bot.kirim("dimana aku tidur?")
        self.assertEqual(pertanyaan["parser"], "cocok")
        self.assertEqual(pertanyaan["semantik"], "lengkap")
        self.assertEqual(pertanyaan["status"], "dihasilkan")
        self.assertEqual(pertanyaan["respons"], "Di rumah.")
        self.assertEqual(pertanyaan["jawaban"]["proposition"]["nilai"]["lemma"], ["di", "rumah"])

    def test_pertanyaan_objek_modal_menargetkan_predikat_pelengkap(self):
        bot = Chatbot()
        hasil = bot.kirim(
            "Aku mau makan nasi. Kamu mau makan apa?",
            addressee_id="joni",
        )
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["jawaban"]["status"], "jawaban_negatif_berdasarkan_fakta")
        self.assertEqual(hasil["respons"], "Aku tidak makan.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-tidak-makan",
        )


    def test_pertanyaan_preferensi_makanan_dijawab_dengan_batas_sensorik_joni(self):
        bot = Chatbot()
        pembuka = bot.kirim("Aku makan nasi.", addressee_id="joni")
        self.assertIn(pembuka["respons"], {"Enak tidak?", "Kamu suka nasi?"})

        hasil = bot.kirim("Kamu suka nasi?", addressee_id="joni")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["jawaban"]["status"], "jawaban_negatif_berdasarkan_fakta")
        self.assertEqual(hasil["respons"], "Aku tidak bisa mencicipi nasi.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-tidak-bisa-mencicipi-nasi",
        )

    def test_pertanyaan_objek_minum_menggunakan_fakta_persona_joni(self):
        bot = Chatbot()
        hasil = bot.kirim(
            "Aku sedang minum air. Kamu sedang minum apa?",
            addressee_id="joni",
        )
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(
            hasil["jawaban"]["status"], "jawaban_negatif_berdasarkan_fakta"
        )
        self.assertEqual(hasil["respons"], "Aku tidak minum.")
        self.assertEqual(
            hasil["jawaban"]["evidence"][0]["fact_id"],
            "persona-joni-tidak-minum",
        )


    def test_fragmen_tujuan_menjadi_jawaban_kontekstual(self):
        bot = Chatbot()
        awal = bot.kirim("Aku pergi ke kampusmu.", addressee_id="joni")
        self.assertEqual(awal["parser"], "cocok")
        self.assertEqual(awal["respons"], "Apa tujuan kamu pergi ke kampusmu?")

        lanjut = bot.kirim("Untuk belajar.", addressee_id="joni")
        self.assertEqual(lanjut["parser"], "cocok")
        self.assertEqual(lanjut["semantik"], "lengkap")
        self.assertEqual(lanjut["intent"], "fragmen_tujuan")
        self.assertEqual(lanjut["status"], "dihasilkan")
        self.assertEqual(lanjut["respons"], "Untuk belajar.")


    def test_jawaban_tujuan_menerima_frasa_verbal_dengan_objek(self):
        bot = Chatbot()
        awal = bot.kirim("Aku pergi ke gunung.", addressee_id="joni")
        self.assertEqual(awal["respons"], "Apa tujuan kamu pergi ke gunung?")

        lanjut = bot.kirim("makan nasi", addressee_id="joni")
        self.assertEqual(lanjut["parser"], "cocok")
        self.assertEqual(lanjut["semantik"], "lengkap")
        self.assertEqual(lanjut["intent"], "fragmen_tujuan")
        self.assertEqual(lanjut["status"], "dihasilkan")
        self.assertEqual(lanjut["respons"], "Makan nasi.")

    def test_jawaban_tujuan_verbal_tanpa_untuk_dikenali_dari_konteks(self):
        bot = Chatbot()
        awal = bot.kirim("Aku pergi ke gunung.", addressee_id="joni")
        self.assertEqual(awal["respons"], "Apa tujuan kamu pergi ke gunung?")

        lanjut = bot.kirim("mandi", addressee_id="joni")
        self.assertEqual(lanjut["parser"], "cocok")
        self.assertEqual(lanjut["semantik"], "lengkap")
        self.assertEqual(lanjut["intent"], "fragmen_tujuan")
        self.assertEqual(lanjut["status"], "dihasilkan")
        self.assertEqual(lanjut["respons"], "Mandi.")


class NonNeuralRuntimeBoundaryTests(unittest.TestCase):
    def test_chatbot_tidak_mengimpor_model_neural_atau_retriever_dialog(self):
        sumber = Path("src/chatbot.py").read_text(encoding="utf-8")
        pohon = ast.parse(sumber, filename="src/chatbot.py")
        modul = set()
        for node in ast.walk(pohon):
            if isinstance(node, ast.Import):
                modul.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                modul.add(node.module)
        self.assertFalse(any("neural" in nama.casefold() for nama in modul))
        self.assertFalse(any("gemma" in nama.casefold() for nama in modul))
        self.assertNotIn("src.dialog_retriever", modul)
        self.assertNotIn("LocalNeuralGenerator", sumber)
        self.assertNotIn("DialogRetriever", sumber)

    def test_chatbot_tidak_menerima_konfigurasi_endpoint_model(self):
        import inspect
        parameter = inspect.signature(Chatbot.__init__).parameters
        self.assertNotIn("neural_endpoint", parameter)
        self.assertNotIn("persistent_memory", parameter)
