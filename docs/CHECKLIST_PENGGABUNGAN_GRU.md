# Checklist Penggabungan GRU
## Integrasi GRU sebagai pendukung generasi bahasa di NLP-Chat

Dokumen ini menjadi peta kerja untuk mengintegrasikan model GRU bahasa Indonesia ke dalam NLP-Chat. Integrasi mengikuti pembagian tanggung jawab terbaru: **Answer Tool tetap menjadi mesin utama yang merencanakan, menentukan, dan membentuk respons percakapan. GRU berperan sebagai pendukung generasi bahasa**, bukan pengganti Answer Tool dan bukan pengambil keputusan semantik.

Checklist ini khusus untuk pekerjaan integrasi GRU. Dokumen ini tidak menggantikan checklist pengembangan NLP-Chat, tidak mengulang audit yang sudah selesai, dan tidak menyatakan integrasi telah terjadi sebelum implementasi serta pengujiannya benar-benar selesai.

## Prinsip desain

- [ ] Answer Tool menjadi pemilik utama proses menjawab: menentukan tujuan respons, memilih informasi yang relevan, menyusun isi, dan memastikan respons menjawab giliran percakapan.
- [ ] GRU membantu Answer Tool menghasilkan atau memperhalus realisasi bahasa agar respons lebih alami. GRU tidak mengambil alih pemahaman, penalaran semantik, pengelolaan konteks, atau keputusan tentang apa yang harus dijawab.
- [ ] Parser tetap bertanggung jawab mengenali input dan membentuk hasil parsing; Parser bukan mesin pembentuk jawaban.
- [ ] Semantic Interpreter menyediakan pemahaman makna dan relasi; Dialog Manager menyediakan fakta serta konteks percakapan yang tersimpan.
- [ ] Answer Tool menggunakan informasi dari Semantic Interpreter dan Dialog Manager untuk merencanakan respons. GRU hanya menerima arahan dan bahan yang telah dipilih Answer Tool.
- [ ] Matriks relevansi dapat digunakan di dalam Answer Tool untuk menilai hubungan antara maksud percakapan, konteks, fakta, dan arah respons yang mungkin.
- [ ] Pemilihan variasi respons dapat memakai probabilitas berbobot atau pengacakan terkendali berdasarkan relevansi. Keacakan hanya memilih arah atau variasi yang sama-sama layak; tidak boleh mengacak fakta, makna, polaritas, pelaku, objek, atau kebenaran jawaban.
- [ ] Perencanaan respons dan pemilihan informasi tetap dikendalikan Answer Tool. GRU tidak boleh menambahkan fakta atau mengubah maksud hanya demi kelancaran bahasa.
- [ ] Keluaran GRU merupakan kandidat realisasi bahasa yang harus diperiksa terhadap rencana respons dan informasi sumber sebelum digunakan.
- [ ] Jika GRU tidak tersedia, gagal, atau menghasilkan kandidat yang tidak sesuai, Answer Tool tetap menjadi jalur utama dan harus dapat melanjutkan dengan kemampuan internalnya atau memilih abstain/klarifikasi yang aman.
- [ ] Tidak menggunakan template dialog, bank respons, atau pasangan pertanyaan-jawaban sebagai jalur utama maupun fallback percakapan. Respons harus dibentuk berdasarkan rencana dan konteks aktual.
- [ ] Tidak memaksakan jawaban ketika informasi tidak cukup. Abstain atau meminta klarifikasi lebih baik daripada mengarang.
- [ ] Checkpoint dan tokenizer harus berasal dari pelatihan yang sama dan cocok dengan konfigurasi model.
- [ ] Bobot model dan berkas tokenizer tidak dimasukkan ke repository GitHub jika ukurannya membebani batas penyimpanan. Integrasi mendukung lokasi artefak eksternal yang dikonfigurasi.
- [ ] Morphological Analyzer yang telah dipensiunkan tidak boleh disambungkan kembali ke runtime/pipeline tanpa keputusan terpisah.
- [ ] Tidak ada perubahan kamus, POS, atau penambahan lemma hanya untuk membuat integrasi GRU bekerja.
- [ ] Integrasi dilakukan bertahap dan tidak merusak perilaku NLP-Chat yang sudah lulus pengujian.

## Alur tanggung jawab yang dituju

`Input pengguna → Parser → Semantic Interpreter + Dialog Manager → Answer Tool`

Di dalam Answer Tool:

`Rencana respons → Penilaian relevansi/matriks → Pemilihan arah respons terkendali → Penyusunan isi → GRU membantu realisasi bahasa → Pemeriksaan hasil → Respons`

Jika GRU tidak tersedia atau hasilnya tidak sesuai:

`GRU gagal/hasil ditolak → Answer Tool membentuk respons dengan kemampuan internalnya atau abstain/klarifikasi aman`

GRU merupakan komponen pendukung yang dipanggil oleh Answer Tool. GRU tidak menjadi jalur utama yang menentukan isi jawaban, dan tidak ada fallback berupa template dialog.

---

## Tahap 1 — Audit kesiapan dan kontrak integrasi

- [x] Periksa titik masuk pipeline chatbot dan urutan pemanggilan modul aktual di branch utama.
- [x] Periksa antarmuka Answer Tool serta bentuk frame semantik dan konteks yang tersedia dari Semantic Interpreter dan Dialog Manager.
- [x] Petakan bagian Answer Tool yang saat ini merencanakan isi respons dan bagian yang membentuk realisasi bahasa.
- [x] Tetapkan kontrak internal agar Answer Tool dapat meminta bantuan realisasi bahasa dari GRU tanpa menyerahkan kendali jawaban kepada GRU.
- [x] Pastikan jalur integrasi tidak memanggil Morphological Analyzer yang telah dipensiunkan.
- [x] Catat artefak GRU yang dibutuhkan: checkpoint Epoch 2, berkas SentencePiece model, ukuran vocabulary, special token ID, serta konfigurasi embedding, hidden size, layer, dan dropout.
- [ ] Pastikan checkpoint dan tokenizer dapat dimuat bersama tanpa ketidaksesuaian ukuran vocabulary atau ID token.
- [ ] Tetapkan lokasi artefak eksternal dan cara konfigurasi path tanpa menyimpan bobot model di repository.
- [x] Dokumentasikan kontrak masukan/keluaran Answer Tool dan GRU, termasuk informasi yang boleh dan tidak boleh diubah GRU.

**Kriteria selesai:** tanggung jawab Answer Tool dan GRU, titik integrasi, kontrak data, artefak model, tokenizer, konfigurasi pemuatan, dan batas perubahan telah diketahui serta terdokumentasi. Belum ada perubahan perilaku chatbot pada tahap audit ini.

### Hasil audit Tahap 1 — 4 Desember 2026

**Temuan runtime aktual**

1. Titik masuk sesi terminal adalah `src/chat_interface.py`, yang membuat `Chatbot` dan memanggil `Chatbot.kirim()`.
2. Orkestrasi berada di `src/chatbot.py`. Urutan aktualnya: Parser → Semantic Interpreter → Intent Recognition → Dialog Manager → penyusunan snapshot → `hasilkan_respons()` pada Answer Tool.
3. Parser menjalankan tokenisasi, normalisasi, pencocokan lemma/turunan yang terdaftar di kamus, lalu parsing. Pengenalan turunan dilakukan melalui indeks turunan dari `data/kamus.json`; ini bukan pemanggilan Morphological Analyzer terpisah.
4. Dialog Manager memperkaya frame dengan resolusi rujukan, konteks, fakta percakapan, dan provenance. Dialog Manager tidak membentuk kalimat balasan.
5. Answer Tool sudah menjadi satu pintu pembentukan respons. Saat ini ia memiliki dua jalur utama: pertanyaan informasi menggunakan `bentuk_jawaban()` dan `realisasikan_proposisi()`; ujaran lain menggunakan `bentuk_respons()` dan realisasi berbasis frame/konteks.
6. Realisasi saat ini masih berupa penyusunan frasa dari frame semantik. Variasi yang tersedia baru `variasi_realisasi=0/1`, bukan matriks relevansi atau pemilihan probabilistik.
7. Belum ditemukan modul Morphological Analyzer dalam daftar berkas `src/`, dan rantai import runtime yang diperiksa tidak memanggil modul tersebut. Nama field seperti `status_morfologi` pada hasil Parser adalah metadata pengenalan bentuk kata, bukan bukti adanya analyzer terpisah.
8. Ada ketidaksesuaian dokumentasi yang perlu dicatat: `docs/SPEC_ANSWER_TOOL_V2.md` masih menggambarkan Morphological Analyzer pada alur runtime, sedangkan kode runtime saat ini tidak memanggilnya. Spesifikasi itu belum diubah dalam tahap ini.

**Kontrak integrasi konseptual Answer Tool–GRU**

| Bagian | Pemilik | Kontrak |
|---|---|---|
| Rencana respons | Answer Tool | Menentukan tujuan giliran, isi inti yang hendak disampaikan, fakta/evidence yang boleh dipakai, konteks relevan, dan batas semantik. |
| Pemilihan arah respons | Answer Tool | Menilai relevansi dan memilih arah respons yang layak. Matriks/probabilitas terkendali hanya bekerja di antara pilihan yang sudah lolos batas semantik. |
| Masukan GRU | Answer Tool → GRU | Mengirim rencana dan bahan realisasi yang telah dipilih. GRU tidak diberi wewenang untuk menetapkan fakta atau mengubah maksud. |
| Keluaran GRU | GRU → Answer Tool | Mengembalikan kandidat teks dan status generasi. Kandidat bukan jawaban final dan belum boleh langsung ditampilkan. |
| Pemeriksaan dan keputusan akhir | Answer Tool | Memeriksa kesetiaan kandidat terhadap rencana, fakta, polaritas, peserta, objek, dan konteks; menerima, menolak, merealisasikan secara internal, atau abstain/klarifikasi. |

Kontrak ini masih berupa batas tanggung jawab dan aliran data tingkat desain. Bentuk payload/serialisasi yang persis belum ditetapkan karena kemampuan checkpoint GRU dalam menerima representasi konteks belum diuji.

**Kesiapan artefak**

- Repository saat ini tidak memuat checkpoint GRU, berkas SentencePiece, maupun konfigurasi pelatihan GRU yang dapat diperiksa. Karena artefak memang direncanakan berada di luar repository, hal ini tidak dianggap sebagai kesalahan repository.
- Keberadaan, lokasi, dan pasangan checkpoint Epoch 2 dengan tokenizer belum dapat diverifikasi dari repository. Kecocokan ukuran vocabulary, special token ID, embedding, hidden size, jumlah layer, dan dropout belum dapat diuji.
- Lokasi eksternal dan mekanisme konfigurasi path belum ditentukan dalam kode. Tidak ada loader GRU atau kontrak pemuatan yang sudah terimplementasi.

**Status Tahap 1:** audit struktur runtime dan pembagian tanggung jawab telah dilakukan; rancangan kontrak tingkat desain telah dicatat. Tahap 1 **belum ditutup** sampai artefak GRU beserta tokenizer dapat diidentifikasi dan dicocokkan, serta lokasi dan konfigurasi pemuatannya ditetapkan. Belum ada kode program atau perilaku chatbot yang diubah.

## Tahap 2 — Pemuat model dan modul penghubung GRU

- [ ] Buat modul penghubung GRU yang terpisah dari Parser, Semantic Interpreter, Dialog Manager, dan logika perencanaan Answer Tool.
- [ ] Pastikan modul tersebut dipanggil oleh Answer Tool sebagai layanan pendukung realisasi bahasa, bukan sebagai pengendali percakapan.
- [ ] Implementasikan pemuatan SentencePiece tokenizer dan checkpoint dari lokasi eksternal yang dikonfigurasi.
- [ ] Validasi konfigurasi model saat pemuatan: ukuran vocabulary, special token, dimensi embedding, hidden size, jumlah layer, dan bentuk state dictionary.
- [ ] Atur model ke mode evaluasi dan perangkat komputasi yang tersedia; sediakan penanganan jika GPU tidak tersedia.
- [ ] Implementasikan fungsi generasi yang meneruskan hidden state secara benar pada setiap langkah generasi.
- [ ] Terapkan batas panjang generasi dan parameter sampling yang dapat dikonfigurasi.
- [ ] Tangani kegagalan file, tokenizer, checkpoint, perangkat, dan proses generasi tanpa membuat chatbot crash.
- [ ] Uji modul GRU secara mandiri sebelum menghubungkannya ke Answer Tool.

**Kriteria selesai:** GRU dapat dimuat dan menghasilkan teks melalui modul terpisah; kegagalan atau ketidaktersediaan model dilaporkan dengan status yang jelas dan tidak menghentikan chatbot.

## Tahap 3 — Perencanaan respons oleh Answer Tool

- [ ] Tegaskan bahwa Answer Tool menerima hasil pemahaman dan konteks, lalu menentukan apa yang perlu disampaikan sebagai respons.
- [ ] Rancang representasi rencana respons yang memuat tujuan giliran, informasi/fakta yang relevan, relasi semantik, dan batasan isi.
- [ ] Pastikan rencana respons mempertimbangkan apakah pengguna sedang bertanya, menyatakan sesuatu, meminta sesuatu, atau mengajak percakapan berlanjut.
- [ ] Pastikan Answer Tool dapat menentukan respons lanjutan yang relevan, bukan sekadar mengulang atau memparafrasekan input pengguna.
- [ ] Pisahkan keputusan tentang isi jawaban dari keputusan tentang cara mengungkapkannya dalam bahasa.
- [ ] Pastikan GRU menerima rencana dan bahan terpilih dari Answer Tool, bukan diminta menebak sendiri maksud percakapan dari input mentah.
- [ ] Pastikan Answer Tool tidak mengandalkan dialog template atau bank respons untuk menentukan jawaban.
- [ ] Tetapkan perilaku abstain atau klarifikasi ketika konteks dan informasi yang tersedia belum cukup.

**Kriteria selesai:** Answer Tool memiliki rencana respons yang dapat diuji secara terpisah dari realisasi bahasa, dan kepemilikan keputusan respons tetap berada pada Answer Tool.

## Tahap 4 — Matriks relevansi dan pemilihan variasi terkendali

- [ ] Tentukan dimensi relevansi yang digunakan Answer Tool, misalnya kesesuaian dengan pertanyaan/permintaan, fakta dalam konteks, kesinambungan topik, dan tujuan giliran percakapan.
- [ ] Rancang matriks atau mekanisme penilaian yang membantu membandingkan beberapa arah respons yang memang didukung konteks.
- [ ] Tentukan bobot dan aturan pemilihan berdasarkan relevansi; bobot harus dapat diperiksa dan diuji, bukan angka acak tanpa dasar.
- [ ] Terapkan probabilitas berbobot atau pengacakan terkendali hanya di antara kandidat yang memenuhi batas relevansi dan kebenaran.
- [ ] Pastikan kandidat yang bertentangan dengan fakta, konteks, polaritas, atau maksud pengguna dikeluarkan sebelum proses pemilihan.
- [ ] Pastikan variasi tidak mengubah fakta atau membuat jawaban yang tidak didukung hanya agar respons terdengar berbeda.
- [ ] Sediakan mode deterministik atau seed yang dapat dikendalikan untuk pengujian berulang.
- [ ] Uji bahwa input dan konteks yang sama dapat menghasilkan variasi yang wajar tanpa kehilangan konsistensi makna.
- [ ] Bandingkan hasil pemilihan matriks dengan perilaku tanpa variasi untuk mengetahui apakah mekanisme ini benar-benar meningkatkan relevansi dan keluwesan.

**Kriteria selesai:** pemilihan variasi dapat dijelaskan, dibatasi oleh relevansi, dapat diuji ulang, dan tidak pernah mengubah kebenaran semantik.

## Tahap 5 — Generasi bahasa dengan bantuan GRU

- [ ] Hubungkan Answer Tool dengan modul GRU untuk merealisasikan rencana respons yang telah dipilih.
- [ ] Berikan GRU informasi yang cukup untuk menyampaikan rencana respons, tanpa menyerahkan keputusan isi dan fakta kepadanya.
- [ ] Uji format masukan yang sesuai dengan kemampuan GRU sebagai model generasi bahasa; jangan mengasumsikan GRU memahami instruksi terstruktur tanpa pengujian.
- [ ] Tetapkan parameter generasi awal yang dapat diulang, termasuk temperature, top-k, dan batas token.
- [ ] Tangani keluaran kosong, terlalu pendek, terpotong, berulang, atau berisi token khusus yang tidak semestinya.
- [ ] Pastikan teks instruksi internal tidak bocor ke respons pengguna.
- [ ] Uji apakah GRU mempertahankan informasi inti, maksud, polaritas, pelaku, objek, dan hubungan yang ditetapkan Answer Tool.
- [ ] Catat hasil yang lebih alami, hasil yang menyimpang dari rencana, dan kasus ketika GRU tidak memberi peningkatan dibanding realisasi internal Answer Tool.

**Kriteria selesai:** GRU membantu mengungkapkan rencana respons Answer Tool dengan bahasa yang lebih alami tanpa mengambil alih keputusan jawaban atau mengubah makna.

## Tahap 6 — Pemeriksaan hasil dan jalur ketika GRU gagal

- [ ] Periksa bahwa hasil GRU tetap sesuai dengan rencana respons yang diberikan Answer Tool.
- [ ] Periksa bahwa hasil tidak membalik polaritas atau menghilangkan negasi penting.
- [ ] Periksa kesesuaian pelaku, objek, predikat, dan hubungan antarklausa.
- [ ] Periksa bahwa hasil tidak memperkenalkan nama, entitas, waktu, tempat, jumlah, atau fakta yang tidak tersedia.
- [ ] Periksa relevansi hasil terhadap pertanyaan, permintaan, atau arah percakapan.
- [ ] Tolak hasil yang ambigu, menyimpang, atau tidak dapat diverifikasi; jangan memaksakan status lolos.
- [ ] Jika hasil GRU ditolak atau generasi gagal, kembalikan kendali ke Answer Tool untuk realisasi internal atau keputusan abstain/klarifikasi.
- [ ] Pastikan tidak ada template dialog atau bank respons yang digunakan sebagai fallback.
- [ ] Catat sumber realisasi (GRU atau kemampuan internal Answer Tool) dan alasan ketika bantuan GRU tidak digunakan.
- [ ] Uji kasus bahasa yang lancar tetapi salah secara semantik, serta kasus yang benar secara semantik tetapi kurang alami.
- [ ] Dokumentasikan batas pemeriksaan; validasi berbasis aturan tidak menjamin seluruh kesalahan makna dapat dideteksi.

**Kriteria selesai:** Answer Tool hanya menggunakan hasil GRU yang sesuai dengan rencana dan batas semantik; kegagalan GRU tidak mematikan kemampuan Answer Tool untuk menjawab secara aman.

## Tahap 7 — Integrasi ke chatbot tanpa regresi

- [ ] Hubungkan pemanggilan GRU pada bagian realisasi bahasa yang dikendalikan Answer Tool.
- [ ] Pertahankan Parser, Semantic Interpreter, Dialog Manager, dan Answer Tool sesuai tanggung jawab masing-masing.
- [ ] Pastikan Parser tidak berubah menjadi mesin pembentuk jawaban dan GRU tidak berubah menjadi pengambil keputusan semantik.
- [ ] Pastikan kegagalan GRU tidak menghentikan sesi percakapan atau merusak konteks Dialog Manager.
- [ ] Pastikan perintah reset tetap membersihkan konteks sesuai perilaku sebelumnya.
- [ ] Pastikan Answer Tool tetap dapat berjalan ketika checkpoint atau tokenizer tidak tersedia.
- [ ] Jalankan unit test dan integration test yang sudah ada.
- [ ] Perbaiki regresi berdasarkan hasil uji; jangan menghapus perilaku lama yang masih benar.
- [ ] Pastikan perubahan tidak mengubah kamus, POS, atau mengaktifkan kembali Morphological Analyzer tanpa persetujuan.

**Kriteria selesai:** GRU terintegrasi sebagai pendukung realisasi bahasa di bawah kendali Answer Tool, dan perilaku NLP-Chat yang telah ada tidak mengalami regresi.

## Tahap 8 — Evaluasi percakapan terintegrasi

- [ ] Susun skenario uji yang mencakup pernyataan, pertanyaan, permintaan, negasi, rujukan, percakapan multi-giliran, dan ajakan percakapan.
- [ ] Bandingkan respons Answer Tool tanpa GRU dengan respons yang dibantu GRU pada skenario yang sama.
- [ ] Nilai ketepatan semantik, relevansi, kemampuan menjawab, kesinambungan konteks, dan kelancaran bahasa secara terpisah.
- [ ] Nilai apakah respons mengambil giliran percakapan secara wajar, bukan hanya mencerminkan kalimat pengguna.
- [ ] Uji variasi respons dari matriks/probabilitas terkendali dan pastikan variasi tetap relevan serta konsisten secara makna.
- [ ] Catat respons yang benar tetapi masih terasa kaku, respons yang alami tetapi tidak menjawab, dan respons yang menyimpang dari rencana.
- [ ] Catat frekuensi penggunaan GRU, realisasi internal Answer Tool, penolakan hasil GRU, dan abstain/klarifikasi.
- [ ] Pastikan tidak ada fakta rekaan yang lolos pada skenario uji yang dirancang untuk mengujinya.
- [ ] Dokumentasikan keterbatasan berdasarkan hasil pengujian, bukan asumsi bahwa integrasi otomatis membuat percakapan alami.

**Kriteria selesai:** evaluasi dapat diulang dan menunjukkan secara terpisah kontribusi GRU, kualitas perencanaan Answer Tool, pengaruh variasi terkendali, serta keterbatasan yang masih ada.

## Tahap 9 — Dokumentasi dan keputusan lanjutan

- [ ] Dokumentasikan cara menyiapkan tokenizer dan checkpoint di lingkungan runtime.
- [ ] Dokumentasikan konfigurasi path artefak eksternal dan cara menjalankan chatbot dengan atau tanpa bantuan GRU.
- [ ] Dokumentasikan pembagian tanggung jawab Parser, Semantic Interpreter, Dialog Manager, Answer Tool, dan GRU.
- [ ] Dokumentasikan kontrak rencana respons, matriks relevansi, pemilihan variasi terkendali, dan pemeriksaan hasil GRU.
- [ ] Perbarui rekap pengujian berdasarkan hasil CI dan uji percakapan terintegrasi.
- [ ] Catat masalah yang perlu ditangani melalui perencanaan respons, mekanisme relevansi, realisasi GRU, validasi, atau pelatihan model; jangan mencampur semua masalah menjadi satu.
- [ ] Tentukan langkah lanjutan berdasarkan hasil evaluasi, bukan asumsi bahwa GRU harus selalu digunakan.

**Kriteria selesai:** dokumentasi dan hasil pengujian mencerminkan implementasi aktual; keputusan pengembangan selanjutnya didukung bukti pengujian.

---

## Kriteria penerimaan akhir

- [ ] Answer Tool tetap menjadi pemilik utama perencanaan dan pembentukan respons.
- [ ] GRU dapat dipanggil Answer Tool sebagai pendukung realisasi bahasa, bukan sebagai mesin utama pengambil keputusan.
- [ ] Checkpoint dan tokenizer yang cocok dapat dimuat dari lokasi eksternal.
- [ ] Rencana respons dibangun dari pemahaman semantik dan konteks NLP-Chat yang sah.
- [ ] Matriks relevansi dan pemilihan variasi terkendali, jika diimplementasikan, hanya memilih arah respons yang relevan dan benar.
- [ ] Hasil GRU diperiksa terhadap rencana respons sebelum digunakan.
- [ ] Hasil GRU yang menyimpang, bertentangan, atau mengarang fakta tidak diterima.
- [ ] Answer Tool tetap dapat membentuk respons atau memilih abstain/klarifikasi ketika GRU gagal atau tidak tersedia.
- [ ] Tidak ada template dialog atau bank respons sebagai jalur utama maupun fallback.
- [ ] Integrasi tidak mengaktifkan kembali Morphological Analyzer dan tidak mengubah kamus/POS tanpa keputusan terpisah.
- [ ] Integrasi tidak merusak perilaku NLP-Chat yang telah ada dan seluruh regresi lulus.
- [ ] Evaluasi menunjukkan kontribusi GRU terhadap kelancaran bahasa tanpa mengorbankan ketepatan dan relevansi.

## Urutan pengerjaan yang disarankan

1. Audit tanggung jawab modul dan kontrak Answer Tool–GRU.
2. Pastikan checkpoint dan tokenizer cocok.
3. Siapkan pemuat dan modul penghubung GRU yang terpisah.
4. Pastikan Answer Tool memiliki rencana respons yang jelas.
5. Rancang dan uji matriks relevansi serta variasi terkendali.
6. Hubungkan GRU sebagai pendukung realisasi bahasa.
7. Periksa hasil GRU dan pastikan Answer Tool tetap berfungsi tanpa GRU.
8. Integrasikan ke chatbot setelah kontrak dan pemeriksaan jelas.
9. Jalankan regresi serta evaluasi percakapan.
10. Dokumentasikan hasil dan tentukan langkah lanjutan.

> **Catatan status:** seluruh item pada dokumen ini sengaja dimulai belum dicentang. Item hanya boleh dicentang setelah pekerjaan, bukti pengujian, dan hasilnya benar-benar tersedia. Dokumen ini merupakan rencana integrasi, bukan bukti bahwa implementasi GRU telah dimulai atau selesai.
