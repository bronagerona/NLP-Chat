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
  - Ukuran data relasi 1.206.347 byte; total folder kerja 30.024.776 byte pada eksekusi pertama dan 30.025.553 byte setelah regenerasi laporan. Keduanya di bawah batas 100 MB. `contains_dialog_text:false`, `runtime_use:false`.
  - Batas: seluruh label tetap hipotesis berbasis sinyal permukaan, bukan relasi semantik yang sudah tervalidasi.
- [x] C3. Ukur cakupan dan ketidakpastian hasil ekstraksi secara agregat.
  - Diagnostik melaporkan cakupan kandidat, unknown-only, distribusi kandidat tunggal/ganda, ko-kemunculan kategori, kekuatan bukti, dan frekuensi kode fitur. Tes: `tests/test_extract_dialog_relations.py`.
  - CI sukses untuk perbaikan diagnostik: [run 47345115211](https://github.com/bronagerona/NLP-Chat/actions/runs/47345115211).
  - Eksekusi ulang penuh dan pemeriksaan laporan lokal: 95.043 record dianalisis; 0 invalid; 40.039 record memiliki kandidat (42,13%); 55.004 unknown-only; 36.074 record memiliki satu kandidat; 3.965 record memiliki beberapa kandidat.
  - Distribusi kandidat per record: 36.074 memiliki 1 kandidat, 3.890 memiliki 2 kandidat, dan 75 memiliki 3 kandidat. Ko-kemunculan terbesar adalah `responding+topic_continuation` sebanyak 1.878 record.
  - Kekuatan bukti: 55.004 insufficient, 22.952 weak, 21.127 moderate. Kekuatan ini tidak terkalibrasi dan bukan probabilitas kebenaran.
  - Keluaran terkompresi 1.206.347 byte; total folder lokal 30.025.553 byte (sekitar 28,6 MiB), di bawah batas 100 MB. `contains_dialog_text:false`; `runtime_use:false`.
  - Kriteria terpenuhi: distribusi kandidat dipisahkan dari unknown; ketidakpastian dan ko-kemunculan dilaporkan; batas interpretasi eksplisit; tidak ada klaim akurasi semantik. Angka kandidat adalah indikator permukaan, bukan label gold atau bukti akurasi.
- [x] C4. Rancang representasi pengetahuan dialog ringkas yang dapat diuji terpisah dari korpus.
  - Skema: `data/dialog/skema_pengetahuan_relasi.json`; katalog abstrak: `data/dialog/pengetahuan_relasi_dialog.json`; penjelasan desain: `docs/DESAIN_PENGETAHUAN_RELASI_DIALOG_RINGKAS.md`.
  - Sembilan relasi didefinisikan melalui fungsi abstrak, peran Turn 1/Turn 2, persyaratan semantik, bukti pendukung, bukti penyangkal, potensi ambiguitas, dan kebijakan keputusan.
  - Tidak menyimpan teks korpus, contoh ujaran, kalimat respons, template, atau pasangan input-output. Katalog menandai `runtime_use:false` dan `semantic_validation:not_performed`.
  - Batas penting: ini definisi konseptual untuk pengujian, bukan klaim bahwa 95.043 pasangan sudah dipahami semantik atau bahwa aturan sudah tervalidasi. Seluruh relasi berstatus `designed_not_empirically_validated`.
  - Kriteria C4 terpenuhi sebagai desain representasi abstrak yang dapat diuji terpisah. Pengujian generalisasi dan kontrol positif/negatif tetap menjadi C5; integrasi runtime tetap dilarang sebelum lolos evaluasi.
- [x] C5. Uji kontrak pengetahuan relasi pada skenario abstrak held-out.
  - Evaluator offline: `scripts/evaluate_dialog_relation_knowledge.py`; kasus uji: `data/dialog/uji_relasi_heldout.json`; tes: `tests/test_evaluate_dialog_relation_knowledge.py`.
  - Cakupan 16 kasus sintetis yang tidak diambil dari korpus: 9 positif (masing-masing satu untuk sembilan relasi), 3 kontrol negatif, 2 ambigu karena relasi pesaing, dan 2 tanpa bukti yang harus tetap unknown.
  - Kebijakan yang diuji: peran giliran harus cocok; bukti penyangkal atau ketidakcocokan peran menolak kandidat; relasi pesaing yang didefinisikan mempertahankan status ambiguous; kurang dari dua jenis bukti pendukung membuat hasil unknown; relasi tak dikenal tetap unknown.
  - CI untuk tes held-out: [run 47347315463](https://github.com/bronagerona/NLP-Chat/actions/runs/47347315463) — completed/success; unit tests dan replay Answer Tool lulus.
  - Evaluator dijalankan sebagai langkah CI agar hasil evaluasi tercatat pada setiap perubahan kode terkait.
  - Batas penting: ini validasi konsistensi kontrak pada struktur semantik sintetis, bukan uji pemahaman bahasa alami, bukan validasi semantik terhadap 95.043 kandidat korpus, dan bukan bukti akurasi dunia nyata. Katalog relasi tetap berstatus `designed_not_empirically_validated`; jangan aktifkan runtime berdasarkan hasil ini saja.
  - Perluasan uji bahasa alami: `data/dialog/uji_relasi_bahasa_alami.json` (7 pasangan sintetis), evaluator `scripts/evaluate_dialog_relation_natural_language.py`, tes `tests/test_evaluate_dialog_relation_natural_language.py`, dokumentasi `docs/EVALUASI_RELASI_DIALOG_BAHASA_ALAMI.md`. CI sukses [run 47348800912](https://github.com/bronagerona/NLP-Chat/actions/runs/47348800912); 7/7 probe struktural lulus melalui Parser + Semantic Interpreter. Cakupan: kandidat menjawab, menyangkal, mengonfirmasi, mengoreksi, kelanjutan topik, ambiguitas menolak-vs-menyangkal, dan satu kontrol negatif.
  - Perluasan berikutnya: 8 probe bahasa alami melalui Parser + Semantic Interpreter, termasuk satu tindakan sosial “Terima kasih.” yang menghasilkan `context_dependent`, bukan label relasi pasti. Hasil CI: [run 47349679188](https://github.com/bronagerona/NLP-Chat/actions/runs/47349679188) — completed/success; 8/8 probe bahasa alami lulus, 16/16 tes kontrak abstrak lulus, 610 unit test lulus, dan replay Answer Tool berhasil.
  - Perluasan klarifikasi: 11 probe bahasa alami. Tiga probe menguji giliran pertama yang belum lengkap diikuti pertanyaan atas pelengkap yang hilang, serta dua kontrol agar pertanyaan biasa tidak otomatis disebut klarifikasi. Status relasi tetap `context_dependent` atau `insufficient_evidence`, bukan kepastian pragmatis. CI sukses [run 47350197153](https://github.com/bronagerona/NLP-Chat/actions/runs/47350197153): 11/11 probe bahasa alami, 16/16 kasus abstrak, dan 611 unit test lulus; replay Answer Tool berhasil.
  - Batas tambahan: hasil `candidate_structure` hanya menunjukkan frame semantik sesuai pola struktural, bukan memastikan maksud pragmatis pembicara. Ungkapan sosial dikenali, tetapi hubungannya dengan giliran sebelumnya tetap bergantung konteks. Perluasan berikutnya menguji 14 probe: terima kasih dengan konteks bantuan vs konteks tidak terkait, serta pengakuan/pemahaman setelah penjelasan vs kontrol tidak terkait. Kedua kategori tetap konservatif (`context_dependent`/`insufficient_evidence`) dan belum merupakan pengenal pragmatis umum. Keputusan Answer Tool belum diuji. CI sukses [run 47350625994](https://github.com/bronagerona/NLP-Chat/actions/runs/47350625994): 14/14 probe bahasa alami, 16/16 kasus abstrak, dan 613 unit test lulus; replay Answer Tool berhasil.
- [x] C6. Integrasikan pengetahuan relasi yang memiliki bukti struktural terbatas ke pemahaman, konteks dialog, dan Answer Tool.
  - Implementasi bersama runtime dan evaluator: `src/dialog_relation.py`; proyeksi frame semantik disimpan pada riwayat Dialog Manager (`src/dialog_manager.py`) dan dihasilkan untuk setiap giliran melalui `src/chatbot.py`.
  - Answer Tool membawa kandidat relasi, status ketidakpastian, dan jenis evidence ke `decision_basis.dialog_relation` pada Response Plan yang sudah ada. Tidak dibuat jalur jawaban kedua, KB/Retrieval, bank dialog, template, atau konten fakta baru.
  - Cakupan runtime sengaja sempit dan mengikuti probe yang diuji: kandidat menjawab/menyangkal/mengonfirmasi/mengoreksi/kelanjutan topik; penolakan-vs-penyangkalan tetap ambigu; klarifikasi dan tindakan sosial hanya context-dependent pada petunjuk terbatas. Relasi yang tidak didukung tetap insufficient_evidence/not_parseable.
  - Integrasi ini menambahkan evidence ke konteks dan rencana keputusan, tetapi belum mengubah redaksi atau isi respons. Dampak terhadap kualitas jawaban belum diklaim dan menjadi sasaran C7.
  - Tes integrasi: `tests/test_dialog_relation_runtime.py`; evaluator bahasa alami menggunakan classifier yang sama dengan runtime. CI sukses [run 47368198219](https://github.com/bronagerona/NLP-Chat/actions/runs/47368198219): 618 unit test, 16/16 kasus abstrak, 18/18 probe bahasa alami, dan replay Answer Tool berhasil.
  - Batas: hasil structural/context-dependent bukan kepastian pragmatis; katalog sembilan relasi secara keseluruhan belum tervalidasi empiris.
- [x] C7. Evaluasi dampak kemampuan relasi Joni sebelum dan sesudah integrasi.
  - Evaluator: `scripts/evaluate_dialog_relation_runtime.py`; tes: `tests/test_evaluate_dialog_relation_runtime.py`; laporan: `docs/EVALUASI_DAMPAK_INTEGRASI_RELASI_DIALOG_C7.md`.
  - Perbandingan memakai 18 skenario sintetis yang sama. Baseline sebelum C6 belum menyediakan metadata relasi antargiliran (0/18); sesudah integrasi, 10/18 kasus memiliki kandidat relasi dengan evidence.
  - Status pasca-integrasi: 5 candidate_structure, 4 context_dependent, 1 ambiguous_structure, 7 insufficient_evidence, dan 1 not_parseable. Seluruh 18/18 status sesuai ekspektasi konservatif probe.
  - CI sukses [run 47368694411](https://github.com/bronagerona/NLP-Chat/actions/runs/47368694411): 619 unit test, 16/16 kasus abstrak, 18/18 probe bahasa alami, evaluasi C7, dan replay Answer Tool berhasil. Tidak ditemukan regresi pada rangkaian tersebut.
  - Batas: yang meningkat adalah ketersediaan metadata evidence relasi, bukan naturalness respons. Isi/redaksi jawaban tidak diubah oleh C6 sehingga peningkatan kualitas kalimat belum diukur dan tidak diklaim. Skenario sintetis bukan bukti akurasi dunia nyata atau validasi seluruh katalog relasi.
- [x] C8. Audit ukuran seluruh keluaran pembelajaran dialog.
  - Laporan: `docs/AUDIT_UKURAN_KELUARAN_PEMBELAJARAN_DIALOG_C8.md`.
  - Folder kerja lokal pada pengukuran terakhir: 30.025.553 byte. Seluruh repository `main` (163 file, dihitung sebagai batas atas konservatif) berukuran 2.417.330 byte.
  - Total konservatif: 32.442.883 byte (30,94 MiB), di bawah target 90 MiB dan batas keras 100 MB. Korpus sumber sekitar 422 MB tidak diduplikasi dan tidak dihitung sebagai keluaran.
  - Pembersihan Actions artifacts berhasil pada [run 47369695633](https://github.com/bronagerona/NLP-Chat/actions/runs/47369695633): 55 artefak duplikat/laporan regenerable dihapus. Satu artefak bobot Epoch 2 dan build Android sampling terbaru dipertahankan tanpa perubahan.
  - Ukuran Actions artifacts turun dari 235.927.191 byte menjadi 28.665.132 byte (27,33 MiB); penghematan 207.262.059 byte (sekitar 197,65 MiB). Seluruh 46 laporan Lexicon Admission lama dan 8 salinan bobot duplikat serta satu build Android lama dihapus.
  - Workflow pembersihan sementara dihapus setelah berhasil. Laporan audit C8 diperbarui.
  - Batas verifikasi: folder lokal memakai pengukuran terakhir yang tercatat, bukan pengukuran langsung baru pada perangkat. Jika ada keluaran baru setelah pengukuran itu, audit perlu diulang.

## Fase D — Pengembangan dan pemanfaatan bank dialog

**Tujuan fase:** memastikan pengetahuan dialog yang sudah tersedia benar-benar dapat diakses dan dimanfaatkan saat runtime Joni, lalu mengukurnya dengan metrik yang dapat diverifikasi. Fase ini tidak berarti memasukkan seluruh pasangan kandidat korpus ke runtime.

### Batas dan prinsip fase D

1. Bedakan tiga lapisan: (a) data/katalog pengetahuan yang tersimpan, (b) mekanisme yang sudah terhubung ke runtime, dan (c) pengetahuan yang benar-benar dipakai dalam keputusan pada percakapan.
2. Katalog abstrak data/dialog/pengetahuan_relasi_dialog.json dan hasil ekstraksi 95.043 pasangan bukan otomatis bank jawaban runtime. Katalog saat ini berstatus desain; integrasi C6 menggunakan classifier/evidence relasi yang cakupannya terbatas.
3. Jangan menyalin teks korpus, membuat bank jawaban, atau memasukkan pasangan kandidat mentah ke runtime. Keluaran korpus tetap offline.
4. Jangan membuat kalimat respons, dialog template, atau pemetaan relasi ke kalimat siap pakai tanpa izin eksplisit pengguna.
5. Pengukuran runtime harus mengutamakan agregat/counter tanpa merekam isi percakapan pengguna.
6. Pertahankan batas keras keluaran pembelajaran maksimal 100 MB dan target utama maksimal 90 MiB.

### Antrean kerja fase D

- [x] D1. Inventarisasi aset bank dialog dan status pemanfaatannya.
  - Daftar setiap aset: skema relasi, katalog pengetahuan abstrak, kandidat hasil ekstraksi, classifier runtime, riwayat konteks, integrasi Answer Tool, dan data evaluasi.
  - Untuk setiap aset, catat lokasi, ukuran bila tersedia, status (offline/desain/terhubung/runtime), konsumen kode, serta batas validasinya.
  - Jangan menyamakan ada di repository dengan dipakai runtime. Jangan mengklaim persentase pemanfaatan sebelum denominator dan metode hitung ditetapkan.
  - Inventaris aktual: katalog abstrak `data/dialog/pengetahuan_relasi_dialog.json` (9 tipe relasi); kandidat ekstraksi 95.043 pasangan dan laporan agregat tetap offline; classifier `src/dialog_relation.py` sudah runtime; frame disimpan oleh Dialog Manager; Answer Tool meneruskan evidence ke Response Plan. Katalog abstrak sebelumnya belum dibaca runtime.
- [x] D2. Petakan alur akses pengetahuan dari giliran masuk sampai keputusan Answer Tool.
  - Telusuri Parser → Semantic Interpreter → Dialog Manager → dialog relation evidence → Answer Tool → Response Plan/Generator.
  - Identifikasi pengetahuan yang dibaca langsung, metadata yang hanya diteruskan, dan aset yang belum memiliki konsumen runtime.
  - Jalur aktual: Chatbot/Parser/Semantic Interpreter → Dialog Manager menyimpan frame relasi → `dialog_relation.py` membandingkan frame dan membaca katalog → Answer Tool melekatkan evidence + metadata aturan katalog ke `decision_basis.dialog_relation` → Response Plan. Response Generator tetap hanya merealisasikan rencana; belum ada klaim bahwa metadata ini sendiri memperbaiki redaksi.
  - Dokumentasikan jalur aktual beserta bukti file/fungsi; jangan mengubah perilaku respons pada tahap pemetaan.
- [x] D3. Tetapkan kontrak akses runtime untuk pengetahuan dialog yang memang diperlukan.
  - Tentukan subset pengetahuan yang aman dan relevan untuk runtime, format pemuatan, validasi skema, perilaku saat data tidak tersedia, dan batas memori.
  - Jangan memuat seluruh 95.043 pasangan kandidat atau seluruh korpus ke runtime.
  - Katalog hanya boleh diaktifkan setelah setiap relasi yang dipakai memiliki evaluasi bahasa alami yang memadai; pertahankan unknown/ambiguous jika bukti tidak cukup.
  - Kontrak awal: muat hanya registri abstrak 9 tipe relasi, validasi struktur minimum dan keunikan tipe; file hilang/rusak menghasilkan katalog kosong (fail closed). Katalog memuat aturan abstrak/evidence policy saja, bukan ujaran, jawaban, atau kandidat mentah. Status `designed_not_empirically_validated` tetap dibawa sebagai metadata, bukan dianggap validasi.
- [x] D4. Implementasikan akses selektif dari komponen runtime ke pengetahuan dialog.
  - Integrasi harus memakai representasi semantik/evidence, bukan pencocokan kalimat mentah atau bank jawaban.
  - Tidak boleh mengubah jawaban menjadi template atau menambahkan kalimat siap pakai.
  - Sertakan tes untuk data hilang/rusak, relasi pesaing, bukti berlawanan, konteks kosong, dan percakapan berurutan.
  - Implementasi: `src/dialog_knowledge.py` memuat katalog; `src/dialog_relation.py` menggunakan registri untuk mengaitkan tipe relasi terdaftar dengan fungsi abstrak, kebijakan keputusan, dan status validasinya. Metadata diteruskan ke Answer Tool melalui jalur relasi yang sudah ada. Probe penolakan-vs-penyangkalan tetap ambigu dan ditandai sebagai probe runtime, bukan dipaksakan masuk katalog.
  - Tes baru: `tests/test_dialog_knowledge_runtime.py` (9 tipe termuat, file hilang/rusak fail closed, aturan katalog muncul pada evidence runtime). CI run [47374921933](https://github.com/bronagerona/NLP-Chat/actions/runs/47374921933).
  - Batas: integrasi ini mengaktifkan katalog abstrak sebagai registri aturan/evidence; **tidak** menghubungkan 95.043 kandidat mentah dan belum membuktikan peningkatan kualitas jawaban pengguna.
- [ ] D5. Tambahkan pengukuran pemanfaatan runtime yang menjaga privasi.
  - Hitung jumlah kesempatan relevan, akses pengetahuan, hasil yang dipakai, abstain, dan alasan tidak dipakai.
  - Simpan agregat/counter saja; jangan menyimpan teks dialog, identitas pengguna, atau transkrip baru.
  - Definisikan denominator secara eksplisit agar rasio akses, rasio pemakaian, dan rasio abstain tidak tercampur.
- [ ] D6. Buat laporan cakupan dan pemanfaatan bank dialog.
  - Pisahkan jumlah jenis/entri pengetahuan yang tersedia, yang terhubung, yang diakses, dan yang memengaruhi keputusan.
  - Sajikan jumlah absolut dan persentase dengan periode serta denominator yang jelas.
  - Jangan menyebut persentase kandidat 95.043 sebagai persentase pemanfaatan runtime.
- [ ] D7. Evaluasi kemampuan pada percakapan baru dan kontrol negatif.
  - Uji relasi yang didukung, konteks lintas giliran, koreksi, konfirmasi, penolakan, klarifikasi, kelanjutan topik, ambiguitas, dan konteks tidak terkait.
  - Ukur ketepatan keputusan, abstention yang benar, regresi, dan kontribusi terhadap jawaban; metadata relasi saja tidak dihitung sebagai peningkatan kualitas jawaban.
  - Skenario evaluasi tidak boleh sekadar mengulang data/fixture yang dipakai untuk implementasi.
- [ ] D8. Audit biaya runtime dan ukuran keluaran setelah integrasi.
  - Ukur tambahan memori, waktu akses, ukuran aset runtime, dan total keluaran pembelajaran.
  - Pertahankan batas keras 100 MB; hapus keluaran regenerable yang tidak diperlukan hanya setelah dependensinya diperiksa.

### Kriteria penyelesaian fase D

Fase D selesai hanya jika jalur akses aktual terdokumentasi, pengetahuan yang dipilih benar-benar diakses oleh runtime, metrik pemanfaatan memiliki denominator yang jelas, evaluasi percakapan baru menunjukkan kontribusi yang terukur tanpa template, abstention tetap konservatif, dan batas penyimpanan/runtime dipatuhi. Jika hanya sebagian aset yang digunakan, laporkan cakupan sebenarnya—jangan mengklaim seluruh bank dialog telah dimanfaatkan.

## Fase E — Pembelajaran massal berbasis struktur semantik

**Tujuan fase:** mengubah pasangan kandidat dialog menjadi pola transisi struktural yang dipelajari otomatis melalui Parser dan Semantic Interpreter, bukan sekadar menghitung penanda permukaan.

- [x] E1. Bangun learner batch offline yang mengagregasi pola struktur antargiliran.
  - Implementasi: `scripts/learn_dialog_patterns.py`; tes: `tests/test_learn_dialog_patterns.py`.
  - Setiap giliran dianalisis melalui Parser + Semantic Interpreter; keluaran mengagregasi bentuk semantik, target pertanyaan, polaritas, peran, dan fitur kesamaan lintas giliran.
  - Keluaran tidak menyimpan teks dialog, lemma, item leksikal, atau kalimat jawaban; tidak membuat label relasi pragmatis yang dianggap benar.
  - Artefak dibatasi maksimal 10 MiB dan seluruh folder kerja maksimal 90 MiB. Artefak berstatus `runtime_use:false`; belum dihubungkan ke runtime.
  - CI PR #1 sukses pada run 47379493489; seluruh langkah validasi, unit test, evaluasi relasi, dan replay Answer Tool berhasil.
  - Batas: kode dan tes sudah lolos CI, tetapi learner belum dijalankan pada 95.043 pasangan lokal. Belum ada jumlah pola hasil belajar yang boleh diklaim.

- [x] E2. Jalankan learner pada pasangan kandidat lokal yang sudah tersedia tanpa memproses ulang korpus mentah.
  - Input: `~/indo_gru_learning/dialog_pairs.jsonl`; learner dijalankan pengguna di Termux pada 2026-12-04, tanpa memproses ulang korpus mentah.
  - Hasil: 95.043 record dianalisis; 0 invalid; 2.337 pola unik; 721 pola dipertahankan; total support pola yang dipertahankan 93.113.
  - Cakupan: 13.516 dari 190.086 giliran berstatus parseable dan 13.516 berstatus semantik lengkap (sekitar 7,11%); status lengkap bukan bukti akurasi semantik.
  - Artefak lokal: `~/indo_gru_learning/dialog_learned_patterns.json`, 1.083.553 byte; `runtime_use:false`, tanpa teks dialog atau item leksikal.
  - Catatan hitungan: `patterns_below_min_support_records_suppressed: 1930` adalah jumlah support/record dari pola yang tersaring, bukan jumlah pola yang tersaring. Jumlah pola tersaring adalah 2.337 - 721 = 1.616.
  - Batas: support 93.113 adalah jumlah kemunculan pola, bukan jumlah dialog unik; satu record dapat mendukung lebih dari satu pola.

- [ ] E3. Audit deskriptif 47 pola dengan kedua giliran berstatus semantik lengkap.
  - Implementasi: `scripts/audit_learned_dialog_patterns.py`; tes: `tests/test_audit_learned_dialog_patterns.py`.
  - Audit menguraikan distribusi jenis makna, tipe kalimat, kategori predikat, bentuk subjek/objek/pelengkap, polaritas, target pertanyaan, overlap lemma lintas giliran, dan 10 pola teratas berdasarkan support.
  - Jalankan lokal pada artefak hasil E2; audit hanya deskriptif, tidak menyimpulkan kebenaran pragmatis dan tidak mengubah runtime.
  - CI menguji fungsi audit pada fixture sintetis; hasil audit aktual 47 pola masih menunggu dijalankan lokal.

- [ ] E4. Uji pola yang dipelajari pada percakapan baru dan kontrol negatif.
  - Pisahkan data evaluasi dari pola yang dipakai untuk membangun artefak.
  - Ukur apakah pola struktural membantu keputusan lintas giliran, termasuk kapan sistem harus abstain.
  - Metadata/pola yang berhasil dimuat belum dihitung sebagai peningkatan kualitas jawaban.

- [ ] E5. Integrasikan pengetahuan hasil belajar ke runtime hanya setelah E4 menunjukkan kontribusi yang terukur.
  - Integrasi harus menggunakan fitur/struktur semantik, bukan teks mentah atau pencocokan kalimat.
  - Tidak boleh menambah dialog template, bank jawaban, atau kalimat respons siap pakai.
  - Audit biaya runtime dan total ukuran keluaran tetap wajib; batas keras 100 MB tidak berubah.

## Definisi selesai

Pembelajaran dialog baru dianggap menghasilkan peningkatan kemampuan jika pola relasi berhasil diekstrak dengan evidence dan status ketidakpastian, direpresentasikan secara ringkas, lulus kontrol positif/negatif, diintegrasikan tanpa template, dan terbukti meningkatkan evaluasi Joni. Pemrosesan korpus dan laporan statistik saja **belum** memenuhi definisi ini.

## Referensi teknis

- Pemroses korpus: `scripts/process_raw_dialog_corpus.py`
- Analyzer pola: `scripts/analyze_dialog_patterns.py`
- Tes analyzer: `tests/test_analyze_dialog_patterns.py`
- Laporan agregat: `reports/dialog_pattern_report.json`
- Arsitektur pembelajaran: `docs/ARSITEKTUR_PEMBELAJARAN_DIALOG.md`
- Peta pengembangan respons: `docs/ROADMAP_JONI_NATURAL_RESPONSE.md`
