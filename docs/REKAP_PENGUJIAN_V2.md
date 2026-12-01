# Rekap Pengujian NLP-Chat v2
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

## Matriks hasil pengujian per subsistem v2

| Subsistem / area | Baseline bukti yang tersedia | Pekerjaan v2 | Status |
|---|---|---|---|
| Fondasi semantik leksikal | Belum ada lapisan semantik leksikal khusus yang disetujui; kamus saat ini berisi lema+POS | Rancang skema terpisah dan uji prototipe terkurasi | Belum dimulai |
| Semantic Interpreter | 24 test method pada rekap historis; cakupan awal frame dan negasi | Audit frame, peran semantik, modalitas, relasi klausa, ambiguitas | Perlu pengembangan |
| Parser / tata bahasa | 86 test method pada file parser menurut rekap historis; banyak pola dasar dan valensi telah diuji | Perluasan frasa, inversi, klausa kompleks, pasif, pertanyaan, elipsis | Perlu pengembangan |
| Morphological Analyzer | 39 test method pada rekap historis | Perluasan hanya berdasarkan kegagalan bentuk nyata dan kontrol false positive | Perlu pengembangan |
| Dialog Manager | 17 test method pada rekap historis; konteks terbatas dan resolusi subjek sederhana | Rujukan objek/jamak, multi-entitas, perubahan topik, elipsis | Perlu pengembangan |
| Response Generator | 17 test method pada rekap historis; generator komposisional awal | Realisasi frame lebih kaya, variasi setia makna, konteks dan ketidakpastian | Perlu pengembangan |
| Evaluasi percakapan | 9 sesi / 22 giliran pada korpus yang tercatat | Korpus lebih representatif dan penilaian kualitas respons/konteks | Perlu pengembangan |
| Integrasi pipeline | Uji integrasi historis tersedia | Audit kontrak antar-modul dan call path KB | Perlu audit |
| Knowledge Base isolation | Keputusan arsitektur membatasi KB pada sapaan/pembuka awal; modul tetap disimpan | Audit call path aktual dan regresi percakapan lanjutan | Perlu audit ulang |
| Dokumentasi | Ditemukan ketidaksinkronan: README menyebut 500 lema; dokumen evaluasi menyebut Tahap 17 | Sinkronisasi dokumen terhadap implementasi | Perlu perbaikan |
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

- Baseline v2 terverifikasi: **326 test method**, 19 file test; CI menjalankan **326 test**, 326 lulus, 0 gagal.
- Commit baseline: `170a2121f744820291ce4ab1f2caed97a8c77701`; workflow [46624300191](https://github.com/bronagerona/NLP-Chat/actions/runs/46624300191) berstatus `completed / success`.
- Kamus tervalidasi: 550 lema dan 12 POS.
- Belum ada implementasi atau test baru untuk v2.
- Semua area pengembangan pada matriks tetap terbuka sampai pekerjaan dirinci, diimplementasikan, diuji, dan dicatat dengan bukti CI.
- Tidak ada rilis/tag yang dibuat atau direncanakan otomatis.
