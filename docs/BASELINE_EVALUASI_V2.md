# Baseline Evaluasi Empat Dimensi v2 — butir 2.4

**Status:** baseline terbatas; bukan skor kualitas menyeluruh.  
**Snapshot repository:** `main` pada commit `b73fb02a2e559c54059105a59b17b0b666a63a0a`.  
**Dataset:** `tests/data/anotasi_gold_v2.json`, schema 2, status `ditinjau_2_3_belum_gold_final`; sumber korpus versi 1, 9 sesi/22 giliran.  
**Tujuan:** menetapkan baseline yang dapat diulang dan memisahkan hasil Parser, frame semantik, konteks/rujukan, serta kesetiaan respons. Tidak ada skor gabungan.

## 1. Aturan umum pengukuran

1. Unit dasar adalah satu giliran/record gold, kecuali metrik yang secara eksplisit menghitung unsur atau kriteria.
2. Setiap hasil wajib menyebut jumlah dinilai, penyebut, jumlah tidak dapat dinilai, sumber anotasi, versi data, dan commit.
3. `unknown`, `partial`, `unavailable`, `undetermined`, dan `ambiguous` tidak boleh otomatis dihitung sebagai benar atau salah. Laporkan sebagai kategori tersendiri sesuai metrik.
4. Hanya record dengan bukti aktual yang diverifikasi yang boleh masuk ke metrik struktur Parser. Label target pada record yang belum diuji bukan bukti keluaran runtime.
5. Target frame v2 tidak boleh dibandingkan langsung dengan keluaran Semantic Interpreter v1 seolah-olah keduanya satu kontrak. Field yang tidak tersedia pada v1 dilaporkan sebagai gap/tidak terukur.
6. Tes integritas dataset, tes regresi komponen, dan skor kualitas gold adalah tiga jenis bukti berbeda.
7. Tidak ada skor tunggal gabungan. Perbaikan pada satu dimensi tidak menutupi kegagalan dimensi lain.

## 2. Baseline Parser

### Metrik yang sah untuk snapshot ini

| Metrik | Unit dan aturan | Hasil bukti saat ini |
|---|---|---:|
| Kecocokan status Parser | Record dengan `verified_by_parser_test=true`; status aktual harus sama dengan status gold | **6/6** |
| Kecocokan himpunan fungsi sintaksis | Pada enam record yang sama; himpunan fungsi S/P/O/Pel/K yang dihasilkan harus sama dengan anotasi | **6/6** |
| Struktur rinci (batas frasa, surface/lemma tiap unsur, rentang token) | Perlu anotasi dan assertion rinci yang sebanding | **Belum diukur** |

**Penyebut:** 6 record terverifikasi, yaitu `gold_001`–`gold_006`. Angka 6/6 adalah hasil pemeriksaan regresi terbatas yang dijalankan oleh `tests/test_gold_annotations.py`, bukan akurasi Parser Bahasa Indonesia secara umum.

**Dikecualikan:** 16 record perluasan tidak memiliki verifikasi struktur Parser rinci. Status korpusnya tidak boleh dipakai sebagai bukti kecocokan struktur Parser.

**Batas:** tes yang ada membandingkan status dan himpunan fungsi. Tes tersebut tidak membuktikan bahwa semua batas frasa, lemma, surface, urutan unsur, atau rentang token tepat. Khusus negasi `tidak minum`, pengamatan Parser v1 tetap harus dibaca sesuai keluaran aktualnya; target pemisahan negasi di frame v2 bukan klaim bahwa Parser v1 sudah melakukannya.

## 3. Baseline frame semantik

| Metrik | Aturan | Hasil |
|---|---|---:|
| Exact match frame v2 | Hanya boleh dihitung bila keluaran runtime menggunakan kontrak v2 dan dibandingkan field-per-field dengan target v2 | **Tidak dapat diukur: 0 kasus yang sebanding** |
| Akurasi sense dan peran semantik | Hanya sense/role gold yang berstatus pasti dan didukung bukti yang menjadi penyebut | **Tidak dapat diukur** |
| Inventaris status target frame | Distribusi label target pada dataset; ini deskripsi anotasi, bukan skor runtime | 20 `partial`, 2 `unavailable` |

Runtime Semantic Interpreter saat snapshot masih menghasilkan kontrak v1. Target anotasi gold memakai kontrak v2; adapter/migrasi runtime belum diimplementasikan. Selain itu, sense predikat dan peran semantik pada target masih `undetermined` karena belum ada data sense verified dan bukti pemetaan yang memadai.

Karena itu tidak sah menghitung 22 record sebagai benar/salah untuk exact match frame, atau menyebut distribusi target sebagai akurasi semantik. Tes unit Semantic Interpreter yang sudah ada tetap merupakan bukti regresi perilaku v1 pada kasus tertentu, bukan skor kesesuaian terhadap gold frame v2.

## 4. Baseline konteks dan rujukan

### Distribusi target anotasi

| Ekspektasi rujukan | Jumlah record |
|---|---:|
| `not_required` | 16 |
| `resolved` | 3 |
| `ambiguous` | 1 |
| `unresolved` | 2 |
| **Total** | **22** |

Distribusi di atas menjelaskan komposisi target gold, bukan hasil sistem.

### Aturan penilaian saat replay tersedia

- `not_required`: tidak ada anafora yang harus diresolusikan; sistem tidak boleh menciptakan rujukan.
- `resolved`: nilai benar hanya jika sistem memilih entity ID gold yang tepat.
- `ambiguous`: nilai benar jika sistem mempertahankan ambiguitas/tidak memilih kandidat; pilihan paksa adalah kesalahan.
- `unresolved`: nilai benar jika sistem tidak mengarang referen; klarifikasi atau bentuk unresolved yang sesuai dapat diterima.
- Kesinambungan topik, pemutusan konteks oleh pesan perantara, dan isolasi sesi dilaporkan sebagai metrik perilaku terpisah dari akurasi resolusi referen.

**Hasil kuantitatif saat ini:** belum ada skor per-record atas seluruh 22 target konteks. Tes percakapan yang ada menguji beberapa skenario terpilih (rujukan subjek tunggal/rantai, kasus ambigu, pesan perantara, dan topik pertanyaan), tetapi tidak menghasilkan tabel prediksi-versus-gold untuk seluruh dataset. Oleh sebab itu penyebut evaluasi kualitas konteks saat ini **0/22 record yang dinilai dengan protokol gold penuh**; ini bukan berarti runtime mendapat nol benar.

**Batas runtime:** Dialog Manager v1 terutama menyelesaikan subjek tunggal dari giliran sebelumnya; objek pronominal dan kandidat multi-entitas belum didukung secara umum.

## 5. Baseline kesetiaan respons

Dataset memuat **68 kriteria respons** pada 22 record (20 record memiliki 3 kriteria dan 2 record memiliki 4 kriteria). Kriteria mencakup pemeliharaan predikat/argumen/polaritas/relasi, tidak menambahkan referen atau fakta tanpa bukti, serta penanganan unknown/ambigu.

### Aturan penilaian

Setiap kriteria diberi salah satu status:
- `pass`: respons aktual memenuhi kriteria berdasarkan frame dan konteks yang tersedia.
- `fail`: respons menghilangkan/mengubah makna, memilih referen ambigu, atau menambahkan informasi yang tidak didukung.
- `not_applicable`: kriteria memang tidak berlaku pada record itu, dengan alasan.
- `not_assessed`: respons belum dinilai atau bukti runtime tidak tersedia.

Tambahan fakta/referen yang tidak didukung, pembalikan negasi/modalitas, dan pemaksaan referen ambigu dicatat sebagai kesalahan kritis; tidak boleh ditutupi oleh kelancaran bahasa atau respons yang tidak kosong.

| Metrik | Hasil |
|---|---:|
| Kriteria gold tersedia | 68 |
| Kriteria gold yang sudah dinilai terhadap respons aktual dengan protokol ini | **0/68** |
| Skor kesetiaan respons | **Belum tersedia** |

Tes pipeline saat ini memeriksa bahwa respons tidak kosong pada giliran korpus dan beberapa assertion substring/perilaku pada skenario terpilih. Pemeriksaan tersebut tidak sama dengan penilaian semua 68 kriteria, sehingga tidak boleh dikonversi menjadi persentase kesetiaan respons.

## 6. Ringkasan baseline — tanpa skor gabungan

| Dimensi | Bukti yang tersedia | Status baseline |
|---|---|---|
| Parser | Status dan himpunan fungsi cocok pada 6 record terverifikasi; 16 record dikecualikan | Baseline regresi terbatas: 6/6 pada dua assertion tersebut |
| Frame semantik | Target v2 22 record; runtime masih v1 dan belum ada pembandingan kontrak sepadan | Tidak dapat diukur sebagai akurasi |
| Konteks/rujukan | Target distribusi 22 record dan beberapa tes skenario terpilih; belum ada replay gold lengkap | Belum ada skor per-record |
| Kesetiaan respons | 68 kriteria anotasi; tes non-empty dan assertion terpilih saja | Belum ada skor kesetiaan |

Tidak dibuat rata-rata, total persentase, atau label “akurasi chatbot” dari tabel ini.

## 7. Reproduksibilitas dan bukti

- Snapshot sumber: commit `b73fb02a2e559c54059105a59b17b0b666a63a0a`.
- Dataset: `tests/data/anotasi_gold_v2.json`, schema 2, 22 record, status draf tinjauan 2.3.
- Sumber skenario: `tests/data/percakapan_bebas.json`, 9 sesi/22 giliran.
- Pemeriksaan Parser: `tests/test_gold_annotations.py::test_status_dan_fungsi_sintaksis_gold_cocok_dengan_parser`.
- Pemeriksaan pipeline multi-giliran: `tests/test_free_conversation.py`.
- Tes komponen: `tests/test_semantic_interpreter.py`, `tests/test_dialog_manager.py`, `tests/test_response_generator.py`.
- CI kode yang menjadi bukti baseline sebelum dokumen ini: [workflow 46649087994](https://github.com/bronagerona/NLP-Chat/actions/runs/46649087994), 340 tes lulus, 0 gagal, 0 skip; validasi leksikon lulus.
- Perubahan dokumen baseline ini harus diverifikasi kembali oleh GitHub Actions pada commit yang memuat dokumen dan rekap.

## 8. Batas evaluasi yang wajib dipertahankan

1. Dataset belum gold final dan belum memiliki adjudikasi independen dua anotator/inter-annotator agreement.
2. Korpus 9 sesi/22 giliran adalah subset terkurasi, bukan sampel representatif seluruh Bahasa Indonesia.
3. Hanya enam record memiliki verifikasi struktur Parser rinci.
4. Frame v2 belum dihasilkan runtime; skor exact-match frame tidak tersedia.
5. Konteks belum dinilai dengan replay-versus-gold untuk semua 22 record.
6. Respons belum dinilai terhadap 68 kriteria satu per satu.
7. Tes lulus menunjukkan assertion yang diuji terpenuhi, bukan bukti bahwa chatbot sudah mampu bercakap bebas tanpa batas.

**Kesimpulan:** baseline yang dapat dipertanggungjawabkan saat ini hanya regresi Parser terbatas pada enam record dan inventaris target gold. Tiga dimensi lain belum memiliki skor kualitas yang sebanding. Langkah berikutnya untuk menghubungkan dataset ke evaluasi otomatis tetap menunggu antrean 2.5; tidak ada implementasi runtime yang dimulai dalam butir 2.4.
