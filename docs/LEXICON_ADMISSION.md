# Lexicon Admission

## Tujuan
Lexicon Admission adalah gerbang pemeriksaan untuk usulan lema baru, termasuk batch puluhan atau ratusan calon. Tool menjaga data/kamus.json tetap berisi lema dasar atau lema leksikal yang disetujui, dengan tepat satu POS per lema. Tool **tidak pernah menambahkan, menghapus, atau mengubah** isi kamus utama.

## Cara kerja batch
Satu kali GitHub Actions menjalankan seluruh daftar pada kamus/kandidat_lema.json. Tidak perlu mengirim calon satu per satu. Workflow berjalan saat file kandidat, kamus, pemeriksa, atau test berubah di push/PR ke main, dan dapat dijalankan manual melalui Actions > Lexicon Admission > Run workflow.

Workflow menghasilkan tiga laporan sebagai artifact bernama laporan-lexicon-admission selama 30 hari:
- `laporan_admisi.json` — hasil pemeriksaan struktur dan konflik kandidat.
- `laporan_admisi.md` — ringkasan batch dan tabel seluruh calon.
- `laporan_integrasi_linguistik.json` — hasil pengujian kandidat melalui alat linguistik.

## Pemeriksaan admission
1. File kandidat dan kamus harus berupa object JSON.
2. Daftar calon_lema harus berupa array dan jumlahnya cocok dengan field jumlah.
3. Setiap calon berupa satu token huruf kecil (a-z).
4. Setiap calon memiliki tepat satu POS berupa string dari 12 kategori proyek.
5. Calon tidak boleh sudah ada di kamus utama.
6. Calon tidak boleh berulang di dalam daftar yang sama.
7. Laporan menampilkan distribusi POS, screening lema dasar, dan alasan status setiap lema.
8. Screening lema memeriksa pola prefiks, sufiks, konfiks, pemulihan nasal, serta daftar bentuk yang sudah memiliki bukti linguistik; hasilnya sinyal pemeriksaan, bukan vonis otomatis.
9. Kandidat yang tidak menghasilkan kecocokan dasar di kamus tetap berstatus belum terbukti sebagai kata dasar; hasil negatif heuristik bukan sertifikasi lema.

## Pengujian integrasi batch
Script `scripts/candidate_linguistic_integration.py` menggabungkan calon ke **salinan kamus di memori**, bukan ke file kamus utama, lalu menjalankan:

- **Lexical Analyzer:** semua calon harus ditemukan dengan lemma dan POS yang tepat.
- **Morphological Analyzer:** semua calon harus dikenali sebagai lemma persis, tanpa dipotong sebagai imbuhan.
- **Parser:** kandidat nomina, verba, adjektiva, dan adverbia diuji pada pola dasar yang sesuai. Konjungsi `melainkan` dan `sekalipun` diuji agar dikenali sebagai kata, tetapi dilaporkan terpisah karena pola majemuknya belum didukung parser.

Untuk batch 50 saat ini, target pengujian parser adalah 48 kandidat pada pola yang sudah didukung dan 2 konjungsi berstatus `DIKENALI_POLA_BELUM_DIDUKUNG`. Status tersebut bukan kegagalan pengenalan kata; itu penanda batas grammar/parser yang diketahui.

Pengujian morfologi batch ini memastikan pengenalan lema persis. Bentuk berimbuhan tidak dibuat secara otomatis dari setiap kandidat karena tidak semua kata dapat diberi imbuhan yang sama secara linguistik. Bentuk turunan hanya ditambahkan sebagai kasus uji ketika bentuk dan aturan linguistiknya sudah ditetapkan.

## Arti hasil
- **LULUS** — alat yang diuji mengenali lema dan POS sesuai data kandidat.
- **DIKENALI_POLA_BELUM_DIDUKUNG** — parser mengenali token dan POS, tetapi pola sintaksisnya belum termasuk cakupan parser.
- **GAGAL** — alat tidak mengenali lema/POS atau hasilnya tidak sesuai harapan.

Lolos pengujian teknis **bukan** persetujuan linguistik final. Screening ini menjalankan pola prefiks, sufiks, konfiks, dan pemulihan nasal terhadap 500 lema kamus, serta aturan khusus yang didukung rujukan linguistik. Hasil negatif hanya berarti tidak ditemukan pola yang bisa dibuktikan oleh aturan saat ini; hasil itu bukan bukti bahwa kata pasti merupakan kata dasar.

Hasil screening batch 50 calon:
- **1 indikasi turunan terkonfirmasi:** `melainkan`, berasal dari dasar `lain` dengan konfiks `me-/-kan`. Rekomendasi screening: keluarkan dari daftar calon lema dasar. Dasar `lain` belum ada di kamus, tetapi asal-usul ini didukung kajian linguistik. (Mujid F. Amin, 2018, [Konjungsi yang Berasal dari Kata Berafiks dalam Bahasa Indonesia](https://ejournal.undip.ac.id/index.php/nusa/article/download/18330/12826), hlm. 131.)
- **1 bentuk leksikal serangkai yang perlu keputusan proyek:** `sekalipun`. Dalam fungsi konjungsi konsesif, kajian tersebut menguraikan pembentukannya dari `sekali + pun`; EYD V menetapkan bentuk konjungsi ini ditulis serangkai. Jadi ini bukan kata dasar tunggal, tetapi bentuk konjungsi padu yang dapat dipertimbangkan sebagai lema leksikal mandiri hanya jika kebijakan proyek mengizinkan bentuk leksikal serangkai. ([Kajian linguistik, hlm. 133](https://ejournal.undip.ac.id/index.php/nusa/article/download/18330/12826); [EYD V — Partikel](https://ejaan.kemendikdasmen.go.id/eyd/penulisan-kata/partikel/).)
- **48 calon:** tidak ditemukan indikasi turunan oleh pola otomatis saat ini. Semua tetap perlu tinjauan ejaan, makna, relevansi, POS kanonis, dan pemakaian.

Pemeriksa belum dapat membuktikan semua kemungkinan sejarah kata, komposisi, atau leksikalisasi. Ia juga tidak memutuskan POS kanonis atau frekuensi. Keputusan akhir untuk setiap calon tetap harus dicatat sebelum penerimaan.

## Menjalankan lokal
```bash
python scripts/lexicon_admission.py
python scripts/candidate_linguistic_integration.py --output artifacts/laporan_integrasi_linguistik.json
python -m unittest tests.test_lexicon_admission -v
python -m unittest tests.test_candidate_linguistic_integration -v
```

## Alur penerimaan
1. Siapkan calon lema dan alasan kebutuhan.
2. Jalankan satu batch Lexicon Admission.
3. Jalankan pengujian integrasi batch pada Lexical Analyzer, Morphological Analyzer, dan cakupan Parser.
4. Tinjau laporan kegagalan dan batas parser; jangan menyamakan pola yang belum didukung dengan kata unknown.
5. Periksa status lema dasar/lema leksikal, ejaan, makna, POS kanonis, bukti pemakaian, dan kebutuhan pengujian.
6. Catat keputusan manusia: diterima, ditolak, atau ditunda.
7. Minta persetujuan eksplisit sebelum mengubah kamus.
8. Setelah disetujui, lakukan perubahan kamus secara terpisah, jalankan validator dan seluruh regression test, lalu perbarui dokumentasi.

**Batas keselamatan:** workflow hanya memeriksa dan menghasilkan laporan. Kandidat hanya dimasukkan ke salinan kamus di memori untuk pengujian; workflow tidak menulis ke `data/kamus.json`, tidak membuat kata turunan secara otomatis, dan tidak mengubah target jumlah kamus. Persetujuan manusia tetap wajib.
