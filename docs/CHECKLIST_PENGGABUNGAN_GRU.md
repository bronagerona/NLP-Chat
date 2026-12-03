# Checklist Penggabungan GRU
## Integrasi GRU Bahasa Indonesia dengan NLP-Chat

Dokumen ini menjadi peta kerja untuk mengintegrasikan model GRU bahasa Indonesia yang telah dilatih dengan pipeline NLP-Chat. Fokusnya adalah menghubungkan kemampuan generasi bahasa GRU dengan pemahaman sintaksis, semantik, konteks, dan pengendalian respons yang sudah dimiliki NLP-Chat.

Checklist ini **khusus untuk pekerjaan integrasi**. Checklist ini tidak menggantikan `docs/CHECKLIST.md`, tidak mengulang audit pengembangan NLP-Chat yang sudah selesai, dan tidak menyatakan integrasi telah terjadi sebelum implementasi serta pengujiannya benar-benar selesai.

## Prinsip desain

- [ ] GRU menjadi generator bahasa utama; NLP-Chat tetap bertanggung jawab atas pemahaman input, representasi semantik, konteks, dan pengendalian respons.
- [ ] GRU menggunakan checkpoint dan tokenizer yang berasal dari pelatihan yang sama; keduanya harus cocok dengan konfigurasi model.
- [ ] Bobot model dan berkas tokenizer tidak dimasukkan ke repository GitHub jika ukurannya membebani batas penyimpanan. Integrasi harus mendukung lokasi artefak eksternal yang dikonfigurasi.
- [ ] GRU menerima informasi yang berasal dari hasil analisis NLP-Chat; sistem tidak boleh mengarang fakta atau referen yang tidak tersedia.
- [ ] Keluaran GRU merupakan kandidat respons, bukan otomatis jawaban yang benar.
- [ ] NLP-Chat memeriksa kandidat GRU terhadap frame semantik, fakta, polaritas, pelaku, objek, topik, dan konteks yang tersedia.
- [ ] Jika kandidat GRU gagal, tidak relevan, atau bertentangan dengan informasi yang diketahui, gunakan Answer Tool sebagai fallback semantik.
- [ ] Template dialog hanya menjadi fallback terakhir jika GRU dan Answer Tool tidak dapat menghasilkan respons yang layak. Template tidak boleh menjadi jalur utama.
- [ ] Penggunaan fallback dicatat agar kegagalan generasi dan keterbatasan sistem dapat dievaluasi.
- [ ] Integrasi dilakukan bertahap dan tidak merusak perilaku NLP-Chat yang sudah lulus pengujian.
- [ ] Morphological Analyzer yang sebelumnya diputuskan untuk diuji dalam keadaan terputus tidak boleh disambungkan kembali tanpa keputusan terpisah.
- [ ] Tidak ada perubahan kamus atau penambahan lemma hanya untuk membuat integrasi GRU bekerja.

## Alur integrasi yang dituju

`Input pengguna → Pipeline NLP-Chat → Frame semantik + konteks → GRU menghasilkan kandidat → Validator NLP-Chat → Respons`

Jika kandidat tidak lolos validasi:

`Kandidat GRU ditolak/gagal → Answer Tool → jika tetap tidak layak: fallback template terakhir atau klarifikasi aman`

---

## Tahap 1 — Audit kesiapan dan kontrak integrasi

- [ ] Periksa ulang titik masuk pipeline chatbot dan urutan pemanggilan modul aktual di branch utama.
- [ ] Periksa antarmuka Answer Tool, bentuk frame semantik, dan data konteks yang benar-benar tersedia pada saat respons dibuat.
- [ ] Pastikan jalur integrasi tidak memanggil Morphological Analyzer yang sedang dipisahkan dari runtime.
- [ ] Catat artefak GRU yang dibutuhkan: checkpoint Epoch 2, berkas SentencePiece model, ukuran vocabulary, special token ID, serta konfigurasi embedding, hidden size, layer, dan dropout.
- [ ] Pastikan checkpoint Epoch 2 dan tokenizer dapat dimuat bersama tanpa ketidaksesuaian ukuran vocabulary atau ID token.
- [ ] Tetapkan lokasi artefak eksternal dan cara konfigurasi path tanpa menyimpan bobot model di repository.
- [ ] Dokumentasikan kontrak data masukan/keluaran antara NLP-Chat, GRU, validator, dan fallback sebelum implementasi.

**Kriteria selesai:** titik integrasi, kontrak data, artefak model, tokenizer, konfigurasi pemuatan, dan batas perubahan telah diketahui serta terdokumentasi. Belum ada perubahan perilaku chatbot pada tahap audit ini.

## Tahap 2 — Pemuat model dan modul penghubung GRU

- [ ] Buat modul penghubung GRU yang terpisah dari Parser, Semantic Interpreter, Dialog Manager, dan Answer Tool.
- [ ] Implementasikan pemuatan SentencePiece tokenizer dan checkpoint Epoch 2 dari lokasi eksternal yang dikonfigurasi.
- [ ] Validasi konfigurasi model saat pemuatan: ukuran vocabulary, special token, dimensi embedding, hidden size, jumlah layer, dan bentuk state dictionary.
- [ ] Atur model ke mode evaluasi dan perangkat komputasi yang tersedia; sediakan penanganan jika GPU tidak tersedia.
- [ ] Implementasikan fungsi generasi yang meneruskan hidden state secara benar pada setiap langkah generasi.
- [ ] Terapkan batas panjang generasi dan parameter sampling yang dapat dikonfigurasi.
- [ ] Tangani kegagalan file, tokenizer, checkpoint, perangkat, dan proses generasi tanpa membuat chatbot crash.
- [ ] Uji modul GRU secara mandiri dengan prompt sederhana sebelum menghubungkannya ke pipeline chatbot.

**Kriteria selesai:** GRU Epoch 2 dapat dimuat dan menghasilkan teks melalui modul terpisah; ketidaktersediaan model ditangani dengan status gagal yang jelas, bukan crash atau jawaban palsu.

## Tahap 3 — Penyusunan konteks dari NLP-Chat

- [ ] Tentukan informasi semantik yang akan dikirim ke GRU, berdasarkan frame aktual yang dihasilkan Semantic Interpreter.
- [ ] Tentukan informasi konteks dialog yang boleh digunakan, termasuk topik dan referen yang telah dipastikan Dialog Manager.
- [ ] Bedakan instruksi/tugas generasi dari isi fakta yang diketahui; jangan mengirim konteks ambigu seolah-olah fakta pasti.
- [ ] Rancang format prompt/konteks yang sesuai dengan kemampuan GRU next-token language model; jangan mengasumsikan GRU memahami format instruksi terstruktur tanpa pengujian.
- [ ] Bandingkan beberapa bentuk penyusunan prompt dengan kasus uji yang sama.
- [ ] Pastikan prompt tidak memasukkan jawaban baku, bank respons, atau pasangan pertanyaan-jawaban sebagai mesin utama.
- [ ] Uji bahwa informasi yang tidak tersedia tidak ditambahkan ke konteks sebagai fakta.

**Kriteria selesai:** format konteks dapat dibangun secara konsisten dari data NLP-Chat yang sah dan telah diuji pada contoh representatif; keterbatasan GRU dalam mengikuti konteks dicatat.

## Tahap 4 — Generasi kandidat respons

- [ ] Hubungkan modul penghubung agar menerima konteks hasil NLP-Chat dan menghasilkan kandidat respons GRU.
- [ ] Tetapkan parameter awal generasi yang dapat diulang untuk pengujian, termasuk temperature, top-k, dan batas token.
- [ ] Tangani keluaran kosong, terlalu pendek, terpotong, berulang, atau berisi token khusus yang tidak semestinya.
- [ ] Pastikan prompt dan kandidat dipisahkan dengan benar sehingga teks instruksi internal tidak bocor ke respons pengguna.
- [ ] Uji variasi pernyataan, pertanyaan, permintaan, negasi, dan percakapan multi-giliran.
- [ ] Catat contoh kandidat yang relevan, tidak relevan, tidak koheren, atau bertentangan dengan konteks.

**Kriteria selesai:** pipeline dapat meminta kandidat dari GRU untuk beberapa jenis input dan mencatat hasilnya tanpa langsung menganggap semua keluaran layak ditampilkan.

## Tahap 5 — Validasi kandidat oleh NLP-Chat

- [ ] Tetapkan pemeriksaan bahwa kandidat tidak membalik polaritas atau menghilangkan negasi yang penting.
- [ ] Tetapkan pemeriksaan kesesuaian pelaku, objek, predikat, dan hubungan antarklausa dengan frame semantik.
- [ ] Tetapkan pemeriksaan bahwa kandidat tidak memperkenalkan nama, entitas, waktu, tempat, jumlah, atau fakta yang tidak tersedia.
- [ ] Tetapkan pemeriksaan relevansi kandidat terhadap pertanyaan atau permintaan pengguna.
- [ ] Tetapkan penanganan kandidat yang ambigu atau tidak dapat diverifikasi; jangan memaksakan status lolos.
- [ ] Uji kandidat yang benar secara bahasa tetapi salah secara semantik.
- [ ] Uji kandidat yang terdengar lancar tetapi mengarang fakta.
- [ ] Uji kandidat yang mengubah makna karena negasi, pelaku, objek, atau konteks.
- [ ] Dokumentasikan batas validator: pemeriksaan berbasis aturan tidak menjamin seluruh kesalahan makna dapat dideteksi.

**Kriteria selesai:** kandidat hanya diterima jika lolos pemeriksaan yang telah ditetapkan; kasus yang tidak dapat diverifikasi ditolak atau dialihkan ke fallback dengan alasan yang tercatat.

## Tahap 6 — Urutan fallback respons

- [ ] Tetapkan GRU sebagai jalur generasi utama ketika model tersedia dan kandidat lolos validasi.
- [ ] Gunakan Answer Tool sebagai fallback semantik ketika GRU gagal, tidak tersedia, atau kandidat ditolak.
- [ ] Gunakan template dialog hanya sebagai fallback terakhir ketika GRU dan Answer Tool tidak dapat menghasilkan respons yang layak.
- [ ] Batasi template terakhir pada fungsi aman seperti klarifikasi atau pemberitahuan keterbatasan; jangan mengarang fakta.
- [ ] Pastikan label intent tidak menjadi pemilih utama kalimat respons.
- [ ] Catat sumber respons: GRU, Answer Tool, atau template fallback.
- [ ] Catat alasan fallback, misalnya model tidak tersedia, generasi kosong, validasi gagal, atau informasi tidak cukup.
- [ ] Uji seluruh cabang prioritas untuk memastikan fallback tidak mengambil alih jalur utama.

**Kriteria selesai:** urutan GRU → Answer Tool → template terakhir berjalan sesuai prioritas; setiap fallback dapat ditelusuri dan tidak menghasilkan fakta rekaan.

## Tahap 7 — Integrasi ke chatbot tanpa regresi

- [ ] Hubungkan modul penghubung ke titik pipeline chatbot yang telah ditetapkan pada Tahap 1.
- [ ] Pertahankan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Answer Tool tetap memiliki tanggung jawab masing-masing.
- [ ] Pastikan kegagalan GRU tidak menghentikan sesi percakapan atau merusak konteks Dialog Manager.
- [ ] Pastikan perintah reset tetap membersihkan konteks sesuai perilaku sebelumnya.
- [ ] Pastikan jalur fallback dapat digunakan ketika checkpoint atau tokenizer tidak tersedia.
- [ ] Jalankan seluruh unit test dan integration test yang sudah ada.
- [ ] Perbaiki regresi hanya berdasarkan hasil uji; jangan menghapus perilaku lama yang masih benar.
- [ ] Pastikan perubahan tidak mengubah kamus, POS, atau mengaktifkan kembali Morphological Analyzer tanpa persetujuan.

**Kriteria selesai:** GRU terhubung ke chatbot dengan urutan fallback yang benar, seluruh regresi lama lulus, dan batas tanggung jawab setiap modul tetap terjaga.

## Tahap 8 — Evaluasi percakapan terintegrasi

- [ ] Susun kumpulan skenario uji integrasi yang mencakup pernyataan, pertanyaan, permintaan, negasi, rujukan, dan percakapan multi-giliran.
- [ ] Jalankan skenario yang sama pada jalur GRU dan fallback untuk membandingkan perilaku.
- [ ] Nilai ketepatan semantik, relevansi, koherensi, kelancaran bahasa, dan kesinambungan konteks secara terpisah.
- [ ] Catat respons yang lolos validasi tetapi masih terasa tidak alami atau kurang menjawab.
- [ ] Catat respons yang ditolak validator beserta alasan penolakannya.
- [ ] Hitung frekuensi penggunaan GRU, Answer Tool, dan template fallback.
- [ ] Pastikan tidak ada fakta rekaan yang lolos pada kasus uji yang dirancang untuk mengujinya.
- [ ] Dokumentasikan keterbatasan yang ditemukan tanpa mengklaim percakapan bebas tanpa batas.

**Kriteria selesai:** hasil evaluasi integrasi dapat diulang, sumber respons dan alasan fallback tercatat, serta kekuatan dan keterbatasan sistem dijelaskan berdasarkan hasil pengujian.

## Tahap 9 — Dokumentasi dan keputusan lanjutan

- [ ] Dokumentasikan cara menyiapkan tokenizer dan checkpoint Epoch 2 di lingkungan runtime.
- [ ] Dokumentasikan konfigurasi path artefak eksternal dan cara menjalankan chatbot dengan GRU.
- [ ] Dokumentasikan arsitektur integrasi, kontrak data, validasi kandidat, dan urutan fallback.
- [ ] Perbarui rekap pengujian berdasarkan hasil CI dan uji percakapan terintegrasi.
- [ ] Catat masalah yang perlu ditangani melalui perbaikan prompt, validator, data, atau pelatihan GRU; jangan mencampur semua masalah menjadi satu.
- [ ] Tentukan langkah lanjutan berdasarkan hasil evaluasi, bukan asumsi bahwa integrasi otomatis meningkatkan kualitas percakapan.

**Kriteria selesai:** dokumentasi dan hasil pengujian mencerminkan implementasi aktual; keputusan pengembangan selanjutnya memiliki bukti pengujian.

---

## Kriteria penerimaan akhir

- [ ] Checkpoint Epoch 2 dan tokenizer yang cocok dapat dimuat dari lokasi eksternal.
- [ ] GRU menghasilkan kandidat respons melalui modul penghubung yang terpisah.
- [ ] Konteks generasi berasal dari frame semantik dan konteks NLP-Chat yang sah.
- [ ] Kandidat GRU diperiksa sebelum ditampilkan kepada pengguna.
- [ ] Kandidat yang tidak relevan, bertentangan, atau mengarang fakta tidak diterima.
- [ ] Answer Tool digunakan sebagai fallback semantik setelah jalur GRU gagal atau ditolak.
- [ ] Template dialog hanya digunakan sebagai fallback terakhir.
- [ ] Sumber respons dan alasan fallback dapat ditelusuri.
- [ ] Integrasi tidak merusak perilaku NLP-Chat yang telah ada dan seluruh regresi lulus.
- [ ] Evaluasi percakapan terintegrasi dan keterbatasannya terdokumentasi.

## Urutan pengerjaan yang disarankan

1. Audit titik integrasi dan kontrak data.
2. Pastikan checkpoint Epoch 2 dan tokenizer cocok.
3. Buat modul pemuat/penghubung GRU yang terpisah.
4. Uji generasi GRU secara mandiri.
5. Rancang dan uji penyusunan konteks dari NLP-Chat.
6. Bangun validasi kandidat dan urutan fallback.
7. Integrasikan ke chatbot setelah kontrak dan validasi jelas.
8. Jalankan regresi serta evaluasi percakapan terintegrasi.
9. Dokumentasikan hasil dan tentukan langkah lanjutan.

> **Catatan status:** seluruh item pada dokumen baru ini sengaja dimulai belum dicentang. Item hanya boleh dicentang setelah pekerjaan, bukti pengujian, dan hasilnya benar-benar tersedia. Pembuatan checklist tidak berarti penggabungan GRU telah dimulai atau selesai.
