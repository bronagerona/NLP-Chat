# Checklist Pembelajaran Dialog dari Korpus

**Tujuan:** mengubah korpus percakapan mentah menjadi pengetahuan pola dialog yang teruji dan dapat meningkatkan kemampuan Joni. Dokumen ini mencatat pekerjaan yang benar-benar selesai dan antrean berikutnya. Setiap butir hanya boleh dicentang setelah implementasi/artefak, kriteria penerimaan, dan bukti verifikasi tersedia.

## Aturan wajib

1. Kerjakan checkbox kosong pertama dari atas ke bawah.
2. Jangan mencentang pekerjaan yang baru dirancang, belum diuji, atau hanya sebagian selesai.
3. Korpus mentah adalah bahan analisis offline, bukan bank jawaban, kamus, atau data runtime.
4. Jangan membuat dialog template, daftar balasan, skrip, atau pemetaan pola ke kalimat karakter. Tidak ada pengecualian tanpa izin eksplisit pengguna.
5. Jangan meminta anotasi/penilaian manual satu per satu terhadap puluhan ribu dialog. Utamakan analisis otomatis dan evaluasi agregat.
6. Tidak menggunakan model neural saat runtime. Pengetahuan yang diekstrak harus berupa struktur/relasi ringkas, bukan kumpulan teks dialog.
7. **Batas keras seluruh keluaran pembelajaran: maksimal 100 MB.** Target data utama maksimal 90 MiB agar tersedia ruang untuk metadata dan laporan. Keluaran turunan disimpan dalam satu folder kerja lokal; jangan membuat salinan korpus atau banyak folder sampel.
8. Jangan mengubah korpus sumber asli.
9. Setiap klaim hubungan dialog harus menyimpan dasar/evidence dan tingkat kepastian; kandidat yang belum pasti tetap unknown/ambiguous, bukan dipaksa menjadi label benar.

## Status hasil yang sudah dicapai

### A. Persiapan dan ekstraksi korpus

- [x] A1. Identifikasi korpus sumber lokal dan pertahankan file asli tanpa perubahan.
  - Sumber: `~/storage/downloads/indo_gru_corpus.txt`.
  - Ukuran saat pemrosesan: sekitar 422 MB; 10.825.630 baris.
- [x] A2. Buat pemroses streaming yang tidak memuat seluruh korpus ke RAM dan tidak menggandakan teks sumber.
  - Implementasi: `scripts/process_raw_dialog_corpus.py`.
- [x] A3. Ekstrak kandidat pasangan berdasarkan satu delimiter `./` tanpa menganggapnya sebagai bukti pasti dua pembicara atau hubungan dialog.
  - Hasil: 95.043 kandidat pasangan; 1.512 baris ambigu; 2.160 baris berpemisah pipe; 82 baris berpemisah tab.
  - Identitas pembicara tidak ditebak dan ditetapkan null.
- [x] A4. Terapkan batas ukuran keluaran dan simpan hasil di satu folder kerja lokal.
  - Folder: `~/indo_gru_learning`.
  - File data utama: 28.813.013 byte (sekitar 27,5 MiB).
  - `output_limit_reached: false`; `runtime_use: false`.
  - Keluaran ini masih berupa kandidat yang belum terverifikasi, bukan 95.043 dialog terkonfirmasi.

### B. Analisis agregat otomatis

- [x] B1. Buat analyzer streaming untuk menghitung bentuk permukaan pasangan tanpa menyalin teks dialog ke laporan.
  - Implementasi: `scripts/analyze_dialog_patterns.py`.
- [x] B2. Uji analyzer dan perbaiki regresi fixture.
  - Tes: `tests/test_analyze_dialog_patterns.py`.
  - CI sukses: [run 47331324779](https://github.com/bronagerona/NLP-Chat/actions/runs/47331324779).
- [x] B3. Hasilkan laporan agregat dan simpan artefak ringkas di repository.
  - Laporan: `reports/dialog_pattern_report.json`.
  - 95.043 record dianalisis; 0 record tidak valid.
  - 19.320 pasangan memiliki giliran kedua berbentuk pertanyaan; 75.723 tidak ditandai sebagai pasangan pertanyaan.
  - Fitur agregat: 10.019 giliran kedua diawali kemungkinan pengakuan/konfirmasi; 12.068 record memiliki penanda negasi pada pembukaan salah satu giliran.
  - Laporan menyatakan `contains_dialog_text: false` dan `runtime_use: false`.
- [x] B4. Dokumentasikan batas interpretasi statistik.
  - Tanda tanya bukan bukti hubungan tanya-jawab; kemiripan kata bukan bukti kesamaan makna; identitas pembicara, makna, dan jawaban tidak ditebak.

## Antrean kerja aktif — kerjakan berurutan

- [x] C1. Tetapkan skema representasi relasi dialog yang akan diekstrak.
  - Skema: `data/dialog/skema_relasi_dialog.json`; desain dan definisi operasional: `docs/DESAIN_SKEMA_RELASI_DIALOG.md`.
  - Taksonomi eksplisit: menjawab, menanggapi, mengoreksi, menolak, mengonfirmasi, melanjutkan topik, mengakui, menyangkal, meminta klarifikasi, dan unknown.
  - Kriteria terpenuhi: status candidate/supported/rejected/unknown/ambiguous; kekuatan bukti dan bukti berlawanan; kalibrasi ditandai uncalibrated; provenance baris sumber; speaker unresolved/null secara default; tidak ada field teks dialog; runtime_use=false.
  - Batas: ini penyelesaian desain kontrak saja. Belum ada klaim extractor berjalan, akurasi relasi, atau peningkatan kemampuan Joni. C2–C5 tetap antrean berikutnya.
  - Bukti commit skema `0a4820168414f8694e770ca82d8b3b2b97b12eba`; desain `4e99b69c210ac699e85aeadcf514b15fd20942fe`.
- [x] C2. Implementasikan ekstraksi otomatis kandidat relasi berdasarkan fitur linguistik dan struktur yang dapat dibuktikan.
  - Implementasi: `scripts/extract_dialog_relations.py`; tes: `tests/test_extract_dialog_relations.py`.
  - Keluaran lokal dalam folder yang sama: `dialog_relation_candidates.jsonl` dan `dialog_relation_report.json`; tidak menyalin teks ujaran, tidak menebak speaker, dan tidak menyentuh korpus asli.
  - Sinyal yang diperiksa mencakup bentuk tanya, penanda afirmasi/negasi, penanda koreksi, konteks permintaan + penolakan, pertanyaan klarifikasi, serta overlap leksikal untuk hipotesis kelanjutan topik. Sinyal hanya menghasilkan kandidat; status supported tidak pernah dikeluarkan oleh extractor ini.
  - Batas ukuran: seluruh folder kerja dihitung bersama; default maksimal 90 MiB (di bawah batas keras 100 MB). Jika ruang tidak cukup, output baru dibatalkan.
  - CI sukses setelah perbaikan tokenisasi dan deteksi penolakan: [run 47342410595](https://github.com/bronagerona/NLP-Chat/actions/runs/47342410595).
  - Eksekusi penuh pada 95.043 record selesai: 0 invalid; hipotesis relasi: acknowledging 10.019, clarification_request 6.789, correcting 124, denying 6.020, refusing 127, responding 12.531, topic_continuation 8.469, unknown 55.004. Status: candidate 44.079 dan unknown 55.004.
  - Ukuran data relasi 1.206.347 byte; total folder kerja 30.024.776 byte (sekitar 28,6 MiB), di bawah batas 100 MB. `contains_dialog_text:false`, `runtime_use:false`.
  - Batas: seluruh label tetap hipotesis berbasis sinyal permukaan, bukan relasi semantik yang sudah tervalidasi. Diagnostik C3 perlu ditinjau dari laporan penuh.
- [ ] C3. Ukur cakupan dan ketidakpastian hasil ekstraksi secara agregat.
  - Implementasi diagnostik awal menghitung rasio record dengan kandidat, unknown-only, multi-hipotesis, distribusi hipotesis, kekuatan bukti, dan frekuensi kode fitur. Tes awal: `tests/test_extract_dialog_relations.py`; CI awal sukses pada [run 47343655981](https://github.com/bronagerona/NLP-Chat/actions/runs/47343655981).
  - Laporan eksekusi penuh pertama tersedia: 95.043 record, 0 invalid, 40.039 record berkandidat (42,13%), 55.004 unknown-only, 3.965 multi-hipotesis. Angka distribusi awal menghitung label unknown sebagai satu hipotesis untuk record unknown-only; karena itu field lama `single_hypothesis_records` tidak boleh dibaca sebagai jumlah record berkandidat dengan satu label.
  - Diagnostik diperjelas pada commit `95d9c5f5a1e47b9a09ff1751ea13cdcd203b36e3` dan tes diperluas pada `f410398cb9c70fd9d40440d030a2b34bbf23150d`: laporan baru memisahkan distribusi hipotesis kandidat dari unknown, menghitung record kandidat tunggal/ganda, dan menghitung ko-kemunculan pasangan kategori relasi.
  - CI untuk versi diagnostik yang diperjelas sedang berjalan: [run 47344980394](https://github.com/bronagerona/NLP-Chat/actions/runs/47344980394).
  - Belum dicentang: setelah CI sukses, jalankan ulang extractor pada seluruh 95.043 kandidat lokal dan tinjau laporan baru. Keluaran lama akan diganti oleh extractor; korpus sumber dan file kandidat awal tidak diubah.
  - Kriteria: jumlah per relasi/status, unknown/ambiguous, distribusi kandidat, overlap antarkategori, serta keterbatasan metode dilaporkan; tidak mengklaim akurasi semantik tanpa gold/evidence yang memadai.
- [ ] C4. Rancang representasi pengetahuan dialog ringkas yang dapat diuji terpisah dari korpus.
  - Kriteria: menyimpan pola/relasi abstrak dan kondisi penerapannya, bukan kalimat korpus atau pasangan ujaran mentah; ukuran seluruh keluaran tetap di bawah 100 MB.
- [ ] C5. Uji pengetahuan hasil ekstraksi pada skenario yang tidak dipakai saat pembentukan pola.
  - Kriteria: uji positif, kontrol negatif, kasus ambigu, dan kasus tanpa bukti; ukur apakah relasi dipahami dengan benar, bukan apakah sistem meniru redaksi korpus.
- [ ] C6. Integrasikan pengetahuan yang lolos evaluasi ke mekanisme pemahaman/konteks/Answer Tool.
  - Kriteria: integrasi tidak membuat jalur jawaban kedua, tidak memakai KB/Retrieval, tidak menghasilkan template, dan tidak mengubah fakta yang tidak tersedia.
- [ ] C7. Evaluasi peningkatan kemampuan Joni sebelum dan sesudah integrasi.
  - Kriteria: bandingkan skenario dan metrik yang sama; catat peningkatan, regresi, dan batas kemampuan; CI harus sukses dan tidak ada klaim belajar yang tidak didukung.
- [ ] C8. Audit total ukuran seluruh keluaran pembelajaran.
  - Kriteria: total semua artefak turunan maksimal 100 MB; target data utama maksimal 90 MiB; tidak ada duplikasi korpus sumber.

## Definisi selesai

Pembelajaran dialog baru dianggap menghasilkan peningkatan kemampuan jika pola relasi berhasil diekstrak dengan evidence dan status ketidakpastian, direpresentasikan secara ringkas, lulus kontrol positif/negatif, diintegrasikan tanpa template, dan terbukti meningkatkan evaluasi Joni. Pemrosesan korpus dan laporan statistik saja **belum** memenuhi definisi ini.

## Referensi teknis

- Pemroses korpus: `scripts/process_raw_dialog_corpus.py`
- Analyzer pola: `scripts/analyze_dialog_patterns.py`
- Tes analyzer: `tests/test_analyze_dialog_patterns.py`
- Laporan agregat: `reports/dialog_pattern_report.json`
- Arsitektur pembelajaran: `docs/ARSITEKTUR_PEMBELAJARAN_DIALOG.md`
- Peta pengembangan respons: `docs/ROADMAP_JONI_NATURAL_RESPONSE.md`
