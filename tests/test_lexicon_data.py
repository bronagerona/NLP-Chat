import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KAMUS_PATH = ROOT / "data" / "kamus.json"


class DataKamusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with KAMUS_PATH.open("r", encoding="utf-8") as file:
            cls.kamus = json.load(file)

    def test_jumlah_entri_tepat_550(self):
        self.assertEqual(len(self.kamus), 550)

    def test_setiap_entri_memiliki_satu_label_pos_string(self):
        self.assertTrue(all(isinstance(pos, str) for pos in self.kamus.values()))

    def test_bentuk_turunan_tidak_disimpan_di_kamus(self):
        for kata in ("membaca", "menulis", "bermain", "belajar", "bekerja", "mengerti", "sarapan", "silakan", "terlalu", "makanan", "minuman", "pakaian", "apakah", "siapakah", "mengerti", "sarapan", "silakan", "terlalu"):
            with self.subTest(kata=kata):
                self.assertNotIn(kata, self.kamus)

    def test_bentuk_tanya_gabungan_tidak_dimasukkan(self):
        for kata in ("dimana", "kemana", "darimana"):
            self.assertNotIn(kata, self.kamus)

    def test_kata_waktu_diklasifikasikan_sebagai_nomina(self):
        self.assertEqual(self.kamus["siang"], "nomina")
        self.assertEqual(self.kamus["malam"], "nomina")

    def test_kata_inti_tambahan_tersedia(self):
        for kata in ("kamar", "pintu", "meja", "bola", "lagu", "surat", "pensil", "pulpen", "tas", "sepatu", "baju", "celana", "topi", "piring", "gelas", "sendok", "garpu", "pisau", "komputer", "telepon", "mobil", "motor", "bus", "kereta", "jendela", "kursi", "dapur", "kebun", "selam"):
            self.assertEqual(self.kamus[kata], "nomina")

    def test_seperti_dan_daripada_diklasifikasikan_sebagai_preposisi(self):
        self.assertEqual(self.kamus["seperti"], "preposisi")
        self.assertEqual(self.kamus["daripada"], "preposisi")

    def test_kata_bilangan_dan_kuantitas_diklasifikasikan_sebagai_numeralia(self):
        kata_numeralia = ("satu", "dua", "sebelas", "belas", "puluh", "pertama", "banyak", "sedikit", "semua", "beberapa", "setiap", "seluruh")
        for kata in kata_numeralia:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "numeralia")

    def test_terima_dan_kasih_memiliki_pos_kanonis(self):
        self.assertEqual(self.kamus["terima"], "verba")
        self.assertEqual(self.kamus["kasih"], "nomina")

    def test_pronomina_dan_kata_penunjuk_memiliki_pos_kanonis(self):
        kelompok = {
            "pronomina": ("saya", "aku", "kamu", "engkau", "anda", "dia", "ia", "beliau", "kami", "kita", "mereka", "kalian", "ku", "kau", "mu"),
            "penunjuk": ("ini", "itu", "demikian", "sini", "situ", "sana", "begini", "begitu"),
        }
        for pos, daftar_kata in kelompok.items():
            for kata in daftar_kata:
                with self.subTest(kata=kata, pos=pos):
                    self.assertEqual(self.kamus[kata], pos)


    def test_interjeksi_verba_permintaan_kata_ingkar_dan_partikel(self):
        kelompok = {
            "interjeksi": ("halo", "hai", "hei", "selamat", "makasih", "maaf", "oke", "wah", "aduh", "hore", "permisi", "waduh", "astaga", "ayo", "yuk"),
            "verba": ("tolong", "mohon"),
            "adverbia": ("tidak", "bukan", "jangan", "belum", "tak", "nggak", "gak", "enggak", "ga"),
            "partikel": ("saja", "aja", "sih", "dong", "kok", "deh", "lah", "kan", "ya", "pun"),
        }
        for pos, daftar_kata in kelompok.items():
            for kata in daftar_kata:
                with self.subTest(kata=kata, pos=pos):
                    self.assertEqual(self.kamus[kata], pos)


    def test_adverbia_dan_kata_yang_dialihkan_memiliki_pos_kanonis(self):
        kelompok = {
            "adverbia": ("tidak", "bukan", "jangan", "belum", "tak", "nggak", "gak", "enggak", "ga", "sudah", "masih", "sangat", "sekali", "agak", "cukup", "lebih", "paling", "juga", "hanya", "cuma", "selalu", "sering", "jarang", "kadang", "pernah", "segera", "hampir", "sekarang", "nanti", "tadi", "kemarin", "besok", "lusa", "dulu", "kini", "mungkin", "pasti", "tentu", "memang", "langsung", "amat", "perlahan", "lagi", "pula", "terus", "sungguh"),
            "adjektiva": ("benar", "baru"),
            "verba": ("kembali",),
        }
        for pos, daftar_kata in kelompok.items():
            for kata in daftar_kata:
                with self.subTest(kata=kata, pos=pos):
                    self.assertEqual(self.kamus[kata], pos)


    def test_adjektiva_batch_6_memiliki_pos_kanonis(self):
        kata_adjektiva = ["baru","benar","besar","kecil","baik","buruk","bagus","jelek","tinggi","rendah","panjang","pendek","lebar","sempit","tebal","tipis","berat","ringan","cepat","lambat","mudah","sulit","lama","tua","muda","panas","dingin","hangat","basah","kering","bersih","kotor","cantik","indah","jelas","enak","lezat","pahit","manis","asin","pedas","senang","sedih","gembira","marah","takut","lapar","haus","kenyang","capek","sakit","sehat","pintar","bodoh","rajin","malas","kaya","miskin","mahal","murah","penuh","kosong","sama","beda","jauh","bahagia","kesal","bosan","ramai","sepi","aman","kuat","lemah","gelap","terang","rawan"]
        for kata in kata_adjektiva:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "adjektiva")

    def test_verba_batch_7_memiliki_pos_kanonis(self):
        kata_verba = ["terima","tolong","mohon","kembali","makan","minum","pergi","datang","pulang","tidur","bangun","duduk","jalan","lari","lihat","dengar","bicara","jawab","baca","tulis","main","tahu","kenal","ingin","mau","suka","cinta","benci","beli","jual","bayar","beri","ambil","taruh","bawa","buka","tutup","masuk","keluar","naik","turun","mulai","selesai","tunggu","cari","pikir","ingat","lupa","coba","buat","masak","cuci","mandi","pakai","ganti","tinggal","hidup","mati","tumbuh","kirim","minta","tolak","setuju","bantu","percaya","bilang","paham","ajak","undang","panggil","pindah","pilih","kumpul","menang","kalah","gagal","ada","punya","bisa","harus","perlu","boleh","dapat","hendak","istirahat","santap","ajar","jumpa","ikut","jadi","sebut","catat","simpan","hubung","tonton","nyanyi","tari","potong","pinjam","antar","jemput","kunjung","rawat","jaga","hitung","harap","gosok","lipat","iris","rebus","panggang","jahit","cicip","hirup","kunyah","telan","aduk","tuang","angkat","dorong","lempar","tangkap","pukul","tendang","peluk","cium","sentuh","pegang","tekan","geser","putar","belok","parkir","sewa","sebar","susun","tata","atur","ukur","timbang","simak","ucap","siram","tanam","tuai","gali","bakar","goreng","cetak","cukur","sikat","rakit","bongkar","pasang","cabut","ikat","korek","pahat","tusuk","ketuk","olah","jilat"]
        for kata in kata_verba:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "verba")
        self.assertEqual(self.kamus["khawatir"], "adjektiva")

    def test_nomina_batch_8_memiliki_pos_kanonis(self):
        kata_nomina = ["kasih","siang","malam","rumah","buku","nasi","nama","orang","anak","ibu","bapak","ayah","mama","papa","adik","kakak","teman","guru","murid","sekolah","kampus","kantor","pasar","toko","kota","desa","negara","dunia","bumi","langit","laut","sungai","gunung","hutan","pohon","bunga","daun","air","api","tanah","batu","hujan","angin","matahari","bulan","bintang","hari","minggu","tahun","waktu","jam","menit","detik","pagi","sore","kopi","teh","roti","ikan","ayam","daging","sayur","buah","telur","susu","gula","garam","uang","harga","barang","kamar","pintu","meja","alat","benda","masalah"]
        for kata in kata_nomina:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "nomina")

    def test_kata_tanya_batch_9_memiliki_pos_kanonis(self):
        kata_tanya = ["apa","siapa","bila","kapan","mana","mengapa","kenapa","bagaimana","berapa"]
        for kata in kata_tanya:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "tanya")

    def test_konjungsi_preposisi_batch_10_memiliki_pos_kanonis(self):
        kelompok = {"konjungsi":["dan","atau","tetapi","tapi","karena","jika","kalau","apabila","sehingga","lalu","kemudian","serta","meskipun","walaupun","supaya","agar","bahwa","ketika","saat","setelah","sebelum","namun","sedangkan","padahal","maka","sementara"],"preposisi":["seperti","daripada","di","ke","dari","pada","dengan","oleh","tentang","untuk","bagi","dalam","atas","bawah","antara","lewat","terhadap","sampai","hingga","tanpa","sejak","selama","sekitar","dekat"]}
        for kata in kelompok["konjungsi"]:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "konjungsi")
        for kata in kelompok["preposisi"]:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "preposisi")

    def test_numeralia_batch_11_memiliki_pos_kanonis(self):
        kata_numeralia = ["tiga","empat","lima","enam","tujuh","delapan","sembilan","sepuluh","seratus","seribu","sejuta","nol","lusin","ratus","miliar","triliun"]
        for kata in kata_numeralia:
            with self.subTest(kata=kata):
                self.assertEqual(self.kamus[kata], "numeralia")

if __name__ == "__main__":
    unittest.main()
