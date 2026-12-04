# Arsitektur Pembelajaran Dialog

## Tujuan

Mempercepat pengembangan kemampuan percakapan NLP-Chat dengan korpus dialog berukuran besar dan pemrosesan otomatis di GitHub Actions, tanpa menjalankan model neural di perangkat Android.

Pembelajaran dialog dipisahkan dari kamus. Kamus tetap menjadi sumber pengenalan lemma, POS, dan makna leksikal. Korpus dialog digunakan untuk menemukan serta menguji kemampuan hubungan antargiliran dan konteks percakapan.

## Batas arsitektur wajib

1. Tidak menggunakan model neural saat runtime Joni di Android.
2. Tidak mengubah atau mencampurkan data dialog ke dalam kamus.
3. Korpus hanya diproses secara offline di lingkungan pengembangan/GitHub Actions.
4. Korpus bukan bank kalimat untuk dipanggil sebagai jawaban saat runtime.
5. Tidak membuat dialog template, skrip percakapan, atau mesin pembentuk jawaban kedua.
6. Answer Tool tetap menjadi satu-satunya pemilik keputusan dan pembentukan jawaban alami.
7. Parser, Semantic Interpreter, dan Dialog Manager tetap memegang tanggung jawab masing-masing.
8. Tidak boleh mengarang fakta atau menganggap satu contoh sebagai bukti kemampuan umum.
9. Tidak ada perubahan kode runtime pada tahap perancangan ini.

## Alur kerja

1. **Korpus dialog** — kumpulan contoh percakapan yang dianotasi untuk evaluasi dan analisis offline.
2. **Pemeriksa korpus** — memvalidasi struktur data, kelengkapan giliran, label kemampuan, dan konsistensi anotasi.
3. **Penganalisis kemampuan** — mengelompokkan contoh menurut fenomena dialog, seperti pertanyaan-jawaban, konfirmasi, penolakan, elipsis, koreksi, dan kesinambungan konteks.
4. **Pembuat evaluasi** — menghasilkan kasus uji terstruktur dari anotasi semantik, bukan mengambil kalimat jawaban siap pakai.
5. **CI GitHub Actions** — menjalankan validasi dan evaluasi secara otomatis setiap ada perubahan korpus atau kode terkait.
6. **Perbaikan algoritma umum** — hasil evaluasi menunjukkan kemampuan yang perlu diperbaiki pada komponen yang tepat. Perbaikan dilakukan pada algoritma, bukan dengan menambahkan respons khusus untuk setiap dialog.
7. **Runtime Joni** — hanya menerima kode dan data pengetahuan terstruktur yang memang diperlukan oleh algoritma; tidak memuat korpus dialog mentah.

## Bentuk data korpus

Setiap contoh menyimpan:
- ID contoh yang stabil.
- Giliran percakapan berurutan.
- Identitas pembicara dan lawan bicara bila diketahui.
- Label fenomena/kemampuan dialog.
- Anotasi makna atau relasi konteks yang diharapkan.
- Kriteria evaluasi yang dapat diperiksa.
- Asal data dan lisensi/sumbernya.

Teks dialog boleh disimpan sebagai bahan evaluasi offline. Teks tersebut tidak boleh digunakan sebagai kalimat jawaban runtime atau dipindahkan ke kamus.

## Tahapan implementasi

### Tahap 1 — Fondasi korpus
- Tetapkan skema data.
- Buat validator korpus.
- Tambahkan beberapa contoh kecil yang disusun dan ditinjau manual.
- Pastikan tidak ada teks jawaban korpus yang diimpor oleh runtime.

### Tahap 2 — Evaluasi otomatis
- Buat runner untuk menjalankan contoh korpus terhadap pipeline NLP-Chat.
- Laporkan hasil per kemampuan, bukan hanya satu skor agregat.
- Pisahkan kegagalan pemahaman, konteks, pemilihan jawaban, dan realisasi.

### Tahap 3 — Analisis pola kemampuan
- Kelompokkan kesalahan berulang.
- Temukan prasyarat semantik/kontekstual yang hilang.
- Usulkan perubahan algoritma umum untuk ditinjau sebelum implementasi.

### Tahap 4 — Perluasan korpus
- Tambahkan data secara bertahap setelah skema dan evaluator stabil.
- Hindari duplikasi dan kebocoran contoh evaluasi.
- Catat sumber serta izin penggunaan data.

## Kriteria keberhasilan

- Korpus dapat diperbesar tanpa mengubah kamus.
- Validasi dan evaluasi dapat berjalan otomatis di GitHub Actions.
- Laporan menunjukkan kemampuan yang lulus/gagal dan contoh penyebabnya.
- Perbaikan algoritma meningkatkan kelompok kasus, bukan hanya satu kalimat.
- Runtime tetap ringan dan tidak membaca korpus dialog mentah.
- Tidak ada dialog template atau bank jawaban yang diperkenalkan.

## Catatan penting

Korpus besar tidak otomatis mengajari sistem memahami bahasa. Manfaatnya datang dari anotasi yang konsisten, evaluasi yang luas, dan perbaikan algoritma umum berdasarkan hasilnya. GitHub Actions menyediakan komputasi untuk proses offline, bukan kemampuan belajar otomatis tanpa rancangan.


## Klasifikasi kandidat permukaan (versi awal)

Pemroses korpus memberi label kandidat berdasarkan tanda baca dan kata pemicu yang terlihat, bukan berdasarkan pemahaman semantik. Kelompok awal meliputi:
- Giliran pertama diakhiri tanda tanya.
- Giliran kedua diakhiri tanda tanya.
- Kedua giliran diakhiri tanda tanya.
- Giliran kedua diawali kata yang mungkin menandai pengakuan/konfirmasi.
- Ada kata negasi pada awal salah satu giliran.
- Tidak ditemukan petunjuk permukaan tersebut.

Setiap catatan menyimpan `surface_cues` dan status `heuristic_unverified`. Label tidak menyatakan bahwa pasangan itu benar-benar tanya-jawab, penolakan, atau tanggapan. Kata pemicu hanya alat penyaringan untuk pemeriksaan berikutnya; bukan daftar jawaban dan tidak masuk runtime.

Pemroses juga mendukung `--start-line` agar sampel dari bagian berbeda korpus dapat dibandingkan tanpa harus memproses seluruh berkas. `--limit` membatasi banyaknya baris yang dibaca mulai dari titik tersebut.


## Audit kualitas kandidat dialog mentah

Skrip \`scripts/audit_dialog_candidates.py\` memeriksa hasil JSONL ekstraksi secara streaming. Audit menghasilkan statistik panjang ujaran, pasangan berulang (berdasarkan teks yang dinormalisasi), pasangan dengan dua giliran identik/mirip, serta penanda untuk ujaran sangat pendek/panjang atau kemungkinan fragmen.

Audit ini hanya menyaring bahan untuk pemeriksaan manual. Kemiripan tidak berarti duplikasi yang salah, dan tanda fragmen tidak membuktikan bahwa ujaran tidak lengkap. Laporan agregat tidak menyalin teks dialog; berkas penanda menyimpan nomor baris, alasan peninjauan (bila ada), jumlah kata, skor kemiripan, dan label relasi kandidat. Pasangan yang memiliki label relasi tetap ditulis meskipun tidak memiliki penanda kualitas. Sumber tidak diubah dan seluruh keluaran tetap offline dengan \`runtime_use: false\`.

## Petunjuk relasi kandidat dari kemiripan ujaran

Audit kualitas juga mencatat `relation_candidates` untuk pasangan yang identik atau mirip. Label yang tersedia adalah:

- `literal_repeat_candidate`: kedua giliran sama setelah normalisasi.
- `confirmation_candidate`: giliran kedua berbentuk pertanyaan dan mirip dengan giliran pertama.
- `perspective_shift_candidate`: terdapat perubahan pronomina orang pertama/kedua dengan susunan kata lain yang hampir sama.
- `social_exchange_candidate`: kedua giliran memuat penanda sosial yang dikenali, misalnya sapaan atau ungkapan kesopanan.
- `unclassified_similarity_candidate`: pasangan mirip tetapi belum cocok dengan petunjuk di atas.

Label dapat muncul lebih dari satu pada satu pasangan. Semua label merupakan petunjuk permukaan, bukan anotasi semantik atau keputusan bahwa dialog tersebut benar. Contohnya, tanda tanya dapat menunjukkan konfirmasi, tetapi konteks percakapan tetap diperlukan untuk memastikannya. Penanda ini hanya untuk audit offline; tidak menjadi template, bank jawaban, atau perilaku runtime Joni.



## Pemeriksaan isi kandidat secara lokal

Skrip `scripts/review_dialog_candidates.py` menggabungkan `dialog_pairs.jsonl` dan `candidate_audit_flags.jsonl` yang tersedia di perangkat pengguna, lalu menulis laporan teks lokal yang mengelompokkan isi dialog menurut `relation_candidates`, termasuk kandidat relasi sosial yang tidak memiliki penanda kualitas lain. Skrip mendukung pemilihan satu kategori dan pembatasan jumlah entri per kategori. Laporan memuat nomor baris sumber, penanda audit (atau tanda `-` bila tidak ada), serta dua tuturan untuk pemeriksaan manusia. Ringkasan `audit_rows_without_relation_candidate` menghitung baris berkas audit yang tidak memiliki label relasi yang ditampilkan; angka ini bukan jumlah pasangan yang hilang dari korpus.

Laporan ini dapat memuat teks korpus. Simpan hanya di perangkat lokal; jangan commit, unggah, atau bagikan tanpa memastikan hak dan lisensi sumber korpus. Skrip hanya membaca kedua berkas masukan dan tidak mengubah korpus, hasil ekstraksi, maupun keluaran audit. Laporan bukan bank jawaban dan tidak digunakan oleh runtime Joni.

## Aturan operasional baru: batas hasil 100 MB

Batas keras seluruh hasil turunan dari satu proses pembelajaran korpus adalah **100 MB**. Untuk memberi ruang bagi laporan dan metadata, keluaran data utama ditargetkan maksimal **90 MB**. Proses wajib memeriksa batas sebelum menulis setiap rekaman; tidak boleh menulis melewati batas.

Ketentuan kerja:
- Korpus asli tetap satu-satunya sumber dan tidak pernah diubah.
- Tidak membuat rangkaian folder sampel 100k, 500k, 1m, dan 10m.
- Tidak menjalankan audit berulang sebagai tahap wajib. Pemeriksaan dilakukan hanya jika ada pertanyaan teknis tertentu.
- Hasil turunan disimpan dalam satu lokasi kerja lokal, bukan di repositori GitHub.
- Hanya anotasi kemampuan yang sudah ditinjau yang boleh menjadi data pembelajaran/evaluasi proyek. Kandidat hasil pemisahan teks tidak otomatis dianggap dialog benar.
- Hasil pembelajaran runtime harus berupa struktur pengetahuan ringkas, bukan salinan kalimat korpus atau bank jawaban.
- Sebelum proses menghasilkan data, perkiraan ukuran dan batas maksimum harus jelas. Jika batas tercapai, proses berhenti dengan status yang terbaca.

Batas 100 MB berlaku untuk seluruh artefak hasil pembelajaran yang disimpan, bukan untuk ukuran korpus sumber. Korpus 422 MB tetap boleh berada di penyimpanan sumber tanpa digandakan.

## Urutan kerja yang disederhanakan

1. Tetapkan satu proses ekstraksi terkontrol dengan batas ukuran keluaran.
2. Pilih sejumlah contoh dari keseluruhan sumber untuk ditinjau; jangan menganggap pemisah teks sebagai bukti bahwa dua ujaran berasal dari dua pembicara.
3. Anotasi relasi dan kemampuan dialog yang benar-benar didukung konteks.
4. Gunakan anotasi untuk memperluas evaluasi Answer Tool dan memperbaiki mekanisme umum.
5. Simpan hanya struktur pengetahuan/evaluasi yang diperlukan; hapus keluaran sementara setelah hasil terpilih tersimpan.

Tidak ada target jumlah audit. Audit bukan tahapan pembelajaran dan tidak boleh menjadi pekerjaan berulang tanpa pertanyaan yang jelas.
