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
6. Answer Tool menjadi satu-satunya pemilik keputusan respons; `src/response_generator.py` hanya merealisasikan Response Plan menjadi bahasa dan tidak boleh mengambil keputusan dialog atau menambah konten semantik.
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


## Proses korpus lokal dengan batas ukuran

Pemroses tunggal yang digunakan adalah `scripts/process_raw_dialog_corpus.py`. Jalankan hanya satu kali pada korpus asli, dengan satu folder keluaran lokal:

```bash
python scripts/process_raw_dialog_corpus.py ~/storage/downloads/indo_gru_corpus.txt
```

Hasil disimpan di `~/indo_gru_learning/`. Tidak perlu membuat sampel 100k/500k/1m/10m dan tidak perlu menjalankan skrip audit atau laporan peninjauan kandidat sebagai rangkaian tahap.

Pengaman ukuran:
- Data utama maksimal 90 MiB secara default; dapat diturunkan dengan `--max-data-mb`, tetapi tidak dapat dinaikkan di atas 90 MiB.
- Sebelum setiap rekaman ditulis, pemroses menghitung ukuran byte rekaman berikutnya. Jika batas akan terlampaui, proses berhenti tanpa menulis rekaman tersebut.
- Setelah laporan dibuat, ukuran gabungan semua keluaran proses diperiksa lagi. Jika melewati 100 MiB, keluaran proses dibatalkan.
- Teks sumber tidak disalin ulang sebagai `source_text`, sehingga setiap tuturan hanya disimpan sekali.
- `--limit` dan `--start-line` tetap tersedia untuk pembatasan baris bila memang diperlukan; keduanya bukan alasan untuk membuat banyak folder sampel.

Sebelum menyusun anotasi, lihat contoh kecil yang seimbang dari tiap kelompok tanpa membuat salinan data:

```bash
python scripts/preview_dialog_candidates.py
```

Perintah ini membaca `~/indo_gru_learning/dialog_pairs.jsonl`, memilih maksimal tiga contoh acak per kelompok secara deterministik, lalu menampilkannya di terminal. Tidak ada berkas baru yang dibuat dan korpus hasil ekstraksi tidak diubah. Jika perlu melihat lebih banyak contoh, gunakan `--per-group 5`; jangan menjalankan audit berulang.

Pasangan dengan pemisah `./` tetap berstatus `candidate_unverified`. Pemisah tersebut tidak membuktikan bahwa dua bagian adalah giliran dua pembicara. Identitas pembicara tidak ditebak. Hasil ekstraksi ini hanya bahan lokal untuk peninjauan dan belum menjadi pengetahuan Joni.

Korpus sumber tidak diubah, tidak disalin ke GitHub, dan tidak dipakai sebagai bank jawaban runtime. Hanya anotasi kemampuan yang sudah ditinjau manusia yang dapat dipertimbangkan untuk evaluasi. Tidak ada jawaban atau dialog template yang dibuat dari korpus.


## Anotasi kandidat secara lokal

Setelah melihat sampel awal, kandidat dapat ditinjau satu per satu dengan:

```bash
python scripts/annotate_dialog_candidates.py
```

Alat ini membaca `~/indo_gru_learning/dialog_pairs.jsonl` dan menyimpan label minimal ke satu file lokal, `~/indo_gru_learning/dialog_annotations.jsonl`. Teks percakapan tidak disalin ke file anotasi. Identitas pembicara tidak ditebak.

Penilaian awal:
- `related`: dua tuturan tampak memiliki hubungan dialog.
- `unrelated`: dua tuturan tidak berkaitan.
- `uncertain`: konteks tidak cukup untuk memutuskan.

Jika `related`, pilih satu jenis relasi semantik: jawaban, pertanyaan lanjutan, pengakuan/penerimaan, koreksi, penolakan, pertukaran sosial, atau lainnya. Kategori ini adalah label analisis, bukan kalimat respons atau template.

Pengaman:
- Secara default hanya mengambil maksimal tiga kandidat per kelompok.
- Kandidat yang sudah dianotasi dilewati pada sesi berikutnya.
- Hasil anotasi dibatasi maksimal 5 MiB dan diperiksa sebelum setiap penulisan.
- Hanya label dan nomor baris sumber yang disimpan; teks korpus tetap berada di file lokal hasil pemrosesan.
- Berkas anotasi tetap lokal dan tidak dikomit ke GitHub.
- Anotasi ini belum otomatis menjadi data runtime atau bukti bahwa Joni sudah memiliki kemampuan tersebut.

## Analisis massal otomatis tanpa penilaian per dialog

Untuk analisis awal seluruh hasil ekstraksi lokal, gunakan satu kali:

```bash
python scripts/analyze_dialog_patterns.py
```

Skrip membaca `~/indo_gru_learning/dialog_pairs.jsonl` secara streaming dan menulis satu laporan agregat ke `~/indo_gru_learning/dialog_pattern_report.json`. Tidak ada prompt penilaian manusia, tidak ada teks dialog yang disalin ke laporan, dan tidak ada jawaban atau template yang dibuat.

Laporan menghitung:
- bentuk pasangan berdasarkan tanda tanya pada kedua giliran;
- distribusi panjang tuturan;
- tingkat tumpang tindih kosakata antargiliran;
- kemunculan awal negasi, kata pengakuan, dan kata tanya;
- ringkasan fitur menurut kelompok kandidat permukaan.

Semua hitungan adalah petunjuk statistik, bukan label semantik atau bukti bahwa dua tuturan merupakan percakapan yang saling berhubungan. Hasil tetap lokal; hanya laporan agregat tanpa teks dialog yang boleh dipertimbangkan untuk dibagikan. Batas laporan 5 MiB, sehingga tetap jauh di bawah batas total hasil pembelajaran 100 MB.

Tahap ini menggantikan penilaian manual berulang untuk eksplorasi awal. Perbaikan algoritma Joni tetap harus didasarkan pada temuan yang dapat diuji, bukan menganggap frekuensi permukaan sebagai pemahaman bahasa.



## Pemisahan keputusan dan realisasi respons

Implementasi aktual memisahkan dua tanggung jawab:
- `src/answer_tool.py`: memahami kebutuhan informasi, membentuk dan memilih kandidat respons, menetapkan tujuan/peran, serta menentukan isi dan evidence.
- `src/response_generator.py`: menyusun Response Plan yang sudah diputuskan menjadi bahasa Indonesia. Modul ini tidak boleh menentukan tujuan percakapan, memilih fakta, atau menambahkan sikap/konten baru.

Kontrak rancangan berikutnya dijelaskan dalam `docs/KONTRAK_KEPUTUSAN_RESPONS_TAHAP_B.md`. Audit implementasi saat ini ada di `docs/AUDIT_ANSWER_TOOL_TAHAP_A.md`.
