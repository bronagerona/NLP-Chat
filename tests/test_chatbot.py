import ast
import unittest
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
            "src/response_generator.py",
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
        self.assertEqual(kedua["intent"], "unknown")
        self.assertEqual(bot.konteks["giliran"], 2)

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

    def test_bentuk_morfologis_setara_menghasilkan_respons_setara(self):
        pasangan = [
            ("Aku nyanyi lagu.", "Aku menyanyikan lagu."),
            ("Aku main bola.", "Aku bermain bola."),
        ]
        for bentuk_dasar, bentuk_berimbuhan in pasangan:
            with self.subTest(pasangan=(bentuk_dasar, bentuk_berimbuhan)):
                hasil_dasar = Chatbot().kirim(bentuk_dasar)
                hasil_berimbuhan = Chatbot().kirim(bentuk_berimbuhan)
                self.assertEqual(hasil_dasar["parser"], "cocok")
                self.assertEqual(hasil_berimbuhan["parser"], "cocok")
                self.assertEqual(hasil_dasar["semantik"], "lengkap")
                self.assertEqual(hasil_berimbuhan["semantik"], "lengkap")
                self.assertEqual(hasil_dasar["respons"], hasil_berimbuhan["respons"])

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

    def test_klarifikasi_pertanyaan_eliptis_tanpa_konteks_spesifik(self):
        hasil = Chatbot().kirim("Kenapa?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "sebagian")
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIn("tentang alasan", hasil["respons"])
        self.assertIn("topik yang jelas", hasil["respons"])
        self.assertNotIn("makan", hasil["respons"])
        self.assertNotIn("tidur", hasil["respons"])

    def test_konteks_membatasi_topik_pertanyaan_eliptis_tanpa_menjawabnya(self):
        bot = Chatbot()
        sebelumnya = bot.kirim("Aku tidur.")
        self.assertEqual(sebelumnya["parser"], "cocok")
        hasil = bot.kirim("Kenapa?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "sebagian")
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertIn("alasan terkait tidur", hasil["respons"])
        self.assertIn("belum tersedia", hasil["respons"])
        self.assertNotIn("karena", hasil["respons"])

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

    def test_pertanyaan_umum_diproses_tanpa_retrieval_pengetahuan(self):
        hasil = Chatbot().kirim("Apa ibu kota Indonesia?")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertNotIn("pengetahuan", hasil)
        self.assertNotIn("Jakarta", hasil["respons"])

    def test_pertanyaan_tentang_proyek_tidak_diambil_dari_knowledge_base(self):
        hasil = Chatbot().kirim("Apa itu NLP-Chat?")
        self.assertEqual(hasil["intent"], "pertanyaan")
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

    def test_ajakan_mempertahankan_penanda_dan_fungsi_ujaran(self):
        hasil = Chatbot().kirim("Ayo makan!")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["fungsi_ujaran"], "ajakan")
        self.assertEqual(hasil["respons"], "ayo makan.")

    def test_pertanyaan_baru_direspons_tanpa_mengarang_fakta(self):
        contoh = (
            ("Bila kamu datang?", "waktu"),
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
                self.assertIn("tentang " + target, hasil["respons"])
                self.assertIn("informasi untuk menjawabnya belum tersedia", hasil["respons"])
                self.assertNotIn("Sumber:", hasil["respons"])

    def test_pertanyaan_jumlah_direspons_tanpa_mengarang_angka(self):
        hasil = Chatbot().kirim("Kamu punya berapa buku?")
        self.assertEqual(hasil["parser"], "cocok")
        self.assertEqual(hasil["semantik"], "lengkap")
        self.assertEqual(hasil["intent"], "pertanyaan")
        self.assertIn("tentang jumlah", hasil["respons"])
        self.assertIn("informasi untuk menjawabnya belum tersedia", hasil["respons"])
        self.assertNotIn("Sumber:", hasil["respons"])
        self.assertNotIn("pengetahuan", hasil)

    def test_pesan_kosong_tidak_menambah_giliran(self):
        bot = Chatbot()
        hasil = bot.kirim("   ")
        self.assertEqual(hasil["status"], "input_kosong")
        self.assertEqual(bot.konteks["giliran"], 0)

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

        bot.reset()
        self.assertEqual(bot.konteks, {
            "giliran": 0, "riwayat": [], "rujukan_aktif": None,
            "topik_aktif": None, "intent_terakhir": None,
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


class ChatInterfaceTests(unittest.TestCase):
    def test_antarmuka_menerima_beberapa_pesan_dan_keluar(self):
        masukan = iter(["Halo", "Terima kasih", "keluar"])
        keluaran = []
        jalankan(input_fn=lambda _: next(masukan), output_fn=keluaran.append)
        teks = "\n".join(keluaran)
        self.assertIn("Halo.", teks)
        self.assertNotIn("Sama-sama!", teks)
        self.assertIn("Sampai jumpa!", teks)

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


if __name__ == "__main__":
    unittest.main()
