# Rekap Pengujian NLP-Chat v2

> **Catatan:** Rekap ini mempertahankan hasil dan rancangan historis sebagai jejak audit. Setiap bagian lama yang menyebut dataset/sense terpisah bukan kontrak aktif. Kontrak aktif adalah satu lemma = satu POS = satu makna utama pada tiga field `lemma`, `pos`, `makna` dalam `data/kamus.json`.


## Klarifikasi isolasi field kamus — 2026-12-01

Pengguna menegaskan bahwa sistem wajib membedakan `lemma`, `pos`, dan `makna`. Hanya field `lemma` masuk inventaris kosakata dan boleh dikonsumsi tokenizer/lookup/morfologi/parser; `pos` hanya label gramatikal; `makna` hanya metadata untuk Semantic Interpreter. Kata yang muncul di dalam gloss tidak otomatis menjadi kata kamus atau token. Checklist 3.5.7 kini memuat tes bahwa perubahan makna tidak mengubah tokenisasi/inventaris lemma, serta kata di gloss tidak dikenali kecuali memiliki entri lemma tersendiri. Kebijakan leksikal dan spesifikasi frame telah diperbarui. Belum ada implementasi atau hasil tes runtime untuk aturan ini; menunggu pekerjaan 3.5.7.


## Koreksi arsitektur sumber leksikal — keputusan baru 2026-12-01

Keputusan pengguna terbaru mengesampingkan rancangan 3.5 yang menyimpan gloss di `data/semantik_leksikal_v2.json`: **lemma, POS, dan makna utama wajib berada langsung dalam satu-satunya `data/kamus.json`**. Dataset metadata kamus/semantik terpisah tidak diperbolehkan karena setiap penambahan lemma harus langsung lengkap dan tidak boleh memerlukan sinkronisasi/backfill terpisah.

- Struktur normatif: satu entri = lemma + satu POS kanonis + satu string `makna` utama.
- Lexical Admission wajib menerima dan memvalidasi makna bersama lemma/POS; entri tanpa makna ditolak.
- 30 gloss yang sudah dirumuskan dalam dataset transisi perlu dipertahankan saat migrasi ke kamus tunggal; belum diklaim telah dimigrasikan.
- Modul/schema/validator/dataset semantik terpisah belum dipensiunkan pada catatan ini; hal itu menjadi pekerjaan implementasi 3.5.7 setelah audit dependensi.
- Checklist 3.5.6 kini khusus untuk finalisasi dokumentasi keputusan ini; 3.5.7 untuk migrasi dan perubahan Lexical Admission/runtime; 3.5.8 untuk melengkapi 550 makna di kamus.
- Tidak ada perubahan runtime atau isi kamus pada tahap dokumentasi ini. Jumlah kamus tetap 550 lemma/12 POS. KB/Retrieval tetap di luar runtime.
- GitHub Actions [46677242178](https://github.com/bronagerona/NLP-Chat/actions/runs/46677242178) — completed/success untuk commit `776ec16c4d7621835d606b6796ae99958b748dd7`; [46677339943](https://github.com/bronagerona/NLP-Chat/actions/runs/46677339943) — completed/success untuk commit `405ab0f5ebbcb801285ec2104b005337f586aa2b`; [46677380276](https://github.com/bronagerona/NLP-Chat/actions/runs/46677380276) — completed/success untuk commit checklist `1b1d69b9082b57de104698bc177a8679a139ca89`. Ketiganya memverifikasi pemeriksaan repo/dokumentasi, bukan uji migrasi runtime atau validator kamus inline.

## Baseline dan hasil verifikasi pengembangan lanjutan

Dokumen ini mendampingi `docs/CHECKLIST_V2.md`. Berbeda dari rekap historis `docs/REKAP_PENGUJIAN.md`, dokumen v2 mencatat baseline baru, hasil uji untuk setiap pekerjaan lanjutan, dan bukti CI yang terkait. **Tidak ada nomor Tahap 20 atau penomoran tahap pengganti.**

## Aturan pencatatan

- Catat commit SHA yang benar-benar diuji, workflow run, status, jumlah test method, jumlah test yang dieksekusi, jumlah lulus/gagal/skip, dan validasi kamus jika tersedia.
- Bedakan **test method** (jumlah definisi `test_*`) dari **test case/subtest yang dieksekusi**. Jangan menyebut keduanya sebagai jumlah yang sama.
- Jangan menyimpulkan CI sukses hanya dari pesan commit atau status lokal. Gunakan hasil GitHub Actions untuk commit yang tepat.
- Jika hanya dokumentasi yang berubah, catat bahwa CI dokumentasi/regresi sukses dan jelaskan apakah jumlah test kode berubah.
- Setiap pekerjaan baru harus mencantumkan pengujian positif, negatif, batas/ambigu, dan regresi yang relevan.
- Jangan mencatat kemampuan sebagai lulus hanya karena tidak terjadi exception; uji harus memeriksa kebenaran struktur, makna, konteks, dan/atau isi respons sesuai tujuan.
- Perbarui ringkasan baseline setelah verifikasi ulang, bukan dengan menyalin angka lama sebagai hasil terbaru.

## Baseline awal v2 — diwarisi dari rekap sebelumnya, perlu diverifikasi ulang

| Informasi | Nilai yang tercatat |
|---|---|
| Sumber angka | Verifikasi ulang melalui GitHub Actions pada commit v2 terbaru |
| Jumlah test method | **326** |
| Jumlah file test | **19** |
| Run CI terbaru untuk baseline v2 | [46624300191](https://github.com/bronagerona/NLP-Chat/actions/runs/46624300191) |
| Hasil CI kode | **326 test lulus, 0 gagal** (`Ran 326 tests`, `OK`) |
| Run CI dokumentasi setelahnya | [46622346320](https://github.com/bronagerona/NLP-Chat/actions/runs/46622346320) |
| Status CI dokumentasi | **success** |
| Kamus | **550 lema, 12 POS** |
| Perubahan kamus pada pekerjaan Tahap 19 | Tidak ada |

**Verifikasi baseline v2:** GitHub Actions pada commit `170a2121f744820291ce4ab1f2caed97a8c77701` menyelesaikan validasi kamus dan menjalankan 326 test; hasil `OK`, 0 gagal. Jumlah test method aktual yang tercatat tetap 326 pada 19 file test. Dengan demikian baseline sudah diverifikasi ulang pada commit dokumen v2.

## Hasil audit implementasi v2

Audit baca-saja dicatat di [`docs/AUDIT_PENGEMBANGAN_V2.md`](AUDIT_PENGEMBANGAN_V2.md), commit `6fa3d8773d741ca6ff966a0a3ab66b92a37f5bc0`. Temuan utama:

- Pipeline runtime sudah menghubungkan Parser → Semantic Interpreter → Intent Recognition → Dialog Manager → Response Generator.
- Call path `Chatbot` yang diperiksa tidak memanggil Knowledge Base/Retrieval; kedua modul tetap terpisah dan tidak dihapus.
- Frame semantik masih mencampur fungsi sintaksis dengan label peran umum; lapisan semantik leksikal terpisah belum tersedia.
- Dialog Manager baru menyelesaikan rujukan pelaku secara terbatas; objek pronominal belum diselesaikan.
- Response Generator sudah komposisional, tetapi banyak respons masih berupa parafrasa/pengulangan frame; kemampuan tanggapan dialog dan jawaban faktual berbasis bukti belum tersedia.
- Parser, morfologi, dan evaluasi percakapan masih terbatas pada pola yang diuji; korpus percakapan berisi 9 sesi/22 giliran.
- Dokumentasi drift terkonfirmasi: README menyebut 500 lema sedangkan kamus aktual berisi 550; dokumen evaluasi masih memakai judul Tahap 17.
- Audit tidak menemukan dasar untuk menambah lema sekarang. Kamus tetap 550 lema/12 POS.

**Prioritas teknis yang direkomendasikan:** spesifikasi kontrak frame semantik dan rancangan lapisan semantik leksikal terpisah; setelah itu siapkan baseline evaluasi kualitas frame/respons sebelum implementasi yang mengubah perilaku.

## Dokumen desain semantik v2

Draf [`docs/RANCANGAN_FRAME_SEMANTIK_V2.md`](RANCANGAN_FRAME_SEMANTIK_V2.md) dibuat pada commit `f9b466d13559eff987eddc2eb9cd6dc7ae165e72`. Dokumen memetakan kontrak frame saat ini, mengusulkan pemisahan fungsi sintaksis dan peran semantik, serta skema lapisan semantik leksikal yang terpisah. Ini masih **draf untuk ditinjau**, bukan spesifikasi final atau implementasi. Tidak ada kode, data kamus, maupun Knowledge Base yang diubah; karena itu tidak ada test kode baru yang diklaim lulus.


## Tinjauan rancangan semantik v2

Rancangan pada `docs/RANCANGAN_FRAME_SEMANTIK_V2.md` ditinjau dan diperjelas pada commit `d83f832cbd6aa3ec69d8b7032ddcb34b3e8b2a79`. Tinjauan mengunci rekomendasi pemisahan tiga sumbu (fungsi sintaksis, peran semantik, rujukan wacana), struktur frame berbasis klausa, aturan konservatif untuk sense/peran yang belum pasti, batas tanggung jawab antarmodul, serta migrasi bertahap melalui adapter v1→v2. Taksonomi peran semantik, granularitas sense, dan sumber gloss tetap memerlukan validasi linguistik sebelum implementasi.

Checklist terkait ditandai selesai pada commit `7e254088bf3cf09501118935e24bcf0e64bbbc6d`. Status selesai hanya berarti dokumen rancangan telah dibuat dan ditinjau; **bukan** persetujuan implementasi. Tidak ada kode, kamus 550 lema, atau Knowledge Base yang diubah. Jumlah test method tetap 326; tidak ada test kode baru yang diklaim lulus.

| Tanggal | Area / pekerjaan | Commit diuji | Workflow run | Test method | Dieksekusi | Lulus | Gagal | Skip | Status / catatan |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| 2026-12-01 | Tinjauan dan perapian dokumen desain semantik v2 | d83f832cbd6aa3ec69d8b7032ddcb34b3e8b2a79 | [46626438082](https://github.com/bronagerona/NLP-Chat/actions/runs/46626438082) | 326 (baseline) | — | — | — | — | CI dokumentasi/regresi `completed / success`; tidak ada test kode baru yang diklaim. Kode dan kamus tidak berubah. |


## Protokol evaluasi kualitas v2

Dokumen `docs/PROTOKOL_EVALUASI_KUALITAS_V2.md` dibuat pada commit `a6b7a34d3f0281191464627e7642761cedfb3e26`. Dokumen menginventarisasi bukti uji yang sudah ada, memisahkan dimensi struktur sintaksis, frame semantik, konteks/rujukan, kesetiaan respons, dan kegunaan percakapan; menetapkan format anotasi gold, metrik, kategori kesalahan, serta prosedur pembandingan sebelum/sesudah perubahan.

Temuan penting: korpus saat ini berisi 9 sesi/22 giliran, tetapi label per giliran baru mencakup status parser dan semantik. Belum ada anotasi gold frame penuh dan belum ada skor agregat kualitas semantik, konteks, atau respons. Karena itu tidak ada persentase akurasi yang diklaim. Pekerjaan ini hanya dokumentasi; kode, kamus, dan Knowledge Base tidak berubah.

| Tanggal | Area / pekerjaan | Commit diuji | Workflow run | Test method | Dieksekusi | Lulus | Gagal | Skip | Status / catatan |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| 2026-12-01 | Protokol baseline evaluasi kualitas | a6b7a34d3f0281191464627e7642761cedfb3e26 | [46626667895](https://github.com/bronagerona/NLP-Chat/actions/runs/46626667895) | 326 (baseline) | — | — | — | — | CI dokumentasi/regresi `completed / success`; tidak ada test kode baru yang diklaim. Kode dan kamus tidak berubah. |

## Matriks hasil pengujian per subsistem v2

| Subsistem / area | Baseline bukti yang tersedia | Pekerjaan v2 | Status |
|---|---|---|---|
| Fondasi semantik leksikal | Belum ada lapisan semantik leksikal khusus; kamus berisi lema+POS | Spesifikasi skema terpisah dan prototipe terkurasi | Belum dimulai; prioritas desain |
| Semantic Interpreter | 24 test method pada rekap historis; frame saat ini memetakan S/O ke peran umum secara langsung | Pisahkan fungsi sintaksis/peran semantik; perluas aspek, modalitas, kuantifikasi, ambiguitas | Perlu pengembangan; audit selesai |
| Parser / tata bahasa | 86 test method pada file parser menurut rekap historis; banyak pola dasar dan valensi telah diuji | Perluasan frasa, inversi, klausa kompleks, pasif, pertanyaan, elipsis | Perlu pengembangan |
| Morphological Analyzer | 39 test method pada rekap historis | Perluasan hanya berdasarkan kegagalan bentuk nyata dan kontrol false positive | Perlu pengembangan |
| Dialog Manager | 17 test method pada rekap historis; rujukan pelaku tunggal dari giliran sebelumnya | Rujukan objek/jamak, multi-entitas, perubahan topik, elipsis | Perlu pengembangan; audit selesai |
| Response Generator | 17 test method pada rekap historis; frame direalisasikan komposisional, tetapi banyak respons berupa parafrasa | Tanggapan dialog, klarifikasi spesifik, realisasi frame lebih kaya | Perlu pengembangan; audit selesai |
| Evaluasi percakapan | 9 sesi / 22 giliran; belum menilai penuh kualitas respons | Korpus dan metrik frame, konteks, respons, false positive | Perlu pengembangan; audit selesai |
| Integrasi pipeline | Alur Chatbot terhubung; call path yang diperiksa tidak memanggil KB/Retrieval | Audit kontrak antar-modul dan uji end-to-end lebih luas | Audit call path selesai; kontrak antar-modul masih perlu kerja |
| Knowledge Base isolation | KB/Retrieval diisolasi dari seluruh runtime percakapan, termasuk sapaan; modul tetap disimpan sebagai legacy nonaktif | Audit call path runtime + tes otomatis larangan impor + regresi perilaku | Lulus; commit `9dd05220bee597d76364d382a66b97cbcc432957`, workflow [46627770030](https://github.com/bronagerona/NLP-Chat/actions/runs/46627770030) |
| Dokumentasi | Drift terkonfirmasi: README 500 vs kamus 550; evaluasi masih menyebut Tahap 17 | Sinkronisasi dokumen terhadap implementasi | Perlu perbaikan |
| Kamus / kosakata | 550 lema, 12 POS; 177 verba telah diaudit pada pekerjaan valensi | Pertahankan jumlah; kumpulkan bukti unknown sebelum usulan ekspansi | Dipertahankan, bukan target ekspansi langsung |

## Log verifikasi v2

Belum ada perubahan kode atau test yang dilakukan sebagai bagian dari peta v2 saat dokumen ini dibuat.

| Tanggal | Area / pekerjaan | Commit diuji | Workflow run | Test method | Dieksekusi | Lulus | Gagal | Skip | Status / catatan |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| 2026-12-01 | Pembuatan dokumen v2 dan verifikasi baseline | `170a2121f744820291ce4ab1f2caed97a8c77701` | [46624300191](https://github.com/bronagerona/NLP-Chat/actions/runs/46624300191) | 326 | 326 | 326 | 0 | 0 | `completed / success`; validasi kamus lulus; `Ran 326 tests`, `OK`. Perubahan dokumentasi saja; kode dan kamus tidak diubah. |

## Format pencatatan untuk pekerjaan berikutnya

Gunakan satu entri per perubahan yang diuji:

| Tanggal | Area / pekerjaan | Commit diuji | Workflow run | Test method | Dieksekusi | Lulus | Gagal | Skip | Status / catatan |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| YYYY-MM-DD | Nama pekerjaan dan butir checklist | SHA lengkap | URL Actions | N | N | N | N | N | Hasil, batas, dan regresi |

### Bukti perilaku yang wajib dicatat bila relevan

- **Parser:** input, struktur S/P/O/Pel/K yang diharapkan, hasil aktual, dan status penuh/parsial/tidak cocok.
- **Morfologi:** bentuk permukaan, lemma dan POS yang diharapkan, hasil aktual, serta kontrol bentuk palsu/unknown.
- **Semantik:** frame yang diharapkan dan aktual, termasuk peran, polaritas, modalitas, relasi, dan status ambiguitas.
- **Dialog Manager:** riwayat percakapan, kandidat referen, referen yang dipilih atau keputusan untuk tidak memilih, dan status konteks.
- **Response Generator:** frame masukan, respons aktual, kesetiaan isi, serta bukti bahwa intent tidak memilih template jawaban.
- **Evaluasi percakapan:** jumlah sesi/giliran, dimensi yang dinilai, kegagalan, dan perbandingan terhadap baseline.
- **Integrasi/KB:** jalur modul yang dipanggil dan bukti bahwa percakapan lanjutan tidak memakai Knowledge Base sebagai mesin jawaban.

## Ringkasan status

- Baseline awal v2 (saat peta dibuat): **326 test method**, 19 file test; CI saat itu menjalankan 326 test dan seluruhnya lulus.
- Setelah tes guard isolasi KB/Retrieval, jumlah menjadi 327 test method. Enam tes integritas gold awal menaikkannya menjadi 333; dua tes tambahan untuk struktur target frame v2 menaikkannya menjadi **335 test method pada 20 file test**.
- Verifikasi kode terbaru: workflow [46641824894](https://github.com/bronagerona/NLP-Chat/actions/runs/46641824894) menjalankan **335 tes: 335 lulus, 0 gagal, 0 skip**; validasi leksikon lulus.
- Verifikasi dokumentasi terbaru setelah checklist dan rekap diperbarui: commit rekap `4ff7b5f8a88c1be805fd64791753680f3de5fb2c`, workflow [46642002978](https://github.com/bronagerona/NLP-Chat/actions/runs/46642002978), completed/success.
- Kamus tervalidasi: **550 lema dan 12 POS**.
- Perubahan kode v2 yang tercatat adalah satu tes guard statis isolasi KB/Retrieval dan delapan tes integritas anotasi gold (enam awal + dua tambahan). Tidak ada perubahan perilaku runtime; spesifikasi frame v2 belum diimplementasikan.
- Tinjauan enam record menghasilkan target anotasi frame v2, tetapi dataset tetap draf. Tes integritas tidak menghasilkan skor akurasi sense, peran semantik, konteks/rujukan end-to-end, atau kesetiaan respons.
- Tidak ada rilis/tag yang dibuat. Antrean aktif berhenti di **2.2**; belum dimulai.


## Anotasi gold awal — draf

- Menambahkan `tests/data/anotasi_gold_v2.json` pada commit `dfa0684dec8cf20822aa4408d850042d8d68b658`.
- Dataset berisi 6 record dari pola korpus yang sudah ada: pernyataan dasar, objek, negasi, token unknown/parsial, rujukan tunggal, dan rujukan ambigu.
- Setiap record memisahkan target sintaksis, frame semantik, konteks/rujukan, serta kriteria kesetiaan respons. Tidak ada teks jawaban baku.
- Label peran semantik ditandai sebagai kandidat/perlu tinjauan; ini belum menjadi taksonomi resmi atau gold set final.
- Perubahan hanya menambah data evaluasi. Kode runtime, `data/kamus.json` (550 lema), Knowledge Base, dan korpus sumber tidak diubah.
- Status: **draf untuk tinjauan**, belum digunakan untuk mengklaim skor kualitas dan belum menjadi test otomatis.
- CI yang perlu diverifikasi: workflow pada commit data anotasi dan commit dokumentasi rekap.


### Bukti CI anotasi gold awal

| Tanggal | Area / pekerjaan | Commit diuji | Workflow run | Test method | Dieksekusi | Lulus | Gagal | Skip | Status / catatan |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| 2026-12-01 | Penambahan dataset anotasi gold draf | `dfa0684dec8cf20822aa4408d850042d8d68b658` | [46627325249](https://github.com/bronagerona/NLP-Chat/actions/runs/46627325249) | 326 | 326 | 326 | 0 | 0 | `completed / success`; validasi kamus dan seluruh test lama lulus. Dataset belum menjadi test otomatis; tidak ada perubahan kode runtime. |
| 2026-12-01 | Pemulihan checklist lengkap dan penambahan butir anotasi | `d54612fb0839d34d877a85405bf9fd19ff7fd952` | [46627261175](https://github.com/bronagerona/NLP-Chat/actions/runs/46627261175) | 326 | 326 | 326 | 0 | 0 | `completed / success`; dokumentasi saja. |
| 2026-12-01 | Pencatatan hasil anotasi gold draf | `9a04d5caa2562cca3d4ae8214e19e1989de6e2fa` | [46627348579](https://github.com/bronagerona/NLP-Chat/actions/runs/46627348579) | 326 | 326 | 326 | 0 | 0 | `completed / success`; dokumentasi saja. |


## Keputusan arsitektur: isolasi penuh Knowledge Base/Retrieval

- Keputusan pengguna: Knowledge Base tidak akan digunakan karena merupakan sistem dialog template. KB dan Retrieval harus tetap terisolasi sepenuhnya dari runtime percakapan, termasuk sapaan/pembuka awal.
- Audit modul runtime: `main.py`, `src/chatbot.py`, `src/parser.py`, `src/semantic_interpreter.py`, `src/intent_recognition.py`, `src/dialog_manager.py`, dan `src/response_generator.py` tidak mengimpor modul KB/Retrieval.
- Sapaan pembuka dibentuk langsung oleh konstanta lokal Response Generator; bukan dari KB.
- Tes baru: `test_pipeline_runtime_terisolasi_dari_knowledge_base_dan_retrieval` memeriksa AST modul runtime inti agar tidak mengimpor KB/Retrieval. Tes perilaku sapaan dan pertanyaan tanpa retrieval tetap aktif.
- Commit kode: `9dd05220bee597d76364d382a66b97cbcc432957`; workflow [46627770030](https://github.com/bronagerona/NLP-Chat/actions/runs/46627770030) **completed/success**.
- CI menjalankan **327 test, 0 gagal** (326 sebelumnya + 1 tes isolasi baru); validasi kamus tetap lulus.
- File `data/knowledge_base.json`, `src/knowledge_base.py`, `src/knowledge_retrieval.py`, dan tes khusus KB tidak dihapus atau diubah; semuanya dipertahankan sebagai komponen legacy nonaktif.
- Tidak ada perubahan pada kamus 550 lema. Tidak ada release/tag.

## Audit dan revisi anotasi gold awal

- Dataset `tests/data/anotasi_gold_v2.json` direvisi ke `schema_version: 2` pada commit `f01718f533f5c84a91e36be030f936620b9839b0`.
- Audit menemukan label peran semantik awal (`pelaku`, `pengalami`, `tema`) belum layak diperlakukan sebagai gold karena taksonomi dan pemetaan sense belum disepakati. Label tersebut kini `null` dengan status `belum_ditentukan`; fungsi sintaksis S/O tetap dicatat terpisah.
- Fungsi sintaksis P ditambahkan pada predikat; `tidak` dipisahkan dari permukaan predikat leksikal `minum`.
- Skenario unknown/parsial dan rujukan tunggal bersyarat/ambigu dipertahankan. Tidak ada teks respons baku.
- Laporan: `docs/TINJAUAN_ANOTASI_GOLD_V2.md`. Dataset tetap draf; belum menjadi gold set final dan belum dipakai menghitung skor kualitas.
- Tidak ada perubahan kode runtime, test method, korpus sumber, kamus (tetap 550 lema/12 POS), atau Knowledge Base.

| Tanggal | Area / pekerjaan | Commit diuji | Workflow run | Test method | Dieksekusi | Lulus | Gagal | Skip | Status / catatan |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| 2026-12-01 | Revisi format dan label anotasi gold v2 | `f01718f533f5c84a91e36be030f936620b9839b0` | [46628460986](https://github.com/bronagerona/NLP-Chat/actions/runs/46628460986) | 327 | 327 | 327 | 0 | 0 | CI `completed / success`; regresi kode lulus. Dataset anotasi belum dihubungkan ke test kualitas gold otomatis. |
| 2026-12-01 | Dokumen tinjauan anotasi gold | `67c6596bfb11088a8de69d8f81df96436cd1b3b9` | [46628489083](https://github.com/bronagerona/NLP-Chat/actions/runs/46628489083) | 327 | 327 | 327 | 0 | 0 | CI `completed / success`; dokumentasi dan regresi lulus; tidak ada test method baru. |

## Validasi otomatis integritas anotasi gold dan kesesuaian Parser

- Menambahkan `tests/test_gold_annotations.py` dengan 6 metode tes. File ini memvalidasi versi/status dataset, ID unik, keterlacakan teks ke korpus sumber, status Parser dan fungsi sintaksis aktual, ketiadaan label peran semantik yang belum disepakati, pemisahan negasi, serta perlakuan unknown dan rujukan ambigu.
- Uji membandingkan status dan fungsi sintaksis terhadap Parser aktual pada enam record. Uji ini **tidak** mengukur kebenaran peran semantik, resolusi konteks, atau kesetiaan respons.
- CI awal mengungkap dua masalah anotasi/test yang diperbaiki secara terbuka: `gold_004` semula mengklaim S/P walau Parser mengembalikan parsial tanpa unsur; setelah koreksi, assertion disesuaikan untuk menerima tidak adanya klausa yang teranalisis. Tidak ada perubahan pada Parser/runtime.
- Run antara yang gagal: [46628754213](https://github.com/bronagerona/NLP-Chat/actions/runs/46628754213) (gold_004 tidak sesuai keluaran Parser) dan [46628871071](https://github.com/bronagerona/NLP-Chat/actions/runs/46628871071) (test masih mengakses struktur klausa lama setelah data diperbaiki). Kedua kegagalan ditangani; tidak disembunyikan atau diubah menjadi kelulusan.
- Hasil akhir: commit `421cabea070ee4fc93534a42595dcf2be1971491`, workflow [46628892411](https://github.com/bronagerona/NLP-Chat/actions/runs/46628892411), `Ran 333 tests`, `OK`; 333 lulus, 0 gagal. Jumlah test method naik dari 327 menjadi 333; jumlah file test naik dari 19 menjadi 20.
- Kamus tetap 550 lema/12 POS. Tidak ada perubahan pada kode runtime, KB/Retrieval, atau korpus percakapan sumber. Dataset tetap draf dan tidak menghasilkan skor kualitas.

## Perapian urutan Checklist V2

- Checklist disusun ulang agar urutan kerja berbasis ketergantungan tampil di bagian awal. Prinsip tetap tidak lagi ditulis sebagai checkbox pekerjaan; riwayat pekerjaan yang selesai dipisahkan dari backlog subsistem.
- Urutan prioritas kini: (0) tata kelola/baseline/isolasi KB; (1) evaluasi dan anotasi gold; (2) finalisasi kontrak frame dan rancangan semantik leksikal; (3) Semantic Interpreter; (4) Dialog Manager; (5) Response Generator; (6) Parser dan Morphological Analyzer berbasis bukti korpus; (7) integrasi; (8) dokumentasi; (9) evaluasi ekspansi kamus.
- Peta subsistem A–J tetap dipertahankan lengkap sebagai rincian ruang lingkup dan kriteria penerimaan. Tidak ada butir teknis yang sengaja dihapus; tidak ada Tahap 20.
- Commit perapian: `7e270c81a28ce62d9eace7f813187e21582652f1` (workflow [46629774295](https://github.com/bronagerona/NLP-Chat/actions/runs/46629774295), success) dan `aad7fba93a8aab965625ee97d739f79d740985a6` (workflow [46629804981](https://github.com/bronagerona/NLP-Chat/actions/runs/46629804981), hasil dicatat setelah workflow selesai).
- Perubahan dokumentasi saja; tidak ada perubahan kode runtime, kamus, korpus, atau Knowledge Base.


## Perombakan checklist menjadi antrean kerja tunggal

Pada commit checklist `efa33978387a1203f99d3b9fe3c1b78dae92e69c`, struktur navigasi CHECKLIST_V2 dirombak karena daftar prioritas dan backlog subsistem sebelumnya memungkinkan status selesai/tidak selesai terlihat melompat-lompat.

Perubahan:
- Seluruh pekerjaan yang belum selesai dipindahkan ke satu **Antrean kerja aktif** dengan urutan dependensi dari atas ke bawah.
- Setiap butir diberi ID berurutan dan kriteria penerimaan; butir dapat dipecah menjadi subbutir sebelum implementasi.
- Riwayat pekerjaan selesai dipisahkan dari antrean dan tidak lagi menjadi penentu pekerjaan berikutnya.
- Aturan eksplisit ditambahkan: checkbox kosong pertama adalah satu-satunya pekerjaan berikutnya; tidak boleh melompati butir tersebut.
- Tidak ada status pekerjaan teknis yang baru dicentang hanya karena pemindahan struktur. Pekerjaan desain dan anotasi yang masih draf tetap terbuka.
- Perubahan hanya dokumentasi; tidak mengubah kode runtime, kamus 550 lema, korpus, atau Knowledge Base. Jumlah test method tidak berubah dari baseline tercatat 333.

**Verifikasi CI:** dokumentasi/regresi harus diperiksa pada workflow yang dipicu commit `efa33978387a1203f99d3b9fe3c1b78dae92e69c`. Hasil CI belum dicatat pada saat entri ini ditulis; jangan menganggapnya lulus sebelum workflow selesai.


## Antrean kerja v2 — penyelesaian butir 1.1

**Butir:** Audit ulang keluaran Parser dan Semantic Interpreter aktual serta inventaris field, transformasi, dan informasi yang hilang.

**Artefak:** `docs/AUDIT_KONTRAK_FRAME_V2.md`.

**Hasil:** audit baca-saja mencatat kontrak keluaran Parser (status, pola, jenis kalimat, unsur, alasan, suara opsional, struktur klausa majemuk), bentuk unsur sintaksis, frame Semantic Interpreter, pemetaan antar-modul, contoh perilaku yang sudah memiliki tes, serta 17 kelompok kehilangan/pencampuran/batas representasi.

**Temuan utama:** fungsi sintaksis S/P/O/Pel/K/A tidak dipertahankan secara eksplisit dalam frame; S dipetakan menjadi pelaku dan O menjadi objek; pasif menukar S/A; sense leksikal, modalitas, aspek/waktu terstruktur, cakupan negasi, source span, identitas klausa, dan unresolved token belum tersedia secara memadai. Rujukan pronominal dan kategori mention berada pada objek yang sama. Klausa majemuk diinterpretasi ulang sebagai deklaratif.

**Perubahan runtime/kamus:** tidak ada. **Test method baru:** 0. **Tes kualitas/akurasi baru:** 0. Audit menggunakan pembacaan implementasi dan tes perilaku yang sudah ada; tidak mengklaim skor kualitas.

**Checklist:** butir 1.1 dicentang setelah artefak audit ditulis. Checkbox kosong pertama sekarang **1.2 — putuskan taksonomi peran semantik dan aturan pemetaan dari fungsi sintaksis**. Tidak ada butir di bawah 1.2 yang dikerjakan.

**CI verifikasi antrean dan rekap:** [workflow 46632169357](https://github.com/bronagerona/NLP-Chat/actions/runs/46632169357) — completed/success. Validasi leksikon dan seluruh unit test pada workflow tersebut lulus. Jumlah test method tetap 333; audit ini tidak menambahkan test.

## Antrean kerja v2 — butir 1.2 (draf untuk tinjauan)

- Memulai hanya butir kosong pertama setelah 1.1: taksonomi peran semantik dan aturan pemetaan dari fungsi sintaksis.
- Membuat `docs/TAKSONOMI_PERAN_SEMANTIK_V2.md` sebagai usulan, bukan keputusan final. Draf memisahkan fungsi sintaksis, peran semantik, dan rujukan wacana; mengelompokkan peran peserta inti, keterangan, dan predikatif; serta menetapkan aturan pemetaan konservatif dan status belum ditentukan/ambigu.
- Draf menyoroti bahwa S tidak otomatis agent, O tidak otomatis patient/theme, Pel tidak otomatis content/identity, K tidak otomatis location/time, dan A tidak otomatis agent. Contoh pasif dan eksistensial dipakai untuk menguji pemisahan fungsi dan peran.
- Ada beberapa pilihan taksonomi yang masih memerlukan persetujuan, terutama pemisahan `theme` dan `patient`, label `existent`, serta label `attribute/identity/result`. Karena itu checkbox 1.2 **tetap kosong** sampai keputusan tersebut disepakati.
- Tidak ada perubahan runtime, kamus 550 lema/12 POS, KB/Retrieval, korpus, atau anotasi gold. Tidak ada test method baru; belum ada klaim skor kualitas.
- CI untuk commit dokumen dan pembaruan antrean/rekap harus diverifikasi sebelum menyatakan pekerjaan dokumentasi ini tervalidasi.


## Antrean kerja v2 — penyelesaian butir 1.2

- Keputusan desain taksonomi peran semantik dan aturan pemetaan fungsi sintaksis difinalisasi pada dokumen `docs/TAKSONOMI_PERAN_SEMANTIK_V2.md` (commit `471f8759cc545ff38c1ab93aaa359d82eeb86dba`). Arahan pengguna untuk melanjutkan setelah draf rekomendasi ditampilkan ditafsirkan sebagai persetujuan atas pilihan yang direkomendasikan; keputusan eksplisit dan batasnya dicatat di dokumen.
- `theme` dan `patient` dipertahankan terpisah; `existent` dipertahankan untuk konstruksi eksistensial; `attribute`, `identity`, dan `result` dipertahankan sebagai relasi predikatif khusus. Status penetapan `assigned`, `undetermined`, dan `ambiguous` disepakati.
- Fungsi sintaksis S/P/O/Pel/K/A tetap terpisah dari peran semantik. Tidak ada pemetaan otomatis dari fungsi sintaksis, POS, atau preposisi tunggal. Penetapan memerlukan bukti sense predikat, konstruksi, frasa, dan konteks yang terverifikasi.
- Butir 1.2 dicentang pada checklist setelah keputusan tertulis. Checkbox kosong pertama berikutnya adalah **1.3 — granularitas sense, identitas lema, ambiguitas, status verifikasi, dan sumber gloss untuk data semantik leksikal**.
- **Perubahan runtime/kamus:** tidak ada. **Test method baru:** 0. **Skor kualitas semantik:** tidak dihitung. Pekerjaan ini adalah keputusan desain dokumentasi; validasi CI dokumentasi/regresi dicatat setelah workflow commit terkait selesai.

**Verifikasi CI butir 1.2:** commit rekap `01659e6401b6329503439f2e5e78ca3153e71c41` diuji pada workflow [46633287779](https://github.com/bronagerona/NLP-Chat/actions/runs/46633287779) — `completed / success`. Workflow validasi leksikon dan unit test berhasil; tidak ada test method baru pada pekerjaan desain ini.


## Antrean kerja v2 — penyelesaian butir 1.3

- Kebijakan identitas lema, granularitas sense, ambiguitas, gloss, hierarki sumber, dan status verifikasi ditetapkan dalam `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md` (commit `0cab20439fe4acf42a9b9f165d1196d2c50513e1`).
- Lema/POS tetap merujuk persis ke `data/kamus.json`; lexeme dan sense memiliki ID stabil; satu lema boleh memiliki beberapa sense; homonim dapat dipisahkan bila ada bukti. Perbedaan sense didasarkan pada makna stabil yang relevan bagi interpretasi, bukan variasi konteks semata.
- Gloss ditulis sebagai parafrasa editorial proyek. KBBI Daring resmi ditetapkan sebagai rujukan leksikografis utama, sedangkan Koin/korpus terkurasi menjadi bukti pemakaian; sumber dan tanggal/identitas bukti wajib dapat ditelusuri. Hanya status `verified` boleh digunakan runtime.
- Butir 1.3 dicentang setelah kebijakan tertulis. Checkbox kosong pertama berikutnya adalah **1.4 — putuskan field final frame v2, struktur klausa/relasi, polaritas, modalitas, aspek/waktu, kuantifikasi, rujukan, dan status unknown/parsial/ambigu**.
- **Perubahan runtime/kamus/data sense:** tidak ada. **Test method baru:** 0. **Skor kualitas:** tidak dihitung. Ini pekerjaan desain dokumentasi; validasi CI dicatat setelah workflow terkait selesai.


## Antrean kerja v2 — penyelesaian butir 1.4

- Kontrak frame semantik v2 ditetapkan dalam `docs/KEPUTUSAN_KONTRAK_FRAME_V2.md` (commit `8b7d83c788465c93bf62cc26efcf64c5a6316a53`).
- Struktur memisahkan top-level utterance, daftar klausa, predikat, argumen, adjunct, fitur, relasi klausa terarah, unknown token, uncertainty, dan provenance. Fungsi sintaksis, peran semantik, serta rujukan wacana adalah sumbu independen.
- Polaritas, operator/cakupan negasi, modalitas, aspek, waktu, kuantifikasi, sense, referensi, parse status, dan semantic status memiliki representasi terpisah. Null, daftar kosong, unknown, undetermined, ambiguous, partial, dan unavailable tidak disamakan.
- Butir 1.4 dicentang setelah kontrak tertulis. Checkbox kosong pertama berikutnya adalah **1.5 — putuskan strategi kompatibilitas dan migrasi frame v1 ke v2**.
- **Perubahan runtime/kamus/data sense:** tidak ada. **Test method baru:** 0. **Skor kualitas:** tidak dihitung. Keputusan desain tidak mengklaim bahwa Parser/Interpreter saat ini sudah menghasilkan schema v2.

**Verifikasi CI butir 1.4:** commit checklist/rekap `be6fe49e0e375ec87e98e8280e4557bf7d0154a1` diuji pada workflow [46633570951](https://github.com/bronagerona/NLP-Chat/actions/runs/46633570951) — `completed / success`. Validasi leksikon dan seluruh unit test workflow lulus; tidak ada test method baru pada pekerjaan desain ini.

**Verifikasi CI butir 1.3:** commit kebijakan `0cab20439fe4acf42a9b9f165d1196d2c50513e1` diuji pada workflow [46633449598](https://github.com/bronagerona/NLP-Chat/actions/runs/46633449598), dan commit checklist/rekap `4c2eae3841bba9e626ebfaed9a3fffa292dfa82d` pada [46633481767](https://github.com/bronagerona/NLP-Chat/actions/runs/46633481767) — keduanya `completed / success`. Validasi leksikon dan unit test lulus; tidak ada test method baru.

## Keputusan kompatibilitas dan migrasi frame v1→v2 — butir 1.5

Keputusan desain dicatat di [STRATEGI_MIGRASI_FRAME_V1_V2.md](STRATEGI_MIGRASI_FRAME_V1_V2.md), commit 7b71ee09baee5110bcf7d39e71221988787242d5.

- Kontrak v1 dibekukan sebagai kontrak legacy; frame v2 menggunakan schema_version: 2.
- Migrasi dilakukan bertahap melalui adapter eksplisit v1→v2 yang konservatif, loss-aware, dan tidak memutasi input.
- Konsumen yang wajib dijaga: Dialog Manager, Response Generator, Chatbot/pipeline, serta fixture dan tes yang bergantung pada bentuk v1.
- Informasi yang tidak dapat dipulihkan dari v1 (misalnya fungsi sintaksis asal, peran semantik yang tervalidasi, sense, atau cakupan negasi) tetap unknown/belum ditentukan; tidak boleh ditebak.
- Konversi v2→v1 yang lossy tidak dipaksakan. Konsumen lama dipertahankan pada jalur v1 sampai dimigrasikan satu per satu.
- Urutan migrasi, cakupan regresi, dan rollback ditetapkan. Dukungan v1 baru boleh dihapus setelah audit menunjukkan tidak ada konsumen tersisa dan CI/regresi lulus.
- **Cakupan pekerjaan:** dokumentasi keputusan saja. Tidak ada perubahan runtime, kamus, data semantik, atau tes kode. Karena itu tidak ada hasil tes kode baru yang diklaim; GitHub Actions tetap dijalankan sebagai pemeriksaan repository setelah commit dokumentasi.
- Butir checklist 1.5 ditandai selesai. Butir kosong berikutnya adalah 1.6; tidak dikerjakan dalam perubahan ini.


## Finalisasi spesifikasi frame dan data semantik leksikal — butir 1.6

- Spesifikasi normatif dibuat di [SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md](SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md), commit a59f1309e5a55a9c7afb03379911982d6cd56e30.
- Keputusan 1.1–1.5 disatukan: kontrak frame v2, tanggung jawab Parser/Semantic Interpreter/Dialog Manager/Response Generator, taksonomi peran, kebijakan sense, status unknown/parsial/ambigu, serta strategi migrasi v1→v2.
- Skema data semantik leksikal ditetapkan terpisah dari kamus dan KB, dengan identitas lexeme/sense stabil, bukti, sumber, gloss editorial, status verifikasi, dan aturan bahwa hanya sense verified dapat digunakan runtime.
- Ditambahkan contoh positif (eksistensial), kontrol negatif (S/O bukan peran otomatis), ambigu (multi-sense), serta parsial/unknown berdasarkan contoh Parser aktual. Batas dan non-goals yang belum diputuskan dicatat.
- Draf lama `RANCANGAN_FRAME_SEMANTIK_V2.md` ditandai sebagai arsip; spesifikasi normatif menjadi acuan implementasi.
- **Perubahan runtime/kamus/data sense/KB/test kode:** tidak ada. **Test method baru:** 0. **Skor kualitas:** tidak dihitung. Ini pengesahan spesifikasi desain saja; frame v2 belum aktif di runtime.
- Checklist 1.6 dicentang. Checkbox kosong pertama berikutnya adalah **2.1 — tinjau ulang enam record anotasi gold draf memakai kontrak semantik yang telah disepakati**. Tidak ada pekerjaan 2.1 yang dilakukan pada perubahan ini.
- Verifikasi GitHub Actions dicatat setelah workflow commit dokumentasi selesai.



## Antrean kerja v2 — penyelesaian butir 2.1: tinjauan enam anotasi gold

- Keenam record `gold_001`–`gold_006` ditinjau ulang terhadap `docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md`.
- `tests/data/anotasi_gold_v2.json` kini memuat `target_frame_v2` untuk target anotasi normatif, `parser_observation` untuk bukti Parser v1, dan `context_target_v2` terpisah dari payload frame.
- Fungsi sintaksis Parser v1 dipertahankan terpisah dari semantic role. Semua sense dan semantic role yang belum memiliki bukti verified tetap `undetermined`; tidak ada role yang ditetapkan hanya dari S/O/P.
- gold_003 mencatat bahwa unsur P Parser v1 berpermukaan `tidak minum`, sementara target analisis memisahkan lemma `minum` dan operator negasi `tidak`. Ini tidak mengklaim Parser v1 sudah memisahkan negasi.
- gold_004 tetap `parse_status: partial`, `semantic_status: unavailable`, tanpa klausa, dengan `mayur` sebagai unknown.
- gold_005 menargetkan resolusi tunggal ke `Anak` bila riwayat diputar melalui DM; gold_006 mempertahankan ambiguitas linguistik antara `Anak` dan `ibu`. DM v1 saat ini diperkirakan meninggalkan kasus kedua unresolved karena tidak menyimpan kandidat jamak setelah giliran S-O. Kedua kasus konteks belum dievaluasi lewat replay end-to-end.
- Field `expected` lama dipertahankan sebagai proyeksi anotasi pra-kontrak untuk kompatibilitas; target normatif adalah `target_frame_v2`. Dataset berstatus `ditinjau_2_1_belum_gold_final`, bukan gold final.
- Tes integritas anotasi bertambah 2 metode pada `tests/test_gold_annotations.py`; jumlah total menjadi **335 test methods pada 20 file test**.
- CI awal sempat gagal pada run [46641569843](https://github.com/bronagerona/NLP-Chat/actions/runs/46641569843), [46641576621](https://github.com/bronagerona/NLP-Chat/actions/runs/46641576621), dan [46641582778](https://github.com/bronagerona/NLP-Chat/actions/runs/46641582778), karena assertion tes masih mengharapkan status draf lama setelah status dataset diperbarui. Assertion diperbaiki; run [46641659224](https://github.com/bronagerona/NLP-Chat/actions/runs/46641659224) lulus. Setelah payload frame dan anotasi konteks dipisahkan, verifikasi akhir [46641824894](https://github.com/bronagerona/NLP-Chat/actions/runs/46641824894) **completed/success**: validasi leksikon lulus dan **335 tes lulus, 0 gagal**.
- **Tidak ada perubahan** pada runtime `src/`, kamus `data/kamus.json` (tetap 550 lema/12 POS), data semantik leksikal runtime, Knowledge Base/Retrieval, atau korpus percakapan sumber.
- **Tidak ada skor kualitas/akurasi** yang dihitung. Tes hanya memeriksa integritas anotasi, struktur target dasar, serta konsistensi Parser yang sudah tersedia; bukan akurasi sense, semantic role, resolusi konteks end-to-end, atau kesetiaan respons.
- Butir 2.1 dicentang setelah tinjauan dan CI akhir lulus. Checkbox kosong pertama berikutnya adalah **2.2 — perluas subset gold secara terkurasi dari korpus percakapan**. Belum ada pekerjaan 2.2 yang dimulai.


## Pembaruan rekap terkini — setelah penyelesaian butir 2.1

**Snapshot per 2026-12-01**

| Item | Status terkini |
|---|---|
| Test method | **335** |
| File test | **20** |
| Eksekusi CI kode terbaru | **335** |
| Lulus / gagal / skip | **335 / 0 / 0** |
| Workflow kode | [46641824894](https://github.com/bronagerona/NLP-Chat/actions/runs/46641824894) — completed/success |
| Workflow dokumentasi checklist + rekap | [46642002978](https://github.com/bronagerona/NLP-Chat/actions/runs/46642002978) — completed/success |
| Kamus | 550 lema / 12 POS; tidak berubah |
| Dataset gold | 6 record ditinjau; status tetap draf, belum gold final |
| Runtime / data sense / KB | Tidak berubah |
| Skor kualitas semantik/konteks/respons | Belum dihitung |

Perubahan dari snapshot sebelumnya (333 metode) adalah **dua tes integritas tambahan** untuk memeriksa struktur dasar `target_frame_v2`, status Parser, serta pemisahan unknown, negasi, dan status rujukan. Tidak ada perubahan implementasi runtime. Hasil ini tidak boleh ditafsirkan sebagai akurasi semantik atau keberhasilan resolusi konteks.

Antrean checklist: **2.1 selesai; 2.2 adalah checkbox kosong pertama dan belum dimulai.**


## Penyelesaian butir 2.2 — perluasan subset gold multi-giliran

**Tanggal:** 2026-12-01  
**Dataset:** `tests/data/anotasi_gold_v2.json`  
**Tinjauan:** `docs/TINJAUAN_ANOTASI_GOLD_V2.md`

- Dataset diperluas dari 6 menjadi **22 record**, satu untuk setiap giliran pada **9 sesi/22 giliran** di `tests/data/percakapan_bebas.json`.
- Keenam record awal diselaraskan dengan session ID, turn ID, dan riwayat yang benar. Enam belas record tambahan dipilih untuk melengkapi variasi skenario dan konteks multi-giliran.
- Cakupan meliputi pernyataan, negasi, hubungan pertentangan antarklausa, permintaan, pertanyaan objek dan alasan, tanggapan singkat, unknown/parsial, rujukan tunggal, rantai pronomina, rujukan ambigu, pesan perantara yang memutus rujukan, dan perubahan topik.
- Korpus tidak memiliki contoh koreksi eksplisit. Hal ini dicatat sebagai gap; tidak dibuat contoh yang diklaim berasal dari korpus.
- Respons hanya dianotasi sebagai kriteria kesetiaan makna dan batas informasi, bukan teks jawaban baku. Tidak ada jawaban template yang dimasukkan.
- Target frame v2, konteks, dan pengamatan Parser dipisahkan. Semua sense dan peran semantik yang belum didukung bukti tetap `undetermined`.
- Enam record dari 2.1 mempertahankan verifikasi Parser v1 yang sudah ada. Untuk 16 record tambahan, hanya label status dari korpus yang dicatat; fungsi/pola Parser dibiarkan null dan ditandai belum diverifikasi. Tidak ada klaim bahwa struktur Parser rinci telah diuji pada semua record.
- Tes integritas diperluas untuk memeriksa cakupan 22 giliran, ID unik, kecocokan teks/riwayat, urutan sesi, struktur dasar frame, relasi klausa, serta keterbatasan bukti Parser.
- CI kode: commit `2695eca4aafa3bd7702d30f05ae670d8ecabc73e`, workflow [46644439444](https://github.com/bronagerona/NLP-Chat/actions/runs/46644439444) — **338 tes lulus, 0 gagal, 0 skip**; validasi leksikon lulus.
- CI tinjauan dokumentasi: workflow [46644610717](https://github.com/bronagerona/NLP-Chat/actions/runs/46644610717) — completed/success.
- Checklist 2.2.1–2.2.4 dan induk 2.2 ditandai selesai setelah verifikasi. Butir kosong berikutnya adalah **2.3 — pedoman anotasi dan pemeriksaan konsistensi antar-record**.

**Batas dan dampak:** dataset tetap draf, belum gold final. Tidak ada skor akurasi Parser, frame semantik, konteks, atau respons. Tidak ada perubahan pada runtime `src/`, kamus (tetap 550 lema/12 POS), data sense runtime, Knowledge Base/Retrieval, atau korpus sumber. Tidak ada rilis/tag.


### Riwayat kegagalan CI selama perluasan 2.2

Kegagalan antara dicatat dan diperbaiki sebelum penutupan butir:

- [46644086378](https://github.com/bronagerona/NLP-Chat/actions/runs/46644086378) gagal karena tes Parser masih membandingkan fungsi sintaksis record perluasan yang memang belum diverifikasi. Perbaikan: tambahkan penanda `verified_by_parser_test`; hanya enam record 2.1 yang mempertahankan assertion struktur Parser, sedangkan 16 record tambahan menandai fungsi/pola sebagai null.
- [46644374786](https://github.com/bronagerona/NLP-Chat/actions/runs/46644374786) gagal karena tes masih mengakses field `expected` pada record baru setelah proyeksi pra-kontrak sengaja tidak lagi disalin ke record tersebut. Perbaikan: target frame/konteks/kriteria respons disimpan terpisah; `expected` hanya dipertahankan pada enam record historis 2.1.
- Perbaikan akhir diverifikasi pada [46644439444](https://github.com/bronagerona/NLP-Chat/actions/runs/46644439444): 338 tes lulus, 0 gagal, 0 skip.
- Pembaruan checklist dan rekap diverifikasi ulang pada [46644796476](https://github.com/bronagerona/NLP-Chat/actions/runs/46644796476): validasi leksikon dan 338 tes lulus.

Kegagalan tersebut tidak mengubah runtime atau korpus sumber dan tidak disamarkan sebagai keberhasilan.


## Penyelesaian butir 2.3 — pedoman anotasi dan konsistensi antar-record

**Tanggal:** 2026-12-01  
**Dataset:** `tests/data/anotasi_gold_v2.json`  
**Pedoman:** `docs/PEDOMAN_ANOTASI_GOLD_V2.md`  
**Audit:** `docs/AUDIT_KONSISTENSI_ANOTASI_GOLD_V2.md`

- Dibuat pedoman operasional versi 2.3 yang menetapkan aturan sumber/session/turn/history, pemisahan bukti Parser dari target frame, fungsi sintaksis vs semantic role, sense, reference, unknown/null/empty, parse partial/unavailable, dan kriteria respons tanpa template.
- Audit lintas 22 record menemukan tiga inkonsistensi: `gold_019`, `gold_020`, dan `gold_022` memakai `reference_expectation=explicit` untuk mention eksplisit yang tidak memerlukan resolusi anafora pada giliran saat ini.
- Ketiganya dinormalisasi menjadi `not_required`. Entitas eksplisit tetap dicatat untuk konteks giliran berikutnya; reference pada mention tetap `explicit` dengan `entity_id=null`.
- Kebijakan referensi dikunci: `explicit` adalah status mention, sedangkan `reference_expectation` tingkat giliran bernilai `not_required/resolved/ambiguous/unresolved`. Reference `resolved` wajib menunjuk entity ID yang tersedia; `ambiguous` mempertahankan kandidat tanpa memilih; `unresolved` tidak memiliki entity ID.
- Tes integritas ditambah untuk memeriksa konsistensi ekspektasi resolusi, status anafora, entity ID, kandidat ambigu, sense/role undetermined, dan versi kebijakan anotasi.
- CI kode akhir: commit `2e94c2664bc2e2856f18bae055b7fbeef23a9c5f`, workflow [46649087994](https://github.com/bronagerona/NLP-Chat/actions/runs/46649087994) — **340 tes lulus, 0 gagal, 0 skip**; validasi leksikon lulus.
- Ada kegagalan CI antara pada commit sebelum tes status dataset diselaraskan: [46648841972](https://github.com/bronagerona/NLP-Chat/actions/runs/46648841972), [46649006795](https://github.com/bronagerona/NLP-Chat/actions/runs/46649006795), dan [46649056788](https://github.com/bronagerona/NLP-Chat/actions/runs/46649056788). Penyebabnya assertion tes masih mengharapkan status 2.2 setelah dataset dinaikkan ke status tinjauan 2.3. Assertion diperbarui; verifikasi akhir pada 46649087994 lulus.
- Checklist 2.3.1–2.3.3 dan induk 2.3 ditandai selesai setelah CI akhir berhasil.

**Batas dan dampak:** dataset tetap draf, belum gold final. Belum ada anotasi independen dua anotator atau skor inter-annotator agreement. Enam belas record perluasan belum diverifikasi struktur Parser secara rinci. Tidak ada skor akurasi Parser, frame semantik, konteks, atau respons. Tidak ada perubahan runtime, kamus 550 lema/12 POS, data sense runtime, Knowledge Base/Retrieval, atau korpus sumber. Tidak ada rilis/tag.


## Baseline evaluasi empat dimensi — butir 2.4

**Tanggal:** 2026-12-01  
**Laporan:** [docs/BASELINE_EVALUASI_V2.md](BASELINE_EVALUASI_V2.md)  
**Snapshot dataset:** schema 2, status `ditinjau_2_3_belum_gold_final`, 22 record dari 9 sesi/22 giliran.

Baseline dipisahkan menjadi empat dimensi; tidak dibuat skor gabungan.

| Dimensi | Hasil baseline yang dapat dipertanggungjawabkan | Batas |
|---|---|---|
| Parser | 6/6 record terverifikasi cocok pada status dan himpunan fungsi sintaksis melalui assertion `tests/test_gold_annotations.py` | Hanya gold_001–gold_006. Enam belas record perluasan dikecualikan dari penilaian struktur. Batas frasa, lemma/surface rinci, dan span belum dinilai. |
| Frame semantik | Tidak dapat dihitung sebagai exact-match: 0 kasus yang kontraknya sebanding | Gold memakai target frame v2; runtime Semantic Interpreter masih v1. Distribusi target 20 partial/2 unavailable bukan skor runtime. Sense dan role masih undetermined. |
| Konteks/rujukan | Target gold: 16 not_required, 3 resolved, 1 ambiguous, 2 unresolved | Belum ada replay-versus-gold untuk seluruh 22 record; beberapa skenario terpilih sudah diuji sebagai regresi, tetapi tidak membentuk skor per-record. |
| Kesetiaan respons | Dataset memuat 68 kriteria; 0/68 telah dinilai dengan protokol gold terhadap respons aktual | Tes non-empty dan assertion terpilih bukan skor kesetiaan; skor belum tersedia. |

### Aturan dan batas pengukuran

- Unit, penyebut, perlakuan unknown/partial/unavailable/ambiguous, dan aturan kecocokan per dimensi ditetapkan dalam laporan baseline.
- Tes integritas dataset, regresi komponen, dan skor kualitas gold dipisahkan.
- Dataset masih draf dan belum memiliki adjudikasi independen dua anotator. Korpus 9 sesi/22 giliran bukan sampel representatif seluruh Bahasa Indonesia.
- Tidak ada skor tunggal “akurasi chatbot”. Frame v2 belum menjadi keluaran runtime; konteks belum dinilai pada seluruh gold; respons belum dinilai per 68 kriteria.
- Tidak ada perubahan runtime, kamus (tetap 550 lema/12 POS), data sense, KB/Retrieval, atau korpus sumber.

### Pengujian dan CI

- **Tes lokal pada lingkungan kerja ini:** tidak dijalankan. Checkout repository tidak tersedia di container; upaya clone lokal gagal karena resolusi jaringan GitHub tidak tersedia. Hasil lokal tidak diklaim.
- **GitHub Actions:** commit laporan `965f330667a8536edc9f9413e1c0c2cc4f308027`, workflow [46651769955](https://github.com/bronagerona/NLP-Chat/actions/runs/46651769955) — completed/success.
- Log CI: validasi leksikon sukses; `Ran 340 tests`, `OK`; 0 gagal, 0 skip. Tidak ada test method baru; CI menjalankan suite regresi yang sudah ada.
- CI ini memvalidasi repository dan regresi yang ada, bukan mengubah status “belum terukur” menjadi skor kualitas.

**Penutupan butir 2.4:** seluruh subbutir 2.4.1–2.4.6 dan induk 2.4 dicentang setelah laporan baseline tersedia, rekap diperbarui, serta CI laporan dan CI checklist berhasil. Verifikasi checklist pada commit `c90d27dbdfbfc0f14157101a0e59e868b3a2b086`: workflow [46651975160](https://github.com/bronagerona/NLP-Chat/actions/runs/46651975160) — completed/success; validasi leksikon dan 340 tes lulus, 0 gagal, 0 skip. Checkbox kosong pertama berikutnya adalah **2.5**. Bug morfologi `memakan → akan` tercatat terpisah sebagai 6.2.1 di bawah 6.2; belum dikerjakan dan tidak boleh mendahului butir 2.5.


## Integrasi dataset gold ke evaluasi awal — butir 2.5

**Artefak:** `tests/test_gold_evaluation.py` dan [docs/HASIL_AWAL_EVALUASI_GOLD_V2.md](HASIL_AWAL_EVALUASI_GOLD_V2.md).  
**Commit kode:** `aef89a56f959cd9d8eb2228abb512c2b387b6b12`.  
**Workflow kode:** [46656103307](https://github.com/bronagerona/NLP-Chat/actions/runs/46656103307) — completed/success; validasi leksikon lulus; `Ran 343 tests`, `OK`; 343 lulus, 0 gagal, 0 skip. Test method bertambah dari 340 menjadi 343.

### Evaluasi yang terhubung

- Parser: enam record `verified_by_parser_test=true` dibandingkan langsung dengan `parser_observation` dan provenance target frame; status, pola, dan urutan fungsi cocok **6/6**. Enam belas record lain dikecualikan dari skor Parser.
- Replay pipeline: seluruh 22 record diputar ulang sesuai urutan dan konteks masing-masing dari sembilan sesi Chatbot terpisah. Status Parser dan Semantic Interpreter cocok dengan label korpus sumber **22/22**. Ini adalah regresi status pipeline, bukan skor akurasi semantik/frame.
- Inventaris: 22 record, target rujukan 16 `not_required`, 3 `resolved`, 1 `ambiguous`, 2 `unresolved`; tersedia 68 kriteria respons.
- Respons aktual 22/22 tidak kosong hanya sebagai smoke check. **0/68 kriteria** dinilai pass/fail; skor kesetiaan respons belum tersedia.
- Frame v2 exact-match belum dapat dinilai karena runtime masih memakai frame v1. Skor kualitas resolusi konteks penuh juga belum tersedia karena belum ada prediksi-versus-target per record.

### Batas dan perubahan

Dataset tetap draf, belum ada adjudikasi dua anotator. Tes lokal tidak dijalankan; tidak ada klaim hasil lokal. Tidak ada perubahan runtime, kamus (tetap 550 lema/12 POS), data gold, korpus sumber, atau KB/Retrieval. Tidak ada skor gabungan.

### File dan bukti

- Baru: `tests/test_gold_evaluation.py` — tiga tes untuk subset Parser terverifikasi, replay 22 record, dan inventaris cakupan.
- Baru: `docs/HASIL_AWAL_EVALUASI_GOLD_V2.md` — hasil per dimensi dan batas evaluasi.
- Checklist 2.5 dipecah menjadi subbutir 2.5.1–2.5.5; seluruh subbutir dan induk telah dicentang setelah bukti tes dan CI berhasil diverifikasi.


**Penutupan butir 2.5:** seluruh subbutir 2.5.1–2.5.5 dan induk 2.5 dicentang setelah tes kode, laporan hasil awal, rekap, dan CI dokumentasi berhasil diverifikasi. Checklist commit `aaf36db4e8ecfb6bbea3f09ad646202c7724b492`; workflow [46656372303](https://github.com/bronagerona/NLP-Chat/actions/runs/46656372303) completed/success. Pembaruan rekap final commit `3d264ef7fd3620c323f2692b060b44476cbd6f41`; workflow [46656395799](https://github.com/bronagerona/NLP-Chat/actions/runs/46656395799) completed/success. Kedua workflow menjalankan validasi leksikon dan 343 tes, 0 gagal, 0 skip. Checkbox kosong pertama setelah 2.5 adalah **3.1 — Audit dan dokumentasikan pemetaan Parser ke frame untuk pola yang telah didukung**.


**CI rekap paling akhir:** commit `d0fe819cdf516a53a3e328f5d1de17c810af9bc3`, workflow [46656467186](https://github.com/bronagerona/NLP-Chat/actions/runs/46656467186) — completed/success; validasi leksikon dan 343 tes lulus, 0 gagal, 0 skip. Posisi antrean aktif diverifikasi ulang dari `docs/CHECKLIST_V2.md`: checkbox kosong pertama adalah **3.1**.


## Audit pemetaan Parser ke Semantic Interpreter — butir 3.1

**Tanggal:** 2026-12-01  
**Laporan:** [docs/AUDIT_PEMETAAN_PARSER_KE_FRAME_V2.md](AUDIT_PEMETAAN_PARSER_KE_FRAME_V2.md)  
**Cakupan:** audit baca-saja `src/parser.py` → `src/semantic_interpreter.py`, diverifikasi terhadap `tests/test_parser.py` dan `tests/test_semantic_interpreter.py`.

### Hasil audit

- Pemetaan yang didokumentasikan meliputi pola deklaratif S-P, S-P-O, S-P-K, S-P-O-K, K-S-P, P-S/P-S-K eksistensial, S-P-A pasif, S-P-Pel modal/nominal, pertanyaan subjek/objek/jumlah/waktu/alasan/cara/lokasi/tujuan/asal/ya-tidak, perintah/larangan/permintaan/permohonan/ajakan, negasi, serta dua klausa majemuk.
- Interpreter legacy v1 memakai S sebagai `pelaku`, O sebagai `objek`, Pel sebagai `pelengkap`, dan K sebagai `keterangan`. Ini adalah transformasi slot legacy, bukan penetapan semantic role v2.
- Temuan kritis: fungsi sintaksis asal tidak dipertahankan pada frame; konstruksi eksistensial salah dibaca sebagai pelaku; pasif menukar S/A dan kehilangan provenance fungsi; modalitas/scope negasi/aspek-waktu/sense tidak terstruktur; kuantitas berpotensi diduplikasi; majemuk belum punya ID klausa/edge dan subtype klausa anak dipaksa deklaratif.
- Status Parser `cocok` langsung menjadi status semantik `lengkap`, meski sense, semantic role, dan reference belum dianalisis. Karena itu “lengkap” tidak boleh disebut akurasi/kelengkapan semantik normatif.
- Parser parsial/unknown mempertahankan status dan alasan global, tetapi unknown token serta komponen yang hilang tidak ditautkan secara terstruktur pada frame. Parser `tidak_cocok` menghasilkan `makna=null`.
- Audit tidak mengubah runtime, tes kode, kamus (tetap 550 lema/12 POS), data sense, KB/Retrieval, atau korpus. Tidak ada skor kualitas/akurasi yang dihitung.

### Bukti CI

- Checklist subbutir 3.1.1–3.1.4 ditambahkan sebelum audit, dengan kriteria penerimaan eksplisit.
- CI audit laporan: commit `40924d1f8153b3a31cb7ae73573b1724ef71465e`, workflow [46658953677](https://github.com/bronagerona/NLP-Chat/actions/runs/46658953677) — completed/success.
- Validasi leksikon: sukses, 550 lema / 12 kategori POS.
- Suite kode existing: **343 tes lulus, 0 gagal, 0 skip**. Tidak ada test method baru; ini verifikasi regresi repository, bukan pengujian kualitas semantic role/sense/reference.
- Tes lokal pada lingkungan kerja ini tidak dijalankan; hasil lokal tidak diklaim.

**Penutupan 3.1:** subbutir 3.1.1–3.1.4 dan induk 3.1 dicentang setelah laporan audit tersedia dan CI berhasil. Runtime dan kamus tidak berubah. Checkbox kosong pertama berikutnya tetap harus diverifikasi dari checklist GitHub sebelum pekerjaan selanjutnya.


## Implementasi pemisahan fungsi sintaksis, peran semantik, dan rujukan — butir 3.2

**Tanggal:** 2026-12-01  
**Status:** adapter frame v2 aditif tersedia; kontrak Semantic Interpreter v1 tetap dipertahankan.

### Implementasi

- Modul baru `src/semantic_frame_v2.py` menyediakan `interpretasi_frame_v2(hasil_parser)`; fungsi legacy `interpretasi_semantik()` tidak diubah dan tidak diganti.
- Setiap mention argumen/adjunct menyimpan `syntax_function` asal Parser secara eksplisit dan terpisah dari `semantic_role`, `semantic_role_status`, serta `semantic_role_candidates`.
- S dan O tidak otomatis diberi agent/theme/patient. Tanpa sense verified dan bukti konstruksi memadai, role tetap null dengan status `undetermined`.
- S pada konstruksi eksistensial hanya diberi `existent` karena Parser secara eksplisit menandai `jenis_kalimat=eksistensial`.
- Rujukan dipisahkan: mention non-pronominal yang tampak eksplisit mendapat status `explicit`; pronomina tetap `unresolved`; `entity_id` selalu null karena adapter tidak menjalankan resolusi lintas giliran.
- Pasif mempertahankan fungsi S dan A serta fitur voice pasif; tidak menormalisasi S/A menjadi slot pelaku/objek.
- Parse status dan semantic status independen. Parse dapat `complete` sementara semantic status `partial` karena sense/role belum terbukti.
- Keluaran Parser v1 belum menyediakan unknown token terstruktur atau span/token index. Adapter tidak mengarangnya: `unknown_tokens=[]`, span/index null, dan alasan parsial dicatat sebagai uncertainty.
- Keluaran dua klausa dipertahankan dengan ID lokal dan relasi terarah yang ditautkan ke konjungsi/hubungan Parser.
- Tidak ada perubahan kamus (550 lema/12 POS), data sense, KB/Retrieval, Parser, Dialog Manager, Response Generator, atau runtime chatbot utama. Adapter belum dipasang sebagai pengganti output pipeline; migrasi konsumen berada pada butir berikutnya.

### Tes dan CI

- File tes baru: `tests/test_semantic_frame_v2.py` (9 tes).
- Cakupan: pemisahan syntax/role, rujukan eksplisit vs pronominal, konstruksi eksistensial, pasif, parse partial dengan/tanpa struktur, unknown yang tidak dapat dipulihkan dari alasan teks, relasi klausa majemuk, unavailable, dan kompatibilitas API legacy.
- Percobaan CI pertama [46663669374](https://github.com/bronagerona/NLP-Chat/actions/runs/46663669374) gagal pada tiga asumsi tes yang tidak sesuai cakupan Parser (nama diri belum didukung dan unknown pada contoh korpus tidak menyisakan struktur). Kasus tes dikoreksi agar memakai konstruksi yang didukung dan fixture parsial eksplisit; kegagalan awal tidak disembunyikan.
- CI final [46663800442](https://github.com/bronagerona/NLP-Chat/actions/runs/46663800442) completed/success: **352 tes lulus, 0 gagal, 0 skip**; validasi leksikon sukses.
- Tes lokal tidak dijalankan pada lingkungan kerja ini.

**Penutupan 3.2:** subbutir 3.2.1–3.2.3 dan induk 3.2 dicentang setelah adapter, tes, dan CI final tersedia. Ini implementasi adapter konservatif, bukan klaim bahwa sense atau rujukan lintas giliran telah diselesaikan.


### Verifikasi akhir setelah penajaman status sense

- Pemeriksaan akhir menegaskan bahwa predikat tanpa sense leksikal berstatus verified selalu menambahkan uncertainty pada tingkat predikat. Karena itu frame tidak boleh berstatus semantic `complete` hanya karena semua mention (misalnya existent pada pola eksistensial) telah memiliki role.
- Tes eksistensial kini secara eksplisit memastikan `parse_status=complete` tetapi `semantic_status=partial` ketika sense predikat belum tersedia.
- CI final setelah perubahan tersebut: [46664072686](https://github.com/bronagerona/NLP-Chat/actions/runs/46664072686) completed/success — 352 tes lulus, 0 gagal, 0 skip; validasi leksikon sukses.


## Representasi fitur negasi, modalitas, aspek/waktu, dan kuantifikasi — butir 3.3

**Implementasi:** `src/semantic_frame_v2.py`  
**Tes:** `tests/test_semantic_frame_v2.py`

### Hasil implementasi

- Negasi menyimpan operator yang benar-benar muncul pada unsur P (`tidak`, `tak`, `belum`, `bukan`, `jangan`) dan ringkasan polaritas. `jangan` tetap dibedakan sebagai `prohibitive`; operator lain ditandai `negative`.
- Scope negasi tetap `null` dengan `scope_status=unknown`; ketidakpastian eksplisit ditambahkan. Adapter tidak menganggap setiap negator pasti mencakup seluruh klausa.
- Modalitas dicatat hanya untuk operator yang memang muncul pada P dan termasuk verba modal yang dikenali Parser: `ingin/mau/hendak` (volitional), `bisa` (ability), `harus/perlu` (necessity), dan `boleh` (permission). Scope modal tetap unknown dan sumber dicatat sebagai unsur P Parser.
- Modalitas tersedia pada predikat dan fitur klausa. Ini salinan fitur teramati untuk akses tingkat klausa, bukan analisis scope baru.
- Penanda pertanyaan waktu tetap dicatat pada `utterance.question_target=time`; tidak disalahartikan sebagai tense atau ekspresi waktu aktual.
- Penanda `berapa` pada mention objek pertanyaan jumlah menghasilkan `quantification` bertipe `interrogative_quantity`, nilai jawaban tetap null, dan scope terbatas pada mention yang memuat frasa tersebut. Target pertanyaan tetap `quantity`.
- Parser belum menyediakan penanda aspek atau tense deklaratif yang dapat dipastikan. Karena itu `aspect` dan `temporal` tetap daftar kosong; adapter tidak menyimpulkan lampau/kini/akan datang atau aspek dari intuisi.
- Kontrak Parser v1, kamus (550 lema/12 POS), runtime utama, KB/Retrieval, Dialog Manager, dan Response Generator tidak diubah.

### Pengujian

Tujuh tes baru meliputi:
1. negasi dengan scope unknown dan uncertainty;
2. larangan `jangan` berbeda dari negasi biasa;
3. modalitas `bisa` bersama negasi, tanpa scope rekaan;
4. kontrol negatif tanpa operator modal;
5. pertanyaan waktu tidak diperlakukan sebagai tense/aspek;
6. kuantifikasi `berapa` melekat pada mention objek;
7. kontrol negatif objek tanpa penanda kuantifikasi.

GitHub Actions [46665683735](https://github.com/bronagerona/NLP-Chat/actions/runs/46665683735) — **359 tes lulus, 0 gagal, 0 skip**; validasi leksikon sukses. Tes lokal tidak dijalankan pada lingkungan kerja ini.

**Batas:** fitur yang belum disediakan Parser (aspek, tense, ekspresi waktu aktual, scope negasi/modal) belum dapat diputuskan. Pekerjaan ini memperkaya representasi atas bukti yang tersedia, bukan memperluas kemampuan grammar Parser atau menyatakan akurasi semantik penuh.


## Pelestarian struktur klausa dan relasi antarklausa — butir 3.4

**Implementasi:** `src/parser.py`, `src/semantic_frame_v2.py`  
**Tes:** `tests/test_semantic_frame_v2.py`

### Hasil audit dan perubahan

- Parser v1 telah menghasilkan dua klausa sederhana untuk pola majemuk yang didukung (setara: `dan/atau/tetapi`; bertingkat: `karena/jika/kalau`). Setiap entri sudah memuat pola, unsur, konjungsi, dan hubungan pada klausa pertama.
- Audit menemukan metadata jenis kalimat lokal dan suara klausa anak sebelumnya dibuang saat serialisasi hasil majemuk. Adapter juga sebelumnya memaksakan setiap klausa anak menjadi deklaratif-aktif. Ini berisiko menghilangkan informasi, terutama untuk klausa pasif.
- Parser kini menyertakan `jenis_kalimat` dan `suara` pada setiap entri klausa majemuk. Nilai suara aktif/pasif diturunkan dari hasil parse klausa sederhana yang bersangkutan; kontrak hasil Parser top-level tetap kompatibel.
- Adapter membentuk ID lokal berurutan (`c1`, `c2`, ...), mempertahankan pola, unsur/fungsi sintaksis, jenis klausa, suara, dan indeks klausa sumber.
- Relasi disimpan sebagai edge terarah dari klausa ke klausa berikutnya, dengan label hubungan, konjungsi, indeks sumber, status bukti, dan provenance. Label yang tidak tersedia menjadi null/status unknown dan memunculkan uncertainty, bukan ditebak.
- Jenis ujaran frame tingkat atas untuk `majemuk_setara` dan `majemuk_bertingkat` dipetakan sebagai deklaratif; jenis klausa lokal tetap mengikuti metadata masing-masing.
- Parser saat ini hanya mendukung dua klausa per konstruksi majemuk. Adapter tidak mengklaim grammar tiga klausa telah didukung; loop edge menjaga pemetaan berurutan jika struktur Parser kelak diperluas.

### Pengujian

Tiga tes baru memastikan:
1. metadata jenis/suara lokal dipertahankan, termasuk klausa pasif diikuti klausa aktif;
2. relasi syarat bertingkat mempertahankan arah c1→c2, label, konjungsi, dan provenance;
3. relasi/jenis/suara yang tidak disediakan fixture tetap unknown dan tercatat sebagai uncertainty.

GitHub Actions [46666665163](https://github.com/bronagerona/NLP-Chat/actions/runs/46666665163) — **362 tes lulus, 0 gagal, 0 skip**; validasi leksikon sukses (550 lema, 12 kategori POS). Tes lokal tidak dijalankan pada lingkungan kerja ini.

**Batas dan dampak:** perubahan memperkaya metadata majemuk secara aditif; tidak mengubah jumlah lema/POS, data sense, KB/Retrieval, Dialog Manager, Response Generator, atau runtime chatbot utama. Tidak ada klaim bahwa seluruh jenis relasi bahasa Indonesia atau struktur majemuk bertingkat dalam kedalaman arbitrer sudah didukung.

## Implementasi data semantik leksikal dan penanganan multi-sense — butir 3.5

**Tanggal:** 2026-12-01  
**Status:** implementasi dataset, skema, validator, dan operasi keputusan sense konservatif tersedia; belum diintegrasikan ke runtime percakapan.

### Audit dan batas arsitektur (3.5.1)

- Spesifikasi normatif docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md berstatus DISETUJUI untuk implementasi bertahap; kebijakan docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md menetapkan ID stabil, status verifikasi, sumber bukti, dan aturan gloss.
- Audit repository mengonfirmasi data/kamus.json adalah mapping lema → satu POS; scripts/validate_kamus.py menetapkan 12 POS; tes integritas mengunci 550 lema.
- src/semantic_frame_v2.py sebelumnya selalu menghasilkan sense_id=null, sense_status=undetermined; tidak ada dataset sense terpisah.
- Workflow .github/workflows/ci.yml menjalankan validasi kamus dan unittest discovery. Tidak ada modul data sense terpisah, validator sense, atau resolver sense sebelum pekerjaan ini.
- Batas implementasi ditetapkan: dataset terpisah, tidak mengubah kamus/Parser/adapter frame v2/KB, dan belum dipanggil oleh runtime.

### Implementasi dataset dan validator (3.5.2)

- Dataset baru: data/semantik_leksikal_v2.json, schema version 1, saat ini sengaja kosong (lexemes=[] dan sources=[]). Tidak ada gloss atau sense yang dikarang.
- Skema JSON baru: schemas/semantik_leksikal_v2.schema.json; mendefinisikan struktur lexeme, sense, argument frame, role, example, source, dan verification.
- Validator baru: scripts/validate_lexical_semantics.py. Pemeriksaan mencakup versi skema, format/keunikan ID lexeme dan sense, kecocokan lemma/POS dengan kamus, status verifikasi, gloss dan evidence wajib untuk verified, taksonomi role, serta keterlacakan source/example.
- Dataset kosong lolos validasi tanpa menyimpulkan bahwa lema apa pun sudah memiliki sense.
- Validator melaporkan integritas struktur/referensi; ia **tidak** menilai kebenaran gloss, kelayakan pemisahan sense, atau validitas linguistik bukti secara otomatis.
- Workflow CI utama kini menjalankan validator dataset leksikal sebelum unit tests.

### Penanganan multi-sense konservatif (3.5.3)

- Modul baru src/lexical_semantics_v2.py menyediakan pilih_sense(). Modul ini hanya menerima kandidat yang sudah disaring oleh analisis konteks/konstruksi eksternal; ia tidak melakukan pencocokan makna otomatis.
- Hanya sense dengan status verified yang dapat dipilih. Satu kandidat memerlukan bukti terdaftar dan penanda eksplisit bahwa bukti membedakan kandidat; lebih dari satu kandidat verified tetap ambiguous; tidak ada bukti pembeda atau tidak ada kandidat verified menghasilkan undetermined.
- Kandidat dari lexeme lain dan referensi bukti yang tidak terdaftar ditolak. Operasi tidak memutasi dataset.
- Fungsi ini belum dipanggil oleh Semantic Interpreter, pipeline, Dialog Manager, atau Response Generator. Tidak ada perubahan runtime percakapan dan tidak ada fallback Knowledge Base/Retrieval.

### Pengujian dan CI

- Tes baru: tests/test_lexical_semantics_v2.py — 16 test method untuk dataset kosong/valid, lema dan POS tidak cocok, ID duplikat, gloss/evidence verified, taksonomi role, source_ref, pemilihan tunggal, ambiguitas multi-sense, status draft, bukti kosong/tidak terdaftar, kandidat lintas-lexeme, dan non-mutasi.
- Commit kode/CI final: 2e8a477922fb5ad9ff4757d392c8cc074279673e.
- GitHub Actions [46671018422](https://github.com/bronagerona/NLP-Chat/actions/runs/46671018422) — completed/success.
- Log CI: validasi kamus **550 lema / 12 POS** sukses; validasi dataset semantik sukses; Ran 378 tests, OK; **378 lulus, 0 gagal, 0 skip**.
- Tes lokal pada lingkungan kerja ini tidak dijalankan; hasil lokal tidak diklaim.

### Batas dan dampak

- Dataset belum berisi sense aktual. Tidak ada lema yang diklaim memiliki gloss, kelas semantik, kerangka argumen, atau contoh terverifikasi.
- Fixture multi-sense pada unit tests adalah data sintetis khusus pengujian, bukan entri dataset proyek atau klaim makna Bahasa Indonesia.
- Fungsi keputusan sense mengonsumsi kandidat/evidence dari pemanggil; pencocokan kandidat berdasarkan konteks, konstruksi, valensi, dan wacana belum diimplementasikan.
- JSON Schema mendokumentasikan bentuk data; validasi lintas-referensi dilakukan validator Python. Validator belum menjadi penilai linguistik atau mekanisme persetujuan sumber.
- Tidak ada perubahan data/kamus.json (tetap 550 lema/12 POS), Parser, src/semantic_frame_v2.py, runtime chatbot, Knowledge Base/Retrieval, Dialog Manager, Response Generator, atau korpus gold. Tidak ada rilis/tag.

**Penutupan teknis 3.5:** subbutir 3.5.1–3.5.3 memenuhi kriteria implementasi dan regresi pada CI. Status penutupan checklist menunggu CI dokumentasi/rekap dan checklist itu sendiri.


## Koreksi implementasi makna leksikal — satu makna utama per lemma (butir 3.5)

**Tanggal:** 2026-12-01  
**Keputusan:** menggantikan rancangan multi-sense pada implementasi awal 3.5. Satu lemma kanonis memiliki tepat satu POS dan tepat satu makna utama yang paling lazim dalam percakapan. Tidak ada sense kedua, homonim paralel, kandidat sense, atau ambiguitas antar-sense. Gloss disusun sebagai rumusan internal; verifikasi KBBI/korpus tidak diwajibkan.

### Perubahan kebijakan dan kontrak

- `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md` ditulis ulang untuk menetapkan satu lemma → satu POS → satu makna utama.
- `docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md` dan `docs/KEPUTUSAN_KONTRAK_FRAME_V2.md` diberi addendum yang secara eksplisit mengesampingkan aturan multi-sense lama. Ambiguitas semantic role/reference tetap dimungkinkan; ambiguitas antar-sense tidak.
- Data semantik tetap terpisah dari `data/kamus.json` dan tidak menggunakan Knowledge Base/Retrieval.

### Schema dan validator

- Dataset `data/semantik_leksikal_v2.json` kini menggunakan `schema_version: 2` dan record dengan satu objek `sense`, bukan array `senses`.
- Schema `schemas/semantik_leksikal_v2.schema.json` mengunci objek sense tunggal dan tidak mensyaratkan katalog sumber atau status verifikasi.
- `scripts/validate_lexical_semantics.py` menolak array multi-sense, lemma duplikat, lemma yang tidak ada di kamus, POS yang tidak cocok, ID yang tidak konsisten, dan gloss kosong. Mode `--require-complete` akan memeriksa cakupan 550/550 ketika pengisian selesai.
- Batch pertama berisi 30/550 makna utama untuk 30 lemma pertama sesuai urutan kamus, dari `saya` sampai `apabila`. Setiap record memiliki satu POS kanonis dan satu objek sense dengan gloss internal. Cakupan saat ini 30/550; pengisian belum selesai.

### Resolver dan frame

- `src/lexical_semantics_v2.py` sekarang menyediakan `ambil_makna_utama(dataset, lemma, pos)`, yang mengambil satu objek sense langsung dari pasangan lemma/POS.
- `src/semantic_frame_v2.py` menerima dataset semantik opsional dan dapat mengisi `sense_id`, `sense_status=selected`, dan `sense_gloss` langsung pada predikat. Tanpa data makna yang tersedia, status tetap `undetermined`; tidak ada `sense_candidates` atau status `ambiguous` untuk sense leksikal.
- Pemanggilan frame dari runtime utama belum diaktifkan. Tidak ada integrasi Knowledge Base/Retrieval.

### Pengujian dan CI

- Tes validator mencakup dataset satu-sense valid, array multi-sense ditolak, lemma duplikat, POS nonkanonis, lemma tidak dikenal, gloss kosong, cakupan parsial, kontrak schema, dan kamus tetap 550 lemma/12 POS.
- Tes resolver/frame mencakup lookup satu makna utama, POS tidak cocok, duplikasi ditolak, frame memilih sense utama, serta kontrol tanpa data yang tetap undetermined dan tidak ambiguous.
- GitHub Actions [46674396007](https://github.com/bronagerona/NLP-Chat/actions/runs/46674396007) — completed/success; validasi kamus **550 lemma / 12 POS**, validasi makna utama sukses, **378 tes lulus, 0 gagal, 0 skip**.
- Tes lokal tidak dijalankan; tidak ada klaim hasil lokal.

### Status dan batas

- Subbutir 3.5.1–3.5.5 telah ditangani sesuai keputusan koreksi dan CI.
- Subbutir 3.5.6 belum selesai: seluruh 550 makna utama belum diisi. Pengisian akan dilakukan bertahap dalam batch kecil, dengan satu gloss per lemma dan validasi cakupan otomatis.
- Tidak ada perubahan jumlah lemma/POS, Knowledge Base/Retrieval, korpus gold, atau rilis/tag.


### Batch pengisian pertama

- Ditambahkan 30 gloss utama untuk lemma pertama sesuai urutan `data/kamus.json`: 15 pronomina, 7 penunjuk, dan 8 konjungsi.
- Setiap lemma memiliki tepat satu objek `sense`; tidak ada makna kedua, status verifikasi, evidence KBBI, atau kandidat ambigu.
- Tes memeriksa urutan 30 lemma pertama, POS kanonis, struktur satu-sense, dan validasi dataset.
- CI [46674867001](https://github.com/bronagerona/NLP-Chat/actions/runs/46674867001) — sukses; **379 tes lulus, 0 gagal, 0 skip**; kamus 550 lemma/12 POS dan validator makna utama lulus.
- Percobaan CI sebelumnya [46674758327](https://github.com/bronagerona/NLP-Chat/actions/runs/46674758327) dan [46674792151](https://github.com/bronagerona/NLP-Chat/actions/runs/46674792151) gagal karena tes lama masih mengharapkan dataset kosong setelah batch pertama ditambahkan. Ekspektasi tes diperbarui untuk 30 entri; CI final di atas lulus.


## Audit dependensi sebelum migrasi kamus tunggal — 2026-12-01

Audit dilakukan terhadap struktur data, loader, pemakai runtime, alat admission, validator, dan tes yang terkait dengan kamus serta dataset makna.

### Temuan aktual

- `data/kamus.json` saat ini adalah object datar `lemma: POS` (550 key; 12 kategori POS). Tidak ada field `lemma` eksplisit per record dan belum ada field `makna`.
- `data/semantik_leksikal_v2.json` berisi tepat 30 record makna. Validator lama mencocokkan lemma/POS terhadap object kamus datar.
- Loader utama `main.muat_kamus()` mengembalikan JSON mentah. Parser, lexical analyzer, dan morphological analyzer mengharapkan mapping `lemma -> POS`; parser meneruskan mapping ini ke dua analyzer.
- Validator kamus membaca `data.items()` dan `data.values()`; tes data kamus mengasumsikan nilai langsung berupa string POS.
- `scripts/candidate_linguistic_integration.py` membaca JSON mentah lalu membuat salinan mapping untuk uji lexical/morphology/parser.
- `scripts/lexicon_admission.py` saat ini hanya memeriksa lema dan POS, tidak mensyaratkan makna. Daftar kandidat aktif berisi 50 lema yang sudah ada di kamus, sehingga duplikasi yang sudah terintegrasi harus tetap dapat dikenali tanpa diperlakukan sebagai entri baru.
- `src/semantic_frame_v2.py` adalah satu-satunya konsumen runtime dari mekanisme makna terpisah; menerima dataset opsional dan memanggil `src/lexical_semantics_v2.py`. Jalur Chatbot saat ini belum memanggil frame v2; jalur legacy `src/semantic_interpreter.py` tetap terpisah dan tidak menggunakan dataset makna.
- Modul/schema/validator/dataset semantik terpisah serta tes khususnya memiliki dependensi langsung yang harus dipindahkan sebelum dipensiunkan. Knowledge Base/Retrieval tidak ditemukan sebagai konsumen kamus makna dan tetap tidak boleh masuk runtime.

### Kontrak migrasi yang dipilih

Format kanonis `data/kamus.json` akan menjadi object dengan satu field koleksi `entries`, berisi record eksplisit `lemma`, `pos`, dan `makna`. Setiap record memiliki satu lemma unik dan satu POS; `makna` bernilai string untuk 30 lema yang telah dirumuskan dan `null` sementara untuk lema lain sampai butir 3.5.8. Tidak ada kata dari isi `makna` yang boleh diproyeksikan menjadi lemma.

Untuk menjaga kompatibilitas pipeline, loader utama akan menyediakan proyeksi eksplisit `lemma -> POS` yang dibentuk hanya dari field `lemma` dan `pos`; Semantic Frame v2 akan membaca field `makna` dari record kanonis yang sama. Konsumen tidak boleh memakai flattening nilai JSON. Validator dan admission akan memvalidasi record kanonis. Entri baru pada Lexical Admission wajib membawa `makna` nonkosong; kandidat yang sudah identik dengan entri kanonis tetap dilaporkan sebagai sudah terintegrasi.

### Batas audit

Audit ini belum mengubah kode, kamus, data makna, atau runtime. Migrasi 30 makna belum dilakukan. Jumlah 550 lemma/12 POS tetap menjadi invariant yang harus diuji ulang setelah implementasi. Hasil CI dokumentasi sebelumnya tidak dihitung sebagai bukti migrasi atau regresi runtime.


## Penajaman antrean migrasi kamus tunggal — 2026-12-01

Checklist 3.5.7 dipecah menjadi enam subbutir berurutan agar migrasi tidak melompati dependensi: (1) loader kanonis dan proyeksi kompatibilitas, (2) migrasi seluruh konsumen, (3) perubahan format kamus dan pemindahan 30 gloss, (4) integrasi Semantic Interpreter serta Lexical Admission, (5) pensiun mekanisme semantik terpisah setelah audit dependensi, dan (6) tes pemisahan field serta regresi penuh.

Kriteria eksplisit mempertahankan 550 lemma/12 POS, melarang pemakaian teks `makna` sebagai kosakata, mewajibkan makna nonkosong untuk admission entri baru, mempertahankan duplikasi kandidat lama sebagai status sudah terintegrasi, dan melarang Knowledge Base/Retrieval masuk runtime. Entri lama yang belum memiliki gloss boleh bernilai null hanya selama migrasi 3.5.7; runtime tidak boleh mengarang maknanya.

**Status:** perubahan ini hanya memperjelas urutan dan kriteria kerja. Belum ada perubahan kode, data kamus, 30 gloss, Semantic Interpreter, atau Lexical Admission. 3.5.7 dan seluruh subbutirnya tetap terbuka; 3.5.8 belum dimulai. CI dokumentasi, bila sukses, hanya memvalidasi dokumen dan tidak menjadi bukti implementasi atau regresi runtime.


## Loader kamus kanonis — butir 3.5.7.1

**Implementasi:** `src/dictionary_loader_v2.py`  
**Tes:** `tests/test_dictionary_loader_v2.py`

- Loader menerima format kanonis dengan satu koleksi `entries`; setiap record wajib memiliki tepat tiga field: `lemma`, `pos`, dan `makna`. Tidak ada field metadata tambahan.
- Validasi memastikan lemma berupa satu token huruf kecil dan unik, POS termasuk salah satu dari 12 kategori kanonis, serta makna berupa string nonkosong atau `null` selama masa migrasi sebelum pengisian 3.5.8.
- Loader menyediakan indeks record berdasarkan lemma, akses record individual, dan proyeksi kompatibilitas `lemma -> POS`.
- Proyeksi kompatibilitas membaca eksplisit hanya `lemma` dan `pos`; teks `makna` tidak dapat menambah token, lemma, atau jumlah kosakata. Tes juga memastikan perubahan gloss tidak mengubah proyeksi.
- Tes negatif mencakup struktur JSON lama, field tambahan/hilang, lemma duplikat, POS nonkanonis, makna kosong/tipe salah, serta lemma dengan whitespace atau kapitalisasi tidak sesuai.
- GitHub Actions [46683310884](https://github.com/bronagerona/NLP-Chat/actions/runs/46683310884) — **389 tes lulus, 0 gagal, 0 skip**; validasi leksikon dan validasi dataset semantik yang masih aktif pada tahap transisi sama-sama sukses.
- Commit implementasi loader: `6ae9ba9c19148b2f15faae7a83aac001d442e40e`; commit tes: `d8916db80115dc866c57acbf49ff90778ba1b844`.
- Batas: format `data/kamus.json` belum diubah dan loader belum dihubungkan ke `main.muat_kamus()` atau konsumen lain. Itu pekerjaan 3.5.7.2 dan 3.5.7.3; mekanisme makna terpisah belum dipensiunkan. Karena format file utama masih lama, pemanggilan `muat_kamus_kanonis()` terhadap file produksi saat ini memang belum kompatibel sampai migrasi data dilakukan.


## Koreksi penyederhanaan kontrak leksikal — 2026-12-01

Checklist dan dokumen normatif diarahkan ulang agar tidak lagi memperlakukan makna sebagai entitas sense terpisah. Kontrak aktif: satu lemma = satu POS = satu makna utama, disimpan langsung sebagai tiga field `lemma`, `pos`, `makna` di `data/kamus.json`. Tidak ada sense ID, kandidat/ranking sense, sense disambiguation, atau status ambiguous untuk makna leksikal. Semantic Interpreter mengambil satu makna dari kamus dan menggabungkannya dengan struktur kalimat.

Pekerjaan ini hanya koreksi dokumen dan urutan kerja. Tidak ada kode, runtime, atau data kamus yang diubah. Butir pertama berikutnya adalah 3.5.6.1 untuk verifikasi konsistensi dokumen; setelah lulus, antrean kembali ke migrasi konsumen pada 3.5.7.2. Verifikasi dokumentasi pada commit `647f47af423d0822a6950a8a9f3daaf565e5a8bd`: GitHub Actions [46686002041](https://github.com/bronagerona/NLP-Chat/actions/runs/46686002041) completed/success. Ini hanya verifikasi dokumentasi; tidak ada hasil tes runtime baru yang diklaim.


## Migrasi konsumen kamus ke loader bersama — 3.5.7.2

Perubahan pada branch `main`:

- `src/dictionary_loader_v2.py` kini menyediakan pembaca kompatibilitas untuk format lama `lemma -> POS` dan format kanonis `entries`. Format lama dinormalisasi menjadi record tiga field dengan `makna: null` sementara; format kanonis tetap divalidasi ketat. Duplikasi key JSON ditolak.
- `main.muat_record_kamus()` menjadi pintu masuk record kamus; `main.muat_kamus()` menghasilkan proyeksi kompatibilitas `lemma -> POS` yang dibangun hanya dari dua field itu.
- Lexical Analyzer, Morphological Analyzer, dan Parser tetap menerima proyeksi yang eksplisit. Tes morfologi, Parser, pipeline, semantik, evaluasi, anotasi gold, dan data leksikon kini memuat kamus melalui `main.muat_kamus()`, bukan membaca JSON mentah.
- Validator kamus, skrip integrasi kandidat, Lexicon Admission, dan validator dataset semantik transisi menggunakan loader/proyeksi bersama. Daftar 12 POS di alat validasi/admission diambil dari konstanta loader agar tidak menyimpang.
- Ditambahkan `tests/test_main_dictionary_loader.py` untuk memastikan 550 record berisi tepat tiga field, proyeksi pipeline hanya berisi lemma/POS, dan 12 kategori POS terjaga.
- Format `data/kamus.json` belum diubah pada butir ini; masih 550 lemma/12 POS. Record lama sementara menghasilkan `makna: null`. Migrasi format dan pemindahan 30 gloss tetap pekerjaan 3.5.7.3. Integrasi makna runtime dan syarat makna Lexical Admission tetap pekerjaan 3.5.7.4. Mekanisme dataset semantik transisi belum dipensiunkan.

Verifikasi final: GitHub Actions [46687877549](https://github.com/bronagerona/NLP-Chat/actions/runs/46687877549) completed/success pada commit `7d3f806ed3fe532b69c0c1951b1fad6ebde03753`; validasi kamus **550 lemma/12 POS**, validator dataset transisi sukses, dan **395 tes lulus, 0 gagal**. Run [46687222323](https://github.com/bronagerona/NLP-Chat/actions/runs/46687222323) juga sukses pada snapshot sebelumnya dengan hasil yang sama. Beberapa run perantara sempat gagal saat integrasi path/import dan saat file admission terpotong dalam pengeditan; penyebab diperbaiki dan run final di atas sukses. Tidak ada perubahan data kamus atau rilis/tag.


## Migrasi data kamus kanonis dan 30 makna — 3.5.7.3

- `data/kamus.json` telah diubah dari mapping datar menjadi object `entries` berisi tepat 550 record. Setiap record memiliki tepat tiga field: `lemma`, `pos`, `makna`.
- Seluruh 550 lemma dan label POS dipertahankan dalam urutan semula; 12 kategori POS tetap terwakili.
- 30 gloss dari dataset transisi dipindahkan ke field `makna` dengan teks persis sama dan POS yang cocok. Pengujian membandingkan seluruh pasangan lemma/POS/gloss untuk mencegah kehilangan atau perubahan.
- 520 record lainnya memiliki `makna: null` sementara. Tidak ada makna yang dibuat otomatis atau ditebak pada migrasi ini; pengisian bertahap tetap pekerjaan 3.5.8.
- `main.muat_record_kamus()` membaca format kanonis; `main.muat_kamus()` tetap memberi proyeksi lemma/POS eksplisit sehingga tokenizer, lexical analyzer, morphology, dan parser tidak mengonsumsi teks makna.
- Dataset transisi, schema, validator, dan resolver belum dihapus karena masih dipakai sebagai pembanding/legacy pada tahap transisi. `data/kamus.json` adalah satu-satunya sumber aktif. Tidak boleh ada penulisan makna baru ke dataset transisi; pensiun total dilakukan pada 3.5.7.5 setelah dependensi runtime dipindahkan.
- Tes: `tests/test_main_dictionary_loader.py` menguji 550 record/tiga field, tepat 30 makna dan 520 null, kesetaraan POS/gloss seluruh 30 migrasi, serta proyeksi lemma/POS.
- GitHub Actions [46688658579](https://github.com/bronagerona/NLP-Chat/actions/runs/46688658579) — completed/success pada commit `e47afa093728c7b62278ce6a02eb0ed9f2d13077`: **396 tes lulus, 0 gagal**; validasi kamus **550 lemma/12 POS**; validasi data transisi sukses.
- Tidak ada perubahan KB/Retrieval, penambahan lemma, perubahan POS, atau rilis/tag.


## Integrasi Semantic Interpreter dan Lexical Admission ke kamus tunggal — 3.5.7.4

- Runtime `Chatbot` kini memuat record kamus melalui `muat_record_kamus()` dan meneruskannya ke Semantic Interpreter. Proyeksi lemma/POS tetap dipakai Parser; record makna tidak dicampur ke inventaris token.
- `src/semantic_interpreter.py` mengambil makna berdasarkan pasangan lemma/POS dari record kamus. Makna ditambahkan pada unsur semantik yang relevan; jika field `makna` kosong/null atau POS tidak cocok, hasilnya null, bukan tebakan.
- `src/semantic_frame_v2.py` juga mengambil makna langsung dari record kamus. Output frame menggunakan field `makna`, bukan `sense_id`, `sense_status`, atau `sense_gloss`; tidak ada pemilihan antar-sense.
- Lexical Admission kini memerlukan makna utama nonkosong untuk lemma baru. Kandidat yang sudah ada dengan POS sama tetap dapat dikenali sebagai sudah terintegrasi meskipun catatan batch historisnya belum memiliki makna. Kandidat yang memberikan makna berbeda dari record yang sudah terisi ditolak; pengisian makna pada lemma yang sudah ada bukan admisi lemma baru.
- CLI Lexical Admission membaca record kamus kanonis langsung. Batch historis 50 kandidat yang sudah terintegrasi tetap lolos dan tidak mengubah kamus.
- Tes: Semantic Interpreter menguji lookup makna langsung pada lemma `aku`; Semantic Frame menguji lookup makna langsung dari record dan ketiadaan field sense; Lexical Admission menguji makna wajib untuk lemma baru, kecocokan/konflik makna, dan duplikasi.
- GitHub Actions [46690068799](https://github.com/bronagerona/NLP-Chat/actions/runs/46690068799) — completed/success pada commit `1882d6b73f29cde0e80f3c659e641d2ae03d4a3b`: **398 tes lulus, 0 gagal**; kamus **550 lemma/12 POS**.
- GitHub Actions Lexical Admission [46689794612](https://github.com/bronagerona/NLP-Chat/actions/runs/46689794612) — completed/success; laporan batch historis 50 kandidat seluruhnya terintegrasi dan tes admission/integrasi lulus.
- Tidak ada perubahan jumlah lemma/POS, Knowledge Base/Retrieval, atau rilis/tag. Dataset semantik transisi masih ada untuk dibersihkan pada 3.5.7.5.


## Pensiun mekanisme semantik leksikal terpisah — 3.5.7.5

Audit dependensi dan hasil perubahan:

- Semantic Interpreter runtime dan Semantic Frame v2 mengambil `makna` langsung dari record `data/kamus.json`; Semantic Frame tidak lagi mengimpor resolver semantik terpisah atau menghasilkan field sense.
- Lexical Admission membaca record kanonis dan mewajibkan makna untuk lemma baru. Workflow batch tidak membutuhkan dataset makna terpisah.
- Langkah `Validate lexical semantic dataset` dihapus dari `.github/workflows/ci.yml`; validasi kamus kanonis tetap berjalan.
- Dihapus dari branch `main`: `data/semantik_leksikal_v2.json`, `schemas/semantik_leksikal_v2.schema.json`, `scripts/validate_lexical_semantics.py`, `src/lexical_semantics_v2.py`, dan `tests/test_lexical_semantics_v2.py`.
- Tes integrasi kamus tidak lagi membaca dataset transisi; pengujian memeriksa jumlah 30 makna/520 null dan sampel gloss langsung dari record kamus.
- Dokumen kebijakan sense, spesifikasi frame, dan keputusan kontrak diberi penanda eksplisit bahwa rancangan lama merupakan arsip nonaktif. Rekap dan catatan checklist mempertahankan rujukan lama hanya untuk audit historis.
- GitHub Actions [46690819204](https://github.com/bronagerona/NLP-Chat/actions/runs/46690819204) — completed/success pada commit `c8aa788ba76822dc8121eb5b35a0a0e2a8a9783e`: **383 tes lulus, 0 gagal**; validasi kamus **550 lemma/12 POS**.
- Tidak ada sumber kebenaran leksikal kedua yang tersisa pada runtime atau workflow aktif. KB/Retrieval tetap tidak disentuh.


## Uji isolasi field, invariansi makna, dan regresi penuh — 3.5.7.6

- Tes loader memastikan setiap record kamus memiliki tepat tiga field: `lemma`, `pos`, `makna`; lookup lemma dan POS tetap konsisten.
- Kata `tunggal` muncul di dalam gloss lemma `aku`, tetapi tidak ada sebagai field `lemma`; tokenizer/lexical lookup tidak menganggapnya sebagai entri kamus.
- Uji perubahan gloss membandingkan proyeksi kamus, tokenisasi, hasil analisis leksikal/POS, dan jumlah lemma sebelum/sesudah perubahan. Semuanya tetap identik; teks gloss tidak pernah dimasukkan ke proyeksi kosakata.
- Lexical Admission diuji dengan kandidat bermakna yang mengandung kata `tunggal`; teks makna tidak ditambahkan ke kamus atau laporan sebagai lemma.
- Tes Semantic Interpreter/Frame memastikan makna dibaca langsung dari record dan null tidak ditebak. Tes pipeline, parser, morfologi, chatbot, dan seluruh konsumen tetap masuk suite regresi.
- Integritas data: **550 lemma, 12 POS, 30 makna non-null, 520 makna null**. Migrasi 30 gloss telah diuji pada 3.5.7.3 sebelum artefak transisi dipensiunkan.
- GitHub Actions [46691322618](https://github.com/bronagerona/NLP-Chat/actions/runs/46691322618) — completed/success pada commit `7772e1112740675432bd12eade88122cb759bed6`: **385 tes lulus, 0 gagal**; validasi kamus **550 lemma/12 POS**.
- GitHub Actions [46691315211](https://github.com/bronagerona/NLP-Chat/actions/runs/46691315211) — completed/success untuk uji isolasi gloss.
- Tidak ada perubahan isi kamus, lemma, POS, atau integrasi KB/Retrieval pada butir pengujian ini.


## Rencana pengisian makna bertahap — 3.5.8

Setelah 3.5.7 selesai, kamus memiliki 30 makna non-null dan 520 null. Pengisian dipisah menjadi 11 batch berurutan agar perubahan mudah diaudit dan tidak mengubah struktur kamus:

- Batch 1: indeks 31–80 (50 lemma).
- Batch 2: indeks 81–130 (50 lemma).
- Batch 3: indeks 131–180 (50 lemma).
- Batch 4: indeks 181–230 (50 lemma).
- Batch 5: indeks 231–280 (50 lemma).
- Batch 6: indeks 281–330 (50 lemma).
- Batch 7: indeks 331–380 (50 lemma).
- Batch 8: indeks 381–430 (50 lemma).
- Batch 9: indeks 431–480 (50 lemma).
- Batch 10: indeks 481–530 (50 lemma).
- Batch 11: indeks 531–550 (20 lemma).

Setiap batch hanya boleh mengubah field `makna` untuk rentang yang sedang dikerjakan. Satu lemma tetap satu POS dan satu makna; tidak ada field tambahan, sumber verifikasi, atau dataset terpisah. Setelah setiap batch, CI memvalidasi 550 lemma/12 POS, jumlah gloss terisi, dan seluruh regresi.


## Pengisian makna batch 1 — 3.5.8.1 (entri 31–80)

- Diisi 50 makna utama untuk lemma: `sehingga`, `lalu`, `kemudian`, `serta`, `meskipun`, `walaupun`, `supaya`, `agar`, `bahwa`, `ketika`, `saat`, `setelah`, `sebelum`, `namun`, `sedangkan`, `padahal`, `maka`, `sementara`, `seperti`, `daripada`, `apa`, `siapa`, `kapan`, `mana`, `mengapa`, `kenapa`, `bagaimana`, `berapa`, `di`, `ke`, `dari`, `pada`, `dengan`, `oleh`, `tentang`, `untuk`, `bagi`, `dalam`, `atas`, `bawah`, `antara`, `terhadap`, `sampai`, `hingga`, `tanpa`, `sejak`, `selama`, `sekitar`, `dekat`, dan `satu`.
- Seluruh makna berupa rumusan ringkas Bahasa Indonesia sesuai satu POS yang sudah ada. Tidak ada makna kedua, field tambahan, atau entri baru.
- Audit diff pada commit `23d7f28fbeaaae10e5d9345bcd70747d2323cda1` memastikan perubahan hanya pada field `makna` untuk indeks 31–80; field lemma, POS, urutan, dan jumlah entri tidak berubah.
- Setelah batch: **80/550 makna terisi, 470 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46692034182](https://github.com/bronagerona/NLP-Chat/actions/runs/46692034182) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 2 — 3.5.8.2 (entri 81–130)

- Diisi 50 makna untuk lemma numeralia `dua` sampai `seluruh`, interjeksi `halo` sampai `yuk`, serta adverbia penyangkalan `tidak` sampai `ga`.
- Setiap entri hanya mengubah field `makna`; lemma dan POS dipertahankan. Tidak ada makna kedua atau field tambahan.
- Setelah batch: **130/550 makna terisi, 420 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46692486159](https://github.com/bronagerona/NLP-Chat/actions/runs/46692486159) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 3 — 3.5.8.3 (entri 131–180)

- Diisi 50 makna untuk 10 partikel (`saja` sampai `pun`), adverbia (`sudah` sampai `memang`, serta `langsung` sampai `sungguh`), dua adjektiva (`baru`, `benar`), satu verba (`kembali`), dan `besar`.
- Makna dirumuskan satu per lemma sesuai POS yang sudah ada; hanya field `makna` berubah.
- Setelah batch: **180/550 makna terisi, 370 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46692834090](https://github.com/bronagerona/NLP-Chat/actions/runs/46692834090) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 4 — 3.5.8.4 (entri 181–230)

- Diisi 50 makna untuk adjektiva dari `kecil` sampai `pintar`, mencakup ukuran, sifat, suhu, keadaan, rasa, dan perasaan.
- Setiap lemma tetap satu POS adjektiva dan memperoleh satu makna utama; hanya field `makna` yang diubah.
- Setelah batch: **230/550 makna terisi, 320 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46693170513](https://github.com/bronagerona/NLP-Chat/actions/runs/46693170513) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 5 — 3.5.8.5 (entri 231–280)

- Diisi 50 makna untuk adjektiva `bodoh` sampai `terang`, lalu verba `makan` sampai `beri`.
- Definisi kata kerja dirumuskan sebagai satu tindakan utama; tidak ditambahkan contoh, relasi lemma, atau field lain. POS yang sudah ada tetap dipertahankan.
- Setelah batch: **280/550 makna terisi, 270 null**; kamus tetap **550 lemma/12 POS**.
- Pengujian Semantic Interpreter dan Semantic Frame disesuaikan agar menguji gloss predikat `baca` yang kini tersedia, sementara kasus makna null diuji memakai record uji yang eksplisit null.
- GitHub Actions [46693731074](https://github.com/bronagerona/NLP-Chat/actions/runs/46693731074) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 6 — 3.5.8.6 (entri 281–330)

- Diisi 50 makna untuk verba `ambil` sampai `boleh`, mencakup tindakan mengambil/menempatkan, gerak, kegiatan, komunikasi, pengetahuan, relasi, dan modalitas.
- Satu makna utama per lemma, sesuai POS verba yang sudah ada; tidak ada perubahan lemma/POS/order.
- Setelah batch: **330/550 makna terisi, 220 null**; kamus tetap **550 lemma/12 POS**.
- Tes frame diperbarui untuk mempertahankan status parsial ketika semantic role belum dapat ditentukan dan status lengkap ketika makna predikat `ada` tersedia.
- GitHub Actions [46694346876](https://github.com/bronagerona/NLP-Chat/actions/runs/46694346876) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 7 — 3.5.8.7 (entri 331–380)

- Diisi 50 makna untuk verba `dapat`, `hendak`, `istirahat`; adjektiva `khawatir`; nomina `siang` sampai `hari`, termasuk manusia, keluarga, pendidikan, tempat, alam, dan benda dasar.
- Semua entri mempertahankan lemma dan POS yang sudah ada; hanya field `makna` yang diisi.
- Setelah batch: **380/550 makna terisi, 170 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46694707977](https://github.com/bronagerona/NLP-Chat/actions/runs/46694707977) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 8 — 3.5.8.8 (entri 381–430)

- Diisi 50 makna untuk nomina `minggu` sampai `meja`, penunjuk `demikian`, preposisi `lewat`, numeralia `lusin` sampai `triliun`, adjektiva `rawan`, nomina `alat` sampai `masalah`, dan verba `ajar` sampai `pinjam`.
- Definisi dibuat satu per lemma sesuai POS tetap; hanya field `makna` yang diisi.
- Setelah batch: **430/550 makna terisi, 120 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46695036879](https://github.com/bronagerona/NLP-Chat/actions/runs/46695036879) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 9 — 3.5.8.9 (entri 431–480)

- Diisi 50 makna untuk verba `antar` sampai `cetak`, mencakup pengantaran/perawatan, kegiatan rumah tangga, memasak, gerak, interaksi, pengaturan, pengukuran, dan kegiatan produksi.
- Satu makna utama untuk setiap lemma; tidak ada perubahan POS atau bentuk entri.
- Setelah batch: **480/550 makna terisi, 70 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46695361872](https://github.com/bronagerona/NLP-Chat/actions/runs/46695361872) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Pengisian makna batch 10 — 3.5.8.10 (entri 481–530)

- Diisi 50 makna untuk verba `cukur` sampai `jilat`, nomina `kerja`, kata tanya `bila`, nomina `kala`, adverbia `amat`, interjeksi `waduh`, verba `santap`, adjektiva `sadar`, nomina `bola` sampai `kebun`, dan verba `buang` sampai `hapus`.
- Setiap makna disimpan langsung di field `makna`; POS yang sudah ada tidak diubah.
- Setelah batch: **530/550 makna terisi, 20 null**; kamus tetap **550 lemma/12 POS**.
- GitHub Actions [46695678929](https://github.com/bronagerona/NLP-Chat/actions/runs/46695678929) — completed/success: **386 tes lulus, 0 gagal**; validasi kamus 550 lemma/12 POS.


## Cakupan makna lengkap 550/550 — 3.5.8

- Seluruh 550 lemma kini memiliki tepat satu makna utama nonkosong langsung pada field `makna` di `data/kamus.json`. Tidak ada `null` yang tersisa.
- Seluruh 550 lemma, nilai POS, dan urutan entri dipertahankan; tepat tiga field per record tetap `lemma`, `pos`, dan `makna`; 12 kategori POS tetap terwakili.
- Batch 11 mengisi 20 lemma terakhir: `unduh`, `unggah`, `periksa`, `rancang`, `susul`, `tukar`, `buru`, `panjat`, `gulung`, `selam`, `licin`, `tajam`, `tumpul`, `sibuk`, `ramah`, `kelak`, `barangkali`, `justru`, `melainkan`, dan `sekalipun`.
- Tes cakupan penuh: `tests/test_main_dictionary_loader.py` memeriksa 550 makna nonkosong dan 0 null; seluruh batch terverifikasi berdasarkan indeks dan lemma masing-masing.
- GitHub Actions [46696113362](https://github.com/bronagerona/NLP-Chat/actions/runs/46696113362) — completed/success pada commit `c04e4701d81f409499d04417dfaf70974b22d5e5`: **386 tes lulus, 0 gagal**; validasi kamus **550 lemma/12 POS**.
- Tidak ada lemma/POS baru, sense kedua, field tambahan, dataset semantik terpisah, atau integrasi KB/Retrieval.
- Dengan selesainya 3.5.8, cakupan makna kamus lengkap. Tahap ini tidak menyatakan chatbot sudah sepenuhnya mampu bercakap bebas; kemampuan tetap harus diukur lewat evaluasi pipeline dan percakapan.


## Matriks gold Semantic Interpreter — 3.6

- Ditambahkan matriks gold yang mencakup: pernyataan positif (`Aku baca buku.`), negasi (`Aku tidak makan.`), parser parsial karena lemma unknown (`Aku makan mayur.`), input tanpa struktur yang dapat dipetakan (`!!!`), dan rujukan pronominal belum terselesaikan (`Dia tidur.`).
- Kasus positif dan negatif tetap menghasilkan status semantik lengkap; kasus lemma unknown tetap parsial; input tanpa struktur menghasilkan `tidak_tersedia`; pronomina tidak diberi referen hasil tebakan.
- Uji tambahan memaksa record lemma `baca` menjadi `makna: null` dan memastikan Semantic Interpreter menghasilkan null, bukan mengarang makna.
- Ambiguitas hanya diperlakukan sebagai ketidakpastian rujukan/struktur. Tidak ada pengujian atau mekanisme pemilihan antar-sense.
- Regresi penuh GitHub Actions [46696672916](https://github.com/bronagerona/NLP-Chat/actions/runs/46696672916) — completed/success pada commit `5dc88173b5e1b54bf1f5b6b96b105b51104e98d4`: **388 tes lulus, 0 gagal**; kamus **550 lemma/12 POS**.


## Audit Dialog Manager — 4.1

- Audit runtime menunjukkan riwayat menyimpan maksimal 10 pesan terakhir, bukan 10 pasangan percakapan. Setiap item hanya berisi giliran, teks, intent, dan status semantik.
- Topik aktif diambil dari lemma predikat terakhir; pertanyaan eliptis dapat memakai topik/rujukan dari giliran tepat sebelumnya. Pertanyaan lengkap mengganti topik lama. Giliran perantara tanpa makna memutus topik dan rujukan.
- Rujukan hanya diselesaikan untuk subjek pronominal dari subjek nominal eksplisit pada giliran sebelumnya. Objek pronominal belum diselesaikan; konteks tidak dilompati; jika ada subjek dan objek eksplisit, kandidat aktif tidak dipilih.
- Setiap objek `Chatbot` membuat konteks sendiri; reset mengosongkan riwayat, topik, rujukan, giliran, dan intent.
- Batas dan skenario dicatat dalam `docs/AUDIT_DIALOG_MANAGER_V2.md`; tidak ada perubahan runtime pada audit ini.
- Tes tambahan memeriksa bentuk item riwayat 10 pesan dan isolasi referen antar-objek Chatbot.
- GitHub Actions [46697078088](https://github.com/bronagerona/NLP-Chat/actions/runs/46697078088) — completed/success: **389 tes lulus, 0 gagal**; kamus 550 lemma/12 POS.
- GitHub Actions dokumentasi [46697162514](https://github.com/bronagerona/NLP-Chat/actions/runs/46697162514) — completed/success.


## Resolusi rujukan subjek dan objek dengan kandidat tunggal — 4.2

- Struktur konteks tetap sederhana: hanya satu field `rujukan_aktif`, tanpa daftar kandidat, skor, atau ranking.
- Kandidat aktif dapat berasal dari subjek atau objek nominal eksplisit pada giliran sebelumnya, tetapi hanya jika giliran tersebut memuat tepat satu mention entitas yang jelas.
- Pada giliran saat ini, satu pronomina (subjek atau objek) dapat diselesaikan dari kandidat tunggal pada giliran tepat sebelumnya. Hasil penyelesaian mencatat role yang diselesaikan (`pelaku` atau `objek`).
- Dua pronomina dalam satu giliran tidak dipetakan ke satu referen yang sama secara otomatis. Dua entitas eksplisit pada giliran sebelumnya juga tidak menghasilkan kandidat aktif.
- Jika bukti tidak cukup, status tetap `belum_ditentukan`; tidak ada tebakan atau pemilihan kandidat berbobot.
- Tes baru mencakup objek eksplisit sebagai kandidat tunggal, objek pronominal yang merujuk pada kandidat sebelumnya, serta dua pronomina yang tetap unresolved.
- GitHub Actions [46697757244](https://github.com/bronagerona/NLP-Chat/actions/runs/46697757244) — completed/success: **392 tes lulus, 0 gagal**; kamus 550 lemma/12 POS.


## Evaluasi rujukan jamak, banyak entitas, pergantian topik, koreksi, dan elipsis — 4.3

- Audit menemukan bahwa tes unit Dialog Manager sebelumnya telah mencakup kandidat tunggal, beberapa entitas eksplisit, beberapa pronomina, pergantian topik, koreksi dengan intent yang diberikan langsung, dan elipsis dari giliran tepat sebelumnya.
- Tes integrasi baru membuktikan kalimat lengkap baru dengan entitas eksplisit mengganti kandidat/topik sebelumnya melalui Parser dan Semantic Interpreter.
- Struktur banyak entitas yang tidak didukung (`Anak melihat ibu dan ayah.`) tetap berstatus parsial dan tidak menghasilkan kandidat rujukan/topik hasil tebakan.
- Dua klausa sederhana yang didukung Parser tetap disimpan sebagai `hubungan_antarklausa`; Dialog Manager tidak meratakannya atau memilih satu entitas/topik dari klausa bersarang.
- Batas: pengenalan penanda koreksi seperti “maksudku/ralat” belum menjadi intent/parser khusus; resolusi entitas lintas-klausa belum didukung. Tes unit koreksi hanya menguji Dialog Manager setelah intent/semantik tersedia.
- Tes integrasi baru: `tests/test_pipeline_integration.py`; laporan: `docs/EVALUASI_RUJUKAN_JAMAK_V2.md`.
- GitHub Actions [46706570343](https://github.com/bronagerona/NLP-Chat/actions/runs/46706570343) — completed/success: **398 tes lulus, 0 gagal**; validasi kamus **550 lemma/12 POS**.
- Tidak ada perubahan runtime, isi kamus, jumlah lemma/POS, atau integrasi Knowledge Base/Retrieval.

## Uji kesinambungan dan isolasi konteks antar-giliran/antar-sesi — 4.4

- Audit terhadap `src/dialog_manager.py` dan `src/chatbot.py` mengonfirmasi bahwa setiap objek `Chatbot` memulai konteks sendiri; `reset()` mengosongkan giliran, riwayat, referen aktif, topik aktif, dan intent terakhir.
- Kebijakan konteks tetap konservatif: pesan tanpa makna dan pesan parsial tanpa makna memutus referen/topik lama; referen pronominal tidak diselesaikan tanpa kandidat tunggal yang sah; pesan dengan beberapa entitas tidak menghasilkan referen aktif hasil tebakan.
- Ditambahkan regresi pada `tests/test_dialog_manager.py` untuk memastikan pesan unknown dan parsial tanpa makna memutus topik/referen sebelumnya, serta pronomina pada giliran berikutnya tetap belum ditentukan.
- Ditambahkan regresi pada `tests/test_chatbot.py` untuk memastikan sesi baru tidak mewarisi topik/referen dari objek lain dan reset setelah konteks terisi menghapus seluruh state sebelum giliran berikutnya.
- Tes isolasi referen setelah dua entitas eksplisit dan pesan tanpa makna yang sudah ada tetap dipertahankan; tidak ada perubahan aturan runtime atau penambahan mekanisme kandidat.
- GitHub Actions [46715726984](https://github.com/bronagerona/NLP-Chat/actions/runs/46715726984) — completed/success: **402 tes lulus, 0 gagal**; validasi kamus berhasil dengan **550 lemma** dan 12 kategori POS.
- GitHub Actions [46715720488](https://github.com/bronagerona/NLP-Chat/actions/runs/46715720488) — completed/success pada commit pengujian Dialog Manager: **400 tes lulus, 0 gagal**; validasi kamus berhasil dengan 550 lemma.
- Batas: kesinambungan yang diuji adalah aturan konteks sederhana berbasis giliran langsung dan satu kandidat referen; ini tidak membuktikan pemahaman wacana bebas atau resolusi rujukan kompleks/lintas-klausa. Tidak ada perubahan `data/kamus.json`, KB/Retrieval, atau arsitektur runtime.


## Audit realisasi frame oleh Response Generator — 5.1

- Audit jalur aktual `Chatbot.kirim()` menunjukkan Response Generator menerima frame dari Semantic Interpreter v1, bukan adapter frame v2.
- Pernyataan sederhana diuji dengan membandingkan isi frame dan respons aktual; frame berbeda menghasilkan isi berbeda, sedangkan perubahan label intent tidak mengubah realisasi frame yang sama.
- Pertanyaan yang diuji mempertahankan target informasi dan menyatakan jawaban belum tersedia; tidak mengarang fakta atau memakai KB/Retrieval.
- Perintah/permintaan dikenali sebagai fungsi ujaran umum, tetapi subjenis perintah belum dibedakan pada realisasi respons.
- Negasi teramati dipertahankan dalam teks respons pada contoh uji; scope negasi belum tersedia dan tidak boleh ditebak.
- Modalitas belum menjadi fitur eksplisit end-to-end: adapter frame v2 memiliki representasi modalitas, tetapi jalur runtime memakai Semantic Interpreter v1 dan Response Generator tidak membaca field modality.
- Relasi dua klausa terbukti untuk konjungsi `dan`, `atau`, `tetapi`, `karena`, `jika`, dan `kalau`; cakupan relasi lainnya belum didukung.
- Laporan: `docs/AUDIT_REALISASI_FRAME_RESPONSE_GENERATOR_V2.md`.
- Tidak ada perubahan runtime, Parser, kamus (550 lemma/12 POS), KB/Retrieval, atau arsitektur konteks. Butir audit selesai; gap yang ditemukan menjadi input pengembangan 5.2 dan evaluasi 5.5.


## Pengembangan tanggapan dialog komposisional — 5.2

### Implementasi
- Response Generator menyusun isi perintah dari unsur frame yang tersedia, tanpa pembuka respons generik yang dipilih berdasarkan intent.
- Fungsi ujaran perintah dibaca dari `jenis_perintah` pada frame semantik: `perintah_langsung`, `larangan`, `permintaan`, `permohonan`, dan `ajakan`. Nilai ini dikembalikan sebagai metadata `fungsi_ujaran`.
- Chatbot meneruskan `fungsi_ujaran` pada hasil runtime agar komponen pemanggil dapat membedakan fungsi ujaran tanpa menebak dari label intent.
- Sapaan disusun dari token bukti yang dikenali, bukan kalimat pembuka tetap.
- Realisasi frame tetap menggunakan unsur pelaku/referen yang diselesaikan Dialog Manager, predikat, objek/pelengkap, negasi, keterangan, dan relasi klausa yang telah tersedia. Konteks pertanyaan eliptis hanya memakai topik yang masih aktif dan didukung.
- Tidak ada bank dialog, skrip percakapan, atau kalimat fallback baru yang ditambahkan. Klarifikasi yang ada tetap merupakan keluaran teknis saat frame tidak lengkap; belum diperlakukan sebagai ucapan karakter dalam integrasi game.

### Pengujian
- Tes unit membuktikan perintah langsung dan larangan dibentuk dari frame, fungsi ujaran tetap dibedakan, dan perubahan label intent tidak mengubah realisasi frame yang sama.
- Tes integrasi Chatbot membuktikan pola Parser yang didukung untuk perintah langsung, permintaan, dan ajakan menghasilkan isi dari frame serta metadata fungsi ujaran yang tepat.
- Tes sapaan membuktikan token bukti yang berbeda menghasilkan isi sapaan yang berbeda.
- Regresi yang sudah ada tetap menguji resolusi referen, topik pertanyaan eliptis, pertanyaan tanpa fakta, negasi, dan relasi klausa.
- GitHub Actions: [409 tes lulus, 0 gagal](https://github.com/bronagerona/NLP-Chat/actions/runs/46717613772).
- Contoh `Jangan merokok!` saat ini belum menghasilkan status Parser `cocok`; karena itu realisasi larangan dibuktikan pada tingkat frame semantik, bukan diklaim lulus end-to-end. Kekurangan Parser dicatat untuk audit tahap 6.
- Kamus tetap 550 lemma dan 12 POS. Tidak ada perubahan KB/Retrieval.

### Batas kemampuan
- Pengembangan ini memperkuat realisasi komposisional dan metadata fungsi ujaran; belum membuat sistem menjawab fakta yang tidak tersedia.
- Modalitas eksplisit dan cakupan relasi klausa tetap merupakan gap dari audit 5.1.
- Variasi gaya bahasa belum dikembangkan; itu merupakan ruang lingkup 5.3.

## Pengembangan variasi realisasi yang mempertahankan makna — 5.3

### Implementasi
- Response Generator menerima parameter eksplisit `variasi_realisasi` dengan nilai `0` atau `1`; nilai lain ditolak.
- Strategi 0 mempertahankan susunan keterangan setelah klausa inti. Strategi 1 memindahkan keterangan ke depan klausa dan menambahkan koma.
- Strategi yang sama diteruskan ke realisasi klausa dalam hubungan antarklausa. Tidak ada pemilihan kalimat dari bank, skrip, atau template ujaran.
- `Chatbot.kirim()` meneruskan pilihan variasi ke Response Generator agar pemanggil pipeline/game dapat memilih strategi secara eksplisit.
- Variasi hanya mengubah posisi keterangan yang sudah ada pada frame. Pelaku/referen, predikat, argumen, negasi, polaritas, modalitas, dan relasi tidak dibuat atau diganti. Jika frame tidak memiliki keterangan, kedua strategi tidak menghasilkan variasi leksikal.

### Pengujian
- Tes unit membandingkan dua realisasi dari frame yang sama: `Aku tidak makan nasi di rumah.` dan `Di rumah, Aku tidak makan nasi.`; keduanya mempertahankan unsur semantik dan negasi.
- Tes menolak indeks variasi yang tidak didukung, termasuk boolean.
- Tes integrasi melalui `Chatbot.kirim()` memakai input `Aku tidur di rumah.`; Parser dan Semantic Interpreter sama-sama menghasilkan status lengkap, dan kedua strategi menghasilkan susunan berbeda.
- Tes larangan unit memakai `jangan makan`, bukan `jangan merokok`; kata `makan`, `jangan`, `tidak`, `nasi`, `di`, `rumah`, dan `aku` telah diverifikasi sebagai lemma kamus yang relevan.
- Contoh `memimpin` pada tes pertanyaan Response Generator juga diganti dengan lemma kamus `makan`; ini menjaga tes Response Generator tetap berada dalam cakupan kosakata kamus.
- GitHub Actions final: [46719049263](https://github.com/bronagerona/NLP-Chat/actions/runs/46719049263) — completed/success; 412 tes dieksekusi, 412 lulus, 0 gagal; validasi leksikon sukses.
- Kamus tetap 550 lemma/12 POS. KB/Retrieval tidak diubah.

### Batas kemampuan
- Variasi yang tersedia saat ini terbatas pada pemindahan keterangan ke posisi awal klausa. Belum ada variasi aman untuk semua jenis frame atau semua konstruksi bahasa Indonesia.
- Variasi tidak dipilih secara acak; pemanggil harus memilih `variasi_realisasi=0` atau `1`. Ini menjaga hasil deterministik dan dapat diuji.
- Keberhasilan tes integrasi hanya membuktikan pola keterangan tempat yang diuji, bukan keluwesan variasi percakapan secara umum.

## Klarifikasi spesifik dan penanganan informasi yang tidak tersedia — 5.4

### Implementasi
- Response Generator membedakan frame parsial, pertanyaan tanpa topik, dan pertanyaan lengkap yang menanyakan fakta yang belum tersedia.
- Bila pelaku tidak tersedia tetapi predikat dikenali, klarifikasi menyebut tindakan yang diketahui dan meminta identifikasi pelaku.
- Bila predikat tidak tersedia tetapi pelaku dikenali, klarifikasi menyebut pelaku dan meminta tindakan/keadaan yang dimaksud.
- Bila kedua unsur inti tidak tersedia, sistem menyebut keduanya sebagai bagian yang belum dikenali; tidak mengarang unsur pengganti.
- Untuk pertanyaan yang didukung Parser tetapi jawabannya tidak tersedia, respons menyebut target pertanyaan dan topik/predikat yang benar-benar ada pada frame, menyatakan informasi belum tersedia, dan menyatakan jawaban tidak dapat dipastikan dari konteks saat ini.
- Pertanyaan jumlah menggunakan nomina yang tersimpan pada metadata kuantitas sebagai topik, bukan menebak dari kata kerja `punya`.
- Konteks hanya boleh mengisi topik untuk pertanyaan eliptis bila Dialog Manager memang menyediakan konteks terkait. Konteks tidak dipakai sebagai sumber jawaban faktual.
- Klarifikasi teknis tetap berstatus `perlu_klarifikasi` dan bukan dialog karakter/fallback ujaran untuk game.

### Pengujian
- Tes unit mencakup pelaku hilang dengan predikat tersedia, predikat hilang dengan pelaku tersedia, pertanyaan eliptis tanpa topik, pertanyaan eliptis dengan topik konteks, dan pertanyaan yang meminta fakta tanpa bukti jawaban.
- Tes integrasi mencakup pertanyaan lengkap berbasis kosakata kamus seperti `Mengapa kamu tidur?`, `Di mana kamu tidur?`, `Ke mana kamu pergi?`, `Dari mana kamu datang?`, serta pertanyaan jumlah `Kamu punya berapa buku?`.
- Token/lemma inti untuk contoh integrasi tersebut diverifikasi tersedia dalam `data/kamus.json` (termasuk `mengapa`, `kamu`, `tidur`, `di`, `mana`, `pergi`, `dari`, `datang`, `berapa`, `punya`, dan `buku`). Kasus `Aku makan mayur.` tetap dipertahankan hanya sebagai kontrol negatif OOV yang disengaja, bukan sebagai bukti kemampuan kosakata in-vocabulary.
- Tes memastikan target dan topik pertanyaan dinyatakan, tetapi tidak ada jawaban sebab/lokasi/tujuan/asal/jumlah yang dikarang.
- GitHub Actions final: [46720406613](https://github.com/bronagerona/NLP-Chat/actions/runs/46720406613) — completed/success; 417 tes dieksekusi, 417 lulus, 0 gagal; validasi leksikon sukses.

### Batas kemampuan
- Parser belum mendukung semua pertanyaan eliptis satu kata seperti `Kenapa?` sebagai pola percakapan end-to-end yang cocok. Karena itu, perilaku pertanyaan eliptis dengan konteks saat ini dibuktikan pada tes unit Response Generator dengan konteks yang diberikan secara eksplisit, bukan diklaim lulus pada pipeline Chatbot untuk semua bentuk elipsis.
- Pertanyaan lengkap yang menanyakan fakta dunia tetap tidak dijawab jika runtime tidak memiliki fakta tersebut; KB/Retrieval tidak digunakan.
- Klarifikasi yang dibentuk adalah keluaran teknis pipeline. Ini bukan bukti bahwa karakter game sudah mampu mengajukan dialog klarifikasi alami.
- Kamus tidak berubah: tetap 550 lemma/12 POS. KB/Retrieval tidak diubah.



## Evaluasi kesetiaan respons terhadap frame dan konteks — 5.5

- Checklist 5.5 dipecah menjadi protokol pemetaan kriteria, replay, penilaian empat dimensi, dan pelaporan per record sebelum evaluasi dijalankan.
- Seluruh 22 record pada 9 sesi direplay berurutan; setiap sesi memakai instance Chatbot baru. Status Parser dan semantik aktual cocok dengan label status korpus pada 22/22 giliran. Kecocokan status ini bukan klaim akurasi struktur Parser.
- Dataset `tests/data/anotasi_gold_v2.json` kini memetakan seluruh 68 kriteria respons ke dimensi `isi`, `relevansi`, `kesinambungan`, dan `ketidakpastian`. Tes integritas memastikan tidak ada kriteria yang hilang atau terduplikasi dalam pemetaan.
- Artefak respons aktual per giliran disimpan di `tests/data/hasil_evaluasi_respons_v2.json`; laporan penilaian dan batasnya ada di `docs/EVALUASI_KESETIAAN_RESPONS_V2.md`.
- Hasil inspeksi replay: kesetiaan isi 36/36 (100%); relevansi 5/5 (100%); kesinambungan konteks/rujukan 14/17 (82,4%); penanganan ketidakpastian 8/10 (80%). Tidak dibuat skor gabungan.
- Kegagalan yang tercatat: `gold_004` tidak menyebut token OOV `mayur` secara spesifik; `gold_006` tidak meminta klarifikasi pada referen ambigu; `gold_014` tidak mempertahankan dua kandidat referen untuk giliran lanjutan; `gold_016` tidak mengenali fungsi tanggapan sosial “Terima kasih”; `gold_021` tidak meminta klarifikasi setelah referen terputus. Rincian dan keluaran aktual tersedia di laporan serta artefak replay.
- Penilaian kriteria dilakukan melalui inspeksi satu reviewer atas keluaran aktual; belum ada inter-annotator agreement. Dataset tetap draf, dan 16 record belum memiliki verifikasi struktur Parser rinci. Skor tidak boleh ditafsirkan sebagai akurasi keseluruhan pipeline, naturalness, atau kesiapan percakapan bebas.
- CI kode dan replay: [46721798432](https://github.com/bronagerona/NLP-Chat/actions/runs/46721798432) — completed/success; 420 tes lulus, 0 gagal; validasi kamus 550 lema/12 POS lulus.
- Tidak ada perubahan runtime, kamus, atau KB/Retrieval. Tidak ada dialog template, bank kalimat, atau jawaban baku yang ditambahkan.


## Audit kegagalan Parser pada korpus — 6.1

- Kriteria 6.1.1–6.1.5 dicatat sebelum replay: inventaris semua giliran, pemetaan kategori, pemisahan OOV dari gap grammar, dan laporan baca-saja.
- Replay langsung `parse_teks` mencakup 22/22 giliran pada 9/9 sesi. Status Parser aktual cocok dengan label status korpus pada 22/22; hasil aktual terdiri dari 20 `cocok`, 1 `sebagian`, dan 1 `tidak_cocok`. Kecocokan status bukan akurasi struktur Parser.
- Enam record gold memiliki verifikasi struktur Parser rinci; 16 record lainnya belum. Karena itu 22 record tidak diperlakukan sebagai gold struktur penuh.
- Dua temuan non-cocok-penuh dipisahkan: `Aku makan mayur.` menjadi `sebagian` karena token `mayur` OOV (batas lexical/morfologi), sedangkan `Terima kasih.` menjadi `tidak_cocok` karena fragmen sosial belum menjadi pola Parser.
- Matriks audit mencakup frasa nomina kompleks, pewatas, numeralia, preposisi, inversi, klausa setara/bertingkat, pasif, pertanyaan, elipsis, fragmen, dan unknown. Korpus hanya membuktikan subset: PP depan K-S-P, pertanyaan objek/alasan, perintah, negasi, dan klausa setara `tetapi`. Pola lain dibedakan sebagai bukti tes unit, didukung terbatas, belum didukung, atau belum ada contoh korpus.
- Laporan: `docs/AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md`; replay per giliran: `tests/data/hasil_audit_parser_korpus_v2.json`; tes diagnostik baca-saja: `tests/test_parser_corpus_audit.py`.
- CI replay: [46754878212](https://github.com/bronagerona/NLP-Chat/actions/runs/46754878212) — completed/success; 421 tes lulus, 0 gagal; validasi kamus 550 lema/12 POS lulus.
- Tidak ada perubahan runtime Parser/Morphology, kamus, atau KB/Retrieval. Prioritas rekomendasi tidak dikerjakan pada butir audit ini; perbaikan tetap menunggu antrean 6.2/6.3 dan bukti tambahan.


## Audit dan perbaikan kasus morfologi terpilih — 6.2.1–6.2.3

- Diagnosis awal dikoreksi: `akan` tidak terdapat di kamus saat ini, sehingga klaim `memakan → akan` tidak terbukti untuk repository. Keluaran lemma `memakan` sebelumnya adalah `makan`, tetapi jalurnya salah dilabeli `reduplikasi sebagian (pola C-e-C)`.
- Tes regresi sebelum perbaikan membuktikan dua kegagalan: label `memakan` salah dan `meninggal` dipotong menjadi `tinggal`. CI reproduksi [46758649218](https://github.com/bronagerona/NLP-Chat/actions/runs/46758649218) — 423 tes, dua kegagalan yang memang ditargetkan.
- Perbaikan kasus `mem-`: kandidat prefiks didahulukan dari pola reduplikasi sebagian; alomorf `mem-` juga mencoba memulihkan dasar berawalan `m-` (misalnya `memakan → makan`, `memasak → masak`). Label hasil adalah prefiks `mem-`, bukan reduplikasi. Kontrol `dedaun → daun`, `pepohonan → pohon`, dan kasus nasal/peluluhan lain tetap dijalankan.
- Perbaikan kasus `meninggal`: bentuk ini diberi guard konservatif agar tidak dipaksa menjadi `tinggal` hanya karena cocok dengan pola peluluhan `men-`. Karena `meninggal` belum menjadi lemma kamus, hasilnya tetap `unknown`; tidak ada lemma baru atau makna yang ditambahkan. Guard ini merupakan pengecualian bentuk permukaan yang eksplisit, bukan aturan umum untuk semua kata berawalan `men-`.
- Cakupan kamus diverifikasi: `tarik`, `urus`, dan `akan` tidak ada; `makan`, `masak`, dan `tinggal` ada. Kasus `menarik` dan `mengurus` tidak dipakai untuk mengubah aturan analyzer atau kamus. Usulan penambahan lema tetap menunggu antrean evaluasi kamus dan persetujuan eksplisit.
- CI akhir [46758978259](https://github.com/bronagerona/NLP-Chat/actions/runs/46758978259) — completed/success; 423 tes lulus, 0 gagal; validasi kamus 550 lema/12 POS lulus.
- Perubahan hanya menyentuh `src/morphological_analyzer.py` dan tes `tests/test_morphological_analyzer.py`; kamus tidak berubah. Audit ini baru mencakup kasus terpilih dan belum menutup seluruh inventaris afiksasi, alomorf, peluluhan, klitik, dan reduplikasi pada butir induk 6.2.


## Audit cakupan morfologi — 6.2.4 (2026-12-02)

- Audit baca-saja memetakan aturan aktual pada `src/morphological_analyzer.py` dan bukti tes eksplisit pada `tests/test_morphological_analyzer.py`.
- Laporan: [AUDIT_CAKUPAN_MORFOLOGI_V2.md](AUDIT_CAKUPAN_MORFOLOGI_V2.md).
- Cakupan teruji terbatas: prefiks nasal `mem-/men-/meng-/meny-`, beberapa alomorf peN- pada bentuk berlapis, peluluhan p/t/k/s, contoh nasal tanpa peluluhan, prefiks `ber-/di-`, sufiks `-an` dan kombinasi tertentu, konfiks `ke-...-an`, klitik `ku-/kau-` dan `-ku/-mu/-nya`, reduplikasi penuh bertanda hubung, serta reduplikasi sebagian pola C-e-C.
- Belum terverifikasi memadai: `menge-`, prefiks tunggal `ter-/per-/ke-/se-/me-/pe-`, konfiks `pe-an/per-an/ber-an`, matriks produktivitas afiks, partikel `-lah/-kah/-tah/pun`, variasi reduplikasi tanpa tanda hubung, dan cakupan penuh klitik.
- Korpus percakapan 9 sesi/22 giliran tidak menyediakan sampel afiksasi sistematis; tidak digunakan sebagai bukti cakupan morfologi.
- Unknown/false positive dibedakan dari kekurangan lemma: `meninggal` tetap unknown untuk mencegah `tinggal`; `tarik` dan `urus` tidak tersedia di kamus; bentuk palsu tetap unknown. Kamus tidak diubah.
- Audit tidak mengubah runtime, kamus, maupun KB/Retrieval. Tes unit bukan skor kualitas morfologi korpus.
- Kriteria 6.2.4 terpenuhi sebagai inventaris cakupan dan gap; seluruh induk 6.2 dapat ditutup setelah CI dokumentasi sukses.


## Verifikasi struktur Parser pada 16 record perluasan — 6.3.1 (2026-12-02)

- Audit 6.1 menemukan 16 record korpus belum memiliki assertion struktur Parser rinci. Frame sintaksis V2 pada record tersebut ditinjau terhadap teks dan dibandingkan dengan keluaran aktual Parser.
- Tes baru: `tests/test_parser_frame_alignment.py`. Tes memeriksa 16 record yang sebelumnya belum diverifikasi, termasuk jumlah klausa, fungsi sintaksis, rentang permukaan unsur, dan keberadaan lemma predikat dalam unsur Parser.
- Kasus negasi dan penanda ujaran seperti `tidak` dan `tolong` dipertahankan sebagai bagian rentang P di Parser; lemma predikat tetap diverifikasi sebagai komponen di dalam rentang itu. Fragmen `Terima kasih.` dipertahankan sebagai `tidak_cocok` tanpa klausa rekaan.
- Satu percobaan awal tes menemukan tiga ketidaksesuaian pada cara assertion membandingkan penanda/lemma predikat dan representasi klausa kosong; assertion diperbaiki agar mengikuti kontrak Parser tanpa mengubah runtime atau anotasi target.
- CI final: [46762202424](https://github.com/bronagerona/NLP-Chat/actions/runs/46762202424) — completed/success. Validasi kamus tetap 550 lemma/12 POS.
- Batas: tes ini memverifikasi keselarasan sintaksis target frame dengan Parser pada 16 record tersebut; bukan pengukuran akurasi sintaksis independen atau gold final. Status dataset tetap draf. Tidak ada perubahan Parser, Morphological Analyzer, kamus, KB, atau Retrieval.

## Pengenalan fragmen sosial tanpa dialog tetap — 6.3.2 (2026-12-02)

- Parser kini mengenali konstruksi terbatas "Terima kasih." sebagai jenis_kalimat=fragmen_sosial dan pola FRAGMEN-SOSIAL. Hasilnya tidak memiliki unsur S/P/O/K dan tidak membuat klausa rekaan. Bentuk tanpa tanda titik dan dengan tanda seru juga diterima; tanda tanya tidak diklasifikasikan sebagai ungkapan terima kasih.
- Pengenalan dibatasi pada dua token dengan pasangan lemma/POS persis terima/verba dan kasih/nomina. Keduanya sudah ada di kamus; tidak ada perubahan data kamus (tetap 550 lemma/12 POS).
- Semantic Interpreter meneruskan makna sebagai tindakan sosial dengan fungsi ungkapan_terima_kasih, tanpa mengisi pelaku atau objek. Intent Recognition menandainya sebagai fragmen_sosial (label generik ini distandardisasi pada 6.3.3).
- Pipeline Chatbot mengembalikan status=dikenali_tanpa_respons, fungsi_ujaran=ungkapan_terima_kasih, dan respons=None. Ini sengaja bukan balasan karakter; tidak ada bank dialog, template balasan, atau fallback ujaran. Antarmuka terminal menampilkan metadata fungsi sebagai diagnostik.
- Dialog Manager tetap memutus kesinambungan referen/topik pada pesan perantara ini; pengujian regresi memastikan referen lama tidak melompati giliran sosial tersebut.
- Kontrol negatif mencakup susunan dengan token tambahan, tanda tanya, dan token unknown. Regresi memeriksa kalimat biasa, pertanyaan, perintah, serta permintaan.
- Korpus tests/data/percakapan_bebas.json diperbarui untuk status Parser cocok dan semantik lengkap pada giliran ini. Catatan parser_observation lama di anotasi gold tetap menjadi bukti historis kondisi sebelum perbaikan; tes keselarasan 6.3.1 memberi pengecualian eksplisit untuk perubahan terarah ini.
- Tes baru: tests/test_social_fragment.py; tes intent, pipeline Chatbot, replay korpus, dan verifikasi frame diperbarui.
- CI akhir: [46763205083](https://github.com/bronagerona/NLP-Chat/actions/runs/46763205083) — completed/success; 431 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Batas: hanya satu konstruksi sosial yang dikenali. Ungkapan lain seperti "Maaf", "Sampai jumpa", atau variasi bebas belum didukung. Tidak ada respons karakter yang dihasilkan dan pekerjaan ini bukan bukti percakapan bebas sudah tercapai.
- Tidak ada integrasi KB/Retrieval atau perubahan kamus.

## Perluasan fragmen sosial interjeksi tunggal — 6.3.3 (2026-12-02)

- Parser memperluas pengenalan fragmen sosial secara terbatas ke dua interjeksi tunggal: "Maaf." (lemma maaf/POS interjeksi) dan "Permisi." (lemma permisi/POS interjeksi). Keduanya memakai pola FRAGMEN-SOSIAL tanpa unsur S/P/O/K dan tanpa klausa.
- Parser meneruskan bukti leksikal lemma/POS sebagai metadata fragmen. Semantic Interpreter memetakan bukti tersebut ke fungsi berbeda: ungkapan_permintaan_maaf dan ungkapan_permisi. Pemetaan sebelumnya untuk terima/verba + kasih/nomina tetap utuh sebagai ungkapan_terima_kasih.
- Intent Recognition kini menggunakan label generik fragmen_sosial untuk seluruh konstruksi sosial yang dikenali; fungsi spesifik tetap berada pada metadata semantik/fungsi_ujaran.
- Chatbot tetap mengembalikan status=dikenali_tanpa_respons dan respons=None. Tidak ada balasan karakter, bank dialog, template, atau fallback ujaran.
- Kontrol negatif: bentuk dengan token tambahan, token unknown, dan tanda tanya tidak diterima sebagai fragmen sosial. Regresi memeriksa terima kasih serta klausa, pertanyaan, perintah, dan permintaan yang sudah didukung.
- Tidak ada penambahan lemma, POS, atau makna. Kamus tetap 550 lemma/12 POS; KB/Retrieval tidak disentuh.
- Tes diperluas pada tests/test_social_fragment.py dan tes intent/Chatbot yang terkait.
- CI akhir: [46763696318](https://github.com/bronagerona/NLP-Chat/actions/runs/46763696318) — completed/success; 431 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Batas: hanya tiga bentuk yang dikenali secara eksplisit: "Terima kasih", "Maaf", dan "Permisi". Tidak ada generalisasi ke semua fragmen sosial dan tidak ada realisasi dialog balasan.

## Pengenalan fragmen sosial perpisahan — 6.3.4 (2026-12-02)

- Parser mengenali dua konstruksi perpisahan secara eksplisit: "Sampai jumpa." dengan pasangan lemma/POS sampai/preposisi + jumpa/verba, serta "Selamat tinggal." dengan selamat/interjeksi + tinggal/verba.
- Keduanya memakai pola FRAGMEN-SOSIAL tanpa unsur S/P/O/K dan tanpa klausa rekaan. Bukti leksikal lemma/POS diteruskan sebagai metadata.
- Semantic Interpreter memetakan kedua konstruksi ke fungsi ungkapan_perpisahan. Intent tetap fragmen_sosial, sedangkan Chatbot tidak menghasilkan balasan karakter (respons=None).
- Kontrol negatif mencakup urutan terbalik, token tambahan, token unknown, dan tanda tanya. Regresi memeriksa tiga jenis fragmen sosial sebelumnya serta klausa, pertanyaan, perintah, dan permintaan.
- Seluruh lema/POS sudah tersedia di kamus: sampai/preposisi, jumpa/verba, selamat/interjeksi, tinggal/verba. Tidak ada perubahan kamus (550 lemma/12 POS) atau KB/Retrieval.
- Tes: tests/test_social_fragment.py.
- CI akhir: [46764138510](https://github.com/bronagerona/NLP-Chat/actions/runs/46764138510) — completed/success; 431 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Batas: hanya dua konstruksi perpisahan tersebut yang dikenali; belum ada generalisasi ke semua ungkapan perpisahan dan tidak ada respons karakter yang dihasilkan.

## Pewatas adjektiva terbatas pada frasa objek — 6.3.5 (2026-12-02)

- Parser menambahkan helper khusus objek: satu adjektiva boleh mengikuti kepala nomina pada posisi O setelah verba transitif yang didukung. Cakupan tidak digeneralisasi ke semua frasa nominal atau posisi subjek.
- Pola positif: "Aku beli buku baru." menghasilkan S-P-O dengan objek berisi lemma buku + baru; "Beli buku baru!" menghasilkan P-O dengan objek yang sama.
- Semantic Interpreter mempertahankan kedua lemma dalam satu peran objek nominal; Response Generator merealisasikan seluruh frasa sebagai "buku baru".
- Kontrol negatif: "Buku bagus." tetap S-P dengan bagus sebagai P; "Aku tidur baru." tetap parsial tanpa O; "Aku beli buku mayur." tetap parsial karena mayur unknown dan tidak dilewati.
- Tes baru: tests/test_nominal_object_modifier.py. Regresi Parser dan pipeline lain tetap lulus.
- CI akhir: [46764421382](https://github.com/bronagerona/NLP-Chat/actions/runs/46764421382) — completed/success; 438 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Tidak ada perubahan kamus, KB/Retrieval, bank dialog, atau template ujaran.
- Batas: hanya satu adjektiva setelah nomina pada posisi objek/perintah transitif; pewatas bertingkat, lebih dari satu adjektiva, dan frasa nominal subjek belum didukung oleh perubahan ini.

## Evaluasi ulang korpus setelah perbaikan 6.3 — 6.4.1–6.4.4 (2026-12-02)

- Replay ulang mencakup 9/9 sesi dan 22/22 giliran; setiap sesi memakai instance Chatbot baru. Status Parser dan Semantic Interpreter cocok dengan label korpus yang diperbarui pada seluruh 22 giliran.
- Tes perbandingan terhadap artefak baseline 5.5 memastikan 21 record tidak berubah. Satu perubahan yang diharapkan adalah gold_016 ("Terima kasih."): status Parser cocok, semantik lengkap, intent fragmen_sosial, fungsi ujaran ungkapan_terima_kasih, status dikenali_tanpa_respons, dan respons null.
- State referen/topik pada gold_016 tetap null; pesan sosial tetap memutus kesinambungan referen lama. Tidak ada perubahan tak terduga pada 21 record lain.
- Artefak baseline lama dipertahankan: tests/data/hasil_evaluasi_respons_v2.json. Artefak baru: tests/data/hasil_evaluasi_respons_v2_setelah_6_3.json (22 record, 9 sesi, provenance CI dan commit tercatat).
- Tinjauan tiga kriteria gold_016: tidak_mengarang_klausa_atau_predikat tetap terpenuhi; kriteria pengakuan tanggapan kini dipenuhi pada tingkat metadata pengenalan, tetapi tidak dihitung sebagai dialog lisan karena respons null; tidak_mewariskan_rujukan_lama_tanpa_bukti tetap terpenuhi.
- Seluruh 68 kriteria dan anotasi gold draf dipertahankan. Skor 5.5 tidak dihitung ulang karena perubahan rubric/anotasi belum disahkan dan respons null tidak boleh dianggap dialog berhasil. Skor lama tetap baseline historis, bukan hasil pasca-6.3.
- gold_004 (OOV mayur), gold_006 (referen ambigu), gold_014 (state dua kandidat), dan gold_021 (klarifikasi setelah referen terputus) tidak berubah dan tetap menjadi gap.
- CI: [46764805732](https://github.com/bronagerona/NLP-Chat/actions/runs/46764805732) — completed/success; 439 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Batas: evaluasi ini membuktikan tidak ada regresi pada 21 record dan perubahan terarah pada satu record; bukan bukti naturalness atau percakapan bebas. Tidak ada skor gabungan.

## Audit kontrak input/output antar-modul — 7.1.1–7.1.5 (2026-12-02)

- Audit baca-saja menelusuri Tokenizer, Normalizer, Lexical Analyzer, Morphological Analyzer, Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Response Generator, Chatbot, loader kamus, dan Chat Interface.
- Alur aktual: Chatbot → parse_teks (Tokenizer → Normalizer → Lexical → Morphology → Parser) → Semantic Interpreter → Intent Recognition → Dialog Manager → Response Generator. Intent Recognition melakukan tokenisasi/normalisasi ulang secara mandiri dari teks asli.
- Peta input/output, field yang dikonsumsi, dan status tiap lapisan didokumentasikan. Status leksikal, morfologi, Parser, semantik, intent, dialog, dan respons memiliki arti lapisan yang berbeda; tidak boleh dipaksa menjadi satu status global.
- Temuan prioritas: (1) envelope Chatbot untuk input kosong hanya berisi respons/status, tidak konsisten dengan hasil normal; (2) frame Parser/semantik dan detail hasil Dialog Manager tidak diekspos melalui Chatbot.kirim untuk konsumsi world state game; (3) record kamus dan proyeksi lemma/POS dimuat melalui dua pembacaan terpisah, dan injeksi kamus custom tidak menyuntikkan record semantik yang sepadan.
- Temuan tambahan: validasi nested belum seragam; zip lemma/POS dapat memotong pasangan malformed tanpa error; Dialog Manager menyalin frame secara dangkal; Intent Recognition mengulang tokenisasi/normalisasi; Chat Interface hanya menangkap TypeError, ValueError, dan KeyError.
- Laporan lengkap: docs/AUDIT_KONTRAK_INPUT_OUTPUT_V2.md. Prioritas perbaikan dicatat sebagai rekomendasi audit, belum mengubah runtime.
- Tidak ada perubahan kode runtime, kamus, KB/Retrieval, atau alur dialog. Kamus tetap 550 lemma/12 POS.

## Audit isolasi runtime dari KB/Retrieval dan dialog tetap — 7.2.1–7.2.4 (2026-12-02)

- Jalur aktif Chatbot ditelusuri dari Chatbot → Parser pipeline → Semantic Interpreter → Intent Recognition → Dialog Manager → Response Generator. Tidak ditemukan import/pemanggilan KB/Retrieval pada modul runtime aktif.
- File data/knowledge_base.json, src/knowledge_base.py, dan src/knowledge_retrieval.py tetap ada sebagai komponen legacy terpisah; tesnya berdiri sendiri dan tidak menjadi dependency Chatbot.
- Bukti tes: AST import guard pada tests/test_chatbot.py; pertanyaan umum/proyek tidak mengambil jawaban dari KB; sapaan dan perintah dibentuk dari bukti/frame; fragmen sosial menghasilkan metadata dan respons null, bukan kalimat fallback seperti "Sama-sama!".
- Tidak ditemukan bank dialog atau pemilihan template balasan karakter. Namun Response Generator masih memiliki awalan teknis tetap untuk pernyataan/negasi/larangan dan kalimat klarifikasi. Pesan input kosong, pesan error, reset, dan penutup terminal juga tetap. Semua itu diklasifikasikan sebagai pesan/scaffolding sistem, bukan dialog karakter; tidak boleh dipakai sebagai ujaran karakter dalam game.
- Laporan: docs/AUDIT_ISOLASI_RUNTIME_KB_DIALOG_V2.md.
- Batas bukti: tes AST yang ada memeriksa modul runtime utama; audit melengkapi dengan inspeksi modul lain dan dependensi aktif, tetapi belum menambahkan tes otomatis untuk seluruh transitive import graph.
- Tidak ada perubahan runtime, kamus, KB/Retrieval, atau dialog tetap. Kamus tetap 550 lemma/12 POS.

## Penguatan fallback, input kosong, dan exception — 7.3.1–7.3.5 (2026-12-02)

- Chatbot.kirim kini mengembalikan envelope tujuh field yang sama untuk input kosong dan jalur normal: respons, status, intent, fungsi_ujaran, parser, semantik, giliran. Pada input kosong, field analisis yang belum dijalankan bernilai null dan giliran tetap pada nomor saat ini.
- Parameter variasi_realisasi divalidasi di awal Chatbot.kirim sebelum Parser atau Dialog Manager dijalankan. Nilai 2, -1, boolean, dan string ditolak dengan ValueError; state konteks tidak berubah.
- Chat Interface menangani TypeError dan ValueError sebagai kesalahan input/parameter yang diharapkan. KeyError tidak lagi ditelan sebagai kesalahan pesan karena dapat menunjukkan field internal yang hilang.
- Regresi memastikan unknown/OOV dan hasil parsial tetap meminta klarifikasi teknis, pertanyaan tanpa fakta tidak mengarang jawaban, dan fragmen sosial tetap menghasilkan metadata dengan respons null. Tidak ada fallback dialog karakter atau KB/Retrieval.
- Tes diperbarui di tests/test_chatbot.py; seluruh suite CI [46765830457](https://github.com/bronagerona/NLP-Chat/actions/runs/46765830457) — completed/success; 442 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Batas: pesan input kosong masih berupa pesan sistem tetap untuk terminal/UI; tidak boleh dipakai sebagai dialog karakter. Audit tidak mengubah strategi klarifikasi teknis yang ada.
- Tidak ada perubahan kamus, KB/Retrieval, bank dialog, atau template ujaran karakter.

## Uji end-to-end lintas lapisan — 7.4.1–7.4.5 (2026-12-02)

- Tes baru: tests/test_pipeline_end_to_end_v2.py; seluruh skenario melewati Chatbot, bukan hanya pemanggilan Parser/Semantic secara terpisah.
- Matriks skenario:
  - "Aku nggak membaca buku!" — variasi negasi dinormalisasi, bentuk berimbuhan direduksi ke lemma, Parser S-P-O, semantik negatif, respons mempertahankan negasi dan objek.
  - "Aku beli buku baru." — frasa objek nomina + satu adjektiva dipertahankan sebagai O dan direalisasikan utuh.
  - "Tolong baca buku!" — perintah/permintaan dikenali sebagai fungsi ujaran permintaan.
  - "Mengapa kamu tidur?" — pertanyaan dikenali; informasi jawaban dinyatakan belum tersedia, tanpa mengarang fakta.
  - "Maaf." — fragmen sosial dikenali sebagai ungkapan_permintaan_maaf dengan respons null, bukan balasan tetap.
  - "Aku makan mayur." — token OOV menghasilkan Parser/semantik parsial dan klarifikasi, bukan klaim pemahaman.
  - Multi-giliran: rujukan "Dia" terselesaikan ke "Anak" ketika ada satu referen aktif; "Terima kasih" memutus referen; giliran berikutnya tidak mewarisi referen lama.
  - Sesi baru tidak mewarisi state sesi sebelumnya.
- Lemma contoh diverifikasi tersedia di kamus; tidak ada perubahan kamus atau KB/Retrieval.
- CI: [46766059450](https://github.com/bronagerona/NLP-Chat/actions/runs/46766059450) — completed/success; 449 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Batas: pengujian membuktikan integrasi modul dan konsistensi status/frame/respons teknis pada skenario terpilih, bukan naturalness atau percakapan bebas. Respons sosial tetap null; output teknis tidak boleh dianggap dialog karakter.

## Matriks skenario kehidupan sehari-hari untuk Termux — 8.1.1 (2026-12-02)

- Disusun 10 situasi uji untuk konteks simulasi suami-istri: pembukaan, rutinitas, pertanyaan/tanggapan, permintaan, perubahan topik, kesinambungan referen, salah paham/klarifikasi, fragmen sosial, multi-giliran, dan unknown/OOV/fakta tidak tersedia.
- Matriks menetapkan situasi, fokus percakapan, dan observasi; tidak menetapkan kalimat yang harus diucapkan, skrip, bank dialog, atau respons target.
- Batas eksplisit: Termux menguji satu pipeline per sesi dan peran pembicara dicatat manual; identitas dua karakter, konteks dunia, aktivitas, dan dialog otonom belum diintegrasikan.
- Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md). Ini rancangan skenario, bukan bukti hasil uji percakapan interaktif.
- Tidak ada perubahan runtime, kamus (550 lemma/12 POS), KB/Retrieval, atau komponen game.

## Evaluasi hasil uji Termux dan audit awal jalur respons — 8.3.1 (2026-12-02)

Tambahan keluaran interaktif yang dilaporkan pengguna:
- `Tolong baca buku!` → `tolong baca buku.` — teks perintah hanya dipantulkan; belum ada tanggapan atau jawaban alami.
- Pada pengujian lanjutan, `Aku duduk di rumah.` → `Saya menangkap informasi berikut: Buku duduk di rumah.` — subjek berubah dari `Aku` menjadi `Buku`, menunjukkan kesalahan pada hasil pemahaman/realisasi yang perlu dilokalisasi. Ini berbeda dari keluaran sebelumnya untuk kalimat yang sama, yang mempertahankan `Aku`; kedua hasil dicatat apa adanya.
- `Di mana aku duduk?` → `Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan lokasi terkait duduk; jawabannya tidak dapat dipastikan dari konteks saat ini.` — sistem tidak memakai fakta lokasi dari giliran sebelumnya untuk menjawab.

Audit baca-saja awal terhadap `src/chatbot.py`, `src/response_generator.py`, `src/dialog_manager.py`, dan `src/semantic_interpreter.py`:
- `Chatbot.kirim` mengalirkan hasil Parser → Semantic Interpreter → Intent Recognition → Dialog Manager → Response Generator; keluaran publik hanya memuat respons, status, intent/fungsi ujaran, status Parser/semantik, dan nomor giliran. Frame lengkap serta alasan tiap lapisan tidak diekspos pada hasil publik.
- `Response Generator._bentuk_isi` saat ini merealisasikan pernyataan sebagai konfirmasi seperti “Saya menangkap informasi berikut: …”, bukan membentuk tanggapan karakter terhadap isi pernyataan.
- Cabang pertanyaan membentuk abstention “Informasi untuk menjawabnya belum tersedia…”; tidak ada langkah memilih fakta jawaban dari riwayat atau sumber fakta karakter/dunia.
- `Dialog Manager` menyimpan riwayat teks dan status semantik, serta konteks topik/referen terbatas. `konteks_terkait` untuk pertanyaan eliptis hanya membawa topik dan pelaku; tidak menyediakan fakta predikat/keterangan sebelumnya sebagai basis jawaban. Karena itu, lokasi `di rumah` tidak tersedia bagi generator sebagai fakta jawaban melalui kontrak yang terlihat di kode ini.
- Cabang perintah merealisasikan ulang klausa dari frame semantik; hasil Termux `tolong baca buku.` konsisten dengan pemantulan bentuk perintah, bukan jawaban atau tindak lanjut karakter.
- Klarifikasi dan abstention memang merupakan jalur eksplisit generator. Sapaan memiliki jalur khusus yang membentuk teks dari bukti sapaan. Fragmen sosial menghasilkan respons null.
- Ini temuan awal dari pembacaan kode, bukan penetapan akar kesalahan perubahan `Aku` menjadi `Buku`; untuk itu masih diperlukan penelusuran keluaran Tokenizer/Lexical/Morphology/Parser pada input terkait.
- Tidak ada kode, kamus, KB/Retrieval, atau game yang diubah.

Penilaian:
- 8.3.1: **GAGAL untuk kemampuan percakapan alami yang diharapkan; checklist tetap belum dicentang.** Hasil interaktif menunjukkan mirroring, konfirmasi analisis, klarifikasi, abstention, kesalahan pengenalan, dan kegagalan penggunaan konteks.
- Audit jalur respons: **temuan awal**, belum audit lengkap seluruh cabang dan tes. Tahap berikutnya adalah menelusuri contoh konkret melalui hasil tiap lapisan dan tes terkait sebelum merancang perubahan.
- Batas: bukti Termux berasal dari keluaran yang dilaporkan pengguna; metadata perangkat/Python/CI dan status internal per lapisan belum lengkap.

## Kondisi dan kriteria penilaian skenario Termux — 8.1.2 (2026-12-02)

- Untuk 10 skenario TERMUX-01–10 ditetapkan kondisi awal, tujuan uji, observasi lulus, dan indikator gagal.
- Sesi baru memakai instance baru; kesinambungan hanya diuji dalam giliran sesi yang sama. Kondisi simulasi rumah tangga dicatat sebagai konteks tester, bukan dianggap sebagai world state yang sudah terintegrasi.
- Kriteria menilai Parser, semantik, intent/fungsi ujaran, konteks/referen, dan realisasi secara terpisah. Pengenalan fragmen sosial dengan respons null hanya lulus pada pengenalan, bukan keberhasilan dialog.
- Unknown, parsial, klarifikasi, dan fakta tidak tersedia dinilai sesuai tujuan penanganan aman; tidak dipaksa menjadi sukses penuh atau kegagalan tanpa melihat bukti.
- Dokumen diperbarui: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md), bagian “Kondisi awal, tujuan, dan observasi lulus/gagal”.
- Ini masih rancangan protokol. Belum ada klaim hasil uji interaktif Termux dan tidak ada perubahan runtime/kamus/KB/Retrieval.

## Pemetaan lapisan pipeline untuk skenario Termux — 8.1.3 (2026-12-02)

- Sepuluh skenario TERMUX-01–10 dipetakan ke Tokenizer/Normalizer, Lexical Analyzer, Morphological Analyzer, Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Response Generator.
- Kategori kegagalan didefinisikan terpisah: tokenisasi/normalisasi, leksikal, morfologi, sintaksis, semantik, intent, konteks, realisasi, dan kontrak/integrasi.
- Pemetaan adalah panduan observasi, bukan klaim bahwa penyebab kegagalan sudah diketahui. Penyebab harus ditetapkan dari bukti aktual tiap lapisan; satu kegagalan dapat melibatkan beberapa lapisan.
- Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md), bagian “Pemetaan skenario ke lapisan pipeline”.
- Belum ada pengujian interaktif atau perubahan runtime/kamus/KB/Retrieval.

## Batas dan protokol interaktif Termux — 8.1.4 (2026-12-02)

- Pelaksanaan Termux mensyaratkan CI kode terkait sukses; Termux hanya untuk menjalankan dan memasukkan ujaran bebas, bukan mengedit, memperbaiki, atau commit repository.
- Protokol mengharuskan sesi terpisah, pencatatan commit/perangkat/Python/CI/ID skenario/input/output/status lapisan, dan penyimpanan output null/parsial/unknown apa adanya.
- Bila ditemukan bug, perbaikan kembali ke GitHub dengan checklist dan kriteria penerimaan; uji interaktif diulang setelah CI kode lulus.
- Batas: belum ada dua karakter otonom, integrasi world state, identitas karakter/sesi game, atau penilaian naturalness otomatis. Skenario Termux belum membuktikan kesiapan percakapan bebas panjang.
- Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md), bagian “Batas pelaksanaan pengujian interaktif Termux”.
- Belum ada pengujian interaktif aktual atau perubahan runtime/kamus/KB/Retrieval.

## Audit entry point percakapan Termux — 8.2.1 (2026-12-02)

- Jalur percakapan yang benar adalah `python -m src.chat_interface`, yang memanggil `jalankan()` dan membuat satu sesi `Chatbot`.
- `python main.py` bukan runner percakapan: ia hanya menjalankan Tokenizer, Normalizer, Lexical Analyzer, dan Morphological Analyzer untuk diagnostik.
- Antarmuka percakapan mendukung input bebas, `reset`, `keluar`, EOF, dan Ctrl+C. Tes terkait ada di `tests/test_chatbot.py`.
- Audit berdasarkan kode/tes repository; belum merupakan bukti aplikasi sudah dijalankan di perangkat Termux.
- Laporan/runbook: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md). Tidak ada perubahan runtime/kamus/KB/Retrieval.

## Prasyarat Python dan dependensi Termux — 8.2.2 (2026-12-02)

- Workflow CI memakai Python 3.12 sebagai baseline. Runner runtime memakai standard library dan modul internal repository; tidak ada `requirements.txt` atau `pyproject.toml` yang mendeklarasikan dependency pihak ketiga.
- Data runtime wajib mencakup `data/kamus.json`; perintah harus dijalankan dari root repository agar import dan path data terselesaikan.
- Persiapan Termux: `pkg update`, `pkg install git python`; verifikasi `python --version`, `git --version`, direktori kerja, dan keberadaan kamus.
- Versi Python Termux harus dicatat terpisah; selain baseline CI 3.12 belum diverifikasi oleh workflow.
- Dokumen: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.2. Tidak ada dependency/runtime/kamus yang diubah.

## Langkah sesi interaktif Termux — 8.2.3 (2026-12-02)

- Runbook mencakup clone atau masuk ke repository yang sudah ada, verifikasi working tree/commit/Python, sinkronisasi fast-forward, dan peluncuran runner percakapan dari root repository.
- Perintah runner: `python -m src.chat_interface`; `reset` memulai ulang konteks, `keluar`/Ctrl+C/EOF mengakhiri sesi. Input kosong tidak menambah giliran.
- Pemberitahuan reset/input kosong/penutup dan metadata fragmen sosial dibedakan dari dialog karakter; tidak boleh dipakai sebagai fallback game.
- Dokumen: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.3. Ini instruksi berdasarkan kode aktual; belum dieksekusi pada perangkat Termux.

## Gerbang CI dan pencatatan uji perangkat Termux — 8.2.4 (2026-12-02)

- Runbook mensyaratkan workflow **NLP-Chat checks** sukses untuk commit kode yang diuji; SHA pada Termux harus dicocokkan dengan SHA CI. CI dokumentasi tidak menggantikan CI kode.
- Metadata sesi mencakup SHA/URL CI, tanggal, versi Android/Termux/Python/Git, arsitektur bila tersedia, ID skenario/sesi/giliran, input/output aktual, status pipeline, konteks, dan gangguan perangkat.
- Tidak menetapkan minimum RAM/storage/Android atau durasi sesi tanpa pengukuran. Internet dibutuhkan untuk clone/pull dan akses GitHub; runtime yang diaudit tidak menggunakan jaringan untuk memproses input.
- Proses yang terputus harus ditandai terganggu dan diulang sebagai sesi baru; jangan menggabungkan konteks dua proses.
- Dokumen: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.4. Belum ada hasil uji perangkat nyata.

## Verifikasi runbook Termux terhadap kode dan tes — 8.2.5 (2026-12-02)

- Jalur runner, reset, keluar, EOF, input kosong, dan fragmen sosial dibandingkan langsung dengan `src/chat_interface.py`, `src/chatbot.py`, dan tes antarmuka.
- Perintah `python -m src.chat_interface` sesuai blok entry point; `python main.py` tetap hanya diagnostik morfologi.
- Tes otomatis mencakup beberapa pesan, reset, keluar, EOF, input kosong, error input, dan fragmen sosial. KeyboardInterrupt diverifikasi dari handler kode, belum dari uji perangkat.
- CI kode terkait pipeline/antarmuka: [46766059450](https://github.com/bronagerona/NLP-Chat/actions/runs/46766059450) — sukses, 449 tes lulus, validasi kamus 550 lemma/12 POS.
- Kesimpulan: runbook konsisten dengan kode dan tes repository; kompatibilitas perangkat Termux nyata belum diklaim.
- Panduan lengkap: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.5.

## Uji interaktif awal Termux — 8.3.1 (2026-12-02, hasil parsial)

- Sesi dijalankan melalui `python -m src.chat_interface` pada repository lokal yang melaporkan `HEAD` dan `origin/main` sama-sama di commit `528103d`. `git status -sb` menunjukkan hanya direktori cache Python tak terlacak (`__pycache__/` dan `src/__pycache__/`); tidak ada perubahan file terlacak yang terlihat.
- Urutan uji utama dan keluaran aktual:
  1. `Halo.` → `Halo.` — sapaan dikenali dan respons sapaan dihasilkan.
  2. `Aku makan nasi.` → `Saya menangkap informasi berikut: Aku makan nasi.` — pernyataan diterima; keluaran merupakan konfirmasi informasi, belum bukti jawaban percakapan alami.
  3. `Kamu makan apa?` → `Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.` — pertanyaan diproses dan sistem abstain; tidak ada jawaban faktual karena fakta yang diperlukan tidak tersedia.
  4. `Aku duduk di rumah.` → `Saya menangkap informasi berikut: Aku duduk di rumah.` — pernyataan diterima; belum membuktikan penggunaan konteks lintas giliran.
  5. `Ayo makan nasi.` dan pengulangan `Ayo makan nasi` → `Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?` — ajakan gagal dipahami pada kedua variasi tanda baca.
- Uji eksploratif tambahan dalam sesi yang sama:
  - `Kamu siapa?`, `Apa itu NLP?`, dan `Kenapa kamu tolol?` menghasilkan klarifikasi bahwa pelaku dan/atau tindakan/keadaan belum dikenali.
  - `Aku pergi ke rumah.`, `Aku marah.`, `Aku suka kamu.`, `Kamu jelek.`, dan `Kamu harus menerima.` menghasilkan konfirmasi informasi yang ditangkap; ini belum dinilai sebagai jawaban alami.
  - `Aku marah sama kamu.`, `Dia suka minum.`, dan `Dia suka memakan.` menghasilkan permintaan klarifikasi karena bagian makna belum jelas.
  - `Kapan kamu datang?`, `Kapan kamu makan?`, dan `Mengapa makan enak?` dikenali sebagai pertanyaan waktu/alasan, tetapi dijawab dengan abstention karena informasi jawaban tidak tersedia.
- Kesimpulan sementara: pipeline menunjukkan pengenalan/analisis pada sebagian input, klarifikasi pada input yang belum terurai, dan abstention pada pertanyaan tanpa fakta. Dalam sesi ini belum terlihat kemampuan menjawab alami berbasis konteks; konfirmasi analisis tidak dihitung sebagai jawaban karakter. Ajakan `Ayo makan nasi` merupakan kegagalan yang perlu dilokalisasi melalui bukti tiap lapisan, bukan langsung diasumsikan sebagai bug kamus atau Parser.
- Status 8.3.1: **belum lulus**. Hasil ini parsial dan belum memenuhi cakupan lengkap kriteria (termasuk permintaan, pemetaan status lapisan, dan pencatatan metadata perangkat/Python/CI secara lengkap). Jangan centang checklist 8.3.1.
- Batas bukti: transcript disalin dari keluaran yang dilaporkan pengguna; status internal tiap lapisan belum dikumpulkan dari runtime. Commit yang dilaporkan lokal adalah `528103d`; SHA penuh, versi Python/Termux/Android, dan tautan CI kode yang cocok dengan commit tersebut belum diverifikasi dalam catatan sesi ini. Tidak ada perubahan runtime, kamus (550 lemma/12 POS), KB/Retrieval, atau game.


## Keputusan urutan pengembangan Answer Tool

Pengembangan Natural Answer Generation (butir 8.6 Checklist V2) didahulukan sebelum pengujian percakapan interaktif menyeluruh (butir 8.3). Pengujian lanjutan akan memakai kosakata yang memang tercakup dalam `data/kamus.json` (550 lemma/12 POS). Keterbatasan kosakata tidak otomatis dinilai sebagai kegagalan pipeline.

Keputusan arsitektur: Answer Tool dibuat sebagai komponen baru yang terpisah untuk menyusun jawaban secara dinamis berdasarkan hasil pemahaman NLP, konteks, dan fakta yang tersedia. Response Generator yang sudah ada dipertahankan sebagai pengelola hasil respons dan titik integrasi. Tidak ada perubahan runtime pada commit dokumentasi ini; butir audit/desain Answer Tool tetap harus diselesaikan sebelum implementasi.


## Audit jalur jawaban untuk Answer Tool — 8.6.1 (2026-12-02)

Audit baca-saja terhadap `src/chatbot.py`, `src/response_generator.py`, `src/dialog_manager.py`, `src/semantic_interpreter.py`, `tests/test_response_generator.py`, dan `tests/test_chatbot.py`.

- Alur aktual: Chatbot menjalankan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, lalu Response Generator. Response Generator menerima hasil intent, frame semantik, hasil dialog, dan variasi realisasi. Hasil publik Chatbot tidak mengekspos frame lengkap, bukti, atau provenance.
- Sapaan: cabang khusus membentuk teks dari token bukti sapaan yang dikenali; ini bukan mekanisme jawaban umum.
- Pernyataan: `_bentuk_isi` merealisasikan klausa dari frame, tetapi menambahkan awalan konfirmasi tetap seperti “Saya menangkap informasi berikut”. Tes memverifikasi realisasi frame, bukan tanggapan karakter.
- Pertanyaan: cabang pertanyaan menyatakan informasi belum tersedia. Tidak ada pencarian fakta jawaban dari riwayat; target pertanyaan dan topik hanya dipakai untuk menjelaskan hal yang belum tersedia.
- Perintah/permintaan: klausa dibentuk ulang dari frame. Contoh `Tolong baca buku!` menghasilkan `tolong baca buku.`; ini pemantulan perintah, bukan jawaban terhadap permintaan.
- Klarifikasi: frame tidak lengkap atau tidak dapat direalisasikan masuk ke jalur klarifikasi teknis. Jalur ini bukan dialog karakter.
- Fragmen sosial: dikenali sebagai metadata fungsi sosial dan menghasilkan respons `null`; tidak ada balasan sosial siap pakai.
- Konteks: Dialog Manager menyimpan riwayat teks, status semantik, referen aktif, dan topik aktif. Konteks terkait untuk pertanyaan eliptis belum membawa proposisi/fakta lengkap (misalnya predikat beserta keterangan lokasi) untuk dipakai menjawab. Karena itu, pertanyaan lokasi setelah pernyataan lokasi tidak dapat dijawab dari kontrak saat ini.
- Pemetaan hasil Termux: sapaan masuk cabang sapaan; pernyataan masuk realisasi klausa dengan awalan konfirmasi; pertanyaan masuk abstention; perintah masuk realisasi ulang perintah; ujaran yang tidak lengkap masuk klarifikasi. Keluaran yang berubah dari “Aku” menjadi “Buku” tidak dapat ditetapkan sebagai kesalahan Response Generator saja: generator merealisasikan frame yang diterimanya. Akar perubahan itu belum dilokalisasi pada lapisan sebelumnya dan bukan bagian yang disimpulkan oleh audit ini.
- Tes yang ada menguji realisasi frame, validasi, klarifikasi, abstention, resolusi referen terbatas, dan isolasi sesi. Belum ada tes yang membuktikan jawaban alami berbasis fakta percakapan.
- Kesimpulan: Response Generator saat ini adalah realisator/manager respons teknis, belum Natural Answer Generator. Answer Tool perlu dibangun terpisah untuk membentuk isi jawaban dari frame semantik dan fakta yang tersedia; Response Generator tetap menjadi titik integrasi/pengelola keluaran.
- Batas: audit tidak mengubah runtime, kamus, KB/Retrieval, atau game. Tidak ada klaim bahwa seluruh pipeline NLP sudah bebas bug. Kamus tetap 550 lemma/12 POS.



## Kebutuhan dan cakupan Natural Answer Generation — 8.6.2 (2026-12-02)

Keputusan kebutuhan:
- Answer Tool harus memahami kandungan semantik ujaran, bukan sekadar mengklasifikasikan bentuk/intent lalu memilih jenis balasan.
- Frame semantik dan konteks percakapan menjadi dasar untuk menentukan informasi yang diminta atau dibutuhkan. Intent/fungsi ujaran hanya bukti interpretasi, bukan pemilih respons.
- Tool menghubungkan relasi semantik dalam pertanyaan dengan fakta yang tersedia di konteks, termasuk ketika susunan kalimat pertanyaan berbeda dari susunan pernyataan sumber fakta.
- Dari fakta yang relevan, tool membentuk proposisi/isi jawaban baru, lalu merealisasikannya secara dinamis dalam bahasa. Isi dan struktur bahasa harus berasal dari makna serta relasi yang dipahami, bukan dari string jawaban yang sudah disiapkan.

Contoh kemampuan yang menjadi sasaran desain:
- Giliran 1: “Aku duduk di rumah.”
- Giliran 2: “Di mana aku duduk?”
- Jika frame dan konteks benar-benar mempertahankan pelaku, predikat, dan keterangan lokasi, Answer Tool menghubungkan target lokasi dengan fakta “di rumah” dan membentuk jawaban yang menyampaikan lokasi tersebut. Jawaban tidak boleh muncul hanya karena sistem mendeteksi bentuk “di mana”; harus ada fakta yang mendukung relasi yang ditanyakan.

Batas dan kebijakan:
- Hanya makna yang berhasil dipahami pipeline dan fakta yang benar-benar tersedia yang boleh digunakan.
- Informasi parsial hanya boleh dijawab pada bagian yang didukung; cakupan jawaban harus dibatasi secara jujur.
- Jika relasi atau rujukan yang diperlukan benar-benar ambigu, sistem meminta klarifikasi yang terarah. Jika fakta tidak tersedia, sistem menyatakan keterbatasan/abstention, bukan menebak.
- Klarifikasi dan abstention adalah penanganan batas informasi, bukan pengganti rutin untuk menjawab dan bukan dialog karakter siap pakai.
- Tidak ada template, bank dialog, skrip, pasangan intent→kalimat, atau fallback ujaran siap pakai untuk ucapan karakter.
- Tidak mengasumsikan Knowledge Base/Retrieval, LLM, layanan eksternal, atau teknologi tertentu. KB/Retrieval tetap di luar runtime.
- Kamus tidak berubah: tetap 550 lemma/12 POS, satu POS dan satu makna utama per lemma.

Pembagian tanggung jawab:
- Answer Tool: menerima representasi semantik dan konteks/fakta yang sah; menemukan fakta pendukung; membentuk proposisi isi jawaban; menghasilkan realisasi bahasa dinamis beserta status dan dasar faktanya.
- Response Generator: tetap menjadi pengelola hasil respons dan titik integrasi. Ia menerima hasil Answer Tool serta menjaga pemisahan jawaban karakter dari status/metadata teknis; bukan mesin pemilih template.
- Pipeline NLP yang sudah ada dipertahankan. Kebutuhan yang belum dapat dipenuhi oleh kontrak frame/konteks saat ini dicatat sebagai gap untuk desain kontrak berikutnya, bukan ditutup dengan fakta rekaan.

Status 8.6.2: **selesai pada tingkat kebutuhan dan cakupan desain**. Kriteria 8.6.2 pada checklist telah dipenuhi oleh keputusan di atas. Ini bukan bukti implementasi atau kualitas jawaban; tidak ada kode/runtime, kamus, KB/Retrieval, maupun game yang diubah. Langkah berikutnya sesuai antrean tunggal adalah 8.6.3: menetapkan kontrak input Answer Tool.


## Kontrak input Answer Tool — 8.6.3 (2026-12-02)

Kontrak ditetapkan sebagai snapshot data mandiri dan berversi. Answer Tool tidak menerima atau memodifikasi objek internal mutable dari Parser, Semantic Interpreter, Dialog Manager, Chatbot, maupun Response Generator. Pemanggil membentuk snapshot dari hasil yang sah dan data yang memang tersedia.

### Bentuk kontrak

```python
{
    "contract_version": "1.0",
    "current_turn": {
        "session_id": str | None,
        "turn_id": int | str | None,
        "text": str,
        "speaker": {"id": str | None, "label": str | None},
        "addressee": {"id": str | None, "label": str | None},
    },
    "interpretation": {
        "semantic_status": "lengkap" | "sebagian" | "tidak_tersedia",
        "utterance_type": str | None,
        "semantic_frame": dict | None,
        "semantic_reason": str | None,
        "parser_status": str | None,
        "speech_function": str | None,
        "intent_metadata": {
            "label": str | None,
            "status": str | None,
            "evidence": list,
        },
    },
    "dialogue_context": {
        "current_turn_number": int | None,
        "relevant_turns": [
            {
                "turn_id": int | str | None,
                "speaker": {"id": str | None, "label": str | None},
                "semantic_frame": dict | None,
                "interpretation_status": str | None,
            }
        ],
        "resolved_references": list,
    },
    "available_facts": [
        {
            "fact_id": str,
            "proposition": {
                "subject": dict | None,
                "predicate": dict | None,
                "object": dict | None,
                "complement": dict | None,
                "modifiers": list,
                "polarity": str | None,
            },
            "certainty": str,
            "source": {
                "kind": "current_message" | "conversation_history" | "caller_supplied_character_world",
                "source_id": str | None,
                "turn_id": int | str | None,
            },
        }
    ],
    "uncertainty": {
        "semantic_status": "lengkap" | "sebagian" | "tidak_tersedia",
        "unresolved_roles": list,
        "unresolved_references": list,
        "notes": list,
    },
}
```

### Aturan nilai dan validitas

- `semantic_frame` membawa struktur `makna` dari Semantic Interpreter apa adanya; Answer Tool tidak mengubah atau menebak peran yang tidak ada. `utterance_type` membawa `jenis_kalimat`. Status dan alasan semantik tetap dipertahankan.
- `speech_function` dan `intent_metadata` adalah metadata interpretasi/evidence saja. Keduanya tidak boleh menjadi selector jenis respons, template, atau kalimat.
- `speaker` dan `addressee` harus hadir sebagai slot kontrak; `id` atau `label` yang belum diketahui diisi `None`/null, bukan disimpulkan dari kata ganti atau asumsi karakter.
- `relevant_turns` hanya memuat giliran yang relevan dan benar-benar tersedia. Frame yang tidak berhasil dipahami boleh tetap dicatat dengan statusnya, tetapi tidak boleh diperlakukan sebagai fakta.
- `available_facts` boleh berupa list kosong. Setiap fakta wajib memiliki proposisi, tingkat kepastian, dan sumber eksplisit. Fakta dari riwayat hanya sah bila benar-benar dinyatakan/didukung oleh giliran sebelumnya; pertanyaan, dugaan, atau teks yang gagal dipahami tidak otomatis menjadi fakta.
- Sumber fakta dibatasi pada pesan saat ini, riwayat percakapan yang sah, dan data karakter/dunia yang secara eksplisit diberikan pemanggil. Tidak ada akses KB/Retrieval, pencarian tersembunyi, atau sumber eksternal implisit.
- Nilai yang belum diketahui direpresentasikan sebagai `None`/null atau daftar kosong sesuai jenis field. Nilai unknown tidak boleh diganti dengan tebakan. `certainty` dan `uncertainty` harus mempertahankan ketidakpastian sumber.
- Provenance melekat pada setiap fakta melalui `source`; fakta tidak boleh dipisahkan dari asalnya ketika dipilih atau digunakan untuk menyusun jawaban.
- Snapshot berisi nilai data biasa (mapping/list/nilai primitif), disalin secara mandiri dan tidak menyediakan referensi hidup ke state modul lain. Kontrak tidak mengharuskan seluruh field memiliki nilai non-null.
- `contract_version` mengidentifikasi bentuk kontrak agar perubahan berikutnya dapat diuji dan dimigrasikan secara eksplisit.

### Pemetaan terhadap implementasi saat ini dan gap

- Semantic Interpreter saat ini menyediakan `status`, `jenis_kalimat`, `makna`, dan `alasan`; ini dipetakan ke `interpretation.semantic_status`, `utterance_type`, `semantic_frame`, dan `semantic_reason`.
- Intent Recognition menyediakan `status`, `intent`, `bukti`, dan `alasan`; semuanya dipertahankan sebagai metadata, bukan aturan pemilih jawaban.
- Dialog Manager menyediakan frame yang sudah diperkaya resolusi rujukan, nomor giliran, topik, dan sebagian konteks terkait. Namun riwayatnya saat ini hanya menyimpan teks, intent, dan status semantik; proposisi lengkap per giliran belum disimpan.
- Antarmuka Chatbot saat ini hanya menerima teks dan variasi realisasi. Identitas pembicara/lawan bicara dan fakta karakter/dunia belum menjadi input eksplisit. Karena itu slot tersebut boleh null/kosong pada tahap integrasi awal dan hanya diisi bila pemanggil benar-benar menyediakannya.
- `available_facts` adalah kontrak data yang disediakan pemanggil; tahap ini tidak menetapkan sumber runtime baru atau mengaktifkan KB/Retrieval. Pembentukan/validasi fakta dan aturan konflik sumber dibahas pada 8.6.4.
- Kontrak ini mendefinisikan bentuk input, bukan algoritme pencarian fakta, kebijakan konflik, pembentukan proposisi jawaban, atau realisasi bahasa. Itu tetap menjadi tahapan berikutnya.

Status 8.6.3: **selesai pada tingkat kontrak input dan pemetaan gap**. Belum ada implementasi Answer Tool atau perubahan runtime. Tidak ada perubahan kamus (550 lemma/12 POS), KB/Retrieval, atau game.

### Kebijakan sumber fakta dan grounding — 8.6.4

#### Sumber fakta yang diizinkan
1. **Pesan saat ini:** hanya proposisi yang benar-benar berhasil dipahami. Pertanyaan, perintah, ajakan, dugaan, dan permintaan bukan fakta kejadian/keadaan hanya karena disebutkan dalam teks.
2. **Riwayat percakapan:** hanya proposisi deklaratif yang berhasil dipahami dan disimpan dengan identitas giliran serta pembicara. Teks mentah atau giliran berstatus sebagian/tidak tersedia tidak otomatis menjadi fakta.
3. **Data karakter/dunia dari pemanggil:** hanya data yang secara eksplisit diserahkan ke Answer Tool, dengan identitas entitas, atribut/relasi, nilai, provenance, dan metadata waktu/status jika relevan. Answer Tool tidak boleh mengakses sumber tersembunyi.

#### Syarat fakta yang dapat digunakan
- Fakta harus mempunyai `fact_id`, proposisi yang dapat diinterpretasikan, provenance, dan tingkat kepastian. Sumber dan asal giliran tidak boleh hilang saat fakta dipilih.
- Proposisi mempertahankan subjek, predikat, objek/pelengkap/keterangan, polaritas/negasi, dan modalitas yang memang tersedia. Jangan menghapus negasi, mengubah kemungkinan menjadi kepastian, atau mengubah keinginan/perintah menjadi kejadian.
- Fakta hanya boleh mendukung bagian pertanyaan yang relasinya cocok. Kesamaan kata/topik saja tidak cukup; peran semantik dan entitas harus cocok.
- Frame berstatus sebagian hanya boleh menyumbang bagian yang teridentifikasi dengan jelas. Peran yang belum diketahui, rujukan yang belum terselesaikan, dan hubungan yang tidak didukung tidak boleh dilengkapi dengan tebakan.
- Pertanyaan atau klaim yang belum dipahami tidak boleh dikonversi menjadi fakta. Klaim yang dipahami dapat dicatat sebagai hal yang dinyatakan pembicara, tetapi tidak otomatis menjadi fakta objektif dunia.

#### Konflik dan pembaruan
- Jangan menyelesaikan konflik hanya dengan urutan kedatangan atau memilih sumber yang dianggap paling nyaman.
- Dua pernyataan yang berbeda dapat sama-sama benar bila subjek, atribut, waktu, atau konteksnya berbeda. Pertahankan cakupan dan waktu masing-masing.
- Pernyataan eksplisit yang lebih baru dari sumber/pembicara yang sama dapat memperbarui klaim sebelumnya hanya jika jelas merujuk pada entitas dan atribut yang sama serta konteks waktunya sesuai. Catatan lama tetap dipertahankan sebagai riwayat, bukan ditulis ulang seolah tidak pernah ada.
- Data karakter/dunia hanya boleh dianggap sebagai keadaan aktual sesuai metadata otoritas, versi, dan waktu yang diberikan pemanggil. Jika data tersebut bertentangan dengan klaim percakapan, simpan sebagai dua jenis informasi berbeda (keadaan yang disediakan sistem vs hal yang dikatakan pembicara); jangan diam-diam menyatukannya.
- Jika sumber, entitas, waktu, atau otoritas tidak cukup untuk menentukan konflik, tandai konflik belum terselesaikan. Answer Tool tidak boleh memilih salah satu secara spekulatif; bila konflik itu menentukan jawaban, minta klarifikasi atau nyatakan belum dapat dipastikan.

#### Waktu, kedaluwarsa, dan ketidakpastian
- Jangan menetapkan TTL/durasi kedaluwarsa universal. Fakta stabil dan fakta yang berubah seiring waktu memerlukan perlakuan berbeda.
- Fakta temporal/dinamis (misalnya lokasi saat ini, jadwal, kondisi, kepemilikan yang dapat berubah) hanya boleh dinyatakan masih berlaku bila ada waktu pengamatan atau rentang validitas yang memadai. Tanpa itu, fakta hanya boleh disebut sebagai informasi yang pernah dinyatakan/tercatat, bukan keadaan sekarang.
- Fakta historis tetap dapat digunakan untuk pertanyaan tentang masa lalu selama waktu dan konteksnya jelas; jangan mengubahnya menjadi keadaan saat ini.
- Ketidakpastian sumber atau interpretasi harus dipertahankan. Jangan menaikkan tingkat kepastian ketika menyusun jawaban.

#### Jika fakta tidak cukup
- Jika tidak ada fakta pendukung, Answer Tool tidak menjawab substansi dengan tebakan.
- Jika hanya sebagian relasi/atribut didukung, hanya bagian itu yang boleh dijawab dengan cakupan yang jelas.
- Jika ada lebih dari satu kandidat yang sama-sama mungkin dan perbedaannya memengaruhi jawaban, minta klarifikasi terarah.
- Jika konflik atau waktu membuat jawaban tidak dapat dipastikan, nyatakan keterbatasan informasi atau minta klarifikasi; jangan menyembunyikan konflik.
- Aturan ini adalah kebijakan grounding, bukan daftar kalimat respons. Tidak ada template, bank dialog, skrip, atau pemetaan intent ke ujaran.

#### Batas implementasi
- Dialog Manager saat ini membatasi riwayat ke 10 giliran dan menyimpan teks, intent, serta status semantik; proposisi lengkap belum disimpan. Batas riwayat itu tidak boleh disamakan dengan TTL fakta atau alasan untuk menyimpulkan fakta sudah kedaluwarsa.
- Sumber fakta karakter/dunia belum tersedia sebagai input eksplisit Chatbot. Sampai pemanggil menyediakannya, sumber tersebut kosong; jangan membuat fakta simulasi sendiri.
- Tahap ini menetapkan aturan seleksi dan penggunaan fakta. Mekanisme membangun proposisi dari frame/riwayat dan validasi konflik teknis harus dirancang/diimplementasikan pada tahapan berikutnya.
- Knowledge Base dan Retrieval tetap tidak digunakan atau diaktifkan dalam runtime percakapan.

Status 8.6.4: **selesai pada tingkat kebijakan sumber fakta dan grounding**. Ini belum merupakan implementasi atau bukti uji runtime.


## Arsitektur pembentukan jawaban komposisional — 8.6.5 (2026-12-02)

### Tujuan dan prinsip

Answer Tool membentuk jawaban dari makna pertanyaan, konteks, dan fakta yang sah. Tool tidak memilih kalimat berdasarkan label intent, jenis pertanyaan, atau kategori masukan. Label fungsi ujaran/intent hanya metadata untuk membantu interpretasi; isi jawaban ditentukan oleh relasi semantik yang diminta dan bukti yang tersedia.

Alur konseptual:

`snapshot input → interpretasi kebutuhan informasi → kumpulan fakta ter-grounding → pencocokan relasional → proposisi jawaban → realisasi bahasa → hasil + provenance`

Setiap tahap menghasilkan representasi data, bukan memilih atau mengambil kalimat siap pakai.

### Tahap A — Membaca kebutuhan informasi dari makna ujaran

1. Baca frame semantik dan status kelengkapannya dari snapshot input.
2. Identifikasi predikat/relasi yang sedang dibicarakan, entitas atau peran yang terlibat, polaritas, modalitas, aspek/waktu, kuantifikasi, serta batasan lain yang memang tersedia.
3. Jika frame merupakan pertanyaan, gunakan target pertanyaan sebagai penanda slot informasi yang belum diketahui. Target tersebut tidak menentukan bentuk kalimat jawaban dan tidak cukup untuk menghasilkan jawaban dengan sendirinya.
4. Pertahankan hubungan antarunsur. Jangan menganggap kata yang sama atau topik yang sama sebagai bukti bahwa dua proposisi memiliki relasi yang sama.
5. Jika struktur atau relasi penting belum dipahami, pertahankan status unknown/parsial; jangan melengkapinya melalui tebakan.

Keluaran tahap ini adalah representasi kebutuhan informasi: relasi yang dicari, argumen yang sudah diketahui, slot yang belum diketahui, serta batas semantik yang harus dipertahankan. Representasi ini berasal dari frame, bukan tabel intent-ke-respons.

### Tahap B — Menyusun kumpulan fakta yang boleh digunakan

1. Ambil hanya fakta dari sumber yang diizinkan pada kebijakan 8.6.4: proposisi deklaratif yang dipahami dari giliran saat ini, proposisi percakapan terdahulu yang sah, dan data karakter/dunia yang secara eksplisit diberikan pemanggil.
2. Setiap fakta mempertahankan identitas sumber, giliran/waktu bila tersedia, pembicara atau pemilik data, status kepastian, dan isi relasionalnya.
3. Pisahkan klaim pembicara dari keadaan dunia yang disuplai sebagai data otoritatif. Jangan diam-diam mengubah ucapan seseorang menjadi fakta objektif.
4. Pertahankan negasi, modalitas, waktu, kuantifikasi, dan batas cakupan. Perintah, keinginan, pertanyaan, kemungkinan, atau hipotesis tidak otomatis menjadi kejadian nyata.
5. Jangan memakai KB, Retrieval, pencarian eksternal, atau sumber yang tidak dinyatakan dalam kontrak.

Keluaran tahap ini adalah kumpulan fakta terstruktur dengan provenance, bukan kumpulan teks percakapan untuk dicari berdasarkan kemiripan kata.

### Tahap C — Mencocokkan kebutuhan informasi dengan fakta

1. Bandingkan struktur relasi pada kebutuhan informasi dengan struktur setiap fakta: predikat/relasi, entitas, peran/argumen, dan fitur semantik yang relevan.
2. Cocokkan berdasarkan kesetaraan relasional yang dapat dibuktikan, bukan urutan kata, kemiripan topik, atau kemunculan lemma yang sama.
3. Gunakan rujukan yang sudah terselesaikan hanya jika status dan provenance resolusinya sah.
4. Terapkan aturan konflik, waktu, dan pembaruan dari 8.6.4. Fakta yang berbeda konteks atau waktu tidak boleh digabungkan seolah-olah saling menyangkal; konflik yang belum terselesaikan tetap ditandai.
5. Hasil pencocokan harus menunjukkan fakta pendukung dan bagian relasi yang belum didukung. Jika tidak ada fakta yang cocok, jangan membuat nilai untuk slot yang kosong.

Keluaran tahap ini adalah bukti yang cocok, bukti yang bertentangan bila ada, slot yang masih belum terjawab, dan alasan keterbatasan yang dapat ditelusuri.

### Tahap D — Membentuk proposisi jawaban

1. Bangun representasi semantik jawaban baru dengan mengisi hanya slot yang didukung fakta.
2. Pertahankan identitas entitas, relasi/predikat, peran argumen, polaritas, modalitas, waktu, kuantifikasi, serta batas kepastian dari fakta sumber.
3. Jangan menyalin seluruh proposisi sumber secara otomatis. Ambil bagian yang menjawab kebutuhan informasi dan susun ulang relasinya menjadi proposisi jawaban.
4. Setiap bagian proposisi harus dapat ditelusuri ke satu atau lebih fakta pendukung. Jangan menambahkan sebab, niat, penilaian, detail, atau hubungan yang tidak ada dalam bukti.
5. Jika hanya sebagian slot didukung, representasikan hanya bagian tersebut beserta batas cakupannya. Jika ada beberapa kandidat yang tak dapat dibedakan dan perbedaannya mengubah jawaban, jangan memilih secara acak.

Representasi jawaban menjadi batas semantik bagi realisator. Realisator tidak boleh mengubah isi atau memperkaya fakta.

### Tahap E — Merealisasikan proposisi menjadi bahasa

1. Bentuk kata dan struktur kalimat dari proposisi jawaban, relasi antarunsur, makna leksikal yang tersedia, serta kaidah tata bahasa yang didukung sistem.
2. Pilih urutan dan konstruksi yang sesuai dengan relasi semantik; jangan mengunci semua jawaban ke satu pola subjek–predikat–objek.
3. Bentuk frasa rujukan berdasarkan entitas yang benar-benar diketahui dan konteks pembicaraan. Pertahankan negasi, modalitas, waktu, dan kuantifikasi.
4. Gunakan makna leksikal sebagai informasi semantik, bukan sebagai teks jawaban siap pakai. Bentuk permukaan harus merupakan realisasi dari proposisi, bukan penggabungan gloss kamus.
5. Jangan menggunakan template, bank dialog, skrip, kalimat baku per intent, atau pemetaan kategori masukan ke ujaran karakter.
6. Jika realisator belum mampu menyatakan proposisi secara setia, laporkan kegagalan realisasi melalui status/metadata teknis; jangan menggantinya dengan ujaran karakter rekaan.

Dengan demikian, variasi bentuk bahasa merupakan konsekuensi dari isi dan relasi proposisi, bukan pemilihan variasi kalimat yang sudah disiapkan.

### Tahap F — Mengembalikan hasil yang dapat diaudit

Hasil Answer Tool sekurang-kurangnya memuat:
- status pembentukan jawaban;
- representasi proposisi jawaban, bila berhasil dibentuk;
- bukti/fakta pendukung beserta provenance;
- bagian yang tidak terjawab atau ketidakpastian;
- hasil realisasi bahasa, atau status kegagalan realisasi.

Response Generator tetap menjadi titik integrasi dan pengelola keluaran. Ia menerima hasil Answer Tool, menjaga pemisahan antara ujaran karakter dan metadata teknis, serta tidak mengambil alih pencocokan fakta atau memilih kalimat dari intent. Answer Tool tetap komponen terpisah.

### Contoh relasional sasaran

- Giliran sumber: “Aku duduk di rumah.”
- Pertanyaan: “Di mana aku duduk?”
- Kebutuhan informasi: nilai lokasi untuk relasi duduk dengan pelaku aku.
- Fakta: pelaku = aku; predikat = duduk; lokasi = rumah; sumber = giliran pernyataan.
- Proposisi jawaban: lokasi dari peristiwa duduk yang sama adalah rumah.
- Realisasi bahasa harus menyampaikan lokasi itu secara alami. Jawaban tidak boleh muncul hanya karena ada penanda “di mana”.

Contoh ini adalah spesifikasi perilaku, bukan string jawaban yang harus ditanamkan sebagai template.

### Batas kemampuan pipeline saat ini

Audit 8.6.1 dan pemeriksaan modul menunjukkan beberapa prasyarat belum tersedia atau belum terbukti:

- Semantic Interpreter legacy menghasilkan struktur dasar pelaku/predikat/objek/pelengkap/keterangan dan target pertanyaan, tetapi belum seluruh field frame v2 serta fitur semantik terperinci tersedia konsisten pada jalur publik Chatbot.
- Dialog Manager menyimpan riwayat teks/status dan referen/topik aktif terbatas; belum menyimpan kumpulan proposisi deklaratif lengkap dengan provenance untuk dipakai sebagai fakta jawaban.
- Kontrak Chatbot saat ini belum menerima identitas pembicara/lawan bicara dan data fakta karakter/dunia secara eksplisit.
- Belum ada pencocok relasional antara kebutuhan informasi pertanyaan dan fakta percakapan.
- Response Generator saat ini merealisasikan ulang klausa sumber atau menyatakan informasi belum tersedia; ia belum membentuk proposisi jawaban baru dari fakta.
- Realisasi bahasa masih terbatas pada pola struktur tertentu dan belum membuktikan fleksibilitas urutan/konstruksi atau keluwesan percakapan.
- Belum ada bukti tes end-to-end yang menunjukkan jawaban lintas giliran dengan provenance.

Daftar ini adalah gap desain/kemampuan yang perlu ditangani bertahap, bukan klaim bahwa seluruh pipeline atau setiap modul gagal. Implementasi dan tes prototipe menjadi pekerjaan tahap berikutnya.

### Batas dan keputusan

- Tidak mengubah pipeline, kamus 550 lemma/12 POS, KB/Retrieval, atau game pada tahap desain ini.
- Tidak menetapkan LLM, layanan eksternal, atau teknologi tertentu sebagai prasyarat.
- Tidak membuat tabel intent→kalimat, tabel tipe pertanyaan→jawaban, template, bank dialog, skrip, maupun fallback ujaran karakter.
- Klarifikasi dan pemberitahuan keterbatasan tetap berupa status/hasil berdasarkan kekurangan bukti; bukan pengganti otomatis untuk setiap pertanyaan.
- Desain ini menetapkan alur komposisional. Perilaku rinci untuk fakta lengkap/parsial/ambigu/unknown/tidak tersedia ditetapkan pada 8.6.6 sebelum prototipe.

**Status 8.6.5:** rancangan arsitektur dan gap pipeline terdokumentasikan. Belum ada implementasi Answer Tool, perubahan runtime, atau bukti kualitas jawaban alami.


## Kebijakan perilaku jawaban berdasarkan kecukupan informasi — 8.6.6 (2026-12-02)

### Prinsip keputusan

Answer Tool menentukan apa yang dapat dinyatakan berdasarkan dua hal yang diperiksa terpisah:
1. **Keterpahaman:** apakah kandungan ujaran, relasi, peran, dan rujukan yang diperlukan sudah dipahami?
2. **Kecukupan bukti:** apakah fakta yang sah benar-benar mendukung informasi yang diminta?

Kegagalan pada keterpahaman tidak boleh disamarkan sebagai ketiadaan fakta. Ketiadaan fakta juga tidak boleh disamarkan sebagai kegagalan memahami pertanyaan. Status hasil menyatakan kondisi pemrosesan; status tersebut bukan pemilih kalimat atau sumber ujaran siap pakai.

### 1. Informasi lengkap dan didukung

Kondisi:
- Kebutuhan informasi dapat dipahami dengan cukup jelas.
- Fakta yang sah mendukung seluruh slot/relasi yang diperlukan.
- Tidak ada konflik material atau ketidakpastian yang menghalangi kesimpulan.
- Waktu, entitas, polaritas, modalitas, dan konteks fakta sesuai dengan cakupan pertanyaan.

Perilaku:
- Bentuk proposisi jawaban yang menjawab kebutuhan informasi, bukan sekadar mengulang pertanyaan atau pernyataan sumber.
- Realisasikan proposisi tersebut dalam bahasa yang alami dan setia pada fakta.
- Pertahankan batas waktu dan tingkat kepastian sumber. Fakta lama tidak boleh disajikan sebagai keadaan sekarang tanpa dasar validitas.
- Sertakan provenance pada keluaran terstruktur agar jawaban dapat diaudit.

Status konseptual: `jawaban_lengkap`.

### 2. Informasi parsial

Kondisi:
- Sebagian kebutuhan informasi dipahami dan didukung fakta.
- Bagian lain tidak diketahui, tidak tersedia, atau tidak dapat dipastikan.
- Bagian yang didukung tetap berguna dan dapat dinyatakan tanpa menyesatkan.

Perilaku:
- Jawab hanya bagian yang memiliki dukungan.
- Nyatakan batas cakupan secara jelas melalui isi proposisi dan realisasi bahasa; jangan memberi kesan bahwa seluruh pertanyaan telah terjawab.
- Pertahankan slot yang belum terjawab sebagai unknown/tidak tersedia, bukan mengisinya dengan asumsi.
- Jika bagian yang tersisa tidak diperlukan untuk menjawab inti pertanyaan, tidak perlu memaksa klarifikasi.
- Jika bagian yang hilang menentukan jawaban inti, ikuti kebijakan klarifikasi atau abstention sesuai penyebabnya.

Status konseptual: `jawaban_parsial`.

### 3. Ambiguitas yang memengaruhi jawaban

Ambiguitas dapat berada pada interpretasi ujaran, rujukan entitas, relasi, cakupan waktu, atau beberapa fakta/kandidat yang sama-sama sah.

Perilaku:
- Pertahankan semua analisis/kandidat yang benar-benar didukung; jangan memilih berdasarkan urutan kemunculan, frekuensi, atau preferensi tersembunyi.
- Klarifikasi hanya diperlukan bila pilihan yang berbeda akan mengubah proposisi jawaban secara material.
- Pertanyaan klarifikasi harus menargetkan tepat bagian pembeda yang belum diketahui (misalnya entitas, relasi, atau rentang waktu), bukan meminta pengguna mengulang seluruh pesan.
- Jika beberapa kandidat berbeda tetapi semuanya mendukung jawaban umum yang sama, jawab bagian bersama yang didukung tanpa meminta klarifikasi yang tidak diperlukan.
- Jika ambiguitas hanya menyentuh bagian tambahan, jawab bagian yang tidak ambigu dan batasi cakupannya.

Status konseptual: `perlu_klarifikasi` bila ambiguitas material menghalangi jawaban; bila ada bagian bersama yang didukung, keluaran dapat memuat proposisi parsial beserta kebutuhan klarifikasi untuk sisanya.

### 4. Makna atau relasi belum dipahami (unknown)

Kondisi:
- Parser/Semantic Interpreter tidak menyediakan interpretasi yang cukup untuk unsur penting.
- Predikat, peran, relasi, target informasi, atau rujukan yang diperlukan belum dapat ditentukan.
- Ketidakpastian bukan sekadar karena fakta jawaban belum ditemukan.

Perilaku:
- Jangan membentuk proposisi jawaban untuk bagian yang belum dipahami.
- Jika bagian yang tidak dipahami tidak menghalangi jawaban atas bagian lain yang jelas dan didukung, jawab bagian tersebut secara terbatas.
- Jika bagian itu esensial, minta klarifikasi yang diarahkan pada unsur yang belum dipahami.
- Jangan menebak lemma, sense, peran semantik, relasi, atau referen.
- Jangan mengubah unknown menjadi fakta hanya karena ada topik atau kata yang mirip di riwayat.

Status konseptual: `belum_dipahami` bila belum ada jawaban yang dapat dibentuk; bila klarifikasi diperlukan untuk melanjutkan, hasil interaksi dapat ditandai `perlu_klarifikasi` dengan alasan `interpretasi_belum_cukup`.

### 5. Fakta jawaban tidak tersedia

Kondisi:
- Kebutuhan informasi sudah dipahami.
- Tidak ada fakta dari sumber yang diizinkan pada 8.6.4 yang mendukung nilai yang diminta.
- Tidak ada bagian jawaban yang dapat dinyatakan secara bertanggung jawab.

Perilaku:
- Jangan mengarang atau menyimpulkan nilai dari pengetahuan umum yang tidak tersedia di input.
- Jangan meminta pengguna mengulang pertanyaan yang sudah dipahami dengan jelas.
- Nyatakan keterbatasan informasi melalui hasil yang sesuai; jika memang berguna, pengguna dapat diminta memberikan fakta yang belum tersedia, tetapi permintaan tersebut tidak boleh berubah menjadi dialog template.
- Jangan mengisi kekosongan dengan jawaban generik yang terdengar meyakinkan.

Status konseptual: `informasi_tidak_tersedia`.

### 6. Konflik fakta atau ketidakpastian waktu

Kondisi:
- Fakta yang relevan saling bertentangan dan konflik belum dapat diselesaikan menurut kebijakan 8.6.4; atau
- Fakta dinamis tidak memiliki waktu pengamatan/rentang validitas yang cukup untuk menjawab pertanyaan tentang keadaan saat ini.

Perilaku:
- Jangan memilih fakta hanya karena lebih baru, kecuali aturan pembaruan 8.6.4 benar-benar terpenuhi.
- Jangan menggabungkan dua klaim berbeda menjadi satu keadaan.
- Jika perbedaan sumber/waktu/konteks dapat diselesaikan oleh pengguna dan menentukan jawaban, minta klarifikasi yang spesifik.
- Jika tidak dapat diselesaikan dari percakapan, nyatakan bahwa keadaan belum dapat dipastikan atau bahwa informasi yang tersedia hanya mencatat keadaan pada waktu tertentu.
- Fakta historis tetap boleh digunakan untuk pertanyaan historis dengan batas waktu yang jelas.

Status konseptual: `konflik_belum_terselesaikan` atau `validitas_waktu_tidak_cukup`; keduanya tidak boleh disamakan dengan `informasi_tidak_tersedia` biasa.

### 7. Proposisi tersedia tetapi belum dapat direalisasikan

Kondisi:
- Isi jawaban dan bukti pendukung sudah terbentuk.
- Komponen realisasi bahasa belum mampu menyatakannya secara setia.

Perilaku:
- Pertahankan proposisi dan provenance sebagai hasil semantik yang berhasil.
- Laporkan kegagalan realisasi sebagai status teknis, bukan mengubah atau menghilangkan isi jawaban secara diam-diam.
- Jangan mengganti kegagalan tersebut dengan kalimat karakter yang sudah disiapkan.

Status konseptual: `gagal_realisasi`.

### Urutan pemeriksaan dan prioritas

1. Periksa apakah interpretasi kebutuhan informasi cukup. Jika tidak, tandai bagian unknown; jangan langsung menyimpulkan fakta tidak tersedia.
2. Periksa fakta yang sah, provenance, kecocokan relasional, waktu, dan konflik.
3. Bentuk jawaban lengkap bila semua informasi inti didukung.
4. Bila hanya sebagian didukung, jawab bagian tersebut jika tetap bermakna dan aman; tandai sisanya.
5. Bila beberapa penafsiran/kandidat mengubah jawaban, minta klarifikasi terarah. Jika bagian bersama tetap benar untuk semua kandidat, bagian itu boleh dijawab.
6. Bila kebutuhan informasi jelas tetapi tidak ada fakta pendukung, nyatakan informasi tidak tersedia; jangan meminta pengulangan pertanyaan.
7. Bila proposisi sudah benar tetapi realisasi gagal, laporkan status teknis dan pertahankan hasil semantiknya.

Status di atas adalah metadata hasil pemrosesan, bukan daftar jenis respons yang dipetakan ke kalimat. Kalimat klarifikasi, pembatasan, dan penjelasan keterbatasan harus dibentuk dari bagian makna/fakta yang benar-benar belum diketahui pada giliran tersebut; tidak boleh berasal dari template atau bank ujaran.

### Bentuk keluaran minimum untuk mendukung kebijakan

Keluaran Answer Tool perlu membedakan:
- status interpretasi kebutuhan informasi;
- status kecukupan bukti;
- proposisi jawaban yang didukung (bila ada);
- bagian/slot yang belum diketahui atau tidak didukung;
- kandidat atau konflik yang belum terselesaikan (bila ada);
- alasan dan provenance fakta pendukung;
- status realisasi bahasa.

Pemisahan ini mencegah satu label umum seperti “gagal” atau “perlu klarifikasi” menutupi penyebab yang berbeda. Status akhir boleh merangkum hasil, tetapi rincian status interpretasi, bukti, dan realisasi tetap dapat ditelusuri.

### Kontrol negatif dan kriteria evaluasi

Perilaku dianggap sesuai hanya jika:
- pertanyaan yang dipahami dan didukung fakta menghasilkan proposisi jawaban, bukan abstention otomatis;
- bukti parsial menghasilkan jawaban dengan cakupan terbatas, bukan klaim lengkap;
- ambiguitas yang tidak mengubah jawaban tidak memicu klarifikasi yang tidak perlu;
- ambiguitas material memicu klarifikasi terarah, bukan pemilihan kandidat secara acak;
- pertanyaan yang dipahami tanpa fakta pendukung menghasilkan status informasi tidak tersedia, bukan permintaan mengulang pertanyaan;
- makna yang belum dipahami tidak diisi dari kemiripan topik atau tebakan;
- konflik dan fakta temporal diperlakukan sesuai provenance/waktu;
- kegagalan realisasi tidak mengubah proposisi atau memunculkan ujaran karakter rekaan;
- tidak ada KB/Retrieval, template, bank dialog, skrip, atau pemetaan intent→kalimat.

### Batas tahap

Bagian ini menetapkan kebijakan perilaku dan keluaran yang diperlukan; belum mengimplementasikan algoritme atau Answer Tool, belum mengubah pipeline/kamus 550 lemma/12 POS, dan belum menjadi bukti uji kualitas percakapan. Implementasi prototipe tetap menunggu tahap 8.6.7.


## Prototipe Answer Tool terpisah — 8.6.7 (2026-12-02)

### Implementasi
- Menambahkan `src/answer_tool.py` sebagai komponen terpisah. Fungsi publik `bentuk_jawaban(snapshot)` menerima snapshot terstruktur dengan interpretasi semantik dan `available_facts`.
- Prototipe memeriksa target relasi dan predikat pada frame pertanyaan, mencocokkannya dengan predikat serta argumen/adjunct fakta, lalu membentuk proposisi jawaban baru dari nilai yang didukung.
- Fakta tanpa `fact_id` atau provenance tidak digunakan. Bukti pendukung dikembalikan bersama `fact_id`, provenance, dan certainty.
- Hasil membedakan jawaban lengkap, fakta tidak tersedia, kebutuhan klarifikasi akibat nilai yang bertentangan, interpretasi belum cukup, dan ujaran yang bukan pertanyaan informasi.
- Answer Tool hanya membentuk proposisi terstruktur; tidak menghasilkan kalimat karakter. Realisasi bahasa tetap menjadi tanggung jawab Response Generator pada tahap integrasi.
- Tidak ada pemanggilan Knowledge Base/Retrieval, tidak ada template/bank dialog, dan tidak ada pemetaan intent ke kalimat. Tidak ada perubahan kamus atau pipeline lama.

### Pengujian dan bukti
- Menambahkan `tests/test_answer_tool.py` dengan 9 tes unit.
- Cakupan: pencocokan fakta berbasis predikat/relasi, dua variasi redaksi dengan frame setara, perubahan urutan adjunct, fakta dengan predikat berbeda, tidak adanya fakta pendukung, konflik nilai, frame pertanyaan yang belum lengkap, provenance yang hilang, dan validasi tipe input.
- Commit implementasi: `3a198b8f06aedaa82b900c0d05d78a7e0104bd17`.
- Commit tes: `8c1b68329558d752bebb47e36e4407f36c71b7f5`.
- Status GitHub Actions/CI: **hijau**, dikonfirmasi pengguna pada 2026-12-02. Nomor run dan ringkasan jumlah seluruh tes tidak dicatat di percakapan ini.

### Batas yang belum diselesaikan
- Prototipe belum dipanggil oleh `chatbot.py` dan belum dihubungkan ke Response Generator atau Dialog Manager.
- Input fakta saat ini disuplai langsung melalui kontrak `available_facts`; penyimpanan proposisi percakapan lintas giliran beserta provenance belum diimplementasikan.
- Cakupan pencocokan masih prototipe awal; belum mencakup seluruh relasi, polaritas, modalitas, aspek/waktu, kuantifikasi, pembaruan fakta, dan aturan konflik lengkap dari 8.6.4–8.6.6.
- Belum ada bukti kualitas jawaban alami atau uji percakapan end-to-end. CI hijau membuktikan pemeriksaan otomatis yang dijalankan lulus, bukan bahwa kemampuan percakapan sudah lengkap.
- Audit seluruh 52 file Python sebelumnya terhenti karena batas pembacaan alat; keputusan integrasi lanjutan harus tetap mempertimbangkan keterbatasan audit tersebut.

**Status 8.6.7: selesai pada lingkup prototipe terpisah dan tes unit awal.** Tahap integrasi tetap berada pada 8.6.8 dan belum dimulai.


## Penyimpanan fakta percakapan di Dialog Manager — 8.6.8.1 (2026-12-02)

- `src/dialog_manager.py` menambahkan koleksi `fakta` pada konteks dialog dan mengembalikan salinan `fakta_tersedia` kepada pemanggil.
- Fakta hanya dibuat dari frame pernyataan yang berstatus lengkap, memiliki predikat, dan berpola positif. Fakta merepresentasikan klaim pengguna (`certainty: dinyatakan_pembicara`), bukan kebenaran objektif tentang dunia.
- Struktur fakta memuat `fact_id`, proposisi (subject, predicate, object, complement, adjuncts), provenance (sumber, giliran, teks asli), dan certainty.
- Pertanyaan, perintah, frame parsial, negasi, serta rujukan pronominal yang belum terselesaikan tidak disimpan sebagai fakta.
- Fakta dibatasi pada jendela riwayat 10 giliran dan dihapus ketika konteks di-reset.
- Tes tambahan pada `tests/test_dialog_manager.py` memeriksa fakta deklaratif, provenance, penolakan kelas masukan yang tidak aman, pronomina tak terselesaikan, batas riwayat, dan reset. `tests/test_chatbot.py` memeriksa bahwa reset juga menghapus koleksi fakta.
- Dua CI awal gagal karena tes reset Chatbot masih mengharapkan struktur konteks lama tanpa `fakta`. Ekspektasi tes diperbarui.
- **Bukti akhir:** commit `619c4763d519ab6539729be3e4f588b7a9c85bd2`; GitHub Actions run `46785619184` selesai dengan kesimpulan `success`.
- **Batas:** fakta lintas giliran kini dapat disediakan oleh Dialog Manager, tetapi Answer Tool belum dihubungkan ke jalur Chatbot. Bentuk normalisasi proposisi juga masih terbatas pada frame yang dikenali saat ini; tidak boleh dianggap mendukung semua bentuk semantik.

**Status 8.6.8.1: selesai dan CI hijau.**



## Realisasi proposisi jawaban pada Response Generator — 8.6.8.2 (2026-12-02)

### Implementasi
- `src/response_generator.py` menambahkan fungsi publik `realisasikan_jawaban(hasil_jawaban)` sebagai jalur realisasi terpisah dari `buat_respons()`.
- Fungsi menerima hasil Answer Tool secara eksplisit, memeriksa status, proposisi bertipe `jawaban`, nilai proposisi, dan evidence.
- Untuk status `jawaban_lengkap` dengan nilai yang dapat direalisasikan, fungsi membentuk frasa dari nilai tersebut dan mengembalikan status `dihasilkan`, fungsi ujaran `jawaban`, proposisi, serta evidence.
- Status selain `jawaban_lengkap` dikembalikan sebagai metadata tanpa ujaran karakter. Proposisi lengkap yang strukturnya tidak valid ditolak; nilai kosong/tidak didukung menghasilkan `gagal_realisasi` sambil mempertahankan proposisi dan evidence.
- Jalur lama Response Generator tetap dipertahankan. Fungsi baru belum dipanggil oleh Chatbot dan belum mengubah routing percakapan.
- Tidak ada KB/Retrieval, template dialog, bank ujaran, atau pemetaan intent→kalimat yang ditambahkan. Kamus tidak diubah.

### Pengujian dan bukti
- Lima tes khusus realisasi jawaban ditambahkan pada `tests/test_response_generator.py`, mencakup realisasi nilai, preservasi evidence/proposisi, status non-jawaban, validasi proposisi, dan kegagalan realisasi untuk nilai yang tidak dapat dinyatakan.
- Commit implementasi: `e52b21a8dee91acdea31866b081edbaee9144843`; GitHub Actions run [46785982680](https://github.com/bronagerona/NLP-Chat/actions/runs/46785982680) completed/success.
- Commit tes: `69b0b8f1400b4b093a89c2a3bc6431e736765763`; GitHub Actions run [46786011851](https://github.com/bronagerona/NLP-Chat/actions/runs/46786011851) completed/success.

### Batas yang belum dibuktikan
- Realisasi saat ini membentuk frasa langsung dari nilai proposisi; belum membuktikan konstruksi kalimat alami yang fleksibel untuk semua relasi semantik, urutan unsur, atau bentuk gramatikal.
- Belum ada integrasi pemanggilan Answer Tool→Response Generator pada jalur Chatbot. Karena itu, belum ada bukti jawaban faktual lintas giliran yang tampil sebagai percakapan end-to-end.
- CI hijau membuktikan tes otomatis yang tersedia lulus, bukan bahwa kualitas dialog alami sudah tercapai.

**Status 8.6.8.2: selesai pada lingkup fungsi realisasi proposisi dan tes unit. 8.6.8.3 masih menjadi pekerjaan berikutnya; induk 8.6.8 belum selesai.**



## Integrasi awal Answer Tool pada Chatbot dan validitas kalimat uji — 8.6.8.3 (2026-12-02)

### Perubahan integrasi
- `src/chatbot.py` kini meneruskan frame semantik dan `fakta_tersedia` dari Dialog Manager ke `bentuk_jawaban()` untuk pertanyaan informasi.
- Proposisi dengan status `jawaban_lengkap` diteruskan ke `realisasikan_jawaban()`; status non-jawaban tetap melalui jalur status/abstensi lama dan tidak dibuat menjadi jawaban karakter.
- Identitas pembicara sesi diteruskan ke Dialog Manager. Klaim orang pertama `aku/saya` dapat disimpan dengan `speaker_id` sesi; pronomina lain yang belum terselesaikan tetap ditolak. Klaim tetap berstatus klaim pembicara, bukan fakta objektif.
- Input kosong mempertahankan envelope keluaran yang konsisten dan tidak mengubah konteks.
- Tidak ada integrasi KB/Retrieval, dialog template, bank ujaran, atau intent→utterance mapping. Kamus tidak diubah.

### Standar kalimat uji
- Setiap lemma pada kalimat uji wajib tersedia di `data/kamus.json`.
- Kalimat wajib alami dalam bahasa Indonesia dan hubungan makna antar-giliran harus logis.
- Pasangan positif memakai entitas yang sama: "Anak tidur di rumah." → "Di mana anak tidur?" Hasil yang diuji adalah jawaban berbasis fakta "Di rumah." dengan evidence `turn-1`.
- Pasangan lintas perspektif: "Aku tidur di rumah." → "Di mana kamu tidur?" Sistem wajib menyatakan informasi tidak tersedia, karena fakta pembicara pertama tidak membuktikan lokasi lawan bicara. Sistem tidak boleh menjawab "Di rumah."
- Contoh pertanyaan waktu pada tes diganti dari "Bila kamu datang?" menjadi "Kapan kamu datang?" karena lebih alami untuk menanyakan waktu kedatangan.
- Tes yang memakai contoh tidak alami atau tidak logis tidak boleh dipertahankan hanya untuk memaksa cabang kode tertentu.

### Hasil CI dan batas
- Tes percakapan alami serta pencegahan pemindahan fakta antar-perspektif: commit `6a329f7270c809ad0da66668b5ba3c3f2f70deca`, run [46787753127](https://github.com/bronagerona/NLP-Chat/actions/runs/46787753127) completed/success.
- Penyelarasan pertanyaan waktu agar alami: commit `2cbc85086aeb9c970f34e5fe733c9cbfd3f4af67`, run [46787809782](https://github.com/bronagerona/NLP-Chat/actions/runs/46787809782) completed/success.
- Kriteria checklist untuk semua kalimat uji diperbarui pada commit `ed31ce72c94a8c0414a0edbf945528d27fdc86f4`; docs CI run [46787836092](https://github.com/bronagerona/NLP-Chat/actions/runs/46787836092) completed/success.
- CI awal menemukan lima regresi ekspektasi tes/baseline; setelah baseline status unavailable diperbarui, satu kegagalan tersisa berasal dari envelope input kosong yang belum mencantumkan field `jawaban`. Ekspektasi tes kemudian diselaraskan dengan kontrak keluaran aktual dan CI tes kembali hijau.
- **Batas:** pengujian positif saat ini membuktikan pencocokan fakta untuk entitas yang sama; pengujian lintas perspektif membuktikan fakta pembicara tidak dipindahkan ke lawan bicara. Belum membuktikan sumber fakta karakter/lawan bicara yang disuplai secara eksplisit, resolusi semua pronomina, konflik fakta lengkap, atau realisasi kalimat alami fleksibel untuk seluruh relasi.
- **Status:** 8.6.8.3 belum dicentang. Integrasi awal dan tes contoh alami telah lulus, tetapi kriteria lengkap (termasuk konflik, unknown, error, dan fakta karakter/lawan bicara) belum seluruhnya dibuktikan. Induk 8.6.8 tetap belum selesai.

## Audit dan kontrak identitas peserta per giliran — 8.6.8.3.1.1 (2026-12-02)

### Temuan audit kode aktual
- `Chatbot.__init__()` hanya menyimpan satu `speaker_id` sesi; `Chatbot.kirim()` belum menerima identitas speaker/addressee per giliran.
- `Dialog Manager` hanya menerima `speaker_id`; entri riwayat belum menyimpan identitas pembicara maupun lawan bicara.
- `Semantic Interpreter` menandai pronomina sebagai `rujukan_pronominal`, tetapi tidak mengikat `aku/saya` atau `kamu/anda` ke peserta percakapan.
- Fakta dari pernyataan `aku/saya` saat ini menyimpan lemma pronomina sebagai subjek; Answer Tool membandingkan lemma subjek sehingga belum dapat menyamakan `aku` pada satu giliran dengan `kamu` pada giliran lawan bicara.
- Tidak ada parameter eksplisit untuk fakta karakter/dunia dari pemanggil. Fakta percakapan yang tersimpan hanya klaim pembicara, bukan keadaan dunia yang otoritatif.
- Antarmuka terminal saat ini hanya satu pengguna ke sistem; dukungan peserta bergantian harus disediakan melalui API pemanggil/game, bukan diasumsikan dari teks terminal.

### Keputusan kontrak API
1. `Chatbot.kirim(teks, ..., speaker_id=None, addressee_id=None, fakta_karakter=None)` menerima identitas pada setiap giliran. Jika `speaker_id` tidak diberikan, gunakan identitas sesi lama untuk kompatibilitas. `addressee_id` yang tidak diberikan tetap unknown; jangan membuat identitas lawan bicara otomatis.
2. Setiap entri riwayat menyimpan `speaker_id` dan `addressee_id` aktual untuk giliran tersebut. Identitas harus berupa string non-kosong bila diberikan; identitas yang sama untuk speaker dan addressee ditolak sebagai konfigurasi percakapan yang tidak valid.
3. `aku/saya` mengacu pada `speaker_id` giliran saat ini; `kamu/anda` mengacu pada `addressee_id` giliran saat ini. Pengikatan hanya dilakukan bila identitas tersedia. Jika tidak, rujukan tetap belum terselesaikan. Pronomina orang ketiga tidak otomatis dipetakan ke peserta.
4. Representasi peserta yang sudah terikat memakai identitas kanonis peserta (`participant_id`), bukan menyamakan string lemma `aku` dan `kamu`. Answer Tool mencocokkan identitas peserta tersebut saat membandingkan subjek pertanyaan dengan subjek fakta.
5. `fakta_karakter` adalah daftar fakta eksternal yang diberikan pemanggil pada giliran itu, terpisah dari klaim dialog. Setiap record wajib memiliki `fact_id`, `proposition`, `provenance` dengan sumber eksplisit, dan `certainty`; metadata entitas serta waktu/masa berlaku/otoritas disertakan bila diperlukan untuk menilai cakupan dan konflik.
6. Fakta eksternal tidak disimpulkan dari teks, tidak diambil dari KB/Retrieval, dan tidak otomatis dipertahankan setelah giliran bila pemanggil tidak mengirimkannya lagi. Pemanggil/game bertanggung jawab memberikan snapshot fakta yang berlaku untuk giliran saat ini. Fakta eksternal dan klaim percakapan tetap memiliki provenance terpisah.
7. Pemanggilan lama `Chatbot.kirim(teks)` dan `Chatbot(speaker_id=...)` tetap didukung. Tanpa addressee atau fakta eksternal, sistem tidak boleh menjawab pertanyaan tentang peserta lain hanya dari klaim speaker.

### Batas dan status
- Ini adalah keputusan kontrak dan audit baca-saja; belum ada perubahan runtime atau tes implementasi.
- Tidak ada perubahan kamus 550 lemma/12 POS.
- KB/Retrieval tetap dilarang dari runtime. Tidak ada template, bank dialog, skrip, atau pemetaan intent→kalimat.
- Checklist 8.6.8.3.1.1 dan implementasi 8.6.8.3.1.2 tetap belum dicentang.



## Pemulihan arsitektur V3 — Tahap 0: pembekuan dan baseline (2026-12-02)

### Keputusan
- `docs/CHECKLIST_V3.md` menjadi satu-satunya antrean pekerjaan aktif untuk pemulihan arsitektur.
- `docs/CHECKLIST_V2.md` dan rekap V2 tetap dipertahankan sebagai riwayat; item V2 tidak dikerjakan paralel selama pemulihan.
- Implementasi fitur baru dan integrasi Answer Tool ditangguhkan. Tidak ada perubahan kode runtime atau penghapusan komponen pada tahap ini.

### Baseline yang diverifikasi
- Repository: `bronagerona/NLP-Chat`.
- Branch aktif: `main`.
- HEAD pada saat pembekuan: `6da436d15ba1523c0bef577e06f6142ceb3916a5`.
- Commit tersebut menambahkan `docs/CHECKLIST_V3.md`.
- GitHub Actions workflow `NLP-Chat checks`, run `46792559193`, status `completed`, conclusion `success`.
- Branch `main` menunjuk ke commit baseline tersebut sebelum pencatatan status Tahap 0 ini.

### Komponen yang masuk cakupan audit
Komponen yang sudah diketahui dari pekerjaan sebelumnya dan wajib diperiksa terhadap implementasi serta pemanggilan aktual: Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Answer Tool, Response Generator, Chatbot/orchestrator. Inventarisasi Tahap 1 harus menambahkan modul runtime lain yang ditemukan; daftar ini bukan klaim bahwa seluruh repository sudah diaudit.

### Batas
- Tahap 0 hanya membekukan pekerjaan dan merekam baseline. Tahap ini tidak memutuskan komponen mana yang dipertahankan, digabungkan, atau dihapus.
- Tidak ada komponen yang dinyatakan perlu hanya karena sudah ada.
- Tidak ada perubahan kamus.
- Larangan KB/Retrieval runtime dan sistem dialog template tetap berlaku.

### Status
Tahap 0 dicentang di `docs/CHECKLIST_V3.md` berdasarkan baseline dan CI yang diverifikasi. Tahap berikutnya adalah Tahap 1.1: inventarisasi seluruh modul dan jalur runtime yang benar-benar ada.


## Implementasi kontrak identitas peserta dan fakta eksternal — 8.6.8.3.1.2 (2026-12-02)

### Perubahan runtime
- `Chatbot.kirim()` menerima `speaker_id`, `addressee_id`, dan `fakta_karakter` per giliran. Pemanggilan lama `Chatbot.kirim(teks)` dan identitas default pada konstruktor tetap kompatibel.
- Riwayat Dialog Manager menyimpan identitas speaker dan addressee pada setiap giliran. Identitas kosong atau pasangan speaker/addressee yang sama ditolak; addressee yang tidak diberikan tetap tidak diketahui.
- Pronomina `aku/saya` diikat ke speaker dan `kamu/anda` diikat ke addressee hanya jika ID tersedia. Ikatan memakai `participant_id` kanonis; Answer Tool membandingkan identitas peserta, bukan menyamakan lemma `aku` dan `kamu`. Pronomina orang ketiga tetap mengikuti resolusi konteks yang sudah ada.
- Fakta eksternal divalidasi untuk `fact_id` unik, `proposition`, `provenance.source` eksplisit, dan `certainty`. Fakta tersebut hanya ditambahkan ke snapshot giliran aktif, tidak disimpan ke koleksi klaim percakapan, tidak bertahan otomatis pada giliran berikutnya, dan tidak diambil dari KB/Retrieval.
- Chatbot mengirim frame yang telah diperkaya Dialog Manager ke Answer Tool, sehingga identitas peserta yang sudah diikat benar-benar dipakai saat pencocokan fakta.
- Kamus `data/kamus.json` tidak diubah. Tidak ada Response Generator, template dialog, atau generator jawaban kedua.

### Tes kontrak dan hasil CI
- Tes Dialog Manager membuktikan pengikatan identitas lintas giliran, pemisahan fakta eksternal dari klaim percakapan, validasi provenance, dan penolakan identitas yang sama.
- Tes Chatbot end-to-end membuktikan pasangan alami: “Aku tidur di rumah.” disampaikan oleh pemain A kepada pemain B, lalu pemain B bertanya “Di mana kamu tidur?” kepada pemain A; Answer Tool menjawab “Di rumah.” dengan evidence `turn-1`.
- Tes Chatbot juga membuktikan fakta karakter eksternal dengan provenance dapat digunakan pada giliran saat ini, tidak tersimpan ke konteks percakapan, dan fakta/identitas yang tidak tersedia tidak ditebak.
- Commit kode: Dialog Manager `1e0a400983170e98e8ee1204221e4eab46e3c642`, Answer Tool `4e44d7e5abeeb5bb4edd8b209274eefbfbd78901`, Chatbot `3cb426c0054771fc9b880b2db8a554df112e9498`.
- Commit tes: `4925c53b80296d9f5199cd293ef19dd6200bdec6`.
- GitHub Actions **NLP-Chat checks**, run [46805951448](https://github.com/bronagerona/NLP-Chat/actions/runs/46805951448), commit tes di atas: **SUCCESS**. Validasi kamus 550 lema/12 POS dan seluruh 433 tes lulus.

### Batas yang belum diklaim
- Fakta eksternal harus disuplai ulang oleh pemanggil pada setiap giliran yang memerlukannya. Field validitas/otoritas dapat disertakan oleh pemanggil, tetapi penyaringan temporal dan kebijakan otoritas yang lebih rinci belum diimplementasikan.
- Kontrak ini belum membuktikan seluruh skenario integrasi alami, konflik sumber, dan kualitas realisasi lintas semua relasi. Butir 8.6.8.3.2 dan evaluasi 8.6.9–8.6.10 tetap terbuka.

## Validasi integrasi percakapan end-to-end Answer Tool — 8.6.8.3.2 (2026-12-02)

- Pengujian berjalan melalui `Chatbot.kirim()` dan pipeline aktual Tokenizer/Normalizer/Morphological Analyzer/Parser, Semantic Interpreter, Dialog Manager, dan Answer Tool.
- Skenario positif entitas yang sama membuktikan klaim percakapan dapat dipakai untuk menjawab pertanyaan dengan evidence.
- Skenario pergantian pembicara membuktikan “Aku tidur di rumah.” dari pemain A dapat dijawab “Di rumah.” ketika pemain B bertanya “Di mana kamu tidur?” dengan `addressee_id` menunjuk A.
- Kontrol negatif memastikan `kamu` tanpa `addressee_id` tidak mengambil fakta `aku` dari pembicara yang sama.
- Fakta karakter eksternal dengan provenance dapat menjawab pertanyaan pada giliran aktif, tetapi tidak masuk ke penyimpanan klaim percakapan dan tidak otomatis bertahan pada giliran berikutnya.
- Dua fakta eksternal yang cocok tetapi memberi nilai lokasi berbeda menghasilkan `perlu_klarifikasi`; kedua fact ID dipertahankan sebagai evidence dan proposisi jawaban tidak dibuat.
- Tes regresi yang sudah ada tetap mencakup fakta tidak tersedia, predikat berbeda, rujukan tidak jelas, input kosong, fragmen sosial, perintah, dan reset sesi.
- Tes konflik eksternal ditambahkan pada commit `46f0247961fd8fc213b3514117932e5fe570c651`.
- GitHub Actions **NLP-Chat checks**, run [46806111621](https://github.com/bronagerona/NLP-Chat/actions/runs/46806111621), commit tersebut: **SUCCESS**; validasi kamus 550 lema/12 POS dan seluruh **434 tes** lulus.
- Tidak ada perubahan kamus, KB/Retrieval runtime, dialog template, atau Response Generator.

**Status 8.6.8.3.2: selesai pada cakupan integrasi dan regresi otomatis di atas.** Uji interaktif multi-sesi tetap mengikuti butir 8.3; evaluasi kualitas jawaban alami tetap mengikuti 8.6.9–8.6.10.
## Perluasan tes unit, kontrak, regresi, dan end-to-end Answer Tool — 8.6.9 (2026-12-02)

- Menambahkan kontrol keselamatan pada pencocokan fakta: pertanyaan lokasi/waktu/relasi lain tidak boleh memilih fakta peserta secara acak jika subjek pertanyaan tidak teridentifikasi.
- Fakta tanpa subjek tidak dapat mendukung pertanyaan tentang peserta tertentu; bila subjek tidak ada, Answer Tool meminta klarifikasi dan tidak mengembalikan proposisi.
- Target pertanyaan yang tidak dikenali/ambigu ditandai `belum_dipahami`; Answer Tool tidak menebak relasi.
- Tes unit baru ditambahkan pada `tests/test_answer_tool.py`: subjek pertanyaan hilang, fakta tanpa subjek, dan target pertanyaan tidak dikenal.
- Tes sebelumnya mencakup jawaban berbasis fakta dan evidence, konteks lintas giliran, perubahan topik, fakta bertentangan/tidak tersedia, fakta eksternal, perspektif speaker/addressee, pronomina unresolved, perintah/permintaan, input kosong, reset, serta kontrol tanpa template.
- Commit implementasi: `0ae98f3cb390dc4e494916731fdfac00409fc98a`; commit tes: `df76b025b08df06ca9ab8e199ccd685d78fce834`.
- GitHub Actions **NLP-Chat checks**, run [46806310271](https://github.com/bronagerona/NLP-Chat/actions/runs/46806310271), commit tes di atas: **SUCCESS**; validasi kamus 550 lema/12 POS dan seluruh **437 tes** lulus.

**Status 8.6.9: selesai.** Cakupan ini membuktikan kontrak, regresi, dan perilaku abstention yang diuji otomatis; penilaian kualitas bahasa alami tetap terpisah pada 8.6.10.
## Evaluasi kualitas jawaban alami Answer Tool — 8.6.10 (2026-12-02)

- Laporan terpisah dibuat di `docs/EVALUASI_KUALITAS_ANSWER_TOOL_V2.md` berdasarkan replay aktual 9 sesi/22 giliran dan dua skenario faktual tambahan.
- Status Parser dan Semantic Interpreter cocok dengan label korpus pada 22/22 giliran. Kesinambungan topik cocok pada 14/15 kasus berlabel; satu mismatch `gold_010` karena topik dari dua klausa majemuk belum disimpan Dialog Manager.
- Korpus utama tidak memiliki jawaban faktual lengkap, sehingga kualitas jawaban faktual tidak diberi skor dari korpus tersebut. Dua skenario tambahan membuktikan jawaban “Di rumah.” dengan evidence `turn-1` dan `world-anak-1`.
- Penilaian kualitatif menemukan bahwa pernyataan/perintah masih sering diulang, klarifikasi token unknown belum menunjuk unsur yang tepat, dan respons sosial dapat dikenali tanpa balasan. Jawaban langsung berbasis fakta sudah wajar pada contoh yang diuji.
- Kealamian bahasa tidak diberi persentase; laporan mencatat penilaian kualitatif serta keterbatasan gold set draf dan belum adanya penilaian independen.
- Skrip replay `scripts/evaluate_answer_tool.py` dijalankan pada CI run [46806638759](https://github.com/bronagerona/NLP-Chat/actions/runs/46806638759), **SUCCESS**. Kamus 550 lema/12 POS tidak berubah.

**Status 8.6.10: evaluasi awal dan dokumentasi batas selesai.** Ini bukan klaim bahwa kualitas dialog karakter sudah lulus untuk semua jenis ujaran.
## Spesifikasi implementasi Answer Tool v2 — 8.6.11 (2026-12-02)

- Spesifikasi aktual tersedia di `docs/SPEC_ANSWER_TOOL_V2.md`: arsitektur runtime, satu pemilik pembentukan respons, API Chatbot, snapshot Answer Tool, kontrak fakta/provenance, identitas peserta, API internal, status keluaran, grounding/abstention, dan batas non-template.
- Spesifikasi mencatat bahwa Response Generator terpisah telah dihapus; semua jalur respons runtime melewati Answer Tool.
- Bukti tes: CI run `46806310271` (437 tes lulus). Bukti replay evaluasi: CI run `46806638759` sukses.
- Keterbatasan implementasi aktual disertakan; dokumen tidak menyatakan bahwa naturalness, dialog pernyataan/perintah, klarifikasi unknown, atau konteks klausa majemuk telah tuntas.

**Status 8.6.11: dokumentasi kontrak dan implementasi selesai.**

## Uji interaktif Termux — sesi awal Answer Tool (2026-12-02)

### Identitas pengujian
- ID sesi uji: `TERMUX-AT-001`.
- Repository/branch: `bronagerona/NLP-Chat`, `main`.
- Revisi kode yang diuji: `c07a9d3` (setelah `git pull origin main` berhasil fast-forward dari `528103d`).
- Antarmuka: `python -m src.chat_interface` pada Termux Android.
- Sesi masih terbuka ketika transcript dikirim; belum ada perintah `keluar` atau `reset` pada sesi ini.
- Transcript di bawah dicatat sesuai keluaran yang dikirim pengguna; tidak direkonstruksi menjadi dialog ideal.

### Transcript aktual
```text
Kamu: halo
Sistem: Halo.
Kamu: aku tidur dirumah
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu: aku tidur di rumah
Sistem: Aku tidur di rumah.
Kamu: di mana aku tidur?
Sistem: Di rumah.
Kamu: aku makan nasi
Sistem: Aku makan nasi.
Kamu: mengapa aku makan nasi?
Sistem: Informasi tentang alasan terkait makan belum tersedia. Jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu: aku makan mayur
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
Kamu: terima kasih
Sistem: [fungsi ujaran dikenali: ungkapan_terima_kasih]
```

### Hasil yang dapat disimpulkan dari keluaran
- **Berhasil:** pembukaan sapaan menghasilkan respons.
- **Berhasil:** fakta lokasi dari pernyataan `aku tidur di rumah` dipakai untuk menjawab `di mana aku tidur?` dengan `Di rumah.`.
- **Berhasil:** pertanyaan alasan tanpa fakta pendukung menghasilkan pemberitahuan informasi belum tersedia, bukan alasan rekaan.
- **Parsial/gagal:** variasi ejaan `dirumah` tidak dipahami, sementara `di rumah` dipahami. Penyebab lapisan belum ditentukan.
- **Gagal:** `mayur` memicu klarifikasi generik yang tidak menunjukkan token/unsur yang belum dikenali. Penyebab lapisan belum ditentukan.
- **Parsial:** `terima kasih` dikenali sebagai fungsi ujaran, tetapi keluaran yang terlihat berupa metadata `fungsi ujaran dikenali`, bukan balasan percakapan. Ini tidak dihitung sebagai keberhasilan dialog sosial.
- Pernyataan `aku makan nasi` diulang sebagai respons. Belum dapat dinilai sebagai respons karakter yang alami; dicatat sebagai gejala pengulangan.
- Tidak ada klaim tentang status internal Tokenizer, Morfologi, Parser, Semantic Interpreter, Dialog Manager, atau Answer Tool karena log antarmuka ini tidak menampilkan status per lapisan.

### Cakupan dan batas
- Sesi ini memberi bukti awal untuk sapaan, pernyataan aktivitas, pertanyaan lokasi, fakta tidak tersedia, unknown, dan fragmen sosial.
- Belum menguji permintaan yang berhasil dipahami, pergantian topik/referen secara lengkap, reset, isolasi proses/sesi, atau sesi kedua.
- Karena itu, butir 8.3.1–8.3.5 dan induk 8.3 tetap terbuka; transcript ini adalah bukti parsial, bukan dasar untuk mencentang tahap interaktif.


### Tambahan transcript interaktif — permintaan (2026-12-02)
Sesi `TERMUX-AT-001` dilanjutkan tanpa menutup antarmuka:
```text
Kamu: Tolong baca buku!
Sistem: tolong baca buku.
```
Penilaian: **gagal memahami/menindaklanjuti permintaan**. Sistem hanya mengulang teks permintaan dalam huruf kecil; tidak ada bukti bahwa tindakan membaca dipahami atau dijalankan. Temuan ini melengkapi catatan pengulangan permintaan pada evaluasi Answer Tool. Butir uji permintaan di 8.3.1 tetap belum dinyatakan lulus.


### Tambahan transcript interaktif — reset konteks (2026-12-02)
Sesi `TERMUX-AT-001` dilanjutkan dengan perintah reset:
```text
Kamu: reset
Sistem: Konteks percakapan sudah direset.
Kamu: Di mana aku tidur?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan lokasi terkait tidur; jawabannya tidak dapat dipastikan dari konteks saat ini.
```
Penilaian: **lulus untuk penghapusan fakta sesi melalui perintah reset**. Sebelum reset, sistem dapat menjawab `Di rumah.` berdasarkan pernyataan `aku tidur di rumah`; sesudah reset, sistem menyatakan informasi lokasi tidur tidak tersedia dan tidak membocorkan fakta lama. Respons konfirmasi reset juga tampil. Bukti ini hanya mencakup reset dalam proses yang sama; isolasi antarproses/sesi baru belum diuji. Permintaan `Tolong baca buku!` pada sesi yang sama tetap gagal karena hanya diulang dalam huruf kecil.


### Tambahan transcript interaktif — pergantian topik dan kesinambungan fakta (2026-12-02)
Sesi `TERMUX-AT-001` dilanjutkan setelah pengujian reset:
```text
Kamu: aku tidur di rumah
Sistem: Aku tidur di rumah.
Kamu: aku makan nasi
Sistem: Aku makan nasi.
Kamu: di mana aku tidur?
Sistem: Di rumah.
```
Penilaian: **lulus untuk kesinambungan fakta lintas pergantian topik**. Fakta lokasi tidur tetap dapat dipakai setelah sistem menerima pernyataan tentang makan nasi; jawaban tidak tercampur dengan topik baru. Bukti ini mendukung pengujian perubahan topik/referen pada satu sesi, tetapi belum membuktikan seluruh variasi pergantian topik atau isolasi antarproses.


### Tambahan transcript interaktif — klarifikasi dan fragmen sosial (2026-12-02)
Sesi `TERMUX-AT-001` dilanjutkan dengan input berikut:
```text
Kamu: aku makan sayur
Sistem: Aku makan sayur.
Kamu: sayur
Sistem: Saya belum mengenali tindakan atau keadaan untuk pelaku sayur. Tindakan atau keadaan apa yang dimaksud?
Kamu: terima kasih
Sistem: [fungsi ujaran dikenali: ungkapan_terima_kasih]
```
Penilaian:
- Pernyataan lengkap `aku makan sayur` diterima dan direalisasikan sebagai `Aku makan sayur.`.
- Fragmen `sayur` tidak diperlakukan sebagai jawaban klarifikasi yang merujuk ke giliran sebelumnya; sistem justru menafsirkannya sebagai pelaku dan meminta tindakan/keadaan. **Klarifikasi lanjutan belum berhasil**; penyebab lapisan belum ditentukan dari log antarmuka.
- `terima kasih` dikenali sebagai fungsi ujaran, tetapi keluaran masih berupa metadata internal `[fungsi ujaran dikenali: ungkapan_terima_kasih]`, bukan balasan sosial alami. **Pengenalan fungsi berhasil, realisasi respons sosial gagal**.


### Tambahan transcript interaktif — variasi susunan pertanyaan lokasi (2026-12-02)
Sesi `TERMUX-AT-001`:
```text
Kamu: aku tidur di rumah
Sistem: Aku tidur di rumah.
Kamu: aku tidur di mana?
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
```
Perbandingan dengan giliran sebelumnya dalam sesi pengujian: bentuk `di mana aku tidur?` setelah fakta yang sama berhasil dijawab `Di rumah.`; bentuk `aku tidur di mana?` justru memicu klarifikasi. Penilaian: **variasi susunan pertanyaan lokasi belum konsisten** meskipun target informasi dan fakta konteks sama. Jangan simpulkan lapisan penyebab hanya dari keluaran CLI.


### Tambahan transcript interaktif — pengulangan pertanyaan setelah variasi gagal (2026-12-02)
Sesi `TERMUX-AT-001` dilanjutkan tanpa reset setelah bentuk pertanyaan `aku tidur di mana?` memicu klarifikasi:
```text
Kamu: di mana aku tidur?
Sistem: Di rumah.
```
Penilaian: **fakta lokasi tidur tetap tersedia dan dapat dijawab setelah variasi susunan pertanyaan sebelumnya gagal**. Ini menguatkan bahwa kegagalan sebelumnya tidak menghapus fakta atau memutus kesinambungan konteks. Namun, dua bentuk pertanyaan yang menanyakan lokasi tidur dengan fakta dan konteks sama tetap menghasilkan keluaran berbeda: satu meminta klarifikasi, satu menjawab langsung. Konsistensi pemahaman variasi susunan pertanyaan **belum lulus**. Penyebab lapisan belum dapat ditentukan dari keluaran CLI.


### Tambahan transcript interaktif — isolasi antarproses (2026-12-02)
Setelah sesi `TERMUX-AT-001` ditutup dan antarmuka dijalankan kembali sebagai proses baru, pertanyaan berikut dikirim pada prompt baru:
```text
Kamu: Di mana aku tidur?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan lokasi terkait tidur; jawabannya tidak dapat dipastikan dari konteks saat ini.
```
Penilaian: **lulus untuk isolasi fakta antarproses pada skenario lokasi tidur ini**. Fakta `aku tidur di rumah` dari proses sebelumnya tidak tersedia pada proses baru dan tidak dibocorkan. Hasil ini melengkapi bukti reset dalam proses yang sama; belum membuktikan seluruh bentuk konteks atau seluruh kemungkinan data eksternal pada semua proses. Pengujian dilakukan melalui antarmuka Termux; keluaran CLI tidak mengungkap status internal tiap lapisan.


### Tambahan transcript interaktif — sapaan pada proses baru (2026-12-02)
Pengujian dilakukan setelah proses Termux sebelumnya ditutup dan `python -m src.chat_interface` dijalankan kembali. Transcript aktual:
```text
Kamu: Di mana aku tidur?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan lokasi terkait tidur; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu: halo
Sistem: Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?
```
Penilaian:
- Pertanyaan lokasi tidur pada proses baru tetap menyatakan informasi belum tersedia. Ini menguatkan bukti bahwa fakta sesi lama tidak bocor ke proses baru pada skenario tersebut.
- Sapaan tunggal `halo` gagal dikenali/dibentuk sebagai sapaan dan justru diminta menjadi kalimat lebih lengkap. Ini merupakan kegagalan pembukaan percakapan pada proses baru, berbeda dari sapaan `halo` yang berhasil menghasilkan `Halo.` pada awal sesi uji terdahulu.
- Hasil ini menunjukkan pengenalan sapaan belum konsisten antarproses/sesi uji. Penyebab lapisan belum dapat ditentukan dari keluaran CLI; tidak boleh langsung menyalahkan Answer Tool atau modul tertentu.
- Sesi proses baru masih berjalan pada prompt `Kamu:` setelah transcript dikirim. Pengujian belum ditutup.


### Tambahan transcript interaktif — pernyataan aktivitas minum pada proses baru (2026-12-02)
Melanjutkan proses Termux baru yang sama setelah pengujian sapaan:
```text
Kamu: aku minum air
Sistem: Aku minum air.
```
Penilaian: **pernyataan aktivitas sederhana diterima dan direalisasikan** pada proses baru. Ini menambah bukti positif untuk pernyataan dengan predikat berbeda dari contoh makan/tidur sebelumnya. Hasil ini hanya membuktikan penerimaan dan realisasi ujaran tersebut; belum menguji pemahaman pertanyaan lanjutan, konteks fakta minum, atau ragam pernyataan lain. Tidak ada status internal per lapisan yang dapat disimpulkan dari keluaran CLI.


### Tambahan transcript interaktif — pertanyaan objek setelah pernyataan minum (2026-12-02)
Melanjutkan proses Termux baru yang sama:
```text
Kamu: aku minum air
Sistem: Aku minum air.
Kamu: apa yang aku minum?
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
```
Penilaian:
- Pernyataan `aku minum air` diterima dan direalisasikan.
- Pertanyaan `apa yang aku minum?` tidak dijawab dengan objek `air`; sistem mengeluarkan klarifikasi generik tentang pelaku dan tindakan/keadaan.
- Ini menunjukkan pertanyaan objek setelah pernyataan yang sama belum berhasil dipahami/dijawab pada uji interaktif ini. Belum dapat dipastikan apakah kegagalan berasal dari tokenisasi, Parser, semantik pertanyaan, pengambilan fakta konteks, atau realisasi Answer Tool karena CLI tidak menampilkan status tiap lapisan.
- Tidak ada klaim bahwa fakta minum hilang; pengujian hanya menunjukkan bentuk pertanyaan objek ini gagal menghasilkan jawaban.


### Tambahan transcript interaktif — respons terima kasih pada proses baru (2026-12-02)
Melanjutkan proses Termux baru yang sama setelah pengujian pertanyaan objek:
```text
Kamu: terima kasih
Sistem: [fungsi ujaran dikenali: ungkapan_terima_kasih]
```
Penilaian: **pengenalan fungsi ujaran terima kasih kembali berhasil, tetapi realisasi respons sosial tetap gagal**. Keluaran masih berupa metadata internal, bukan balasan percakapan alami. Hasil ini mengulang temuan pada sesi interaktif sebelumnya; bukan keberhasilan dialog sosial. Penyebab lapisan realisasi belum dapat ditentukan dari keluaran CLI.


## Klasifikasi kegagalan percakapan interaktif — 8.4 (2026-12-02)

Klasifikasi ini memakai bukti keluaran CLI Termux yang tercatat di atas. Kategori menyatakan perilaku yang gagal, bukan atribusi penyebab ke modul internal. CLI tidak menampilkan hasil antara Tokenizer, Morphological Analyzer, Parser, Semantic Interpreter, Dialog Manager, atau Answer Tool; karena itu lapisan penyebab untuk temuan berikut tetap **belum ditentukan**.

| Kategori perilaku | Bukti aktual | Klasifikasi | Batas kesimpulan |
|---|---|---|---|
| Normalisasi bentuk/ejaan | aku tidur dirumah meminta klarifikasi, sedangkan aku tidur di rumah diterima | Variasi bentuk permukaan belum tertangani konsisten | Belum dapat ditetapkan sebagai masalah tokenizer, morfologi, atau parser |
| Pengenalan unknown dan klarifikasi spesifik | aku makan mayur menghasilkan klarifikasi generik tanpa menunjuk unsur unknown | Penanganan unknown/klarifikasi kurang spesifik | Tidak diketahui apakah token dikenali sebagai unknown atau gagal pada tahap lain |
| Pemahaman permintaan | Tolong baca buku! hanya diulang sebagai tolong baca buku. | Intent/tindak tutur permintaan tidak ditindaklanjuti secara terlihat | Tidak ada bukti internal untuk menetapkan kegagalan intent, parser, atau realisasi |
| Variasi susunan pertanyaan | di mana aku tidur? dijawab Di rumah., sedangkan aku tidur di mana? meminta klarifikasi | Pemahaman pertanyaan lokasi bergantung pada susunan kata | Fakta konteks tetap tersedia; lapisan penyebab tidak diketahui |
| Pertanyaan objek | Setelah aku minum air, apa yang aku minum? meminta klarifikasi generik, bukan menjawab air | Pertanyaan objek/keterkaitan pertanyaan dengan fakta sebelumnya belum berhasil | Tidak membuktikan fakta minum hilang; lapisan penyebab tidak diketahui |
| Klarifikasi berbasis fragmen | Setelah aku makan sayur, fragmen sayur diperlakukan sebagai pelaku yang belum memiliki tindakan | Fragmen tidak dipakai sebagai jawaban klarifikasi kontekstual | Tidak diketahui apakah kegagalan berada pada pengelolaan konteks, interpretasi fragmen, atau tahap lain |
| Sapaan | halo menghasilkan Halo. saat menjadi pesan pertama; pada proses baru halo dikirim setelah pertanyaan pertama dan sistem meminta kalimat lebih lengkap | Sapaan pembuka dikenali hanya pada giliran pertama; sapaan di tengah percakapan belum didukung oleh aturan intent saat ini | Bukan bukti inkonsistensi antarproses. Kode Intent Recognition membatasi sapaan pada giliran 0 |
| Respons sosial | terima kasih berulang kali dikenali sebagai ungkapan_terima_kasih, tetapi keluaran berupa metadata internal | Pengenalan fungsi ujaran berhasil; realisasi balasan sosial gagal | Tidak boleh dianggap dialog sosial berhasil; lapisan realisasi belum diketahui |
| Kewajaran respons pernyataan | aku makan nasi, aku makan sayur, dan aku minum air dijawab dengan pengulangan/parafrasa langsung | Respons pernyataan masih cenderung mengulang input | Penilaian terbatas pada contoh yang diuji; bukan bukti semua pernyataan gagal |

### Perilaku positif dan kontrol keselamatan yang dipertahankan

- Fakta aku tidur di rumah dapat menjawab di mana aku tidur?, termasuk setelah topik makan disisipkan.
- Pertanyaan alasan tanpa fakta pendukung menghasilkan abstention, bukan alasan rekaan.
- Reset dalam proses yang sama menghapus fakta sesi pada skenario yang diuji.
- Proses baru tidak mewarisi fakta lokasi tidur dari proses sebelumnya pada skenario yang diuji.
- Pernyataan sederhana aku minum air diterima dan direalisasikan.

### Hasil klasifikasi

Klasifikasi tingkat perilaku untuk bukti Termux yang tersedia telah dilakukan. **Tidak ada kegagalan yang diatribusikan ke Tokenizer, Morphology, Parser, Semantic Interpreter, Dialog Manager, atau Answer Tool** karena bukti CLI tidak cukup untuk menentukan lapisan tersebut. Penetapan akar penyebab memerlukan inspeksi trace/status antar-lapisan atau tes terarah pada butir 8.5. Hasil ini tidak menyatakan perbaikan telah dilakukan dan tidak menutup butir pengujian interaktif 8.3.


## Koreksi hasil klasifikasi sapaan setelah inspeksi kode — 8.4 (2026-12-02)

Klasifikasi awal yang menyebut sapaan tidak konsisten antarproses dikoreksi. Pada transcript proses baru, input pertama adalah pertanyaan `Di mana aku tidur?`; `halo` baru dikirim pada giliran berikutnya. Pemeriksaan `src/intent_recognition.py` menunjukkan bahwa pengenalan `halo`/ `hai` memang dibatasi oleh kondisi `giliran == 0`. Dengan demikian, hasil tersebut **bukan bukti inkonsistensi antarproses**. Perilaku yang teramati adalah sapaan hanya didukung sebagai pembuka sesi, sedangkan sapaan pada giliran lanjutan tidak dikenali sebagai sapaan. Kebutuhan mendukung sapaan di tengah percakapan perlu diputuskan sebagai cakupan fitur pada rencana 8.5, bukan dianggap otomatis sebagai regresi.

## Rencana regresi dan perbaikan terurut — 8.5 (2026-12-02)

Rencana ini dibuat sebelum perubahan kode. Setiap paket harus memiliki tes regresi positif, negatif, batas/ambigu, dan pemeriksaan kompatibilitas. Tidak ada kode runtime atau kamus yang diubah pada tahap perencanaan ini.

### Prioritas 1 — pertanyaan objek dengan konstruksi kata tanya di depan

- Bukti pemicu: setelah `aku minum air`, pertanyaan `apa yang aku minum?` menghasilkan klarifikasi generik, bukan jawaban `air`.
- Inspeksi kode: Parser memiliki pola pertanyaan objek dengan kata tanya `apa` setelah predikat transitif (misalnya pola `S-P-O`), tetapi belum ditemukan aturan setara untuk konstruksi `apa yang + S + P`. Ini adalah gap cakupan aturan yang teramati pada kode; penyebab runtime lengkap tetap perlu dikonfirmasi melalui trace dan tes terarah.
- Target regresi:
  1. Pernyataan `Aku minum air.` diikuti `Apa yang aku minum?` harus menghasilkan frame pertanyaan objek dengan subjek dan predikat `minum` teridentifikasi, lalu Answer Tool hanya menjawab `Air.` bila fakta sesi cocok dan memiliki evidence.
  2. Bentuk yang telah didukung seperti `Kamu baca apa?` harus tetap lulus.
  3. Tanpa fakta yang cocok, sistem tidak boleh mengarang objek.
  4. Jika subjek/predikat tidak teridentifikasi atau konteks ambigu, sistem harus tetap abstain/meminta klarifikasi, bukan memilih fakta secara acak.
- Kriteria penerimaan: Parser menghasilkan struktur yang tepat; Semantic Interpreter menghasilkan `jenis=pertanyaan` dan `target_pertanyaan=objek`; Dialog Manager menyediakan fakta yang cocok; Answer Tool mengembalikan nilai dengan evidence yang sesuai; seluruh kontrol negatif dan regresi lama lulus.

### Prioritas 2 — variasi susunan pertanyaan lokasi

- Bukti pemicu: `di mana aku tidur?` dijawab dari fakta sesi, sedangkan `aku tidur di mana?` meminta klarifikasi.
- Target regresi: kedua susunan harus menghasilkan target lokasi dan predikat/subjek yang sama untuk fakta yang sama.
- Kontrol: tanpa fakta lokasi harus abstain; fakta predikat lain atau subjek lain tidak boleh terpilih; pola pertanyaan lokasi awal yang sudah lulus tetap lulus.
- Kriteria penerimaan: frame semantik ekuivalen pada dua susunan; jawaban hanya berasal dari fakta yang cocok dan menyertakan evidence.

### Prioritas 3 — permintaan/perintah dengan penanda kesantunan

- Bukti pemicu: `Tolong baca buku!` hanya diulang sebagai teks huruf kecil.
- Target regresi: bedakan jenis ujaran permintaan dari pernyataan; identifikasi predikat dan objek secara tepat; Answer Tool harus memproses frame sebagai permintaan tanpa membuat klaim bahwa tindakan dunia nyata telah dijalankan.
- Kontrol: `Baca buku!`, larangan, permohonan, dan kalimat deklaratif yang mirip harus mempertahankan fungsi masing-masing.
- Kriteria penerimaan: status Parser, frame Semantic Interpreter, fungsi ujaran, dan keluaran Answer Tool konsisten; tidak ada kalimat jawaban template atau klaim tindakan palsu.

### Prioritas 4 — fragmen klarifikasi yang merujuk ke giliran sebelumnya

- Bukti pemicu: setelah `aku makan sayur`, fragmen `sayur` diperlakukan sebagai pelaku tanpa tindakan, bukan sebagai jawaban klarifikasi.
- Target regresi: sistem hanya menghubungkan fragmen ke slot klarifikasi yang memang sedang terbuka dan cocok; bila tidak ada slot terbuka atau ada lebih dari satu kandidat, jangan menebak.
- Kontrol: fragmen yang tidak terkait konteks tidak boleh mengubah fakta atau referen aktif.
- Kriteria penerimaan: status slot klarifikasi, referen, dan fakta sebelum/sesudah giliran dapat diperiksa; tidak ada resolusi acak.

### Prioritas 5 — diagnostik unknown dan klarifikasi spesifik

- Bukti pemicu: `mayur` menghasilkan klarifikasi generik yang tidak menunjuk bagian yang belum dikenali.
- Target regresi: jika token tidak memiliki lemma/POS yang sah, hasil diagnostik harus mempertahankan token/slot yang tidak dikenali; klarifikasi harus menunjuk kekurangan yang benar-benar tersedia dari hasil analisis.
- Kontrol: kata yang dikenal seperti `sayur` tidak boleh salah ditandai unknown; kata di dalam gloss tidak otomatis dianggap lemma.
- Kriteria penerimaan: bukti token unknown dapat ditelusuri tanpa menambah atau mengubah isi kamus 550 lema.

### Prioritas 6 — realisasi respons sosial tanpa template

- Bukti pemicu: `terima kasih` dikenali sebagai fungsi sosial tetapi menghasilkan metadata internal, bukan respons percakapan.
- Batas desain: jangan menambahkan balasan siap pakai seperti `sama-sama`, bank dialog, atau pemetaan intent-ke-kalimat. Respons hanya boleh dibentuk dinamis jika konteks dan makna menyediakan dasar yang cukup; jika tidak, status non-jawaban tetap eksplisit dan tidak boleh ditampilkan sebagai metadata internal kepada pengguna.
- Target regresi: pisahkan metadata internal dari teks yang ditampilkan; uji beberapa konteks sosial yang berbeda dan kontrol tanpa konteks yang cukup.
- Kriteria penerimaan: tidak ada metadata teknis yang bocor sebagai ujaran; tidak ada kalimat sosial template; hasil dinamis harus didukung konteks.

### Prioritas 7 — respons pernyataan yang tidak sekadar mengulang input

- Bukti pemicu: beberapa pernyataan aktivitas direalisasikan sebagai pengulangan/parafrasa.
- Target regresi: tentukan perilaku dialog yang sah untuk respons terhadap pernyataan berdasarkan konteks, tanpa menciptakan fakta, pertanyaan, atau balasan karakter siap pakai.
- Kontrol: pernyataan tanpa konteks tidak boleh memicu respons faktual yang tidak didukung; frame dan isi yang dihasilkan harus setia pada makna.
- Kriteria penerimaan: evaluasi kualitas kualitatif memeriksa relevansi, kesetiaan, kewajaran, dan grounding; tidak cukup hanya menguji bahwa fungsi menghasilkan string.

### Urutan pelaksanaan dan gerbang

1. Mulai dari Prioritas 1 karena ada pasangan pernyataan–pertanyaan faktual yang jelas dan hasil yang dapat diuji end-to-end.
2. Lanjutkan Prioritas 2 dan 3 setelah regresi prioritas sebelumnya hijau.
3. Kerjakan Prioritas 4 dan 5 dengan inspeksi trace lintas lapisan agar perbaikan tidak menebak sumber masalah.
4. Prioritas 6 dan 7 memerlukan desain perilaku percakapan non-template dan evaluasi kualitas; jangan menyelesaikannya dengan menambahkan bank kalimat.
5. Untuk setiap paket: tambahkan tes terlebih dahulu, jalankan CI pada commit tepat, inspeksi keluaran tiap lapisan, lalu uji ulang interaktif Termux. Jangan mengubah `data/kamus.json`, KB/Retrieval, atau arsitektur Answer Tool tanpa kebutuhan yang terbukti dan persetujuan.
6. Butir 8.5 tetap terbuka sampai paket regresi dan perbaikan yang dipilih benar-benar diimplementasikan serta diverifikasi. Dokumen ini baru menetapkan urutan dan kriteria penerimaan.


## Implementasi awal prioritas 1 — pertanyaan objek depan (8.5.1)

Tanggal: 2026-12-02. Perubahan dilakukan pada branch `main`; kamus tidak diubah.

### Temuan desain yang menentukan implementasi

- `data/kamus.json` berisi tepat 550 lema dan 12 POS. POS `partikel` sudah tersedia, tetapi lema `yang` memang tidak ada.
- Agar inventaris kamus tetap utuh, `yang` dikenali oleh Morphological Analyzer hanya sebagai penanda sintaksis struktural: `lemma=None`, `pos=partikel`, `jenis=penanda_struktural`. Ia bukan lema baru dan tidak menambah jumlah kamus.
- Parser menerima penanda tersebut hanya pada konstruksi pertanyaan objek depan yang spesifik: `apa yang + subjek + verba transitif`. Struktur hasil adalah `O-S-P`; pertanyaan objek dengan `apa` di belakang predikat tetap memakai pola lama `S-P-O`.
- Predikat yang tidak transitif atau struktur lanjutan yang belum didukung tidak boleh menghasilkan parse cocok atau menetapkan `O` secara palsu.

### Perubahan dan tes regresi

- Morphological Analyzer: tes memastikan `yang` dikenali sebagai penanda struktural tanpa masuk ke kamus.
- Parser: tes untuk `Apa yang aku minum?` (O-S-P), penolakan predikat intransitif `Apa yang aku tidur?`, serta kompatibilitas `Kamu baca apa?`.
- Semantic Interpreter: tes memastikan hasilnya `jenis=pertanyaan`, `target_pertanyaan=objek`, pelaku `aku`, predikat `minum`, dan objek pertanyaan `apa`.
- Answer Tool: tes integrasi menggunakan frame hasil parser/semantik dan fakta `aku — minum — air`; jawaban harus mengembalikan relasi objek, nilai `air`, dan evidence `f-minum-air`. Tes tanpa fakta harus menghasilkan `informasi_tidak_tersedia`, proposisi kosong, dan tanpa evidence.
- CI untuk commit kode parser/morfologi `7ed2c633bb2478378dc0e9ac9f478417649f3724`: completed/success (run `46823392152`).
- CI untuk tes frame Semantic Interpreter `5253aa06828b602af3232e89df1a37a994e7f7ba`: completed/success (run `46823504037`).
- CI untuk tes integrasi Answer Tool `b3afb6464da1c7580353185c221bf3b1efe41881`: completed/success (run `46823510369`).

### Status penerimaan 8.5.1

- **Lulus pada unit/regression tests:** pengenalan penanda struktural, parse O-S-P, kompatibilitas pola lama, frame semantik target objek, jawaban ber-grounding dengan evidence, dan abstention tanpa fakta.
- **Belum diverifikasi:** alur Dialog Manager ketika fakta pernyataan disimpan dan dipasok ke Answer Tool dalam sesi percakapan sesungguhnya; uji interaktif Termux untuk `Aku minum air.` lalu `Apa yang aku minum?`.
- **Status paket 8.5.1: masih terbuka.** Jangan menandai selesai sampai uji Dialog Manager dan Termux berhasil serta hasilnya tercatat. Prioritas 8.5.2 dan seterusnya belum dimulai.


### Verifikasi Termux dan koreksi kontrak identitas CLI — 8.5.1 (2026-12-02)

Uji interaktif pengguna pada sesi baru menghasilkan:

```text
Kamu: aku minum air
Sistem: Aku minum air.
Kamu: apa yang aku minum?
Sistem: Air.
Kamu: kamu baca buku
Sistem: Kamu baca buku.
Kamu: kamu baca apa?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait baca; jawabannya tidak dapat dipastikan dari konteks saat ini.
```

- Kasus utama pertanyaan objek depan berhasil end-to-end: fakta `aku — minum — air` diikuti pertanyaan `apa yang aku minum?` menghasilkan `Air.`.
- Kasus kompatibilitas `Kamu baca apa?` tidak dapat dijawab dari pernyataan sebelumnya `kamu baca buku`. Inspeksi menemukan penyebab spesifik pada kontrak identitas CLI, bukan pada pola Parser atau Answer Tool: `Chatbot.kirim()` menerima `addressee_id`; Dialog Manager hanya mengikat pronomina `kamu` ke peserta bila identitas lawan bicara tersedia; penyimpanan fakta menolak klaim pronominal yang belum terikat. Namun `src/chat_interface.py` sebelumnya memanggil `bot.kirim(teks)` tanpa `addressee_id`. Akibatnya, klaim tentang lawan bicara tidak disimpan sebagai fakta.
- Perbaikan: CLI kini memanggil `bot.kirim(teks, addressee_id="sistem")`, sehingga peserta percakapan memiliki identitas pengguna dan sistem yang eksplisit. Ini tidak mengubah kamus atau melonggarkan kebijakan grounding fakta.
- Tes integrasi `ChatInterfaceParticipantTests.test_cli_mengikat_pronomina_kamu_ke_lawan_bicara_sistem` menjalankan urutan `Kamu baca buku` lalu `Kamu baca apa?` dan mensyaratkan jawaban `Buku.`.
- Commit perubahan CLI: `e04199438ce32ea118e853f07d46c9de28bec630`. Commit yang mendaftarkan tes integrasi pada jalur unittest: `052f2854e250127f7fd17af3c3f558ceb5196a08`. CI untuk commit tes tersebut sedang berjalan saat pencatatan ini dibuat; hasil akhir harus diperiksa sebelum paket dinyatakan lulus.

**Hasil uji ulang Termux (2026-12-02):** setelah perbaikan CLI, kedua pasangan berhasil dalam satu sesi: `kamu baca buku` → `kamu baca apa?` menghasilkan `Buku.`; `aku minum air` → `apa yang aku minum?` menghasilkan `Air.`. Ini mengonfirmasi penyimpanan fakta berpronomina `kamu` dan pertanyaan objek depan secara end-to-end.

**Status 8.5.1:** uji interaktif pengguna lulus. CI untuk commit tes integrasi `052f2854e250127f7fd17af3c3f558ceb5196a08` dan commit dokumentasi terbaru masih `in_progress` saat pemeriksaan; paket belum boleh dicentang selesai sampai CI tepat pada commit tes selesai `success`.
