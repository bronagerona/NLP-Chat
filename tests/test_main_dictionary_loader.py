import unittest

from main import muat_kamus, muat_record_kamus
from src.morphological_analyzer import analisis_morfologi
from src.normalizer import normalisasi
from src.tokenizer import tokenisasi


class MainDictionaryLoaderTests(unittest.TestCase):
    def test_loader_menghasilkan_record_dengan_field_kanonis(self):
        records = muat_record_kamus()
        self.assertEqual(set(records), set(muat_kamus()))
        for lemma, record in records.items():
            with self.subTest(lemma=lemma):
                self.assertEqual(set(record), {"lemma", "pos", "makna", "turunan"})
                self.assertEqual(record["lemma"], lemma)
                self.assertTrue(record["makna"] is None or (isinstance(record["makna"], str) and record["makna"].strip()))

    def test_seluruh_lemma_memiliki_satu_makna_non_kosong(self):
        records = muat_record_kamus()
        self.assertEqual(sum(record["makna"] is not None for record in records.values()), len(records))
        self.assertEqual(sum(record["makna"] is None for record in records.values()), 0)
        self.assertEqual(records["saya"]["makna"], "Kata ganti untuk menyebut diri orang yang sedang berbicara.")
        self.assertEqual(records["aku"]["makna"], "Kata ganti diri orang pertama tunggal dalam percakapan akrab.")
        self.assertEqual(records["apabila"]["makna"], "Kata penghubung yang menyatakan syarat atau kemungkinan terjadinya sesuatu.")
        self.assertEqual(records["sehingga"]["makna"], "Kata penghubung yang menyatakan akibat atau hasil dari keadaan atau peristiwa sebelumnya.")
        self.assertEqual(records["satu"]["makna"], "Bilangan yang menyatakan jumlah tepat satu.")
        self.assertEqual(records["dua"]["makna"], "Bilangan yang menyatakan jumlah dua.")
        self.assertEqual(records["kasih"]["makna"], "Perasaan sayang atau cinta kepada seseorang.")
        self.assertEqual(records["tidak"]["makna"], "Kata yang menyatakan penyangkalan atau ketiadaan suatu tindakan atau keadaan.")
        self.assertEqual(records["saja"]["makna"], "Partikel yang membatasi sesuatu pada hal yang disebutkan.")
        self.assertEqual(records["kecil"]["makna"], "Memiliki ukuran yang lebih rendah daripada ukuran umum atau pembandingnya.")
        self.assertEqual(records["makan"]["makna"], "Memasukkan makanan ke dalam tubuh melalui mulut untuk memperoleh tenaga.")
        self.assertEqual(records["ambil"]["makna"], "Mengambil sesuatu dari tempatnya atau dari pihak lain untuk dikuasai atau digunakan.")
        self.assertEqual(records["rumah"]["makna"], "Bangunan yang digunakan sebagai tempat tinggal.")
        self.assertEqual(records["minggu"]["makna"], "Jangka waktu tujuh hari berturut-turut.")
        self.assertEqual(records["antar"]["makna"], "Membawa atau mengirim seseorang atau sesuatu ke tempat tujuan.")
        self.assertEqual(records["bola"]["makna"], "Benda berbentuk bulat yang digunakan dalam berbagai permainan.")
        self.assertEqual(records["unduh"]["makna"], "Mengambil atau memindahkan berkas atau data dari sistem lain ke perangkat sendiri.")
        self.assertEqual(records["sekalipun"]["makna"], "Kata penghubung yang menyatakan bahwa sesuatu tetap terjadi meskipun ada keadaan yang berlawanan.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "unduh", "unggah", "periksa", "rancang", "susul", "tukar", "buru", "panjat",
            "gulung", "selam", "licin", "tajam", "tumpul", "sibuk", "ramah", "kelak",
            "barangkali", "justru", "melainkan", "sekalipun",
        )))
        self.assertEqual(records["hapus"]["makna"], "Menghilangkan tulisan, tanda, atau data dari suatu permukaan atau media.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "cukur", "sikat", "rakit", "bongkar", "pasang", "cabut", "ikat", "korek",
            "pahat", "tusuk", "ketuk", "olah", "jilat", "kerja", "bila", "kala", "amat",
            "waduh", "santap", "sadar", "bola", "lagu", "surat", "pensil", "pulpen", "tas",
            "sepatu", "baju", "celana", "topi", "piring", "gelas", "sendok", "garpu",
            "pisau", "komputer", "telepon", "mobil", "motor", "bus", "kereta", "jendela",
            "kursi", "dapur", "kebun", "buang", "kejar", "terbang", "ketik", "hapus",
        )))
        self.assertEqual(records["cetak"]["makna"], "Menghasilkan tulisan, gambar, atau bentuk dengan alat atau proses pencetakan.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "antar", "jemput", "kunjung", "rawat", "jaga", "hitung", "harap", "gosok",
            "lipat", "iris", "rebus", "panggang", "jahit", "cicip", "hirup", "kunyah",
            "telan", "aduk", "tuang", "angkat", "dorong", "lempar", "tangkap", "pukul",
            "tendang", "peluk", "cium", "sentuh", "pegang", "tekan", "geser", "putar",
            "belok", "parkir", "sewa", "sebar", "susun", "tata", "atur", "ukur", "timbang",
            "simak", "ucap", "siram", "tanam", "tuai", "gali", "bakar", "goreng", "cetak",
        )))
        self.assertEqual(records["pinjam"]["makna"], "Menggunakan sesuatu milik pihak lain untuk sementara dengan izin dan akan mengembalikannya.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "minggu", "tahun", "waktu", "jam", "menit", "detik", "pagi", "sore", "kopi",
            "teh", "roti", "ikan", "ayam", "daging", "sayur", "buah", "telur", "susu",
            "gula", "garam", "uang", "harga", "barang", "kamar", "pintu", "meja", "demikian",
            "lewat", "lusin", "ratus", "miliar", "triliun", "rawan", "alat", "benda",
            "masalah", "ajar", "jumpa", "tanya", "ikut", "jadi", "sebut", "catat",
            "simpan", "hubung", "tonton", "nyanyi", "tari", "potong", "pinjam",
        )))
        self.assertEqual(records["hari"]["makna"], "Jangka waktu sekitar dua puluh empat jam.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "dapat", "hendak", "istirahat", "siang", "malam", "khawatir", "rumah", "buku",
            "nasi", "nama", "orang", "anak", "ibu", "bapak", "ayah", "mama", "papa",
            "adik", "kakak", "teman", "guru", "murid", "sekolah", "kampus", "kantor",
            "pasar", "toko", "kota", "desa", "negara", "dunia", "bumi", "langit", "laut",
            "sungai", "gunung", "hutan", "pohon", "bunga", "daun", "air", "api", "tanah",
            "batu", "hujan", "angin", "matahari", "bulan", "bintang", "hari",
        )))
        self.assertEqual(records["boleh"]["makna"], "Mendapat izin atau diperkenankan melakukan sesuatu.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "ambil", "taruh", "bawa", "buka", "tutup", "masuk", "keluar", "naik", "turun",
            "mulai", "selesai", "tunggu", "cari", "pikir", "ingat", "lupa", "coba", "buat",
            "masak", "cuci", "mandi", "pakai", "ganti", "tinggal", "hidup", "mati", "tumbuh",
            "kirim", "minta", "tolak", "setuju", "bantu", "percaya", "bilang", "paham", "ajak",
            "undang", "panggil", "pindah", "pilih", "kumpul", "menang", "kalah", "gagal",
            "ada", "punya", "bisa", "harus", "perlu", "boleh",
        )))
        self.assertEqual(records["beri"]["makna"], "Menyerahkan sesuatu kepada orang lain untuk dimiliki atau digunakan.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "bodoh", "rajin", "malas", "kaya", "miskin", "mahal", "murah", "penuh",
            "kosong", "sama", "beda", "jauh", "bahagia", "kesal", "bosan", "ramai",
            "sepi", "aman", "kuat", "lemah", "gelap", "terang", "makan", "minum",
            "pergi", "datang", "pulang", "tidur", "bangun", "duduk", "jalan", "lari",
            "lihat", "dengar", "bicara", "jawab", "baca", "tulis", "main", "tahu",
            "kenal", "ingin", "mau", "suka", "cinta", "benci", "beli", "jual", "bayar", "beri",
        )))
        self.assertEqual(records["pintar"]["makna"], "Memiliki kemampuan berpikir, memahami, atau belajar dengan baik.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "kecil", "baik", "buruk", "bagus", "jelek", "tinggi", "rendah", "panjang",
            "pendek", "lebar", "sempit", "tebal", "tipis", "berat", "ringan", "cepat",
            "lambat", "mudah", "sulit", "lama", "tua", "muda", "panas", "dingin",
            "hangat", "basah", "kering", "bersih", "kotor", "cantik", "indah", "jelas",
            "enak", "lezat", "pahit", "manis", "asin", "pedas", "senang", "sedih",
            "gembira", "marah", "takut", "lapar", "haus", "kenyang", "capek", "sakit",
            "sehat", "pintar",
        )))
        self.assertEqual(records["sudah"]["makna"], "Kata yang menyatakan bahwa suatu tindakan telah selesai atau keadaan telah tercapai.")
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "saja", "aja", "sih", "dong", "kok", "deh", "lah", "kan", "ya", "pun",
            "sudah", "masih", "sangat", "sekali", "agak", "cukup", "lebih", "paling",
            "juga", "hanya", "cuma", "selalu", "sering", "jarang", "kadang", "pernah",
            "baru", "segera", "hampir", "sekarang", "nanti", "tadi", "kemarin", "besok",
            "lusa", "dulu", "kini", "mungkin", "pasti", "tentu", "memang", "benar",
            "langsung", "perlahan", "lagi", "pula", "terus", "kembali", "sungguh", "besar",
        )))
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan",
            "sepuluh", "sebelas", "belas", "puluh", "seratus", "seribu", "sejuta",
            "nol", "pertama", "banyak", "sedikit", "semua", "beberapa", "setiap",
            "seluruh", "halo", "hai", "hei", "selamat", "terima", "kasih", "makasih",
            "maaf", "tolong", "oke", "wah", "aduh", "hore", "permisi", "mohon",
            "astaga", "ayo", "yuk", "tidak", "bukan", "jangan", "belum", "tak",
            "nggak", "gak", "enggak", "ga",
        )))
        self.assertTrue(all(records[lemma]["makna"] for lemma in (
            "sehingga", "lalu", "kemudian", "serta", "meskipun", "walaupun", "supaya",
            "agar", "bahwa", "ketika", "saat", "setelah", "sebelum", "namun",
            "sedangkan", "padahal", "maka", "sementara", "seperti", "daripada",
            "apa", "siapa", "kapan", "mana", "mengapa", "kenapa", "bagaimana",
            "berapa", "di", "ke", "dari", "pada", "dengan", "oleh", "tentang",
            "untuk", "bagi", "dalam", "atas", "bawah", "antara", "terhadap",
            "sampai", "hingga", "tanpa", "sejak", "selama", "sekitar", "dekat", "satu",
        )))

    def test_pipeline_menerima_proyeksi_lemma_pos_saja(self):
        kamus = muat_kamus()
        self.assertGreaterEqual(len(kamus), 500)
        self.assertTrue(all(isinstance(pos, str) for pos in kamus.values()))
        self.assertNotIn("makna", kamus)
        self.assertEqual(len(set(kamus.values())), 12)

    def test_kata_yang_hanya_muncul_di_gloss_tidak_menjadi_lemma(self):
        kamus = muat_kamus()
        self.assertNotIn("tunggal", kamus)  # muncul di gloss lemma "aku"
        tokens = tokenisasi("tunggal")
        hasil = analisis_morfologi(tokens, normalisasi(tokens), kamus)
        self.assertEqual(hasil[0]["status_morfologi"], "tidak_ditemukan")
        self.assertEqual(hasil[0]["token_normal"], "tunggal")

    def test_proyeksi_mempertahankan_pos_kanonis(self):
        kamus = muat_kamus()
        self.assertEqual(kamus["makan"], "verba")
        self.assertEqual(kamus["saya"], "pronomina")


if __name__ == "__main__":
    unittest.main()
