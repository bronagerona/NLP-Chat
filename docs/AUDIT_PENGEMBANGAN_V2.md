# Audit Pengembangan Sistem NLP-Chat v2
## Temuan kondisi implementasi pada branch main

**Tanggal audit:** 2026-12-01  
**Branch:** `main`  
**Commit yang diaudit:** `a1cfe9945d6870eefb858a747608b99f7a2f04ad` (perubahan checklist audit sebelum laporan ini)  
**Jenis audit:** baca-saja; tidak ada perubahan kode, kamus, atau perilaku runtime.

Audit ini membandingkan source, test, dan dokumentasi yang ada dengan peta kerja `CHECKLIST_V2.md`. Temuan di bawah membedakan apa yang sudah diimplementasikan, batas yang sudah diuji, dan pekerjaan yang belum terbukti.

## 1. Gambaran alur runtime

Dari `src/chatbot.py`, alur utama saat ini adalah:

1. `parse_teks` — tokenisasi/normalisasi, analisis leksikal dan morfologi, lalu parsing.
2. `interpretasi_semantik` — membentuk frame dari hasil parser.
3. `kenali_intent` — mengenali fungsi ujaran dengan pola awal dan bukti parser/semantik.
4. `kelola_dialog` — memperbarui konteks dan menyelesaikan rujukan terbatas.
5. `buat_respons` — merealisasikan frame semantik dan konteks menjadi respons.

Alur ini sudah berbasis pipeline NLP. Namun, pipeline yang terhubung belum sama dengan kemampuan percakapan bebas yang luas: cakupan struktur, representasi makna, konteks, dan realisasi respons masih terbatas.

## 2. Temuan per subsistem

### A. Fondasi semantik leksikal

**Kondisi terverifikasi**
- `data/kamus.json` berisi tepat **550 lema** dan **12 kategori POS**.
- Kamus saat ini merupakan inventaris lema dan POS, bukan basis definisi/sense leksikal yang kaya.
- Tidak ditemukan lapisan data semantik leksikal khusus yang terpisah dan digunakan oleh pipeline.

**Kesenjangan**
- Sistem belum mempunyai kontrak eksplisit untuk sense/makna lema, kelas semantik, pembatasan pemakaian, atau relasi leksikal.
- Semantic Interpreter masih banyak bergantung pada lemma, POS, dan aturan hard-coded.

**Rekomendasi**
- Rancang lapisan semantik leksikal terpisah dari `data/kamus.json` dan Knowledge Base.
- Jangan mengisi seluruh 550 lema secara massal. Mulai dari sampel lema yang dibutuhkan oleh kasus uji dan perluas hanya berdasarkan bukti.
- Jangan mengubah kamus 550 lema tanpa persetujuan eksplisit.

### B. Semantic Interpreter

**Kondisi terverifikasi**
- Sudah menghasilkan frame yang memuat jenis kalimat, pelaku, predikat, objek, pelengkap, keterangan, polaritas, target pertanyaan, serta relasi antarklausa sederhana.
- Mempertahankan status lengkap/sebagian/tidak tersedia.
- Menangani negasi dasar, pertanyaan yang didukung, dan beberapa relasi klausa.

**Kesenjangan**
- Fungsi sintaksis parser dipetakan langsung ke label semantik umum. Contohnya unsur S diperlakukan sebagai `pelaku`, dan O sebagai `objek`; fungsi sintaksis dan peran semantik belum dipisahkan secara formal.
- Kategori predikat masih kasar (tindakan/keadaan/identitas/belum diklasifikasikan).
- Informasi aspek, waktu, modalitas, kuantifikasi, cakupan negasi, dan makna multi-sense belum direpresentasikan secara menyeluruh.
- Relasi antarklausa hanya mempertahankan bentuk yang disediakan parser; cakupannya masih terbatas.

**Rekomendasi**
- Tetapkan kontrak frame semantik yang membedakan fungsi sintaksis dari peran semantik.
- Rancang perluasan frame dan status ambiguitas sebelum menambah banyak aturan.
- Hubungkan ke data semantik leksikal setelah skema terpisah disepakati.

### C. Parser dan tata bahasa

**Kondisi terverifikasi**
- Parser memiliki aturan eksplisit untuk pola dasar, valensi verba yang telah diaudit, pertanyaan tertentu, konstruksi eksistensial, perintah, pasif beragen, dan kalimat majemuk dua klausa tertentu.
- Hasil parser membedakan cocok, sebagian, dan tidak cocok.
- Penanganan unknown dan objek yang tidak didukung cukup konservatif.

**Kesenjangan**
- `_parse_majemuk` secara eksplisit membatasi penguraian pada dua klausa.
- Frasa nomina kompleks, inversi yang lebih luas, klausa bertingkat, elipsis, dan variasi struktur percakapan belum menjadi cakupan umum.
- Pasif tanpa agen eksplisit tetap memiliki batas yang telah dicatat dalam evaluasi.
- Parser masih memakai kelompok valensi dan pola eksplisit; cakupan tidak otomatis meluas hanya karena lema tersedia.

**Rekomendasi**
- Perluas berdasarkan korpus dan kegagalan yang dapat direproduksi.
- Pertahankan hasil parsial ketika struktur belum didukung; jangan memaksakan S/P/O.

### D. Morphological Analyzer

**Kondisi terverifikasi**
- Menerapkan aturan prefiks, sufiks, konfiks, peluluhan, klitik, dan beberapa pola reduplikasi.
- Pencarian lema berantai memiliki batas lapisan maksimum tiga.
- Analisis bersifat konservatif dan memerlukan kandidat lema yang terdaftar di kamus.

**Kesenjangan**
- Belum ada bukti audit korpus luas untuk seluruh bentuk tidak baku, variasi percakapan, alomorf, dan kombinasi afiks.
- Kegagalan bentuk turunan perlu dipisahkan dari kebutuhan lema baru.

**Rekomendasi**
- Kumpulkan contoh unknown/gagal dari percakapan uji, kelompokkan berdasarkan pola, lalu uji false positive sebelum menambah aturan.
- Jangan menjadikan penambahan lema sebagai solusi otomatis untuk kegagalan morfologi.

### E. Dialog Manager

**Kondisi terverifikasi**
- Konteks bersifat per sesi, memiliki riwayat maksimum 10 pesan, topik aktif, rujukan aktif, dan intent terakhir.
- Resolusi rujukan yang terbukti saat ini terutama untuk pronomina pelaku tunggal berdasarkan referen aktif dari giliran sebelumnya.
- Pertanyaan eliptis dapat memakai topik dari giliran sebelumnya dengan batas tertentu.
- Ada kontrol agar rujukan terputus oleh pesan perantara tidak dipaksakan.

**Kesenjangan**
- Objek pronominal belum diselesaikan.
- Rujukan jamak, banyak kandidat, multi-entitas, koreksi pengguna, dan perubahan topik yang lebih kompleks belum ditangani secara umum.
- Riwayat 10 pesan disimpan, tetapi mekanisme resolusi yang ada tidak melakukan pemahaman menyeluruh atas seluruh riwayat; banyak keputusan masih bergantung pada konteks giliran sebelumnya.

**Rekomendasi**
- Perluas model kandidat referen dan aturan resolusi secara bertahap, dimulai dari objek pronominal dengan kasus tunggal yang tidak ambigu.
- Uji kasus ambigu sebagai kontrol negatif; jangan memilih referen secara paksa.

### F. Response Generator

**Kondisi terverifikasi**
- Generator membentuk respons dari frame semantik dan konteks.
- Test menunjukkan label intent yang berbeda tidak mengubah realisasi frame yang sama; frame berbeda menghasilkan isi berbeda.
- Sapaan pembuka tetap dihasilkan langsung oleh Response Generator; ini bukan penggunaan Knowledge Base dan bukan retrieval.
- Generator tidak mengakses Knowledge Base atau retrieval.
- Pertanyaan yang tidak memiliki informasi jawaban direspons dengan menyatakan informasi belum tersedia, bukan membuat fakta.

**Kesenjangan utama**
- Respons pernyataan umumnya berupa pengulangan/parafrasa struktur pengguna dengan pembuka seperti “Saya menangkap informasi berikut”.
- Pertanyaan faktual yang tidak memiliki data tidak dapat dijawab; respons hanya mengidentifikasi target pertanyaan dan menyatakan informasi belum tersedia.
- Repertoar tindak tutur, tanggapan kontekstual, pertanyaan klarifikasi yang spesifik, dan variasi realisasi masih terbatas.
- Realisasi kalimat majemuk dibatasi dua klausa dan relasi tertentu.

**Rekomendasi**
- Kembangkan generator dari frame yang lebih kaya, bukan dari template intent.
- Bedakan respons pemahaman, tanggapan dialog, klarifikasi, dan jawaban yang memang didukung data.
- Jangan mengklaim sistem sudah mampu menjawab pertanyaan faktual umum hanya karena dapat mengenali bentuk pertanyaannya.

### G. Intent Recognition

**Kondisi terverifikasi**
- Sapaan dikenali hanya pada giliran pertama.
- Permintaan dan pertanyaan dikenali melalui pola/struktur tertentu.
- Intent dipakai sebagai metadata/sinyal; Response Generator menyatakan intent bukan pemilih isi jawaban.

**Kesenjangan**
- Klasifikasi fungsi ujaran masih terbatas; banyak ujaran selain sapaan, permintaan, dan pertanyaan berakhir sebagai `unknown`.
- Belum ada inventaris tindak tutur percakapan yang luas (misalnya persetujuan, penolakan, koreksi, ucapan terima kasih, perkenalan, dan respons sosial).

**Rekomendasi**
- Perluas pengenalan fungsi ujaran hanya setelah kontrak frame dan evaluasi respons jelas.
- Jangan membuat tabel balasan tetap per intent.

### H. Integrasi pipeline dan Knowledge Base

**Kondisi terverifikasi**
- `src/chatbot.py` menghubungkan parser, semantic interpreter, intent recognition, dialog manager, dan response generator.
- `src/chatbot.py` tidak mengimpor `knowledge_base` atau `knowledge_retrieval`.
- `src/response_generator.py` secara eksplisit menyatakan tidak mengakses Knowledge Base/retrieval.
- Tes Chatbot memeriksa pertanyaan umum/proyek tidak dijawab dari KB; tes retrieval menguji modul retrieval secara terpisah.

**Kesimpulan**
- Audit diperluas ke modul runtime inti: `main.py`, `src/chatbot.py`, Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Response Generator. Tidak ditemukan import langsung `knowledge_base` atau `knowledge_retrieval`.
- Sapaan awal juga tidak menggunakan KB: respons pembuka berasal dari konstanta lokal Response Generator.
- Ditambahkan tes AST `test_pipeline_runtime_terisolasi_dari_knowledge_base_dan_retrieval` untuk mencegah modul runtime inti mengimpor KB/Retrieval. Tes sapaan dan tes pertanyaan umum/proyek tanpa retrieval tetap dipertahankan.
- Keputusan arsitektur terbaru: **isolasi penuh KB/Retrieval dari semua runtime percakapan, termasuk sapaan awal**. Modul dan data lama tetap disimpan sebagai legacy nonaktif; tidak dihapus.
- Modul dan data KB tetap ada secara terpisah. Audit ini bukan alasan untuk menghapusnya atau mengubah batas penggunaannya.

### I. Evaluasi percakapan

**Kondisi terverifikasi**
- Korpus `tests/data/percakapan_bebas.json` memuat 9 sesi dan 22 giliran.
- Tes memeriksa status parser/semantik serta beberapa perilaku konteks dan isi respons.
- Dokumentasi evaluasi sendiri menyatakan bahwa korpus ini belum menilai secara penuh ketepatan respons atau kesinambungan konteks.

**Kesenjangan**
- Korpus masih kecil dan banyak kasus berada dalam pola yang memang sudah didukung.
- Belum ada evaluasi terpisah yang kuat untuk kesetiaan frame, ketepatan tanggapan, relevansi dialog, kualitas klarifikasi, dan false positive.
- Kelulusan 326 test tidak sama dengan bukti bahwa percakapan bebas telah tercapai.

**Rekomendasi**
- Perluas evaluasi perilaku dan anotasi target frame/konteks sebelum membuat klaim kemampuan lebih luas.
- Pisahkan metrik parser, semantik, konteks, dan respons.

### J. Dokumentasi dan kamus

**Temuan dokumentasi**
- `README.md` masih menyebut 500 lema; data kamus aktual berisi 550.
- `docs/FREE_CONVERSATION_EVALUATION.md` masih memakai judul Tahap 17 dan beberapa rujukan tahap lama, meskipun korpus saat ini telah diperluas menjadi 9 sesi/22 giliran.
- Sejumlah dokumen subsistem masih memakai judul tahap historis. Itu boleh dipertahankan sebagai catatan sejarah, tetapi klaim kemampuan dan cakupan harus disinkronkan dengan implementasi.

**Kondisi kamus**
- Data kamus tetap 550 lema/12 POS.
- Audit ini tidak menemukan alasan berbasis data untuk menambah lema secara langsung. Perlu pengumpulan bukti unknown terlebih dahulu.

## 3. Urutan prioritas yang direkomendasikan

Urutan berikut adalah rekomendasi ketergantungan teknis, bukan nomor tahap.

| Prioritas | Area | Alasan |
|---:|---|---|
| 1 | Kontrak representasi semantik + rancangan data semantik leksikal | Parser, konteks, dan generator memerlukan representasi makna yang konsisten; saat ini fungsi sintaksis dan peran semantik masih tercampur. |
| 2 | Baseline evaluasi kualitas respons dan frame | Harus ada ukuran perilaku sebelum memperluas sistem, agar perubahan tidak hanya menambah test struktur tanpa meningkatkan percakapan. |
| 3 | Penguatan Semantic Interpreter | Mempertahankan peran, polaritas, modalitas, aspek/waktu, kuantifikasi, dan relasi secara lebih akurat. |
| 4 | Dialog Manager | Setelah struktur semantik lebih jelas, perluas rujukan objek, banyak entitas, dan pergantian topik. |
| 5 | Response Generator | Bangun respons yang lebih dialogis dari frame/konteks, bukan sekadar mengulang kalimat pengguna. |
| 6 | Parser dan Morfologi | Perluas pola dari kegagalan korpus yang terukur; hindari penambahan aturan/lemma tanpa bukti. |
| 7 | Intent Recognition | Perluas fungsi ujaran sebagai sinyal tambahan, bukan pemilih template jawaban. |
| 8 | Sinkronisasi dokumentasi | Perbaiki klaim 500/550 dan keterangan evaluasi agar tidak menyesatkan. |
| 9 | Ekspansi kamus | Tunda sampai bukti unknown menunjukkan kebutuhan lema baru yang tidak bisa diselesaikan dengan morfologi atau semantik. |

## 4. Rekomendasi pekerjaan pertama

Mulai dengan **spesifikasi kontrak frame semantik dan rancangan lapisan semantik leksikal terpisah**.

Cakupan awal yang disarankan:
1. Inventaris field frame saat ini dan asal field dari parser.
2. Definisikan pemisahan fungsi sintaksis (S/P/O/Pel/K) dari peran semantik (misalnya pelaku, pasien/tema, penerima, lokasi, waktu) tanpa mengasumsikan setiap S selalu pelaku.
3. Definisikan cara menyimpan satu atau lebih sense untuk lema, kelas semantik, dan status data yang belum diverifikasi.
4. Pilih sampel kecil dari lema yang sudah ada dan contoh kalimat yang tersedia.
5. Tentukan kontrak integrasi untuk Semantic Interpreter terlebih dahulu; jangan mengubah parser, generator, kamus, atau KB sebelum spesifikasi disetujui.
6. Siapkan kasus positif, negatif, dan ambigu untuk membuktikan bahwa lapisan baru tidak menebak.

**Belum dilakukan pada audit awal:** implementasi frame semantik, penambahan data semantik, dan perubahan kamus. Audit isolasi KB yang diperbarui dilakukan terpisah dan hasilnya dicatat pada checklist/reka p v2. Semua itu memerlukan butir checklist yang rinci dan kriteria uji sebelum dikerjakan.

## 5. Batas audit

Audit ini berbasis pembacaan source, test, data, dan dokumen pada branch `main`. Audit ini bukan pembuktian formal seluruh kemungkinan jalur runtime, bukan evaluasi manusia atas kualitas semua respons, dan bukan klaim bahwa setiap pola bahasa telah diuji. Setiap temuan implementasi baru harus diverifikasi lagi dengan tes terarah sebelum perubahan kode.
