# CHECKLIST V3 — PEMULIHAN DAN PENYEDERHANAAN ARSITEKTUR NLP-CHAT

**Status:** Aktif  
**Prioritas:** Menggantikan antrean pengembangan V2 sampai pemulihan arsitektur selesai.  
**Aturan:** Kerjakan berurutan. Jangan melompati gerbang keputusan. Jangan menandai tahap selesai tanpa bukti.

## Tujuan utama — menentukan tool yang diperlukan dan membuang tool yang tidak diperlukan

## STATUS OTORITATIF CHECKLIST — 2 Desember 2026

Bagian ini adalah acuan status terkini dan mengesampingkan catatan audit/implementasi lama di bawahnya jika ada perbedaan. Catatan lama dipertahankan sebagai riwayat, bukan antrean pekerjaan baru.

- Tahap 0: SELESAI.
- Tahap 1: SELESAI berdasarkan inventarisasi, peta dependensi lintas-modul, bukti pemanggilan, tabel keputusan, migrasi yang telah dijalankan, dan hasil CI. Tidak ada audit awal yang perlu diulang.
- Tahap 2: SELESAI. Putusan seluruh komponen tercatat pada tabel keputusan di bawah.
- Tahap 3: SELESAI. Arsitektur target ditetapkan di bawah berdasarkan keputusan yang sudah ada; bukan desain ulang.
- Tahap 4: BERLANGSUNG. Migrasi yang telah selesai tidak dibuka kembali. Hanya item implementasi yang benar-benar tersisa yang dikerjakan.
- Tahap 5: BELUM SELESAI. Satu rangkaian pengujian akhir akan dilakukan setelah migrasi Tahap 4 selesai.
- Tahap 6: BELUM SELESAI. Dilakukan sekali setelah Tahap 5 lulus.

**Aturan anti-pengulangan:** status [x] dan bukti commit/CI adalah final untuk pekerjaan tersebut. Jangan mengaudit ulang komponen yang sudah selesai. Kotak yang belum dicentang berarti pekerjaan/gerbang itu memang belum selesai, bukan perintah mengulang tahap sebelumnya. Pemeriksaan tambahan hanya boleh dilakukan untuk kegagalan tes atau hambatan spesifik yang baru ditemukan.

## Arsitektur target yang ditetapkan (Tahap 3)

```text
Masukan pengguna
  -> Chat Interface
  -> Chatbot (orkestrator)
      -> Tokenizer
      -> Normalizer
      -> Morphological Analyzer (pencocokan kamus + morfologi)
      -> Parser (struktur sintaksis)
      -> Semantic Interpreter (frame makna)
      -> Intent Recognition (sapaan pembuka/fragmen sosial saja)
      -> Dialog Manager (konteks, rujukan, topik, fakta + provenance)
      -> Answer Tool (satu-satunya pembentuk respons alami dinamis)
  -> Chat Interface menampilkan respons
```

Kontrak batas:
- Dictionary Loader v2 memuat dan memvalidasi kamus kanonis; Chatbot menggunakan satu kumpulan record dan proyeksi yang dibentuk dari record yang sama.
- `main.py` hanya CLI analisis dan wrapper kompatibilitas; `run_chatbot.py` hanya entry point.
- Skrip `scripts/` dan workflow GitHub Actions adalah alat pengembangan/CI, bukan komponen runtime percakapan.
- Response Generator, Lexical Analyzer terpisah, Semantic Frame v2, Knowledge Base, dan Knowledge Retrieval tidak ada dalam runtime akhir. Response Generator dan Lexical Analyzer sudah dihapus setelah migrasi; Semantic Frame v2 sudah dihapus; KB/Retrieval tidak boleh ditambahkan kembali.
- Answer Tool tetap wajib ada dan menjadi satu-satunya pemilik pembentukan respons. Tidak ada template dialog atau generator jawaban kedua.


Checklist V3 dibuat untuk menghasilkan keputusan final tentang **setiap tool, modul, generator, dan komponen runtime NLP-Chat**:

- **DIPERLUKAN — PERTAHANKAN:** hanya jika komponen memiliki tanggung jawab unik yang memang dibutuhkan sistem.
- **TUMPANG TINDIH — GABUNGKAN:** jika tugasnya sama dengan komponen lain; pilih satu pemilik dan pindahkan tanggung jawab ke sana.
- **TIDAK DIPERLUKAN — HAPUS DARI RUNTIME:** jika tidak memiliki fungsi unik yang dibutuhkan atau seluruh pekerjaannya sudah ditangani pemilik lain.

**Hasil akhir yang wajib:** daftar lengkap komponen dengan keputusan tegas, arsitektur akhir yang hanya mempertahankan tool yang diperlukan, dan penghapusan tool/logika yang tidak diperlukan atau tumpang tindih. Tidak boleh berhenti pada inventarisasi, audit, atau saran penyesuaian. Audit hanyalah cara untuk memperoleh bukti sebelum memutuskan; tujuan checklist ini adalah memutuskan dan melaksanakan penyederhanaan arsitektur.

Jangan mempertahankan komponen hanya karena sudah pernah dibuat, sudah memiliki tes, atau membutuhkan sedikit penyesuaian. Setiap komponen harus membuktikan bahwa tugasnya unik dan diperlukan.

## Keputusan arsitektur yang sudah ditetapkan pengguna

- **Answer Tool WAJIB ADA dan WAJIB DIPERTAHANKAN.** Fungsinya adalah membentuk jawaban alami secara dinamis berdasarkan makna yang dipahami, konteks percakapan, dan fakta yang tersedia.
- Audit komponen lain harus menilai apakah ada tool atau modul yang mengambil alih, menduplikasi, atau mengulang tanggung jawab Answer Tool.
- Jika ditemukan tumpang tindih dengan tanggung jawab Answer Tool, **Answer Tool tetap dipertahankan**. Komponen lain yang menduplikasi tugas tersebut harus digabungkan ke pemilik yang tepat atau dihapus dari runtime; jangan menghapus Answer Tool untuk menyelesaikan duplikasi.
- Komponen lain tetap boleh dipertahankan hanya jika terbukti memiliki tanggung jawab pendukung yang berbeda dan benar-benar diperlukan. Nama atau keberadaannya saja bukan alasan untuk mempertahankannya.
- Keputusan ini tidak mengizinkan Answer Tool membuat dialog template, bank kalimat, skrip, atau menebak fakta. Jawaban tetap harus dinamis dan berpijak pada bukti.

## Larangan dan batas tetap

- DILARANG menggunakan Knowledge Base (KB) atau Retrieval dalam runtime percakapan.
- DILARANG membuat atau menggunakan dialog template, bank dialog, skrip, daftar balasan siap pakai, atau pemetaan intent/kategori masukan ke kalimat karakter.
- Jawaban karakter harus dibentuk secara dinamis dari makna yang dipahami, konteks, dan fakta yang tersedia; jangan mengarang fakta.
- Jangan menambah tool, generator, lapisan, atau modul baru sebelum audit membuktikan ada tanggung jawab unik yang belum memiliki pemilik.
- Jangan mengubah kamus selama pemulihan tanpa persetujuan eksplisit. Ketentuan kamus tetap: 550 lemma, 12 POS, satu POS dan satu makna utama per lemma, dengan `data/kamus.json` sebagai satu-satunya sumber kebenaran.
- Jangan menghapus file atau komponen hanya berdasarkan nama. Telusuri pemanggilan, dependensi, tes, dan perilaku runtime terlebih dahulu.
- Semua perubahan kode dan dokumentasi dilakukan di GitHub, bukan di Termux. Termux hanya untuk pengujian interaktif setelah CI terkait lulus.
- Jangan membuat release atau tag tanpa persetujuan eksplisit.

## Tahap 0 — Bekukan pekerjaan dan tetapkan V3 sebagai antrean aktif

- [x] 0.1 Hentikan sementara implementasi fitur dan integrasi Answer Tool. Jangan menambah atau memperbaiki tool selama audit.
- [x] 0.2 Catat commit dasar, status CI, dan pekerjaan yang belum selesai agar kondisi awal dapat dipulihkan.
- [x] 0.3 Tetapkan dokumen ini sebagai satu-satunya antrean pekerjaan aktif. CHECKLIST_V2 tetap disimpan sebagai riwayat; jangan melanjutkan item V2 secara paralel.
- [x] 0.4 Catat komponen yang sudah dibuat pada tahap sebelumnya, termasuk Answer Tool, Response Generator, Dialog Manager, Intent Recognition, Semantic Interpreter, Parser, dan Chatbot. Pencatatan bukan persetujuan untuk mempertahankannya.

**Bukti Tahap 0:**
- Branch aktif: `main`.
- Commit dasar dan HEAD saat pembekuan: `6da436d15ba1523c0bef577e06f6142ceb3916a5`.
- CI commit dasar: workflow `NLP-Chat checks`, run `46792559193`, hasil `success`.
- Checklist V2 dipertahankan sebagai arsip; V3 adalah antrean aktif.
- Implementasi fitur dan integrasi Answer Tool ditangguhkan. Belum ada kode runtime yang diubah atau komponen yang dihapus.
- Komponen yang akan dinilai pada audit: Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Answer Tool, Response Generator, Chatbot/orchestrator, serta modul runtime lain yang ditemukan dari inventarisasi dan penelusuran pemanggilan.

**Kriteria lulus:** pengembangan fitur berhenti sementara, kondisi awal tercatat, dan hanya V3 yang menjadi antrean aktif.

## Tahap 1 — Satu audit menyeluruh berbasis kode dan alur runtime

- [x] 1.1 Inventarisasi struktur repository, modul runtime, entry point, skrip pendukung, workflow, data, dan berkas tes.
- [x] 1.2 Telusuri seluruh titik pemanggilan dan dependensi antarkomponen; bedakan kode aktif, kode uji, kode mati, dan kode legacy.
- [x] 1.3 Untuk setiap komponen, tulis tugas yang benar-benar dikerjakan berdasarkan implementasi, bukan nama, komentar, atau rencana lama.
- [x] 1.4 Petakan siapa yang melakukan interpretasi bahasa, penentuan fungsi ujaran, pengelolaan konteks/fakta, pengambilan keputusan, pembentukan proposisi jawaban, realisasi bahasa, dan orkestrasi.
- [x] 1.5 Temukan tanggung jawab yang dikerjakan ganda, keputusan yang tersebar, data yang dihitung ulang, pemanggilan berputar, serta komponen yang tidak memberi kontribusi unik.
- [x] 1.6 Periksa tes dan hasil CI untuk mengetahui perilaku yang benar-benar terbukti. Tes yang lulus tidak otomatis membuktikan desain komponen diperlukan.
- [x] 1.7 Untuk setiap temuan, sertakan bukti berupa file, fungsi/kelas, jalur pemanggilan, dan tes terkait. Jangan menyimpulkan dari dugaan.

**Catatan penelusuran sub-tahap 1.2 — dependensi Response Generator (branch `main`):**

- Satu-satunya impor runtime langsung yang ditemukan pada jalur percakapan adalah `src/chatbot.py`: `from src.response_generator import buat_respons, realisasikan_jawaban`.
- `Chatbot.kirim()` memanggil `realisasikan_jawaban()` untuk hasil Answer Tool berstatus `jawaban_lengkap`; untuk hasil pertanyaan yang belum lengkap dan semua ujaran lainnya, ia memanggil `buat_respons()`.
- `src/chat_interface.py` hanya memanggil `Chatbot.kirim()`; `run_chatbot.py` hanya menjalankan `jalankan()`. Keduanya tidak memanggil Response Generator secara langsung.
- `tests/test_response_generator.py` menguji kedua fungsi secara langsung. `tests/test_chatbot.py` menguji pipeline Chatbot dan mencantumkan keberadaan `src/response_generator.py`.
- Dengan demikian, jalur runtime yang harus dialihkan adalah Chatbot → Answer Tool. Tes khusus Response Generator juga harus dipindahkan/ditulis ulang sebagai tes perilaku Answer Tool sebelum modul lama dihapus.
- Belum ada perubahan kode runtime. Belum aman menghapus file karena `buat_respons()` masih menangani pernyataan, perintah, sapaan, dan klarifikasi, sedangkan Answer Tool saat ini baru membentuk proposisi jawaban faktual.

**Status:** penelusuran dependensi Response Generator sudah memiliki bukti awal, tetapi sub-tahap 1.2 tetap terbuka sampai titik pemanggilan dan dependensi seluruh komponen selesai ditelusuri. Pencarian kode GitHub tidak menghasilkan hasil, sehingga kesimpulan ini dibatasi pada file yang diperiksa langsung.

**Catatan penelusuran sub-tahap 1.2 — Answer Tool, Dialog Manager, Intent Recognition, dan Semantic Interpreter (branch `main`):**

- `src/dialog_manager.py::kelola_dialog()` memperbarui riwayat (maksimal 10 giliran), mengelola rujukan pronominal dari giliran sebelumnya, mempertahankan topik aktif untuk pertanyaan eliptis, dan menyimpan klaim deklaratif positif lengkap sebagai fakta dengan provenance pembicara/giliran/teks serta certainty `dinyatakan_pembicara`.
- Dialog Manager mengembalikan `fakta_tersedia`, `makna` yang diperkaya resolusi rujukan, `konteks_terkait`, dan status dialog. Implementasinya tidak membentuk kalimat balasan. Tanggung jawab konteks/fakta ini berbeda dari pembentukan jawaban; pertahankan sementara sebagai pemilik konteks.
- `src/answer_tool.py::bentuk_jawaban()` menerima interpretasi semantik dan fakta tersedia, mencocokkan predikat/subjek/relasi, menolak fakta tanpa provenance, mengembalikan informasi_tidak_tersedia bila tidak ada fakta, dan perlu_klarifikasi bila nilai fakta yang cocok bertentangan. Ia membentuk proposisi jawaban, tetapi belum menghasilkan bahasa alami.
- `src/semantic_interpreter.py::interpretasi_semantik()` membentuk frame makna dari hasil Parser, termasuk jenis ujaran, peran, predikat, polaritas, target pertanyaan, serta struktur klausa majemuk. Ini merupakan pemilik representasi makna.
- `src/intent_recognition.py::kenali_intent()` mengklasifikasikan sapaan, fragmen sosial, permintaan, dan pertanyaan berdasarkan pola/token serta bukti parser/semantik. Ada potensi duplikasi: Semantic Interpreter sudah menyediakan `makna.jenis` dan `jenis_kalimat`, sementara Intent Recognition mengklasifikasikan kembali pertanyaan/permintaan dan Chatbot memakai label intent untuk mengendalikan jalur Answer Tool.
- Keputusan sementara: Dialog Manager dipertahankan sebagai pengelola konteks/fakta; Answer Tool dipertahankan dan kelak mengambil alih seluruh pembentukan bahasa dari Response Generator; Semantic Interpreter dipertahankan sebagai pembentuk frame makna; Intent Recognition belum diputuskan sampai pemetaan pemakaiannya di seluruh runtime dan tes selesai.
- Belum ada perubahan kode runtime dan belum ada penghapusan. Catatan ini adalah bukti parsial untuk 1.2, bukan tanda bahwa 1.2 selesai.

**Bukti sub-tahap 1.1 — inventarisasi struktur repository (branch `main`):**

- Entry point/runtime: `run_chatbot.py`, `main.py`, `src/chat_interface.py`, `src/chatbot.py`.
- Modul `src/`: `answer_tool.py`, `chatbot.py`, `dialog_manager.py`, `intent_recognition.py`, `parser.py`, `semantic_interpreter.py`, `semantic_frame_v2.py`, `dictionary_loader_v2.py`, `lexical_analyzer.py`, `morphological_analyzer.py`, `normalizer.py`, `tokenizer.py`, serta `__init__.py`.
- Skrip pendukung: `scripts/candidate_linguistic_integration.py`, `scripts/lexicon_admission.py`, `scripts/validate_kamus.py`.
- Data: `data/kamus.json`, `kamus/kandidat_lema.json`.
- Otomasi: `.github/workflows/ci.yml`, `.github/workflows/lexicon-admission.yml`.
- Tes: berkas `tests/test_*.py`, termasuk tes Answer Tool (termasuk realisasi respons), Chatbot, Dialog Manager, Intent Recognition, Parser, Semantic Interpreter, serta tes pipeline dan kamus.
- Dokumen utama: `README.md` dan `docs/CHECKLIST_V3.md`.

**Batas hasil 1.1:** inventarisasi struktur selesai. Belum ada keputusan penghapusan file berdasarkan nama. Status aktif/mati/legacy dan seluruh relasi pemanggilan masih harus dibuktikan pada sub-tahap 1.2–1.3.

**Kriteria lulus:** satu peta arsitektur aktual dan satu daftar temuan berbukti selesai. Audit ini tidak diulang dari awal kecuali ditemukan bukti baru yang mengubah keputusan.

## Tahap 2 — Putusan tegas untuk setiap komponen

- [x] 2.1 Buat tabel keputusan untuk setiap komponen: nama, tanggung jawab aktual, bukti, tumpang tindih, keputusan, dan alasan.
- [x] 2.2 Beri tepat satu keputusan: **PERTAHANKAN**, **GABUNGKAN KE [nama pemilik]**, atau **HAPUS DARI RUNTIME**.
- [x] 2.3 Tetapkan satu pemilik untuk setiap tanggung jawab. Tidak boleh ada dua pemilik untuk pekerjaan yang sama.
- [x] 2.4 Jika dua komponen mengerjakan tugas yang sama, pilih satu pemilik berdasarkan fungsi yang paling tepat dan hapus tanggung jawab duplikat dari komponen lainnya. Jangan menyempurnakan keduanya.
- [x] 2.5 Jika sebuah komponen tidak memiliki tugas unik yang diperlukan, putuskan untuk menghapusnya dari runtime. Jangan mempertahankannya karena investasi waktu sebelumnya.
- [x] 2.6 Bedakan penghapusan dari runtime dengan penghapusan file permanen. Penghapusan file hanya dilakukan setelah dependensi, tes, dan kebutuhan riwayat diperiksa.
- [x] 2.7 Jangan mulai perubahan kode sebelum seluruh komponen dalam cakupan audit memiliki putusan dan arsitektur target disetujui secara dokumenter.

**Kriteria lulus:** tidak ada komponen tanpa keputusan, tidak ada tanggung jawab tanpa pemilik, dan tidak ada tanggung jawab dengan lebih dari satu pemilik.

## Tahap 3 — Tetapkan arsitektur target yang sederhana

- [x] 3.1 Gambar alur runtime target dari masukan sampai keluaran berdasarkan putusan Tahap 2.
- [x] 3.2 Definisikan satu tanggung jawab, masukan, keluaran, dan batas keputusan untuk setiap komponen yang dipertahankan.
- [x] 3.3 Pastikan hanya satu komponen yang bertanggung jawab membentuk proposisi jawaban.
- [x] 3.4 Pastikan hanya satu jalur yang bertanggung jawab merealisasikan proposisi menjadi bahasa alami.
- [x] 3.5 Pastikan pengelolaan konteks/fakta tidak mengambil alih interpretasi bahasa atau pembentukan jawaban.
- [x] 3.6 Pastikan orkestrator hanya mengatur aliran dan kontrak antarkomponen, bukan mengulang pekerjaan internal komponen.
- [x] 3.7 Tetapkan kontrak data yang diperlukan saja. Jangan menambah lapisan atau abstraksi tanpa kebutuhan yang dibuktikan.
- [x] 3.8 Dokumentasikan komponen yang dipertahankan, digabungkan, dan dikeluarkan dari runtime beserta alur target.

**Kriteria lulus:** arsitektur target dapat dijelaskan secara sederhana; setiap pekerjaan memiliki satu pemilik dan satu jalur yang jelas.

## Tahap 4 — Bersihkan dan migrasikan implementasi

- [ ] 4.1 Kerjakan migrasi sesuai urutan dependensi yang sudah dipetakan.
- [ ] 4.2 Pindahkan tanggung jawab hasil keputusan penggabungan ke pemilik tunggalnya.
- [ ] 4.3 Hapus logika duplikat dari komponen yang bukan pemilik tanggung jawab.
- [ ] 4.4 Hapus pemanggilan, adapter, state, konfigurasi, dan dependensi runtime yang hanya diperlukan komponen yang dikeluarkan.
- [ ] 4.5 Hapus komponen dari runtime setelah seluruh pemanggil dan dependensinya ditangani.
- [ ] 4.6 Jangan meninggalkan dua jalur aktif untuk pekerjaan yang sama, termasuk jalur fallback yang diam-diam mengulang keputusan atau pembentukan jawaban.
- [ ] 4.7 Pertahankan perilaku yang memang sudah benar; jangan melakukan perombakan bagian yang tidak terkait tanpa bukti.
- [ ] 4.8 Perbarui dokumentasi arsitektur dan rekap pengujian berdasarkan perubahan nyata.

**Kriteria lulus:** implementasi mengikuti arsitektur target; komponen yang dikeluarkan tidak lagi dipanggil runtime; tidak ada logika ganda yang tertinggal.

## Tahap 5 — Uji fungsi dan pastikan tidak ada tumpang tindih

- [ ] 5.1 Jalankan tes unit dan integrasi yang relevan untuk setiap komponen yang dipertahankan.
- [ ] 5.2 Tambahkan tes kontrak yang membuktikan setiap tanggung jawab dijalankan oleh pemilik tunggal.
- [ ] 5.3 Uji bahwa komponen non-pemilik tidak mengulang keputusan atau membentuk keluaran kedua.
- [ ] 5.4 Uji alur percakapan dari masukan sampai jawaban melalui runtime sebenarnya.
- [ ] 5.5 Gunakan kalimat uji yang seluruh lemmanya tersedia di kamus, alami dalam bahasa Indonesia, logis dalam konteks percakapan, dan memiliki jawaban yang sesuai dengan fakta serta sudut pandang peserta.
- [ ] 5.6 Uji jawaban lengkap, parsial, fakta tidak tersedia, rujukan peserta, konflik fakta, dan kebutuhan klarifikasi sesuai kemampuan yang memang diimplementasikan.
- [ ] 5.7 Pastikan tidak ada tebakan fakta, pemindahan fakta antarpartisipan, KB/Retrieval runtime, atau dialog template.
- [ ] 5.8 Jalankan seluruh CI terkait dan catat hasil aktual. Jangan menyebut lulus sebelum hasil CI final berhasil.

**Kriteria lulus:** tes fungsi lulus, tes anti-tumpang-tindih lulus, skenario percakapan alami lulus, dan seluruh CI terkait berhasil.

## Tahap 6 — Audit penutup dan pemulihan selesai

- [ ] 6.1 Lakukan pemeriksaan akhir terarah terhadap arsitektur hasil migrasi, bukan mengulang audit awal tanpa alasan.
- [ ] 6.2 Cocokkan implementasi aktual dengan tabel keputusan dan arsitektur target.
- [ ] 6.3 Pastikan setiap tanggung jawab hanya memiliki satu pemilik dan tidak ada komponen runtime tanpa fungsi unik.
- [ ] 6.4 Pastikan tidak ada KB/Retrieval atau sistem dialog template dalam runtime.
- [ ] 6.5 Pastikan aturan kamus tetap utuh dan tidak ada perubahan dataset yang tidak disetujui.
- [ ] 6.6 Lengkapi rekap dengan bukti perubahan, tes, CI, dan daftar komponen yang dihapus/digabungkan/dipertahankan.
- [ ] 6.7 Nyatakan pemulihan selesai hanya jika semua kriteria Tahap 0–6 terpenuhi.

**Kriteria lulus akhir:** arsitektur lebih sederhana, setiap tanggung jawab memiliki satu pemilik, duplikasi runtime telah disingkirkan, fungsi yang dipertahankan terbukti lewat tes, dan CI terkait berhasil.

## Aturan pelaksanaan agar pekerjaan tidak berputar-putar

1. Kerjakan hanya satu sub-tahap pada satu waktu.
2. Sebelum mengubah kode, laporkan hasil dan keputusan audit yang relevan.
3. Jangan meminta pengguna awam memilih keputusan teknis. Berikan rekomendasi final beserta bukti dan alasannya.
4. Jangan membuat audit baru untuk pertanyaan yang sudah dijawab oleh bukti audit yang ada.
5. Jika bukti belum cukup, nyatakan bagian spesifik yang belum diketahui dan lakukan pemeriksaan terbatas untuk menutup celah itu.
6. Setelah satu sub-tahap selesai, laporkan hasil, bukti, status CI bila relevan, dan satu pekerjaan berikutnya. Lalu berhenti menunggu persetujuan untuk lanjut.
7. Jangan menandai checklist selesai hanya karena dokumentasi diperbarui atau CI dokumentasi hijau.


**Catatan penelusuran sub-tahap 1.2 — Parser, Semantic Interpreter, dan Semantic Frame v2 (branch `main`):**

- `src/chatbot.py` mengimpor dan memanggil `parse_teks()` dari Parser, lalu meneruskan hasilnya ke `interpretasi_semantik()`. Ini membuktikan Parser dan Semantic Interpreter berada di jalur runtime utama.
- Parser memasok struktur sintaksis dan metadata klausa; Semantic Interpreter mengubah hasil itu menjadi makna percakapan yang dipakai Chatbot dan Answer Tool.
- `src/semantic_frame_v2.py::interpretasi_frame_v2()` adalah adapter tambahan dari kontrak Parser v1. Ia menghasilkan skema frame v2 dengan mention, kandidat/peran semantik yang belum ditentukan, relasi klausa, polaritas, negasi, modalitas, dan ketidakpastian.
- Tidak ditemukan pemanggilan `interpretasi_frame_v2()` pada `src/chatbot.py`; pipeline utama hanya memakai Semantic Interpreter. Pencarian kode GitHub untuk nama fungsi/modul tidak menghasilkan hasil, sehingga kesimpulan pemakaian runtime dibatasi pada jalur yang diperiksa.
- `tests/test_semantic_frame_v2.py` menguji adapter v2 secara langsung; `tests/test_semantic_interpreter.py` menguji interpretasi legacy yang benar-benar dipakai runtime. Keduanya punya kontrak keluaran berbeda. Tes v2 membuktikan fitur tambahan seperti relasi klausa, metadata klausa, negasi/modalitas eksplisit, dan uncertainty, tetapi keberadaan tes bukan bukti bahwa adapter harus berada di runtime.
- **Putusan sementara:** Parser dipertahankan sebagai pemilik analisis sintaksis; Semantic Interpreter dipertahankan sebagai pemilik representasi makna runtime. Semantic Frame v2 **dikeluarkan dari jalur runtime utama untuk saat ini** dan tidak boleh menjadi lapisan interpretasi kedua. File/tes v2 belum dihapus sebelum audit cakupan seluruh repository dan keputusan Tahap 2.
- Belum ada perubahan kode runtime dan belum ada penghapusan file. Sub-tahap 1.2 tetap terbuka sampai seluruh komponen dan titik pemanggilannya selesai ditelusuri.


**Catatan penelusuran sub-tahap 1.2 — Intent Recognition dan tesnya (branch `main`):**

- `src/intent_recognition.py::kenali_intent()` memakai tokenisasi/normalisasi, bukti Parser, dan bukti Semantic Interpreter untuk mengklasifikasikan sapaan awal, fragmen sosial, permintaan, pertanyaan, atau `unknown`.
- `tests/test_intent_recognition.py` menguji sapaan awal (hanya giliran pertama), fragmen sosial `Terima kasih`, pertanyaan dari Parser/tanda tanya, permintaan dengan penanda atau predikat `minta`, serta pencegahan salah klasifikasi `Aku tolong dia`.
- Terdapat tumpang tindih: Intent Recognition mengklasifikasikan pertanyaan dari `jenis_kalimat` Parser, padahal Semantic Interpreter sudah memberi `makna.jenis = pertanyaan` dan target pertanyaan. Permintaan juga sebagian dikenali dari jenis kalimat Parser atau informasi predikat semantik.
- Ada tanggung jawab unik yang belum terbukti dimiliki komponen lain: klasifikasi sapaan pembuka yang dibatasi giliran pertama dan fragmen sosial seperti terima kasih. Intent Recognition juga menyediakan label fungsi ujaran yang dipakai Chatbot untuk mengendalikan jalur pemrosesan.
- **Putusan sementara:** pertahankan Intent Recognition sebagai pemilik klasifikasi fungsi interaksi yang tidak sama dengan representasi makna; sederhanakan agar tidak mengulang klasifikasi pertanyaan/jenis ujaran yang sudah tersedia dari Parser/Semantic Interpreter. Gunakan hasil Parser/Semantic Interpreter sebagai bukti, bukan menghitung ulang kategori yang sudah diputuskan di sana. Detail kontrak dan pemanggil akan difinalkan pada Tahap 2 setelah penelusuran seluruh komponen.
- Belum ada perubahan kode runtime atau tes. Sub-tahap 1.2 tetap terbuka.


**Catatan penelusuran sub-tahap 1.2 — Dialog Manager dan integrasi Chatbot (branch `main`):**

- `src/chatbot.py::Chatbot.kirim()` meneruskan hasil Semantic Interpreter ke `kelola_dialog()`, lalu memakai `hasil_dialog["fakta_tersedia"]` dan seluruh `hasil_dialog` sebagai masukan Answer Tool. Ini membuktikan Dialog Manager memasok konteks/fakta secara langsung ke pemilik pembentukan jawaban faktual.
- Chatbot juga memperbarui `self.konteks` dari keluaran Dialog Manager untuk giliran berikutnya. Dialog Manager bukan sekadar utilitas tes; ia berada pada jalur runtime aktif.
- `tests/test_dialog_manager.py` membuktikan perilaku penyimpanan fakta dengan provenance/speaker_id, penolakan fakta negatif/parsial/rujukan belum terselesaikan, resolusi pronomina dari konteks, kesinambungan topik untuk elipsis, pemutusan konteks pada pesan perantara/unknown, batas riwayat, dan reset.
- **Putusan:** Dialog Manager **DIPERTAHANKAN** sebagai pemilik pengelolaan konteks dialog, resolusi rujukan, dan penyediaan fakta dengan provenance. Tugas ini tidak boleh dipindahkan ke Answer Tool; Answer Tool mengonsumsi konteks/fakta yang sudah disiapkan Dialog Manager untuk membentuk jawaban.
- Belum ada perubahan kode runtime atau tes. Sub-tahap 1.2 tetap terbuka sampai seluruh komponen dan pemanggilnya selesai diaudit.


**Catatan penelusuran sub-tahap 1.2 — Answer Tool dan tesnya (branch `main`):**

- `src/answer_tool.py::bentuk_jawaban()` menerima semantic interpretation dan available facts dari Dialog Manager. Ia memvalidasi jenis pertanyaan, target relasi, dan predikat; mencocokkan fakta dengan predikat/subjek; mensyaratkan `fact_id` dan `provenance`; menolak fakta yang tidak cocok; serta mendeteksi nilai fakta yang bertentangan.
- Jika fakta sah tunggal cocok, Answer Tool membentuk proposisi terstruktur dan menyertakan evidence/provenance. Jika fakta tidak ada, ia mengembalikan `informasi_tidak_tersedia`; jika fakta bertentangan, ia mengembalikan `perlu_klarifikasi`. Ia tidak mengarang fakta.
- `tests/test_answer_tool.py` menguji pencocokan, kesetaraan variasi redaksi bermakna sama, urutan adjunct, predikat yang tidak cocok, fakta kosong, konflik, predikat tidak diketahui, provenance wajib, dan validasi snapshot.
- **Kekurangan utama terkonfirmasi dari kode:** Answer Tool belum membentuk kalimat alami. Docstring menyatakan ia tidak merealisasikan kalimat dan hasil sukses memberi `realization_status = "menunggu_response_generator"`. Chatbot saat ini memanggil `realisasikan_jawaban()` pada Response Generator untuk jawaban lengkap, dan `buat_respons()` untuk jalur lain.
- **Putusan:** Answer Tool **WAJIB DIPERTAHANKAN DAN DIKEMBANGKAN** menjadi satu-satunya pemilik pembentukan jawaban alami. Logika proposisi, grounding, evidence, dan keputusan status tetap menjadi fondasinya; kemampuan realisasi bahasa dari Response Generator harus dipindahkan ke Answer Tool sebelum komponen Response Generator dihapus. Tidak boleh menggantinya dengan template atau bank dialog.
- Belum ada perubahan kode runtime atau tes. Tahap audit belum selesai; perlu memeriksa Response Generator dan seluruh kontrak/pemanggilnya sebelum menentukan migrasi rinci.


**Catatan penelusuran sub-tahap 1.2 — Response Generator dan tesnya (branch `main`):**

- `src/response_generator.py` memiliki dua fungsi publik yang dipakai integrasi: `buat_respons()` untuk interaksi umum (sapaan, fragmen sosial, pernyataan, perintah, pertanyaan yang belum terjawab, klarifikasi) dan `realisasikan_jawaban()` untuk mengubah nilai proposisi Answer Tool menjadi frasa jawaban.
- Kemampuan yang perlu dipertahankan dan dipindahkan ke Answer Tool: realisasi klausa dari frame semantik (pelaku, predikat, objek, pelengkap, keterangan); penanganan negasi/polaritas; hubungan antarklausa; penggunaan referen hasil resolusi Dialog Manager; pemakaian topik konteks untuk pertanyaan eliptis; validasi input/status; dan realisasi nilai proposisi jawaban beserta pelestarian evidence.
- Sapaan pembuka saat ini dibentuk dari bukti token yang dikenali Intent Recognition. Fragmen sosial dikenali tanpa membuat balasan. Perilaku ini harus tetap mengikuti bukti dan fungsi interaksi, bukan menghasilkan balasan siap pakai.
- **Masalah desain yang ditemukan:** modul ini mengandung banyak frasa tetap untuk pembuka pernyataan, klarifikasi, dan pemberitahuan informasi yang tidak tersedia (misalnya pola "Saya menangkap informasi berikut..." dan "Informasi ... belum tersedia..."). Walaupun sebagian konten klausa berasal dari frame, lapisan frasa tetap ini masih menyerupai template. Pola tersebut tidak boleh sekadar dipindahkan apa adanya ke Answer Tool.
- `tests/test_response_generator.py` menguji realisasi nilai jawaban, validasi proposisi, sapaan berbasis bukti, penyusunan pernyataan/perintah/larangan, penggunaan konteks dan referen terselesaikan, klarifikasi unsur yang hilang, pertanyaan eliptis, negasi, variasi posisi keterangan, dan hubungan antarklausa. Tes-tes perilaku ini perlu dipindahkan/ditulis ulang sebagai tes Answer Tool; tes yang hanya mengunci frasa template harus diganti dengan pengujian makna, ketepatan informasi, keluwesan susunan, dan kealamian bahasa.
- **Putusan:** Response Generator tetap ditetapkan untuk dihapus sebagai modul terpisah setelah migrasi. Jangan menghapusnya sekarang. Migrasikan kemampuan uniknya ke Answer Tool, rancang realisasi bahasa dinamis tanpa template/dialog bank, alihkan semua pemanggil Chatbot, perbarui tes, lalu baru hapus modul dan tes lama.
- Belum ada perubahan kode runtime atau tes. Audit pemanggil Chatbot dan seluruh dependensi Response Generator masih harus diverifikasi sebelum rencana migrasi dinyatakan lengkap.


**Catatan penelusuran sub-tahap 1.2 — integrasi Chatbot dan dependensi Response Generator (branch `main`):**

- `src/chatbot.py` adalah satu-satunya pemanggil runtime langsung yang ditemukan pada jalur utama: mengimpor `buat_respons` dan `realisasikan_jawaban` dari `src.response_generator`.
- Jalur pertanyaan: Chatbot memanggil Answer Tool; jika status `jawaban_lengkap`, hasilnya diteruskan ke `realisasikan_jawaban()`. Jika tidak lengkap, Chatbot memanggil `buat_respons()` lalu menimpa status respons dengan status Answer Tool.
- Jalur selain pertanyaan informasi memanggil `buat_respons()` secara langsung. Jadi migrasi harus membuat Answer Tool menangani baik hasil proposisi jawaban maupun realisasi interaksi umum, bukan hanya jawaban faktual.
- Chatbot juga meneruskan `hasil_dialog` dan `fakta_tersedia`; Answer Tool perlu menerima data konteks/fakta tersebut tanpa mengambil alih kepemilikan Dialog Manager.
- `src/chat_interface.py` hanya memanggil `Chatbot.kirim()` dan menampilkan `hasil["respons"]`; ia tidak mengimpor Response Generator. Antarmuka tidak perlu memiliki logika realisasi bahasa.
- `tests/test_chatbot.py` menguji alur ujung-ke-ujung: sapaan/fragmen sosial, variasi realisasi, kesetaraan bentuk morfologis dan aktif-pasif, resolusi pronomina lintas giliran, pertanyaan dan fakta dengan provenance, larangan mengarang fakta, perintah/permintaan/ajakan, klausa majemuk, input kosong, reset sesi, serta isolasi konteks. Tes-tes pipeline ini harus tetap hidup dan diarahkan ke Answer Tool setelah integrasi diubah.
- Tes pipeline juga memuat daftar modul runtime untuk memastikan Knowledge Base/Retrieval tidak diimpor. Ketika Response Generator dihapus, daftar modul tersebut harus diperbarui agar sesuai arsitektur baru.
- **Putusan integrasi:** ubah Chatbot agar hanya memanggil Answer Tool untuk menghasilkan seluruh respons. Hapus dua impor/panggilan Response Generator setelah Answer Tool menyediakan kontrak pengganti dan seluruh tes pipeline lulus. Chat Interface tetap menjadi lapisan I/O, tanpa generator sendiri.
- Pemeriksaan pencarian kode GitHub untuk nama fungsi tidak mengembalikan hasil yang dapat dipakai; karena itu kesimpulan "satu-satunya pemanggil langsung yang ditemukan" dibatasi pada jalur utama yang diperiksa, bukan klaim absolut tentang seluruh file repository. Sebelum penghapusan, lakukan pencarian lokal menyeluruh/tes impor untuk memastikan tidak ada pemanggil lain.
- Belum ada perubahan kode runtime atau tes. Audit komponen lain dan pemetaan kontrak final tetap perlu diselesaikan sebelum implementasi.


**Catatan penelusuran sub-tahap 1.2 — Lexical Analyzer dan Morphological Analyzer (branch `main`):**

- `src/parser.py::parse_teks()` adalah pemanggil runtime langsung yang ditemukan. Pipeline-nya: `tokenisasi()` → `normalisasi()` → `analisis_leksikal()` → `analisis_morfologi()` → `parse()`.
- `src/lexical_analyzer.py::analisis_token()` hanya mencocokkan `token_normal` secara persis ke kamus untuk memperoleh lemma/POS, atau memberi status `unknown`/tanda baca. Ia tidak menguraikan imbuhan.
- `src/morphological_analyzer.py::analisis_token_morfologi()` juga memeriksa kecocokan persis token ke kamus terlebih dahulu, kemudian menguraikan imbuhan/klitik dan memverifikasi kandidat lemma ke kamus. `analisis_morfologi()` mengulang analisis tersebut untuk setiap token dan menimpa lemma/POS/status dari hasil leksikal.
- `analisis_morfologi()` menggunakan `kata` dan `token_normal` dari hasil leksikal; ia tidak membutuhkan hasil lemma/POS/status leksikal sebagai keputusan akhir. Dengan demikian, pencocokan persis kata dasar terjadi dua kali, sementara fungsi unik Lexical Analyzer yang tersisa terutama membentuk pasangan token asli-token normal sebagai masukan morfologi.
- `tests/test_lexical_analyzer.py` menguji pencocokan kata, unknown, tanda baca, normalisasi, urutan token, validasi input, dan ketidakberubahan kamus. Tes morfologi terpisah menguji penguraian imbuhan/klitik. Keberadaan tes tidak menghilangkan duplikasi tanggung jawab yang terlihat pada implementasi.
- **Putusan audit:** Lexical Analyzer **TUMPANG TINDIH — GABUNGKAN KE Morphological Analyzer**. Pemilik akhir pencocokan kata persis dan analisis token adalah Morphological Analyzer, karena ia sudah melakukan pencocokan persis dan membutuhkan token normal sebagai input untuk analisis lanjutan. Saat migrasi, pertahankan metadata token asli/normal dan perilaku tanda baca/unknown serta cakupan tesnya; hapus tahap pencocokan lemma/POS awal yang dihitung ulang. Jangan hapus file atau mengubah runtime sekarang.
- Bukti jalur runtime berasal dari `parse_teks()` di Parser; tes langsung Lexical Analyzer berada di `tests/test_lexical_analyzer.py`. Belum ada tes/CI yang dijalankan pada sesi audit ini, dan belum ada perubahan kode runtime.



**Catatan penelusuran sub-tahap 1.2 — Tokenizer dan Normalizer (branch `main`):**

- Jalur Parser yang telah diperiksa menjalankan `tokenisasi(teks)`, lalu `normalisasi(tokens)`, sebelum analisis token berikutnya. Keduanya merupakan tahap prapemrosesan pada jalur runtime.
- `src/tokenizer.py::tokenisasi()` memecah teks menjadi token kata, angka/desimal, dan tanda baca; spasi/whitespace diabaikan dan kapitalisasi asli dipertahankan. Tokenizer tidak mengubah bentuk kata.
- `src/normalizer.py::normalisasi()` menjalankan normalisasi per token: huruf kecil dan pemetaan variasi informal negasi `nggak/gak/enggak/ga` menjadi `tidak`. Tanda baca dipertahankan. Normalizer tidak memecah teks menjadi token.
- `tests/test_tokenizer.py` menguji pemisahan kata, tanda baca, whitespace, angka/desimal, tanda hubung, singkatan, pelestarian kapitalisasi, input kosong, dan validasi tipe. `tests/test_normalizer.py` menguji lowercase, variasi negasi, pelestarian tanda baca dan token asli, input kosong, serta validasi tipe.
- **Putusan audit:** Tokenizer **DIPERTAHANKAN** sebagai pemilik segmentasi teks menjadi token. Normalizer **DIPERTAHANKAN** sebagai pemilik normalisasi bentuk token. Tanggung jawab keduanya berbeda dan berurutan; menggabungkannya akan mencampur segmentasi dengan perubahan bentuk token tanpa menghilangkan duplikasi yang terbukti.
- Pencarian kode GitHub berdasarkan nama pemanggilan tidak mengembalikan hasil yang dapat dipakai, sehingga bukti pemanggil dibatasi pada jalur Parser yang diperiksa langsung. Tes unit masing-masing tersedia, tetapi tidak dijalankan dalam sesi audit ini.
- Belum ada perubahan kode runtime dan belum ada penghapusan. Sub-tahap 1.2 tetap terbuka sampai modul lain dalam inventarisasi selesai ditelusuri.



**Catatan penelusuran sub-tahap 1.2 — Dictionary Loader v2 (branch `main`):**

- `main.py` mengimpor `muat_record_kamus` dari `src.dictionary_loader_v2` dan menggunakan `proyeksi_lemma_pos()` untuk menyediakan kontrak lemma→POS bagi pipeline lama.
- `src/chatbot.py` memanggil `muat_record_kamus()` dan `muat_kamus()` secara terpisah saat inisialisasi. Karena `muat_kamus()` di `main.py` sendiri memanggil `muat_record_kamus()`, file kamus dibaca dua kali pada inisialisasi Chatbot.
- Loader memiliki fungsi unik: membaca JSON kanonis, memvalidasi struktur `entries`, memastikan setiap record tepat memiliki `lemma`, `pos`, dan `makna`, memeriksa duplikasi key/lemma dan kategori POS, serta menyediakan akses record dan proyeksi lemma→POS. Ini bukan fungsi analisis leksikal/morfologi dan tidak boleh dipindahkan ke kedua analyzer tersebut.
- Loader juga memiliki jalur kompatibilitas format lama. Keberadaannya dicatat sebagai mekanisme transisi yang perlu dievaluasi saat audit tes dan data, bukan sebagai alasan mengubah format kamus kanonis.
- Pencarian kode GitHub untuk nama fungsi loader tidak mengembalikan hasil yang dapat dipakai. Bukti pemakaian yang terkonfirmasi adalah impor eksplisit di `main.py` dan pemanggilan melalui `src/chatbot.py`. Cakupan pemanggil di seluruh repository belum dianggap terbukti lengkap.
- **Putusan audit:** Dictionary Loader v2 **DIPERTAHANKAN** sebagai satu-satunya pemilik pemuatan dan validasi kamus. Pada tahap implementasi, sederhanakan inisialisasi Chatbot agar record kamus dimuat sekali lalu proyeksi lemma→POS dibentuk dari record yang sama; jangan membaca file dua kali.
- Kode runtime belum diubah. Tes dan CI belum dijalankan pada sesi audit ini. Putusan ini hanya mencatat tanggung jawab modul dan masalah pembacaan ganda; belum mengizinkan penghapusan atau perubahan data kamus.


**Catatan penelusuran sub-tahap 1.2 — Semantic Interpreter (branch `main`):**

- `src/chatbot.py` mengimpor dan memanggil `interpretasi_semantik(hasil_parser, self.record_kamus)` setelah Parser. Ini adalah jalur runtime percakapan yang diperiksa.
- `src/semantic_interpreter.py` mengubah struktur sintaksis Parser menjadi representasi makna: pelaku, predikat, objek, pelengkap, keterangan, jenis/target pertanyaan, jenis perintah, polaritas/negasi, suara aktif-pasif, serta hubungan antarklausa. Ia juga menandai rujukan pronominal sebagai belum ditentukan agar tidak menebak referen.
- Semantic Interpreter membaca field `makna` dari record kamus berdasarkan pasangan lemma dan POS yang cocok melalui `_makna_untuk_lemmas()`. Jika makna tidak tersedia/null atau POS tidak cocok, hasilnya `None`; modul tidak mencari sinonim, tidak memilih sense alternatif, dan tidak melakukan retrieval.
- Data makna dipakai sebagai anotasi semantik pada frame, bukan sebagai jawaban percakapan. Answer Tool tetap memiliki tugas pencocokan fakta percakapan yang memiliki provenance; Semantic Interpreter tidak membentuk respons alami.
- `tests/test_semantic_interpreter.py` mencakup peran pelaku/predikat/objek, kategori tindakan/keadaan/identitas, negasi, keterangan, pertanyaan dan targetnya, perintah/larangan, hubungan antarklausa, status parsial/tidak tersedia, pronomina yang belum terselesaikan, serta perilaku makna null yang tidak ditebak.
- Pemeriksaan pencarian kode GitHub untuk nama fungsi tidak menghasilkan hasil yang dapat dipakai; pemanggil runtime yang terkonfirmasi adalah `src/chatbot.py`. Tes khusus tersedia, tetapi tidak dijalankan dalam sesi audit ini.
- **Putusan audit:** Semantic Interpreter **DIPERTAHANKAN** sebagai satu-satunya pemilik transformasi hasil Parser menjadi frame makna runtime. Ia tidak digabung ke Answer Tool: Semantic Interpreter memahami struktur/makna ujaran, sedangkan Answer Tool menggunakan frame itu untuk membentuk proposisi jawaban berdasarkan fakta yang tersedia. Jangan menambahkan retrieval atau generator jawaban ke Semantic Interpreter.
- Kode runtime dan tes belum diubah. CI belum dijalankan. Sub-tahap 1.2 tetap terbuka sampai seluruh modul inventarisasi ditelusuri.


**Catatan penelusuran sub-tahap 1.2 — Knowledge Base dan Knowledge Retrieval (branch `main`):**

- `src/knowledge_base.py` memuat dan memvalidasi file `data/knowledge_base.json`; record berisi title, category, answer, keywords, dan metadata source.
- `src/knowledge_retrieval.py` mencari record dengan overlap kata kunci setelah memakai Tokenizer dan Normalizer. Ia mengembalikan record jawaban siap pakai jika skor melewati ambang dan tidak ambigu.
- Pada `src/chatbot.py` yang diperiksa, tidak ada import, pemuatan, atau pemanggilan Knowledge Base maupun Knowledge Retrieval. Jalur runtime Chatbot menggunakan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Answer Tool, dan Response Generator.
- `tests/test_knowledge_retrieval.py` mengimpor kedua modul secara langsung dan menguji pemuatan/validasi Knowledge Base serta pencarian berbasis keyword. Jadi modul masih memiliki pemakai pada tes, tetapi tes tersebut bukan bukti integrasi runtime.
- Pencarian pemanggil menyeluruh di seluruh repository belum berhasil dipastikan; kesimpulan runtime dibatasi pada jalur `src/chatbot.py` yang diperiksa dan tes yang ditemukan.
- **Putusan audit:** Knowledge Base dan Knowledge Retrieval **TIDAK BOLEH MASUK KE RUNTIME PERCAKAPAN**. Keduanya tetap terisolasi dari pipeline NLP dan Answer Tool. Retrieval keyword yang mengembalikan field `answer` tidak boleh menjadi mesin jawaban atau fallback. **Catatan keputusan saat audit awal:** modul dipertahankan sementara sebagai legacy terisolasi. Keputusan ini kemudian DIGANTIKAN oleh persetujuan pengguna pada 2026-12-02 untuk menghapus seluruh komponen Knowledge Base/Retrieval.
- Kode runtime, file Knowledge Base, dan tes belum diubah. Tes dan CI belum dijalankan. Sub-tahap 1.2 tetap terbuka.


**Keputusan implementasi — penghapusan Knowledge Base dan Retrieval (2026-12-02):**

- Atas instruksi eksplisit pengguna, komponen Knowledge Base dan Retrieval dihapus dari branch `main`.
- File dihapus: `data/knowledge_base.json`, `src/knowledge_base.py`, `src/knowledge_retrieval.py`, `tests/test_knowledge_retrieval.py`, dan dokumentasi khusus `docs/KNOWLEDGE_BASE.md`.
- `tests/test_chatbot.py::test_pipeline_runtime_terisolasi_dari_knowledge_base_dan_retrieval` **dipertahankan** sebagai pengaman arsitektur: modul runtime tetap dilarang mengimpor KB/Retrieval.
- `docs/AUDIT_ISOLASI_RUNTIME_KB_DIALOG_V2.md` dipertahankan sebagai catatan audit historis; isinya merekam keadaan saat audit, bukan instruksi untuk menghidupkan kembali komponen.
- Tidak ada perubahan pada `data/kamus.json`, Parser, Semantic Interpreter, Dialog Manager, Answer Tool, atau komponen NLP lain.
- Penghapusan file berhasil dilakukan melalui lima commit berurutan. Tes dan CI belum dijalankan setelah penghapusan; karena itu integritas keseluruhan repository belum dinyatakan lulus sampai pemeriksaan CI dilakukan.


**Catatan penelusuran sub-tahap 1.2 — Semantic Frame v2 (branch `main`, setelah penghapusan KB/Retrieval):**

- `src/semantic_frame_v2.py::interpretasi_frame_v2()` membangun skema frame terpisah versi 2 dari keluaran Parser. Informasi tambahannya mencakup mention, fungsi sintaksis, kandidat/peran semantik dengan status kepastian, referensi eksplisit/pronominal, kuantifikasi, polaritas, operator negasi dan modalitas, metadata suara klausa, relasi antarklausa, serta jejak sumber Parser.
- Adapter mengambil field `makna` dari record kamus berdasarkan lemma dan POS yang cocok. Nilai yang tidak didukung tetap `None`/unknown; modul tidak melakukan retrieval.
- Jalur runtime `src/chatbot.py` yang diperiksa memanggil `interpretasi_semantik()`, bukan `interpretasi_frame_v2()`. Chatbot tidak mengimpor Semantic Frame v2.
- `tests/test_semantic_frame_v2.py` mengimpor adapter secara langsung dan menguji skema v2, ketidakpastian peran, referensi pronominal, konstruksi eksistensial, suara pasif, klausa majemuk/relasi, negasi, modalitas, serta parse parsial/tidak tersedia. Ini membuktikan modul masih punya pemakai tes, bukan pemakai runtime.
- **Putusan audit:** Semantic Frame v2 **TIDAK MENJADI LAPISAN RUNTIME KEDUA**. Runtime tetap memakai Semantic Interpreter sebagai pemilik interpretasi semantik. Semantic Frame v2 dicatat sebagai adapter/eksperimen kontrak v2 di luar runtime, karena belum ada pemanggil runtime dan belum ada keputusan migrasi kontrak yang membuktikan skema v2 siap menggantikan kontrak yang dipakai Answer Tool dan Chatbot. Jangan menggabungkannya ke Semantic Interpreter atau Answer Tool secara spekulatif.
- File dan tes Semantic Frame v2 **belum dihapus**; keputusan pengarsipan/penghapusan ditunda sampai audit seluruh repository dan tes selesai. Kode runtime tidak diubah. Tes dan CI belum dijalankan pada tahap ini.
- Batas bukti: inspeksi langsung memastikan Chatbot tidak memanggil adapter; pencarian kode GitHub tidak memberi hasil yang dapat dipakai untuk menyatakan tidak ada referensi lain di seluruh repository. Karena itu keputusan dibatasi pada jalur runtime utama yang diperiksa.
- Sub-tahap 1.2 tetap terbuka.


**Catatan penelusuran sub-tahap 1.2 — Chat Interface (branch `main`):**

- `src/chat_interface.py` mengimpor `Chatbot` dan menyediakan `jalankan()` sebagai antarmuka terminal. Tanggung jawabnya hanya membaca input, menampilkan output, meneruskan pesan ke `bot.kirim()`, menangani perintah terminal `keluar` dan `reset`, serta menangani EOF/KeyboardInterrupt dan kesalahan input TypeError/ValueError.
- Modul tidak mengimpor Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Answer Tool, maupun Response Generator secara langsung. Ia hanya membaca field hasil Chatbot (`respons` dan `fungsi_ujaran`) untuk ditampilkan.
- Daftar direktori `tests/` pada branch `main` tidak memuat file tes khusus `test_chat_interface.py`. Pengujian antarmuka terminal khusus belum terkonfirmasi; integrasi Chatbot diuji terpisah di `tests/test_chatbot.py`.
- **Putusan audit:** Chat Interface **DIPERTAHANKAN** sebagai lapisan I/O terminal yang tipis. Jangan pindahkan pemrosesan bahasa atau pembentukan jawaban ke antarmuka. Tidak perlu membuat Response Tool atau generator baru. Penambahan tes antarmuka dapat dipertimbangkan pada tahap pengujian, bukan alasan mengubah arsitektur sekarang.
- Kode runtime tidak diubah dan tidak ada file dihapus. Tes dan CI belum dijalankan pada tahap audit ini.
- **Koreksi urutan audit:** Intent Recognition telah diaudit dan dicatat sebelumnya di Checklist V3; karena itu tidak perlu mengulang auditnya. Pemeriksaan berikutnya beralih ke komponen yang belum diaudit.
- Sub-tahap 1.2 tetap terbuka.


**Pendalaman audit sub-tahap 1.2 — Morphological Analyzer dan batas tanggung jawab Lexical Analyzer (branch `main`):**

- Jalur runtime terkonfirmasi langsung pada `src/parser.py::parse_teks()`: Tokenizer → Normalizer → `analisis_leksikal()` → `analisis_morfologi()` → Parser. Hasil leksikal diteruskan langsung ke Morphological Analyzer.
- `src/lexical_analyzer.py` mencocokkan token normal ke kamus untuk menetapkan lemma/POS/status, serta mempertahankan pasangan token asli dan token normal.
- `src/morphological_analyzer.py` kembali melakukan pencocokan persis terhadap kamus sebelum mencoba analisis prefiks, sufiks, konfiks, peluluhan, klitik, kombinasi imbuhan, dan reduplikasi penuh. Ia menghasilkan lemma, POS, status morfologi, jenis bentuk, dan jejak imbuhan yang dipakai Parser.
- Dengan demikian pencocokan kata dasar/POS dilakukan dua kali. Morphological Analyzer sudah memiliki fungsi pencocokan persis yang diperlukan sebagai titik awal analisis bentuk; keluaran leksikal sebelumnya tidak dipakai sebagai dasar keputusan lemma/POS akhir. Data yang benar-benar dibutuhkan dari tahap leksikal adalah token asli dan token normal untuk dipertahankan.
- Tes Morphological Analyzer mencakup kata dasar seluruh kamus, bentuk turunan, pola imbuhan dan peluluhan, klitik, kombinasi imbuhan, reduplikasi, tanda baca, token tidak dikenal, validasi input, dan ketidakubahan kamus. Tes Lexical Analyzer mencakup pencocokan kamus, unknown, tanda baca, normalisasi token, urutan token, validasi, dan ketidakubahan kamus. Tes tersedia tetapi belum dijalankan dalam audit ini.
- **Putusan audit dipertegas:** Morphological Analyzer **DIPERTAHANKAN dan menjadi pemilik tunggal analisis token leksikal+morfologis** setelah migrasi. Lexical Analyzer **DIGABUNGKAN ke Morphological Analyzer**, bukan dipertahankan sebagai tahap analisis terpisah. Saat implementasi, Morphological Analyzer harus menerima token asli dan token normal, melakukan pencocokan persis satu kali, lalu meneruskan analisis morfologis hanya jika tidak ada kecocokan kamus. Pertahankan metadata token, perilaku tanda baca/unknown, dan cakupan tes; setelah seluruh pemanggil dan tes dimigrasikan, hapus modul Lexical Analyzer dan tes duplikatifnya.
- **Belum boleh menghapus atau mengubah runtime sekarang.** Perubahan baru dilakukan setelah audit seluruh komponen selesai dan target arsitektur ditetapkan pada tahap berikutnya.
- CI dan tes tidak dijalankan. Sub-tahap 1.2 tetap terbuka.


**Catatan audit sub-tahap 1.2 — Parser (branch `main`):**

- `parse_teks()` menerima teks dan kamus, lalu mengorkestrasi Tokenizer, Normalizer, Lexical Analyzer, Morphological Analyzer, dan memanggil `parse()`. Ini adalah titik integrasi pipeline sintaksis saat ini.
- `parse()` menerima hasil morfologi (token, lemma, POS, imbuhan) dan membangun struktur sintaksis: unsur S/P/O/Pel/K/A, pola kalimat, status cocok/sebagian/tidak cocok, serta struktur klausa majemuk. Parser tidak melakukan tokenisasi, normalisasi, pencarian lemma, atau pembentukan jawaban.
- Aturan sintaksis yang ditangani mencakup frasa nominal/objek/keterangan, valensi verba dan pasif, modalitas pada konstruksi pelengkap, perintah, pertanyaan, konstruksi eksistensial, fragmen sosial, dan hubungan klausa. Daftar verba transitif/intransitif di Parser merupakan aturan valensi untuk pengenalan pola, bukan pengganti kamus POS atau mesin analisis morfologi.
- Semantic Interpreter mengonsumsi struktur Parser untuk membentuk frame makna: peran pelaku/objek/pelengkap/keterangan, polaritas, kategori predikat, target pertanyaan, dan hubungan antarklausa. Parser menentukan struktur dan label jenis konstruksi; Semantic Interpreter memetakan struktur tersebut ke representasi makna. Keduanya berurutan dengan kontrak berbeda, bukan dua parser.
- Tes Parser yang diperiksa menguji pola S-P, S-P-O, valensi verba transitif/intransitif, dan konstruksi sintaksis; tes mengimpor pipeline lama termasuk Lexical Analyzer, sehingga harus diperbarui ketika penggabungan Lexical→Morphology dilaksanakan.
- **Putusan audit:** Parser **DIPERTAHANKAN** sebagai satu-satunya pemilik analisis sintaksis dan pengenalan struktur kalimat. Jangan pindahkan aturan sintaksis ke Semantic Interpreter atau Answer Tool. Semantic Interpreter tetap pemilik interpretasi makna, bukan parser kedua. Pada tahap migrasi, ubah hanya orkestrasi `parse_teks()` agar memanggil Morphological Analyzer langsung setelah Tokenizer/Normalizer, sesuai keputusan penggabungan Lexical Analyzer; kontrak keluaran sintaksis dipertahankan.
- Kode runtime dan tes belum diubah; file belum dihapus. Tes dan CI belum dijalankan. Sub-tahap 1.2 tetap terbuka.


**Catatan audit sub-tahap 1.2 — Tokenizer dan Normalizer (branch `main`):**

- Tokenizer (`src/tokenizer.py::tokenisasi`) hanya memecah teks menjadi token kata, angka/desimal, dan tanda baca; whitespace diabaikan dan kapitalisasi asli dipertahankan.
- Normalizer (`src/normalizer.py::normalisasi` / `normalisasi_token`) menerima urutan token yang sudah terbentuk, mengubah huruf menjadi lowercase, dan memetakan variasi informal negasi `nggak/gak/enggak/ga` menjadi `tidak`. Tanda baca dipertahankan dan input token asli tidak dimutasi.
- Parser mengorkestrasi keduanya secara berurutan: `tokenisasi(teks)` lalu `normalisasi(tokens_asli)`. Tidak ditemukan tanggung jawab yang sama: Tokenizer menentukan batas token; Normalizer mengubah bentuk token tanpa mengubah segmentasi.
- Tes masing-masing menguji fungsi yang berbeda: pemisahan kata/angka/tanda baca/whitespace untuk Tokenizer; lowercase, variasi negasi, preservasi tanda baca dan input asli untuk Normalizer.
- **Putusan audit:** Tokenizer **DIPERTAHANKAN** sebagai pemilik segmentasi teks. Normalizer **DIPERTAHANKAN** sebagai pemilik normalisasi token. Keduanya tetap modul terpisah dan tetap berurutan; jangan digabung.
- Kode runtime dan tes belum diubah. Tes dan CI belum dijalankan. Sub-tahap 1.2 tetap terbuka.


**Catatan audit sub-tahap 1.2 — Dictionary Loader dan integrasi pemuatan kamus (branch `main`):**

- `src/dictionary_loader_v2.py` menjadi pemilik pemuatan dan validasi record kamus: memeriksa struktur kanonis `entries`, tepat tiga field `lemma/pos/makna`, keunikan lemma dan key JSON, format lemma, serta 12 kategori POS. Fungsi `proyeksi_lemma_pos()` menghasilkan mapping kompatibilitas lemma→POS tanpa memasukkan teks makna ke inventaris kosakata.
- `main.py::muat_record_kamus()` memanggil loader untuk memperoleh record lengkap. `main.py::muat_kamus()` memanggil loader lagi lalu membuat proyeksi lemma→POS. `main.py::analisis()` masih menjalankan Lexical Analyzer lalu Morphological Analyzer; orkestrasi ini akan berubah sesuai keputusan penggabungan Lexical Analyzer yang sudah dicatat.
- **Duplikasi pemuatan terkonfirmasi di Chatbot:** `Chatbot.__init__()` selalu memanggil `muat_record_kamus()`, lalu memanggil `muat_kamus()` bila kamus tidak diinjeksi. Karena `muat_kamus()` membaca dan memvalidasi file melalui `muat_record_kamus()` lagi, satu inisialisasi Chatbot normal membaca file JSON dua kali. Record lengkap dan proyeksi lemma→POS seharusnya dibentuk dari satu hasil pemuatan yang sama.
- Chatbot memakai dua bentuk data dengan tujuan berbeda: proyeksi lemma→POS untuk Parser, dan record lengkap untuk Semantic Interpreter. Kedua bentuk ini bukan dua sumber data; keduanya harus berasal dari satu pemuatan record kanonis. Parameter injeksi `kamus` pada konstruktor dapat membuat proyeksi yang dipakai Parser berbeda dari record yang dipakai Semantic Interpreter; kontrak injeksi ini perlu dirapikan saat migrasi agar tidak terjadi ketidaksinkronan.
- Loader juga masih menyediakan jalur kompatibilitas format lama lemma→POS dengan makna null. Jalur ini bersifat transisi; jangan mengubah atau menghapusnya sebelum memeriksa format seluruh data dan kebutuhan tes pada tahap implementasi.
- Tes loader yang diperiksa mencakup validasi struktur kanonis, format kompatibilitas, POS, lemma duplikat, field tambahan/hilang, makna null/string, dan proyeksi yang tidak dipengaruhi teks makna. Tes belum dijalankan. Pencarian GitHub untuk nama fungsi tidak mengembalikan hasil yang dapat dipakai; kesimpulan pemanggil didasarkan pada inspeksi langsung `main.py` dan `src/chatbot.py`.
- **Putusan audit:** Dictionary Loader v2 **DIPERTAHANKAN** sebagai satu-satunya pemilik pembacaan dan validasi kamus. Jangan pindahkan pemuatan/validasi kamus ke Analyzer, Parser, Semantic Interpreter, atau Answer Tool. Pada tahap implementasi, Chatbot harus memuat record satu kali, lalu membentuk proyeksi lemma→POS dari record yang sama; rapikan kontrak injeksi kamus agar Parser dan Semantic Interpreter tidak memakai sumber berbeda. `main.py::muat_kamus()` tetap dapat menjadi wrapper kompatibilitas yang membuat proyeksi dari satu pemuatan untuk pemanggil CLI.
- **Tidak ada kode runtime atau tes yang diubah dan tidak ada file dihapus.** Tes dan CI belum dijalankan. Sub-tahap 1.2 tetap terbuka.


## Catatan penelusuran — entry point, skrip pendukung, dan workflow (branch `main`)

### Entry point dan CLI

- `run_chatbot.py` hanya mengimpor `jalankan()` dari `src.chat_interface` dan menjalankannya saat dieksekusi langsung. Tidak ada analisis bahasa, pengelolaan konteks, atau pembentukan jawaban di file ini.
- **Putusan:** `run_chatbot.py` dipertahankan sebagai entry point tipis. Tidak perlu menambahkan generator atau logika NLP di sini.
- `main.py` adalah CLI analisis token, bukan jalur percakapan Chatbot. `analisis()` saat ini menjalankan Tokenizer → Normalizer → Lexical Analyzer → Morphological Analyzer. Ini masih memanggil dua analyzer untuk tahap pengenalan token yang tumpang tindih.
- `main.py` juga menyediakan `muat_record_kamus()` dan `muat_kamus()`; `muat_kamus()` merupakan proyeksi kompatibilitas dari Dictionary Loader. Tes skrip admisi dan integrasi kandidat mengimpor `muat_kamus()` dari sini.
- **Putusan:** `main.py` dipertahankan sementara sebagai CLI/kompatibilitas, tetapi jalur `analisis()` wajib dimigrasikan agar memanggil Morphological Analyzer langsung setelah Tokenizer dan Normalizer. Jangan biarkan Lexical Analyzer tetap menjadi tahap runtime kedua. `muat_kamus()` tetap menjadi wrapper kompatibilitas; satu pemuatan record harus menghasilkan proyeksi lemma/POS tanpa membaca JSON dua kali.

### Skrip pendukung dan tes

- `scripts/lexicon_admission.py` memeriksa struktur batch kandidat, format lemma, POS, makna, duplikasi, konflik dengan kamus, serta membuat laporan. Skrip ini tidak menulis kandidat ke `data/kamus.json`; hasil yang lolos tetap memerlukan tinjauan manusia.
- **Putusan:** dipertahankan sebagai alat administrasi/pemeriksaan data pengembangan, bukan komponen runtime percakapan. Tidak mengambil alih tugas Dictionary Loader.
- `scripts/candidate_linguistic_integration.py` menguji 50 kandidat melalui fungsi Lexical Analyzer, Morphological Analyzer, dan Parser. Ia merupakan skrip verifikasi pipeline yang dipakai workflow Lexicon Admission, bukan jalur percakapan.
- **Putusan:** dipertahankan sebagai alat uji integrasi, tetapi disederhanakan setelah penggabungan analyzer: hilangkan pemeriksaan Lexical Analyzer terpisah dan buktikan pengenalan token/lemma melalui Morphological Analyzer serta dukungan Parser. Tes `tests/test_candidate_linguistic_integration.py` harus mengikuti kontrak baru.
- `scripts/validate_kamus.py` memakai Dictionary Loader untuk memuat dan memvalidasi format kanonis, lalu menambahkan kebijakan dataset berupa jumlah minimum entri dan keterwakilan 12 POS. CI memanggil skrip ini sebelum unit test.
- **Putusan:** dipertahankan sebagai pemeriksa kebijakan dataset/CI. Dictionary Loader tetap satu-satunya pemilik validasi struktur record, field, lemma, POS, dan duplikasi; validator skrip tidak boleh berkembang menjadi loader atau validator struktur kedua. Helper pemeriksaan key JSON duplikat di skrip ini perlu ditinjau saat pembersihan karena pemuatan aktual sudah melalui loader.
- `tests/test_dictionary_loader_v2.py` masih mengimpor Lexical Analyzer untuk membuktikan proyeksi kamus. Tes tersebut harus dipindahkan ke pengujian Morphological Analyzer setelah penggabungan; tes loader tetap menguji kontrak record dan proyeksi lemma/POS.
- `tests/test_lexicon_admission.py`, `tests/test_candidate_linguistic_integration.py`, dan `tests/test_validate_kamus.py` menguji alat pendukung masing-masing. Keberadaan tes tidak menjadikan skrip-skrip tersebut bagian dari runtime percakapan.

### Workflow CI

- `.github/workflows/ci.yml` berjalan pada push ke `main` dan pull request ke `main`; ia menjalankan `scripts/validate_kamus.py` lalu `python -m unittest discover -s tests -v`.
- `.github/workflows/lexicon-admission.yml` berjalan saat perubahan pada kandidat/kamus/skrip/tes terkait, saat pull request dengan path tersebut, atau secara manual. Ia menjalankan Lexicon Admission, integrasi linguistik kandidat, dua kelompok tes terkait, lalu mengunggah laporan sebagai artefak.
- **Putusan:** kedua workflow dipertahankan sebagai otomasi CI yang berbeda cakupannya. Workflow bukan komponen runtime percakapan. Workflow Lexicon Admission harus tetap diselaraskan dengan penggabungan analyzer agar tidak menguji komponen yang sudah dikeluarkan.
- Pemeriksaan ini membaca konfigurasi workflow dan kode/tes yang dirujuk; tidak menjalankan workflow atau mengklaim CI lulus.

### Dampak pada gerbang checklist

- Catatan ini menutup penelusuran spesifik entry point, skrip pendukung, dan workflow di atas. Belum membuktikan seluruh pemanggilan/dependensi repository selesai ditelusuri.
- Sub-tahap 1.2 tetap terbuka sampai sisa pemanggilan lintas modul dan tes yang belum dipetakan selesai. Tidak ada kode runtime, skrip, tes, workflow, atau kamus yang diubah dalam langkah audit ini.
- Tidak ada file yang dihapus. Tidak ada tes atau CI yang dijalankan.


## Catatan penelusuran — peta dependensi runtime dan tes lintas modul

### Jalur runtime aktif yang terkonfirmasi dari implementasi

```text
run_chatbot.py
  -> src.chat_interface.jalankan()
      -> src.chatbot.Chatbot.kirim()
          -> main.muat_record_kamus() + main.muat_kamus()
          -> Parser.parse_teks()
              -> Tokenizer
              -> Normalizer
              -> Lexical Analyzer
              -> Morphological Analyzer
              -> Parser.parse()
          -> Semantic Interpreter.interpretasi_semantik()
          -> Intent Recognition.kenali_intent()
          -> Dialog Manager.kelola_dialog()
          -> Answer Tool.hasilkan_respons() [seluruh respons, termasuk grounding dan realisasi bahasa]
  -> hasil respons ditampilkan oleh Chat Interface
```

Bukti pemanggilan utama: `src/chatbot.py::Chatbot.__init__`, `src/chatbot.py::Chatbot.kirim`, `src/parser.py::parse_teks`, `src/chat_interface.py::jalankan`, dan `run_chatbot.py`.

### Ketergantungan penting dan konsekuensi migrasi

1. **Lexical Analyzer** masih dipanggil oleh Parser dan CLI `main.py`. Ia juga digunakan langsung oleh alat integrasi kandidat dan beberapa tes tahap demi tahap (`tests/test_pipeline_integration.py`, `tests/test_main_dictionary_loader.py`, `tests/test_dictionary_loader_v2.py`, serta tes khususnya). Maka penghapusan file tidak boleh dilakukan sebelum seluruh pemanggilan runtime, skrip, dan tes tersebut dipindahkan ke kontrak Morphological Analyzer. `tests/test_lexical_analyzer.py` adalah tes khusus modul yang nantinya diganti/dihapus bersama modul setelah perilaku uniknya tercakup.
2. **Response Generator** masih dipanggil langsung oleh Chatbot melalui `buat_respons()` dan `realisasikan_jawaban()`. Tes perilakunya ada di `tests/test_response_generator.py`; tes integrasi Chatbot juga masih mengunci perilaku respons. Modul ini belum aman dihapus. Semua perilaku yang valid harus lebih dahulu dimiliki Answer Tool dan diuji melalui kontrak Answer Tool/Chatbot.
3. **Answer Tool** saat ini dipanggil Chatbot untuk jalur pertanyaan, tetapi hasilnya masih direalisasikan oleh Response Generator. Target migrasi tetap satu pemilik: Answer Tool mengambil alih pembentukan respons alami, dan Chatbot hanya mengorkestrasi hasilnya.
4. **Semantic Frame v2** tidak dipanggil Chatbot atau jalur runtime utama yang diperiksa. Ia dipanggil oleh `tests/test_semantic_frame_v2.py` dan dibandingkan dengan kontrak Semantic Interpreter. Putusan tetap di luar runtime utama; keputusan arsip/penghapusan file dan tes ditunda sampai tabel Stage 2 serta kebutuhan historis diputuskan.
5. **Dictionary Loader** dipanggil melalui wrapper `main.py`. Chatbot saat ini memanggil `muat_record_kamus()` dan `muat_kamus()` secara terpisah; wrapper kedua memuat record lagi sebelum membuat proyeksi. Ini menyebabkan pembacaan kamus ganda saat inisialisasi default. Perbaikan yang sudah ditetapkan: satu kali muat record, lalu proyeksi lemma/POS dari record yang sama.
6. **Intent Recognition, Dialog Manager, Semantic Interpreter, Parser, Tokenizer, dan Normalizer** terhubung dalam jalur Chatbot/Parser. Peran masing-masing sudah dicatat pada audit komponen terdahulu; catatan ini hanya menetapkan posisi dan dependensi pemanggilnya, bukan mengulang audit fungsi.
7. **Knowledge Base dan Knowledge Retrieval** tidak ada di pohon file aktif dan tidak boleh dimunculkan kembali. Tes arsitektur `tests/test_chatbot.py` masih mencantumkan Response Generator dalam daftar modul runtime yang diperiksa untuk larangan impor KB/Retrieval; tes guard ini perlu diperbarui saat Response Generator dikeluarkan.

### Klasifikasi file pendukung

- Runtime percakapan: `src/chat_interface.py`, `src/chatbot.py`, modul NLP yang dipanggilnya, `main.py` sebagai sumber loader/proyeksi kompatibilitas, dan `run_chatbot.py` sebagai entry point.
- Alat pengembangan/CI, bukan runtime percakapan: `scripts/lexicon_admission.py`, `scripts/candidate_linguistic_integration.py`, `scripts/validate_kamus.py`, serta kedua workflow GitHub Actions.
- Tes: seluruh `tests/test_*.py` adalah verifikasi, bukan komponen runtime. Tes yang mengimpor langsung modul yang akan digabung/dikeluarkan wajib dimigrasikan bersama implementasi.
- Data runtime: `data/kamus.json` tetap sumber tunggal kamus kanonis. `kamus/kandidat_lema.json` adalah data kandidat untuk alat admisi, bukan kamus runtime.
- Dokumentasi audit lama dan dokumen V2 adalah arsip/evidence; keberadaannya tidak menjadikan adapter atau modul lama aktif di runtime.

### Batas bukti dan status gerbang

- Peta di atas didasarkan pada pohon repository branch `main`, implementasi runtime utama, entry point, workflow, dan tes integrasi yang diperiksa. Peta ini mengonfirmasi dependensi kritis untuk migrasi Lexical Analyzer, Response Generator, Semantic Frame v2, dan Dictionary Loader.
- Belum dilakukan eksekusi tes atau CI dalam audit ini; status lulus/gagal tidak disimpulkan.
- Tahap 1.2 tetap terbuka sampai pemeriksaan akhir terhadap seluruh referensi langsung pada tes/skrip selesai. Jangan hapus modul berdasarkan catatan ini saja.
- Temuan ini menjadi input Stage 2; tidak ada perubahan kode runtime, tes, workflow, atau data kamus pada langkah ini.


## Tahap 2 — Draf tabel keputusan final berdasarkan audit yang sudah tercatat

**Tujuan catatan ini:** mengubah temuan audit yang sudah ada menjadi putusan tegas. Ini bukan audit ulang. Putusan di bawah adalah keputusan arsitektur untuk migrasi; status "digabungkan" atau "dikeluarkan dari runtime" tidak berarti file boleh langsung dihapus sebelum dependensi dan tes dimigrasikan.

| Komponen/tool | Tanggung jawab aktual yang tercatat | Putusan Stage 2 | Alasan dan batas migrasi |
|---|---|---|---|
| Tokenizer | Memecah teks menjadi token kata, angka, dan tanda baca. | **PERTAHANKAN** | Tanggung jawab segmentasi unik; tidak digabung dengan normalisasi. |
| Normalizer | Lowercase dan normalisasi variasi bentuk negasi informal; mempertahankan tanda baca. | **PERTAHANKAN** | Tanggung jawab normalisasi token berbeda dari segmentasi. |
| Lexical Analyzer | Pencocokan token normal ke kamus dan pemasangan metadata token asli/normal. | **GABUNGKAN KE Morphological Analyzer — SUDAH DILAKSANAKAN** | Pencocokan persis, metadata token asli/normal, dan analisis morfologi kini ditangani satu fungsi Morphological Analyzer. Modul dan tes Lexical Analyzer terpisah sudah dihapus setelah pemanggil runtime, skrip, dan tes dimigrasikan. |
| Morphological Analyzer | Pencocokan kata dasar dan analisis imbuhan, klitik, peluluhan, serta reduplikasi. | **PERTAHANKAN** | Menjadi satu-satunya pemilik analisis token leksikal dan morfologis setelah migrasi. |
| Parser | Membangun struktur sintaksis dan struktur klausa dari hasil analisis token. | **PERTAHANKAN** | Satu-satunya pemilik analisis sintaksis. Orkestrasi internal kelak melewati Lexical Analyzer terpisah. |
| Semantic Interpreter | Mengubah struktur Parser menjadi frame makna percakapan. | **PERTAHANKAN** | Satu-satunya pemilik interpretasi makna runtime; bukan parser kedua atau pembentuk jawaban. |
| Semantic Frame v2 | Adapter/format frame semantik tambahan yang tidak dipanggil jalur runtime utama. | **HAPUS DARI RUNTIME** | Sudah berada di luar jalur runtime utama. File dan tesnya belum dihapus; keputusan arsip/penghapusan permanen ditunda sampai kebutuhan historis dan referensi tes dituntaskan. |
| Intent Recognition | Mengenali fungsi interaksi khusus seperti sapaan pembuka dan fragmen sosial; saat ini juga mengulang sebagian klasifikasi pertanyaan/permintaan. | **PERTAHANKAN** | Tetap hanya untuk fungsi interaksi unik. Sederhanakan dengan menghapus klasifikasi pertanyaan/permintaan yang sudah tersedia dari Parser/Semantic Interpreter. |
| Dialog Manager | Mengelola konteks percakapan, rujukan pronominal, topik aktif, fakta, dan provenance. | **PERTAHANKAN** | Pemilik tunggal konteks/fakta; tidak membentuk bahasa jawaban. |
| Answer Tool | Memeriksa kecocokan fakta/proposisi dan provenance, menangani fakta kosong/konflik, serta membentuk seluruh respons alami secara dinamis. | **PERTAHANKAN** | Satu-satunya pemilik pembentukan respons. Dilarang memakai template atau mengarang fakta. |
| Response Generator | Dahulu membentuk respons interaksi dan merealisasikan proposisi Answer Tool. | **GABUNGKAN KE Answer Tool, LALU HAPUS** | Migrasi telah selesai; modul dan tes khususnya sudah dihapus. Tidak ada generator jawaban kedua. |
| Chatbot | Mengorkestrasi pipeline NLP dan konteks; meneruskan seluruh interaksi ke Answer Tool. | **PERTAHANKAN** | Hanya sebagai orkestrator; tidak membentuk respons sendiri. Muat record kamus satu kali dan bentuk proyeksi dari record yang sama. |
| Chat Interface | Membaca masukan terminal, memanggil Chatbot, dan menampilkan hasil. | **PERTAHANKAN** | Lapisan I/O tipis; tidak boleh mengambil alih pemrosesan bahasa atau pembentukan jawaban. |
| Dictionary Loader v2 | Memuat dan memvalidasi record kamus kanonis serta membuat proyeksi lemma/POS. | **PERTAHANKAN** | Satu-satunya pemilik pemuatan dan validasi struktur kamus. Hilangkan pembacaan ganda di inisialisasi Chatbot. |
| main.py | CLI analisis dan wrapper kompatibilitas pemuatan/proyeksi kamus. | **PERTAHANKAN** | Bukan generator atau komponen percakapan kedua. Ubah pipeline analisis agar tidak memanggil Lexical Analyzer terpisah; pertahankan wrapper kompatibilitas dengan satu kali pemuatan record. |
| run_chatbot.py | Entry point tipis yang menjalankan Chat Interface. | **PERTAHANKAN** | Tidak memiliki logika NLP atau pembentukan jawaban. |
| scripts/lexicon_admission.py | Memeriksa data kandidat dan membuat laporan untuk tinjauan manusia. | **PERTAHANKAN** | Alat administrasi data pengembangan, bukan runtime; tidak menulis kamus kanonis secara otomatis. |
| scripts/candidate_linguistic_integration.py | Menguji kandidat melalui pipeline linguistik. | **PERTAHANKAN** | Alat uji pengembangan; setelah penggabungan analyzer, uji Morphological Analyzer langsung tanpa tahap Lexical Analyzer terpisah. |
| scripts/validate_kamus.py | Memeriksa kebijakan dataset untuk CI setelah memuat kamus melalui Dictionary Loader. | **PERTAHANKAN** | Tetap sebagai pemeriksa kebijakan dataset; jangan menduplikasi validasi struktur yang menjadi milik Dictionary Loader. |
| .github/workflows/ci.yml | Menjalankan validasi dataset dan seluruh unit test. | **PERTAHANKAN** | Otomasi CI, bukan runtime percakapan. |
| .github/workflows/lexicon-admission.yml | Menjalankan pemeriksaan kandidat dan integrasi linguistik. | **PERTAHANKAN** | Otomasi alur admisi kandidat; selaraskan dengan kontrak Morphological Analyzer setelah migrasi. |
| Knowledge Base dan Knowledge Retrieval | Komponen penyimpanan/pengambilan pengetahuan yang sebelumnya pernah ada. | **HAPUS DARI RUNTIME** | File runtime terkait sudah dihapus atas keputusan eksplisit pengguna. Dilarang dibuat ulang atau diintegrasikan kembali. |

### Batas cakupan tabel

- `data/kamus.json` bukan tool atau modul; tetap dipertahankan sebagai satu-satunya sumber kamus kanonis dan tidak diubah tanpa persetujuan eksplisit.
- Berkas di `tests/` adalah verifikasi, bukan komponen runtime. Tes dipertahankan selama migrasi; tes yang mengunci kontrak modul yang digabung/dikeluarkan harus dipindahkan atau ditulis ulang sebelum tes lama dihapus.
- Semantic Frame v2 masih berada di luar runtime utama dan menunggu keputusan historis/penghapusan. Response Generator dan Lexical Analyzer telah dihapus setelah pemanggil serta tesnya dimigrasikan.
- Tabel ini menggunakan hasil audit yang telah tercatat. Tahap 1.2 tetap terbuka untuk pemeriksaan akhir referensi langsung yang belum terpetakan; jika pemeriksaan itu menemukan bukti baru yang mengubah keputusan, revisi hanya baris terkait.
- Tidak ada kode runtime, tes, skrip, workflow, atau data kamus yang diubah pada langkah ini. Tes dan CI belum dijalankan.

**Status Stage 2:** draf keputusan untuk seluruh komponen dan alat yang sudah masuk cakupan inventarisasi telah dicatat. Stage 2 belum dinyatakan selesai: arsitektur target pada Stage 3 belum didokumentasikan, dan gerbang 2.7 melarang perubahan kode sebelum target tersebut ditetapkan. Stage 1.2 juga masih terbuka untuk pemeriksaan referensi langsung terakhir.


## Catatan pelaksanaan Tahap 4 — Penggabungan Lexical Analyzer (2 Desember 2026)

**Status:** migrasi penggabungan Lexical Analyzer ke Morphological Analyzer selesai dan telah diverifikasi CI.

### Perubahan yang dilakukan

- `src/morphological_analyzer.py::analisis_morfologi()` sekarang menerima langsung `tokens_asli`, `tokens_normal`, dan kamus. Fungsi ini melakukan pencocokan kata dasar ke kamus satu kali, lalu menjalankan analisis imbuhan/klitik hanya bila diperlukan.
- Metadata token asli dan token normal tetap dipertahankan. Hasil juga mempertahankan pembedaan kata dikenal, kata turunan, kata tidak dikenal, tanda baca, dan reduplikasi penuh.
- `src/parser.py::parse_teks()` sekarang menjalankan Tokenizer → Normalizer → Morphological Analyzer → Parser; tidak lagi memanggil Lexical Analyzer.
- `main.py::analisis()` menggunakan jalur yang sama dan tidak lagi mengimpor Lexical Analyzer.
- Skrip `scripts/candidate_linguistic_integration.py` sekarang menguji Morphological Analyzer dan Parser tanpa tahap leksikal terpisah.
- Tes Parser, pipeline, Morphological Analyzer, Dictionary Loader, main, dan integrasi kandidat telah dimigrasikan ke kontrak baru. Tes tambahan memeriksa preservasi token asli/normal, kata dasar, bentuk turunan, unknown, tanda baca, dan validasi panjang/tipe input.
- Setelah pemanggil dan tes dipindahkan, `src/lexical_analyzer.py` dan `tests/test_lexical_analyzer.py` dihapus. Pemeriksaan pohon repository mengonfirmasi kedua path tersebut sudah tidak ada.

### Bukti commit implementasi

- Morphological Analyzer: `3cc854ae1c76e7325a1732bd9270c31c8c973bb1`
- Parser: `d4b9d99dbec516e1919e8f2201a679e5e226e0fa`
- main.py: `e2899a1950724fc1c00573482bac3ed6cc94845f`
- Migrasi tes Morphological Analyzer: `e10321ed49f969e5c448d4ec5e625752ed97b66c`
- Migrasi tes Parser: `20ff5795e68e48251a1f00161f1073cded76c369`
- Migrasi tes pipeline: `6fe9eeccd82869700f387d48e671d0c8062d1442`
- Migrasi tes main: `a446d317fe33e7c98480d32e5a5141650425c9e2`
- Migrasi tes Dictionary Loader: `a59f602f165f2278c31ccd3a007956460aad98e1`
- Migrasi skrip integrasi kandidat: `e1c3894f20fad5b3c7fbb44414eb65113f15223b`
- Migrasi tes integrasi kandidat: `7c923a037de16f1e97dea2b687abf28a8bdae050`
- Tes tambahan kontrak analyzer terpadu: `18dfee206e2524c84a8be2fa86473fce1a0a857d`
- Penghapusan modul dan tes lama: `859acbed249df916cd4a247663cae38218ba7c44`, `caa022aa91f86644b6cb0ddf9673054e0e9d9470`

### Hasil verifikasi

- Workflow **NLP-Chat checks** pada commit akhir `caa022aa91f86644b6cb0ddf9673054e0e9d9470`: **SUCCESS** (run `46799643805`); langkah validasi kamus dan seluruh unit test berhasil.
- Workflow **Lexicon Admission** setelah migrasi skrip dan tes kandidat: **SUCCESS** (run `46799521654`).
- Pemeriksaan pohon repository: `src/lexical_analyzer.py` dan `tests/test_lexical_analyzer.py` tidak ditemukan.
- Data kamus `data/kamus.json` tidak diubah.
- Perubahan ini hanya menyelesaikan penggabungan Lexical Analyzer. Tahap 4 keseluruhan belum selesai karena migrasi Response Generator → Answer Tool dan penyederhanaan komponen lain masih menunggu giliran. Tahap 1.2 juga tetap terbuka untuk penutupan audit lintas-komponen yang tersisa.

## Catatan pelaksanaan Tahap 4 — Penggabungan Response Generator ke Answer Tool (2 Desember 2026)

**Status:** migrasi Response Generator ke Answer Tool selesai pada jalur runtime utama dan CI NLP-Chat checks berhasil.

### Keputusan dan perubahan nyata

- Answer Tool tetap dipertahankan sebagai satu-satunya pemilik pembentukan respons alami.
- Logika pembentukan klausa dari frame semantik, realisasi proposisi jawaban, pemakaian referen hasil Dialog Manager, konteks pertanyaan eliptis, negasi/polaritas, relasi antarklausa, sapaan berbasis bukti, fragmen sosial, perintah, serta klarifikasi dipindahkan ke src/answer_tool.py.
- Ditambahkan satu pintu hasilkan_respons() pada Answer Tool. Chatbot kini mengirim seluruh interaksi ke fungsi ini; Chatbot tidak lagi mengimpor atau memanggil Response Generator.
- Frasa pembuka tetap seperti “Saya menangkap informasi berikut” dan pembungkus sejenis dihilangkan. Pernyataan direalisasikan langsung dari frame semantik; fallback/klarifikasi tetap bergantung pada unsur makna dan konteks yang tersedia, bukan pemetaan intent ke dialog siap pakai.
- Realisasi jawaban lengkap tetap mengambil nilai dari proposisi yang didukung fakta dan mempertahankan evidence/provenance. Answer Tool tidak menambah fakta.
- Tes perilaku yang sebelumnya berada di tests/test_response_generator.py dipindahkan ke tests/test_answer_tool_responses.py; tes kontrak Answer Tool dan tes integrasi Chatbot diperbarui. Baseline replay respons diperbarui untuk merekam keluaran tanpa frasa pembungkus tetap.
- Dihapus: src/response_generator.py dan tests/test_response_generator.py.
- Pemeriksaan pohon repository dan pencarian kode tidak menemukan lagi modul, tes, impor, atau pemanggilan aktif bernama response_generator, buat_respons, atau realisasikan_jawaban. Dua dokumen lama yang menyebut Response Generator tetap merupakan catatan historis/audit, bukan kode runtime.
- data/kamus.json tidak diubah. Knowledge Base dan Retrieval tidak ditambahkan kembali.

### Bukti perubahan dan verifikasi

- Answer Tool + realisasi dipusatkan: 790e50ba8923e633ae774d844e7058cd9a65d8e5, penyempurnaan realisasi dinamis: f3aef0ddc070b64316fd47901bdf1594a9d93fcd dan d92a0048dbed1f2a6944df93471fde43c174f393.
- Chatbot dialihkan ke Answer Tool: 13a77507adcbaaca6902675a5e40f00c615a3e68.
- Tes migrasi dan penghapusan modul: 2235508230a20b2b069d70bfad46e9822e637c2c, c73cd069a016ab55f51459118837fbdbca5ed60c, 4cb3e2a76cacfa287d7135aae8446ffa6eaa33a5, d1c4879bf203516b03ea7a9ee4930f5e449248b2, 5395a4c68cc994e507e953fecd774e706f4b3acf, 71dd6d0954602e0cd4075b48ccd2dac676416e24, acda4290c6c63a29b4e14b6b8973b54859e3239b.
- CI terakhir: workflow NLP-Chat checks, run 46800550284, commit acda4290c6c63a29b4e14b6b8973b54859e3239b, hasil **success**. Tahap validasi kamus dan seluruh unit/integration tests berhasil.
- Kegagalan CI antara selama migrasi telah diperbaiki; hanya hasil run terakhir yang dinyatakan sebagai verifikasi final.

**Batas penyelesaian:** pekerjaan penggabungan Response Generator selesai. Ini tidak berarti seluruh Tahap 4 atau pemulihan V3 selesai; komponen lain yang masih berada dalam antrean tetap mengikuti keputusan dan urutan checklist.

## Catatan pelaksanaan Tahap 4 — Pemuatan kamus satu kali oleh Chatbot (2 Desember 2026)

**Status implementasi:** perubahan kode dan tes sudah dikirim ke branch `main`; verifikasi CI untuk commit tes sedang berjalan.

### Perubahan yang dilakukan

- `src/chatbot.py` tidak lagi mengimpor atau memanggil `main.muat_kamus()` saat inisialisasi.
- Chatbot memanggil `muat_record_kamus()` tepat satu kali untuk memperoleh record kanonis.
- Proyeksi lemma → POS untuk Morphological Analyzer dibuat dengan `proyeksi_lemma_pos(self.record_kamus)`, menggunakan record yang sama; tidak ada pembacaan ulang file JSON.
- Bila kamus proyeksi disuntikkan oleh pemanggil, Chatbot tetap memuat record kanonis satu kali untuk Semantic Interpreter, tetapi tidak membuat proyeksi yang tidak diperlukan.
- Ditambahkan tes Chatbot yang memverifikasi loader dipanggil tepat sekali, objek record yang sama disimpan, dan proyeksi lemma/POS sesuai record.
- `main.py` dan kontrak Dictionary Loader v2 tidak diubah. `data/kamus.json` tidak diubah.

### Bukti perubahan

- `src/chatbot.py`: commit `52cb4f41f14d4a507137aaa7386ffb2b86169171`.
- `tests/test_chatbot.py`: commit `84ba738134b0e7c3204e6c71ea985cc7dcd38b01`.

### Verifikasi

- Workflow **NLP-Chat checks** untuk commit `84ba738134b0e7c3204e6c71ea985cc7dcd38b01` sedang berjalan saat catatan ini ditulis; hasil akhir belum diklaim.
- Tes baru mengunci jumlah pemanggilan loader menjadi tepat satu kali.
- Kamus kanonis tetap tidak berubah.

**Putusan:** perbaikan pemuatan ganda di inisialisasi Chatbot telah diterapkan. Status tugas baru boleh dinyatakan terverifikasi setelah workflow CI selesai dengan hasil sukses.


## Catatan pelaksanaan Tahap 4 — Penyederhanaan Intent Recognition (2 Desember 2026)

**Status implementasi:** selesai dan terverifikasi CI.

### Perubahan yang dilakukan

- `src/intent_recognition.py` tidak lagi memiliki daftar tipe pertanyaan, penanda permintaan (`tolong`, `mohon`, `minta`), aturan tanda tanya, atau aturan predikat permintaan.
- Intent Recognition sekarang hanya mengenali fungsi interaksi unik yang belum dimiliki komponen lain: sapaan pada giliran pembuka dan fragmen sosial yang didukung Parser/Semantic Interpreter.
- Untuk ujaran lain, label jenis makna diteruskan langsung dari Semantic Interpreter; jika frame makna tidak tersedia, hasilnya `unknown`. Intent Recognition tidak membangun klasifikasi alternatif.
- Dialog Manager sekarang mengenali pertanyaan eliptis langsung dari `makna.jenis == "pertanyaan"`, bukan dari label Intent Recognition.
- Answer Tool sekarang memilih jalur jawaban informasi langsung dari frame semantik, bukan dari label intent pertanyaan.
- Tes Intent Recognition ditulis ulang untuk mengunci batas tanggung jawab tersebut. Tes Dialog Manager, regresi fragmen sosial, tes Chatbot, dan replay baseline evaluasi diselaraskan dengan kontrak baru.
- Bentuk pertanyaan yang belum dikenali Parser/Semantic Interpreter tidak lagi otomatis dianggap pertanyaan hanya karena memiliki tanda tanya. Tidak ada Knowledge Base/Retrieval yang ditambahkan.
- `data/kamus.json` tidak diubah.

### Bukti perubahan

- Intent Recognition: `85d8d6e99b03f7f2ef6c8e13275766070f3561e2`, penyempurnaan pass-through jenis semantik: `7ed07d88a4712284cfeece90648252d5d5887a1e`.
- Answer Tool: `1c735fe75e85614c89b295d293a03e4d84200fe9`.
- Dialog Manager: `3bc56d34116ed70fe60e2bb03bf2cf929dfc62cd`.
- Tes Intent Recognition: `66fb9c054b02a165a3b832a48ece86706c280ace`.
- Tes Dialog Manager: `cbe4c11d2188d4321ce397efecbe0f8686f16870`.
- Tes regresi sosial: `dfedaba95cf6435a0fbc4e00908a2a137dde8d44`.
- Replay baseline semantik: `8de1a0253938d59a8b9218bd15bb720dd2923ce2`.
- Tes bentuk tanya yang belum didukung: `259da6204d6b60819a19de48bb08cd42e3378510`, `84cc5ac12bcfc9bc96f1e2136b464cd76fb282bf`, `111eb82de5060a4dacc2c91c6c8dc755b41bda41`.

### Hasil verifikasi

- Workflow **NLP-Chat checks**, run `46801733849`, commit `111eb82de5060a4dacc2c91c6c8dc755b41bda41`: **SUCCESS**.
- Validasi kamus: sukses.
- Seluruh 449 unit dan integration tests: sukses.
- Tes memastikan pertanyaan yang didukung tetap masuk jalur Answer Tool; pertanyaan eliptis memakai makna semantik; fragmen sosial dan sapaan tetap berfungsi.
- Klasifikasi pertanyaan/permintaan yang tumpang tindih tidak lagi dijalankan oleh Intent Recognition.

**Putusan:** penyederhanaan Intent Recognition selesai. Komponen ini dipertahankan hanya untuk fungsi interaksi unik, bukan sebagai pengklasifikasi kedua.


## Catatan pelaksanaan Tahap 4 — Penghapusan Semantic Frame v2 (2 Desember 2026)

**Status:** penghapusan selesai.

- Pemeriksaan pohon repository dan referensi menunjukkan `src/semantic_frame_v2.py` hanya menjadi modul adapter terpisah; tidak ada pemanggilan dari jalur runtime Chatbot.
- `tests/test_semantic_frame_v2.py` hanya menguji kontrak adapter v2 secara langsung. Ketergantungannya pada Parser, kamus, dan Semantic Interpreter hanya untuk menyiapkan/membandingkan hasil dalam tes tersebut, bukan pemanggilan runtime.
- Tidak ada fungsi v2 yang dipindahkan ke runtime. Parser tetap menjadi pemilik struktur sintaksis dan Semantic Interpreter tetap menjadi satu-satunya pemilik interpretasi semantik runtime.
- Dihapus: `src/semantic_frame_v2.py` dan `tests/test_semantic_frame_v2.py`.
- `data/kamus.json`, Parser, Semantic Interpreter, Answer Tool, dan Knowledge Base/Retrieval tidak diubah atau ditambahkan.

**Bukti penghapusan:** commit modul `f737d4c206b825bf33fbaf9a9cb6648278f60e4f`; commit tes `b4255e9d671c774a7cefd1fb450ae0547dc15ed0`.

**Verifikasi:** penghapusan telah dikirim ke branch `main`. CI setelah perubahan ini belum diperiksa; status tes belum dinyatakan lulus sampai workflow terbaru selesai.


## Catatan pelaksanaan Tahap 4 — Pemisahan validasi loader dan kebijakan dataset (2 Desember 2026)

**Status implementasi:** pemisahan tanggung jawab sudah diterapkan; menunggu verifikasi CI.

- src/dictionary_loader_v2.py tetap menjadi satu-satunya pemilik validasi struktur JSON, kontrak record, lemma/POS, dan key duplikat.
- scripts/validate_kamus.py dipertahankan sebagai pemeriksa kebijakan dataset CI saja: jumlah minimum/jumlah tepat entri dan keterwakilan seluruh 12 POS.
- Dihapus dari skrip CI: validator key JSON duplikat dan pemeriksaan ulang struktur/format lemma serta POS yang sudah dijalankan loader.
- Tes skrip diperbarui: menguji kebijakan jumlah dan cakupan POS, serta memastikan key duplikat ditolak melalui Dictionary Loader.
- data/kamus.json tidak diubah.

**Bukti perubahan:** skrip 7a690ebae94df649c4dfb5bd31c2b804c155b14b; tes 6cc88be9f82b1dfd24fa939461b2e5ca447c1b38.

**Verifikasi:** workflow NLP-Chat checks run 46802544573 pada commit 6cc88be9f82b1dfd24fa939461b2e5ca447c1b38 berstatus SUCCESS; Validate lexicon dan Run unit tests berhasil.


## Koreksi status dan catatan historis (2 Desember 2026)

Catatan pelaksanaan lama di atas merekam keadaan pada saat masing-masing langkah dilakukan. Pernyataan seperti “masih menunggu CI”, “belum dihapus”, atau alur lama yang masih menyebut Lexical Analyzer/Response Generator adalah snapshot historis dan **bukan status saat ini**. Status terkini ditentukan oleh bagian STATUS OTORITATIF, tabel keputusan, catatan migrasi terbaru, dan bukti berikut:

- Lexical Analyzer: sudah digabung ke Morphological Analyzer, file dan tes terpisah sudah dihapus.
- Response Generator: sudah dipindahkan sepenuhnya ke Answer Tool, file dan tes terpisah sudah dihapus.
- Semantic Frame v2: file dan tes sudah dihapus. CI setelah penghapusan tercatat lulus pada riwayat percakapan pengguna.
- Chatbot: pemuatan kamus satu kali dari record kanonis dan proyeksi record yang sama sudah diterapkan; CI run 46801147551 sukses.
- Intent Recognition: penyederhanaan selesai; CI run 46801733849 sukses (449 tes).
- Validasi dataset: tanggung jawab struktur didelegasikan ke Dictionary Loader; CI run 46802595308 pada HEAD checklist sebelumnya sukses.
- Dataset `data/kamus.json` tidak diubah.

Tidak ada kewajiban untuk mengulang pemeriksaan atau CI dari item-item tersebut. Pengujian akhir Tahap 5 nanti adalah satu kali pengujian integrasi sistem setelah sisa implementasi Tahap 4 selesai, bukan pengulangan audit per komponen.
