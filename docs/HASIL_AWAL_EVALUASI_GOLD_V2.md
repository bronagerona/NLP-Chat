# Hasil Awal Evaluasi Gold v2 — butir 2.5

**Status:** evaluasi regresi awal terhubung; evaluasi kualitas penuh belum tersedia.  
**Commit kode diuji:** `aef89a56f959cd9d8eb2228abb512c2b387b6b12`.  
**Dataset:** `tests/data/anotasi_gold_v2.json`, schema 2, status `ditinjau_2_3_belum_gold_final`, 22 record dari 9 sesi/22 giliran.  
**Kamus:** tidak diubah; tetap 550 lema/12 POS.

## 1. Tes dan pengukuran yang kini terhubung

File baru `tests/test_gold_evaluation.py` menyediakan tiga tes evaluasi berbasis dataset:

1. `test_parser_gold_terverifikasi_dibandingkan_dengan_bukti_parser_aktual`: menjalankan Parser untuk enam record dengan `verified_by_parser_test=true`, lalu membandingkan status, pola, dan urutan fungsi aktual dengan `parser_observation` serta provenance target frame.
2. `test_replay_gold_seluruh_sesi_cocok_dengan_status_korpus_sumber`: membangun Chatbot terpisah untuk setiap sesi, memutar ulang giliran sesuai urutan dataset, lalu membandingkan status Parser dan status Semantic Interpreter dengan label korpus sumber. Respons diperiksa hanya agar tidak kosong sebagai smoke check, bukan sebagai penilaian kesetiaan.
3. `test_inventaris_evaluasi_memisahkan_dimensi_yang_dapat_dinilai`: mengunci cakupan 22 record, enam record Parser terverifikasi, distribusi target rujukan, dan jumlah kriteria respons; tidak menghitung skor kualitas dari anotasi yang belum dapat dinilai otomatis.

Tes integritas yang sudah ada di `tests/test_gold_annotations.py` tetap dipertahankan. Tes evaluasi baru tidak mengganti atau menghapusnya.

## 2. Hasil awal per dimensi

### Parser

| Pengukuran | Hasil |
|---|---:|
| Record gold terverifikasi | 6 |
| Status aktual cocok dengan `parser_observation` | **6/6** |
| Pola aktual cocok | **6/6** |
| Urutan fungsi sintaksis aktual cocok | **6/6** |

Penyebut hanya enam record terverifikasi (`gold_001`–`gold_006`). Enam belas record lain tidak dimasukkan ke skor Parser karena belum memiliki verifikasi Parser rinci.

### Frame semantik

| Pengukuran | Hasil |
|---|---:|
| Replay status semantik pipeline vs label korpus sumber | **22/22 cocok** |
| Exact-match frame v2 | **Belum dapat diukur** |

Kecocokan 22/22 di atas hanya menyatakan status pipeline v1 (`lengkap/sebagian/tidak_tersedia`) cocok dengan label korpus. Ini bukan akurasi frame semantik. Runtime belum menghasilkan kontrak frame v2 dan target sense/peran semantik masih undetermined. Tidak ada perbandingan makna field-per-field yang sah.

### Konteks dan rujukan

| Ekspektasi target anotasi | Jumlah |
|---|---:|
| `not_required` | 16 |
| `resolved` | 3 |
| `ambiguous` | 1 |
| `unresolved` | 2 |
| **Total** | **22** |

Replay 22 giliran berjalan dalam sembilan instance Chatbot yang terpisah, sehingga riwayat antarsesi tidak dicampur. Namun tes ini belum membandingkan prediksi entity ID/keputusan resolusi aktual dengan target konteks pada semua record. **Skor kualitas resolusi konteks belum tersedia.** Tes perilaku rujukan terpilih yang sudah ada tetap merupakan regresi skenario, bukan skor gold 22 record.

### Kesetiaan respons

| Pengukuran | Hasil |
|---|---:|
| Kriteria respons pada dataset | 68 |
| Respons aktual yang diperiksa tidak kosong pada replay | 22/22 |
| Kriteria yang dinilai pass/fail terhadap respons aktual | **0/68** |
| Skor kesetiaan respons | **Belum tersedia** |

Respons tidak kosong hanya membuktikan pipeline menghasilkan teks. Itu tidak membuktikan isi respons setia terhadap frame/konteks. Enam puluh delapan kriteria masih berupa anotasi editorial berbahasa alami dan belum mempunyai evaluator otomatis yang tervalidasi; tidak ada skor yang diklaim.

## 3. Ringkasan tanpa skor gabungan

| Dimensi | Hasil awal | Makna yang boleh disimpulkan |
|---|---|---|
| Parser | 6/6 pada status, pola, dan urutan fungsi | Regresi Parser cocok untuk subset gold terverifikasi saja |
| Frame semantik | Status pipeline v1 22/22 cocok dengan label korpus; frame v2 belum terukur | Cakupan regresi status, bukan akurasi semantik |
| Konteks/rujukan | 22 giliran direplay; target rujukan terinventarisasi, prediksi belum dinilai penuh | Isolasi sesi dan replay diuji; skor resolusi belum tersedia |
| Kesetiaan respons | 22/22 menghasilkan teks; 0/68 kriteria dinilai | Smoke check saja; kesetiaan isi belum terukur |

Tidak ada rata-rata atau skor tunggal kualitas chatbot.

## 4. Bukti CI

GitHub Actions untuk commit kode `aef89a56f959cd9d8eb2228abb512c2b387b6b12`:

- [Workflow 46656103307](https://github.com/bronagerona/NLP-Chat/actions/runs/46656103307) — completed/success.
- Log: validasi leksikon sukses; `Ran 343 tests`, `OK`; 343 lulus, 0 gagal, 0 skip.
- Tiga tes baru pada `tests/test_gold_evaluation.py` seluruhnya `ok`.
- Jumlah test method bertambah dari 340 menjadi 343. Tidak ada tes yang di-skip.

**Tes lokal:** tidak dijalankan pada lingkungan kerja ini; hasil lokal tidak diklaim. Verifikasi yang tersedia adalah GitHub Actions.

## 5. Batas dan tindak lanjut

1. Dataset tetap draf, bukan gold final; belum ada adjudikasi independen dua anotator/inter-annotator agreement.
2. Enam record Parser terverifikasi belum mewakili semua konstruksi Bahasa Indonesia.
3. Replay status 22 record menggunakan label korpus sumber, bukan gold semantic frame yang sebanding.
4. Runtime Semantic Interpreter masih v1; target frame v2 belum dapat dinilai exact-match.
5. Konteks/rujukan belum memiliki tabel prediksi-versus-target per record.
6. Respons belum dinilai terhadap 68 kriteria. Pemeriksaan teks tidak kosong bukan evaluasi kesetiaan.
7. Korpus hanya 9 sesi/22 giliran; tidak mewakili percakapan bebas tanpa batas.

**Kesimpulan:** dataset gold kini terhubung ke regresi Parser untuk enam record terverifikasi dan replay pipeline untuk 22 giliran. Hasil awal mendukung klaim regresi terbatas tersebut saja. Tiga dimensi kualitas frame v2, resolusi konteks menyeluruh, dan kesetiaan respons tetap belum memiliki skor. Tidak ada perubahan runtime, data gold, korpus sumber, KB/Retrieval, atau kamus.
