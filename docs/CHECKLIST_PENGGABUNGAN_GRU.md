# Checklist Penggabungan GRU
## Pengembangan Answer Tool terlebih dahulu, integrasi GRU pada tahap akhir

Dokumen ini menjadi peta kerja pengembangan kemampuan percakapan NLP-Chat dan integrasi GRU. **Penggabungan GRU dilakukan pada tahap akhir**, setelah Answer Tool memiliki kemampuan merencanakan dan membentuk respons percakapan secara mandiri serta telah melalui pengujian.

Answer Tool tetap menjadi mesin utama yang menentukan apa yang perlu dijawab dan menyusun respons. Sejak awal pengembangannya, Answer Tool dibangun bersama mekanisme penilaian relevansi dan pemilihan isi; tidak ada fase Answer Tool mandiri yang mendahului matriks relevansi. Istilah “mandiri” berarti Answer Tool mampu bekerja tanpa GRU, bukan bekerja tanpa matriks relevansi. GRU kelak hanya menjadi pendukung realisasi bahasa, bukan pengganti Answer Tool dan bukan pengambil keputusan semantik.

Checklist ini adalah rencana kerja, bukan bukti bahwa seluruh tahap telah diimplementasikan.

## Prinsip dan pembagian tanggung jawab

- [ ] Parser bertanggung jawab mengenali kata dan struktur input serta menghasilkan hasil parsing.
- [ ] Parser mengenali bentuk turunan sebagai kata utuh berdasarkan data turunan yang tersedia di kamus. Parser tidak perlu menganalisis imbuhan atau membentuk turunan kata.
- [ ] Morphological Analyzer sudah dihapus dari sistem dan tidak termasuk dalam arsitektur maupun rencana integrasi saat ini.
- [ ] Semantic Interpreter menangani pemahaman makna dan relasi semantik.
- [ ] Dialog Manager menangani fakta, rujukan, provenance, dan konteks percakapan.
- [x] Answer Tool menerima hasil pemahaman dan konteks, lalu menentukan apa yang perlu disampaikan sebagai respons.
- [x] Identitas runtime chatbot ditetapkan sebagai Joni, Jagoan Parser, tanpa mengarang preferensi atau kebutuhan pribadi.
- [ ] Answer Tool menjadi pemilik perencanaan respons, pemilihan isi, dan pembentukan jawaban.
- [ ] Answer Tool tidak sekadar menyalin, mencerminkan, atau memparafrasekan input pengguna; ia harus mampu mengambil giliran percakapan secara relevan.
- [ ] Tidak menggunakan dialog template, bank respons, atau pasangan pertanyaan-jawaban sebagai jalur utama maupun fallback.
- [ ] Tidak mengarang fakta. Jika informasi tidak cukup, Answer Tool memilih abstain atau meminta klarifikasi.
- [ ] Matriks relevansi dan probabilitas berbobot/pengacakan terkendali boleh digunakan di dalam Answer Tool untuk memilih di antara arah respons yang sama-sama relevan dan didukung konteks.
- [ ] Keacakan tidak boleh mengubah fakta, makna, polaritas, pelaku, objek, atau kebenaran jawaban.
- [ ] GRU baru dipertimbangkan setelah Answer Tool matang dan pengujian kemampuan percakapannya memadai.
- [ ] Saat kelak diintegrasikan, GRU hanya membantu realisasi bahasa dari rencana yang telah dibuat Answer Tool.
- [ ] Tidak ada perubahan kamus, POS, atau penambahan lemma hanya demi membuat Answer Tool atau GRU bekerja.
- [ ] Setiap tahap diuji dan tidak boleh merusak perilaku NLP-Chat yang sudah benar.

## Alur arsitektur

`Input pengguna → Parser → Semantic Interpreter + Dialog Manager → Answer Tool`

Di dalam Answer Tool:

`Pemahaman hasil + konteks → Perencanaan respons → Penilaian relevansi → Pemilihan isi/arah respons → Pembentukan respons`

**Pada tahap akhir saja**, GRU dapat membantu:

`Rencana respons Answer Tool → GRU membantu realisasi bahasa → Answer Tool memeriksa hasil → Respons`

Answer Tool harus tetap dapat bekerja tanpa GRU. GRU tidak menentukan fakta, maksud, atau keputusan jawaban.

---

## Tahap 1 — Pengembangan Answer Tool dan matriks relevansi sebagai satu kesatuan

Answer Tool dan matriks relevansi dirancang serta dikembangkan bersama sejak pekerjaan dimulai. **Tidak ada tahap membangun Answer Tool tanpa matrix, dan tidak ada tahap menambahkan matrix setelah Answer Tool selesai.** Semua butir di bawah adalah bagian-bagian dari satu tahap pengembangan terpadu, bukan tahapan berurutan yang berdiri sendiri.

Urutan berikut menunjukkan urutan kerja teknis di dalam satu tahap: matrix dirancang sebagai fondasi pengambilan keputusan Answer Tool, lalu seluruh kemampuan Answer Tool dibangun dengan menggunakan hasil penilaian matrix. Kemandirian Answer Tool berarti dapat bekerja tanpa GRU, bukan tanpa matrix.

**A. Rancang fondasi penilaian dan pemilihan dengan matrix**

- [x] Petakan kemampuan Answer Tool yang sudah tersedia sebagai bahan integrasi, sambil mempertahankan perilaku yang telah benar.
- [x] Petakan masukan runtime yang tersedia untuk matrix: hasil Parser, Semantic Interpreter, fakta, rujukan, dan konteks dari Dialog Manager.
- [x] Tetapkan apa yang akan dinilai: beberapa kandidat arah atau tujuan respons yang mungkin menjawab atau menanggapi ujaran pengguna.
- [x] Tetapkan dimensi relevansi, seperti kesesuaian dengan ujaran pengguna, dukungan fakta, kesinambungan topik, tujuan giliran, dan konteks percakapan.
- [x] Rancang matriks penilaian untuk membandingkan kandidat arah respons berdasarkan dimensi tersebut.
- [x] Tentukan bobot yang dapat dijelaskan, diuji, dan disesuaikan berdasarkan hasil pengujian.
- [x] Tetapkan batas kelayakan: singkirkan kandidat yang bertentangan dengan fakta, konteks, maksud, polaritas, pelaku, objek, atau relasi.
- [x] Terapkan pemilihan berbobot atau probabilitas terkendali hanya di antara kandidat yang lolos batas relevansi dan kebenaran.
- [x] Sediakan mode deterministik atau seed agar keputusan dapat diuji dan diulang.

**B. Bangun kemampuan Answer Tool dengan keputusan matrix sebagai fondasinya**

- [x] Gunakan hasil penilaian dan pemilihan matrix untuk menentukan tujuan serta arah respons pada giliran percakapan.
- [x] Untuk pertanyaan faktual, sediakan kandidat jawaban ringkas dan kandidat proposisi utuh hanya jika bukti yang sama memuat struktur lengkap; keduanya memiliki jalur realisasi berbeda.
- [ ] Pastikan Answer Tool menentukan isi yang perlu disampaikan berdasarkan hasil pemahaman dan konteks, bukan sekadar menyalin input.
- [x] Untuk pernyataan, sediakan arah berbagi satu atau beberapa fakta persona yang eksplisit, lengkap, terkait predikat ujaran, dan tidak saling bertentangan; fakta duplikat disatukan dan konflik polaritas meniadakan kandidat.
- [x] Pisahkan keputusan tentang isi respons dari proses mengungkapkannya dalam bahasa.
- [x] Klasifikasikan tujuan percakapan per giliran dan nilai peran kandidat berdasarkan kecocokannya dengan tujuan tersebut; simpan tujuan serta peran terpilih pada metadata rencana respons.
- [x] Gunakan identitas peserta dan provenance fakta persona untuk menjawab pertanyaan yang secara eksplisit ditujukan kepada Joni, tanpa mengubah bentuk fakta sumber.
- [x] Cocokkan fakta persona dengan topik pernyataan melalui predikat, objek, pelengkap, atau keterangan; jangan menjadikan kesamaan subjek saja sebagai dasar relevansi.
- [x] Nilai kesinambungan topik dari predikat aktif Dialog Manager; skor turun ketika predikat berganti dan tidak otomatis tinggi hanya karena riwayat fakta tersedia.
- [ ] Pastikan Answer Tool dapat menjawab pertanyaan, menanggapi pernyataan, merespons permintaan, memberi reaksi, dan melanjutkan percakapan.
- [ ] Kembangkan pembentukan respons alami berdasarkan arah dan isi yang telah dipilih.
- [ ] Pastikan variasi respons tidak menciptakan fakta baru atau mengubah makna.
- [ ] Tetapkan perilaku abstain atau meminta klarifikasi jika tidak ada kandidat yang cukup relevan atau informasi tidak memadai.
- [ ] Hindari dialog template dan bank respons; respons dibentuk berdasarkan keputusan, informasi, dan konteks aktual.
- [ ] Bandingkan hasil pemilihan deterministik dan variasi terkendali untuk mengukur manfaat tanpa mengorbankan ketepatan.

**Kriteria selesai:** Answer Tool menggunakan matrix relevansi sebagai bagian inti proses pengambilan keputusan sejak awal; matrix membantu memilih arah respons yang relevan dan benar, lalu Answer Tool membentuk respons yang wajar. Seluruh kemampuan ini dapat berjalan tanpa GRU.

## Tahap 2 — Pengujian dan pematangan Answer Tool tanpa GRU

- [ ] Uji percakapan satu giliran dan multi-giliran.
- [ ] Uji pernyataan, pertanyaan, permintaan, tanggapan, negasi, rujukan, dan pergantian topik.
- [ ] Uji apakah Answer Tool menjawab pertanyaan yang diajukan, bukan hanya mengulang input.
- [ ] Uji apakah Answer Tool dapat memberi tanggapan atau melanjutkan percakapan secara relevan.
- [ ] Uji kesinambungan konteks dan perilaku setelah reset.
- [ ] Catat keberhasilan dan kegagalan dari pengujian percakapan nyata.
- [ ] Perbaiki Answer Tool berdasarkan kegagalan yang teramati tanpa merusak kasus yang sudah lulus.
- [ ] Pastikan respons tidak memakai template dialog atau bank respons.
- [ ] Pastikan variasi respons tidak mengubah fakta dan makna.
- [ ] Tetapkan kriteria kematangan Answer Tool sebelum pekerjaan GRU dimulai.

**Kriteria selesai:** Answer Tool dapat bekerja secara mandiri dengan kualitas respons dan kesinambungan percakapan yang cukup stabil. Penggabungan GRU belum dilakukan pada tahap ini.

## Tahap 3 — Persiapan integrasi GRU (tahap akhir dimulai)

Tahap ini baru dikerjakan setelah Tahap 1–2 dinilai memadai.

- [ ] Identifikasi checkpoint GRU Epoch 2 dan tokenizer SentencePiece yang menjadi pasangannya.
- [ ] Verifikasi checkpoint dan tokenizer berasal dari pelatihan yang sama.
- [ ] Cocokkan ukuran vocabulary dan special token ID.
- [ ] Periksa konfigurasi embedding, hidden size, jumlah layer, dropout, dan bentuk state dictionary.
- [ ] Tentukan lokasi artefak eksternal dan mekanisme konfigurasi path.
- [ ] Jangan menyimpan bobot model berukuran besar di repository jika membebani penyimpanan.
- [ ] Tentukan bentuk masukan dan keluaran GRU berdasarkan kemampuan checkpoint yang benar-benar diuji.

**Kriteria selesai:** artefak model, tokenizer, konfigurasi, dan cara pemuatan telah terverifikasi. Belum ada perubahan perilaku chatbot hanya karena persiapan ini.

## Tahap 4 — Modul pemuat dan penghubung GRU

- [ ] Buat modul GRU terpisah dari Parser, Semantic Interpreter, Dialog Manager, dan perencanaan Answer Tool.
- [ ] Pastikan Answer Tool yang memanggil GRU sebagai pendukung realisasi bahasa.
- [ ] Implementasikan pemuatan checkpoint dan tokenizer dari lokasi yang dikonfigurasi.
- [ ] Validasi kecocokan vocabulary, token khusus, dimensi embedding, hidden size, jumlah layer, dan state dictionary.
- [ ] Implementasikan generasi teks dan penanganan hidden state sesuai arsitektur model.
- [ ] Atur batas panjang generasi dan parameter sampling.
- [ ] Tangani kegagalan file, tokenizer, checkpoint, perangkat, atau proses generasi tanpa membuat chatbot crash.
- [ ] Uji modul GRU secara mandiri sebelum dihubungkan ke Answer Tool.

**Kriteria selesai:** modul GRU dapat dimuat dan menghasilkan kandidat teks secara mandiri, serta kegagalannya tidak menghentikan chatbot.

## Tahap 5 — Integrasi GRU sebagai pendukung realisasi bahasa

- [ ] Hubungkan GRU pada bagian realisasi bahasa yang dikendalikan Answer Tool.
- [ ] Kirim hanya rencana respons dan bahan yang telah dipilih Answer Tool.
- [ ] Jangan menyerahkan penentuan fakta, maksud, atau isi jawaban kepada GRU.
- [ ] Uji format masukan sesuai kemampuan checkpoint; jangan mengasumsikan model memahami instruksi terstruktur tanpa bukti.
- [ ] Uji apakah GRU mempertahankan informasi inti, maksud, polaritas, pelaku, objek, dan relasi.
- [ ] Tangani keluaran kosong, berulang, terpotong, atau berisi token khusus yang tidak semestinya.
- [ ] Pastikan Answer Tool tetap menjadi pengambil keputusan akhir atas kandidat GRU.

**Kriteria selesai:** GRU membantu mengungkapkan rencana respons Answer Tool dengan bahasa yang lebih alami tanpa mengambil alih keputusan jawaban.

## Tahap 6 — Validasi hasil GRU dan pencegahan regresi

- [ ] Periksa kesesuaian kandidat GRU dengan rencana respons.
- [ ] Periksa fakta, polaritas, negasi, pelaku, objek, dan hubungan antarklausa.
- [ ] Tolak hasil yang menyimpang, ambigu, atau menambahkan informasi yang tidak tersedia.
- [ ] Jika hasil GRU ditolak atau generasi gagal, kembalikan kendali kepada Answer Tool.
- [ ] Pastikan Answer Tool dapat menggunakan kemampuan internalnya atau memilih abstain/klarifikasi tanpa GRU.
- [ ] Jangan menggunakan template dialog atau bank respons sebagai fallback.
- [ ] Jalankan unit test dan integration test yang relevan.
- [ ] Uji ulang perilaku lama yang sudah benar dan perbaiki regresi yang ditemukan.

**Kriteria selesai:** hanya hasil GRU yang sesuai rencana dan batas semantik yang dapat digunakan; kegagalan GRU tidak melumpuhkan Answer Tool.

## Tahap 7 — Evaluasi percakapan dan dokumentasi akhir

- [ ] Bandingkan percakapan dengan Answer Tool tanpa GRU dan dengan bantuan GRU.
- [ ] Nilai ketepatan semantik, relevansi, kemampuan menjawab, kesinambungan konteks, dan kelancaran bahasa secara terpisah.
- [ ] Catat apakah respons mengambil giliran percakapan secara wajar, bukan sekadar mencerminkan input.
- [ ] Catat respons yang benar tetapi kaku, respons yang lancar tetapi menyimpang, dan respons yang tidak menjawab.
- [ ] Dokumentasikan pembagian tanggung jawab Parser, Semantic Interpreter, Dialog Manager, Answer Tool, dan GRU.
- [ ] Dokumentasikan konfigurasi artefak GRU dan cara menjalankan chatbot dengan atau tanpa GRU.
- [ ] Perbarui rekap pengujian berdasarkan hasil CI dan pengujian percakapan.
- [ ] Tentukan pengembangan lanjutan berdasarkan bukti pengujian.

**Kriteria selesai:** kontribusi GRU dan kualitas Answer Tool dapat dinilai secara terpisah, dan dokumentasi sesuai implementasi aktual.

---

## Kriteria penerimaan akhir

- [ ] Parser mengenali turunan kata secara utuh berdasarkan data kamus; Morphological Analyzer tidak menjadi bagian sistem.
- [ ] Answer Tool menjadi pemilik utama perencanaan, pemilihan isi, dan pembentukan respons.
- [ ] Answer Tool mampu menjawab dan mengambil giliran percakapan secara relevan tanpa bergantung pada GRU.
- [ ] Tidak ada dialog template atau bank respons sebagai jalur utama maupun fallback.
- [ ] Matriks relevansi dan variasi terkendali, jika diterapkan, tidak mengubah fakta atau makna.
- [ ] GRU baru diintegrasikan setelah Answer Tool matang dan pengujian mandirinya memadai.
- [ ] GRU hanya membantu realisasi bahasa dan tidak mengambil keputusan semantik.
- [ ] Kandidat GRU diperiksa sebelum ditampilkan.
- [ ] Answer Tool tetap berfungsi ketika GRU tidak tersedia atau gagal.
- [ ] Integrasi tidak mengubah kamus/POS tanpa keputusan terpisah dan tidak merusak perilaku yang sudah benar.
- [ ] Pengujian regresi dan evaluasi percakapan menunjukkan hasil yang dapat dipertanggungjawabkan.

## Urutan pengerjaan

1. Kembangkan Answer Tool dan matriks relevansi secara terpadu sejak awal, termasuk perencanaan respons, penilaian relevansi, pemilihan isi, dan variasi terkendali. Jangan membangun Answer Tool tanpa matriks untuk kemudian menambahkannya sebagai tahap berikutnya.
2. Uji dan matangkan Answer Tool tanpa GRU.
3. Setelah Answer Tool siap, identifikasi dan verifikasi checkpoint serta tokenizer GRU.
4. Siapkan modul pemuat dan penghubung GRU.
5. Integrasikan GRU sebagai pendukung realisasi bahasa di bawah kendali Answer Tool.
6. Validasi hasil, jalankan pengujian regresi, dan evaluasi percakapan.
7. Dokumentasikan hasil akhir.

> **Catatan status:** seluruh item tahap-tahap baru dimulai belum dicentang. Tahap audit GRU sebelumnya tidak dianggap sebagai persetujuan untuk memulai integrasi. Fokus pengerjaan saat ini adalah Answer Tool; integrasi GRU ditunda sampai tahap akhir.


## Catatan pengembangan lanjutan — GRU sebagai fallback asynchronous

Usulan arah pengembangan: GRU dapat digunakan sebagai **fallback asynchronous** ketika Answer Tool tidak berhasil menghasilkan respons yang layak. GRU bukan mesin utama dan tidak mengambil alih keputusan semantik atau perencanaan respons dari Answer Tool.

Alur yang diusulkan:

`Input pengguna → Parser → Semantic Interpreter + Dialog Manager → Answer Tool`

- Jika Answer Tool berhasil menghasilkan respons yang layak, respons tersebut langsung digunakan dan GRU tidak dipanggil.
- Jika Answer Tool mengalami fallback karena keterbatasan dalam membentuk respons alami, sistem meneruskan bahan yang relevan ke GRU secara asynchronous.
- Fallback/abstain sementara dari Answer Tool tidak ditampilkan di chat selama proses GRU berlangsung.
- GRU menghasilkan kandidat respons berdasarkan makna, konteks, fakta yang tersedia, dan identitas persona Joni.
- Hasil GRU harus divalidasi agar tetap relevan, didukung fakta, dan tidak bertentangan dengan makna maupun konteks.
- Jika hasil GRU lolos validasi, hanya hasil tersebut yang ditampilkan sebagai respons untuk giliran pengguna yang sama.
- Jika GRU gagal, hasilnya kosong/tidak layak, atau melewati batas waktu, Answer Tool menggunakan mekanisme abstain atau klarifikasi sebagai hasil akhir.
- Satu giliran pengguna hanya boleh menghasilkan satu respons final; proses asynchronous tidak boleh menyebabkan dua jawaban untuk giliran yang sama.

Prioritas awal adalah fallback ketika Answer Tool memahami maksud dan konteks, tetapi belum mampu membentuk tanggapan alami. Fallback akibat kegagalan pemahaman tidak otomatis diserahkan kepada GRU karena GRU tidak boleh menebak maksud atau mengarang fakta yang tidak tersedia.

Catatan ini merupakan rancangan untuk dipertimbangkan pada tahap integrasi GRU nanti. Belum mengubah implementasi runtime dan tidak mengubah prioritas saat ini: mematangkan Answer Tool terlebih dahulu.


## Catatan hasil pengujian percakapan — pemrosesan giliran dan identitas Joni

- [x] Antarmuka terminal menetapkan Joni sebagai lawan bicara pengguna, bukan identitas sistem yang terpisah.
- [x] Satu masukan dapat diproses sebagai beberapa kalimat mandiri secara berurutan; hasil yang ditampilkan berasal dari kalimat terakhir, sementara konteks kalimat sebelumnya tetap disimpan.
- [ ] Tambahkan dan verifikasi fakta persona Joni hanya setelah fakta tersebut ditentukan secara eksplisit; tanpa fakta, pertanyaan tentang keadaan pribadi Joni harus tetap dijawab dengan batas pengetahuan yang jujur.
- [ ] Uji percakapan terminal: pertanyaan tentang Joni, pernyataan pengguna diikuti pertanyaan kepada Joni, dan kesinambungan konteks setelah beberapa kalimat.


## Perbaikan regresi percakapan — frasa tempat dan pertanyaan modal

- [x] Parser memisahkan preposisi yang ditulis menempel pada nomina hanya jika kedua bagian sudah terdaftar di kamus; tidak menambah lemma baru.
- [x] Semantic Interpreter menargetkan verba pelengkap pada pertanyaan objek modal, misalnya "Kamu mau makan apa?", dan tetap menyimpan verba modal secara terpisah.
- [x] Tambahkan pengujian Parser, Semantic Interpreter, dan pipeline untuk "aku tidur dirumah", "dimana aku tidur?", serta pertanyaan objek pada konstruksi modal.
- [x] Verifikasi seluruh pengujian dan evaluasi melalui GitHub Actions (run 47230650227 berhasil).
- [ ] Verifikasi ulang rangkaian percakapan melalui terminal setelah perubahan tersedia di perangkat pengguna.
