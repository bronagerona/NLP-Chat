# Checklist Penyederhanaan Arsitektur Pengenalan Kata NLP-Chat

Dokumen ini merupakan jalur pekerjaan tersendiri untuk menyederhanakan pengenalan kata dan menghilangkan tanggung jawab yang tumpang tindih antarmodul. Checklist ini **tidak termasuk pengembangan atau penggabungan GRU**.

## Tujuan

Menetapkan Parser sebagai satu-satunya pusat pengenalan kata pada pipeline runtime NLP-Chat. Kamus menyediakan lemma, POS, dan daftar bentuk turunan yang terdaftar. Parser mencocokkan bentuk kata lengkap, lalu memetakan bentuk tersebut ke lemma dan POS. Modul setelah Parser menggunakan hasil analisis Parser dan tidak membuat analisis leksikal atau morfologi tandingan.

## Prinsip desain

- [ ] Setiap tanggung jawab pengenalan kata berada di Parser, bukan tersebar di beberapa tool.
- [ ] Bentuk turunan dikenali melalui pencocokan bentuk lengkap yang tercatat di kamus; sistem tidak perlu membongkar atau membentuk imbuhan secara produktif.
- [ ] Setiap lemma memiliki tepat satu POS.
- [ ] Data turunan cukup menyimpan informasi yang benar-benar digunakan. Target struktur minimal setiap bentuk turunan adalah POS; field pola imbuhan tidak dipertahankan hanya sebagai metadata dekoratif.
- [ ] Parser memetakan bentuk turunan ke lemma asal dan POS yang tercatat.
- [ ] Semantic Interpreter bertugas menafsirkan struktur dan hubungan dalam kalimat, bukan mengulang pencarian kata atau analisis imbuhan.
- [ ] Answer Tool dan Dialog Manager menggunakan hasil semantik/parser sesuai kontraknya; keduanya tidak memiliki kamus atau analyzer sendiri.
- [ ] Tidak ada modul yang dihapus sebelum seluruh pemanggil, ketergantungan, dan tesnya diperiksa.
- [ ] Perubahan dilakukan bertahap dan mempertahankan perilaku yang sudah terbukti melalui tes regresi.
- [ ] Tidak menambah lemma atau bentuk turunan hanya untuk membuat tes baru lulus.
- [ ] Tidak mengubah atau menghapus data makna leksikal sebelum seluruh pemakaiannya ditelusuri dan dampaknya diputuskan.
- [ ] Tidak mengubah jalur GRU atau pekerjaan penggabungan GRU dalam checklist ini.

## Arsitektur sasaran

`Input → Tokenizer → Normalizer → Parser (pengenalan kata dan struktur kalimat) → Semantic Interpreter → Intent/Dialog Manager → Answer Tool → Output`

Parser menggunakan kamus kanonis sebagai sumber lemma, POS, dan bentuk turunan. Diagram ini menggambarkan tanggung jawab konseptual; urutan pemanggilan aktual tetap harus diverifikasi terhadap kode runtime.

---

## Tahap 1 — Audit baseline dan seluruh pemakaian analyzer

- [ ] Catat commit baseline dan status CI sebelum perubahan.
- [ ] Petakan seluruh file yang mengimpor atau memanggil `src.morphological_analyzer`.
- [ ] Bedakan pemakaian pada runtime chatbot, antarmuka diagnostik, skrip eksperimen, alat administrasi, dan tes.
- [ ] Petakan fungsi pengenalan kata yang sudah dimiliki Parser, termasuk pencocokan lemma, pencocokan bentuk turunan, reduplikasi terdaftar, dan status token unknown.
- [ ] Telusuri seluruh pemakaian hasil analisis morfologi seperti `lemma`, `pos`, `jenis_morfologi`, dan `imbuhan` di modul hilir.
- [ ] Catat setiap fungsi yang melakukan pencarian lemma/POS di luar Parser.
- [ ] Buat peta tanggung jawab aktual dan daftar ketergantungan sebelum mengubah kode.

**Kriteria selesai:** seluruh pemanggil analyzer dan seluruh jalur pengenalan kata di repository telah terpetakan. Setiap pemakaian diberi klasifikasi runtime atau non-runtime; tidak ada klaim bahwa analyzer sudah terputus hanya berdasarkan satu jalur chatbot.

## Tahap 2 — Tetapkan kontrak data kamus yang disederhanakan

- [ ] Periksa struktur aktual `data/kamus.json` dan validasi seluruh entri lemma serta turunannya.
- [ ] Tetapkan kontrak turunan minimal: setiap bentuk turunan menyimpan `pos` saja.
- [ ] Pastikan bentuk turunan tetap merupakan bentuk kata lengkap yang eksplisit, bukan hasil tebakan aturan imbuhan.
- [ ] Pastikan setiap bentuk turunan dipetakan ke satu lemma pemilik dan satu POS yang valid.
- [ ] Audit duplikasi bentuk turunan, benturan dengan lemma, serta kepemilikan bentuk yang sama oleh lebih dari satu lemma.
- [ ] Tentukan kompatibilitas atau migrasi data lama yang masih memiliki field `pola`.
- [ ] Siapkan tes validator untuk format baru dan format yang harus ditolak.
- [ ] Dokumentasikan kontrak kamus baru sebelum migrasi data.

**Kriteria selesai:** format baru terdokumentasi, aturan validasi jelas, dan tes dapat membedakan data valid, data lama yang belum dimigrasikan, serta data tidak valid. Belum ada field yang dihapus sebelum parser dan loader siap menerima kontrak baru.

## Tahap 3 — Hilangkan ketergantungan pola imbuhan dari Parser

- [ ] Identifikasi semua pemakaian `pola` dan `_imbuhan_dari_pola` di Parser.
- [ ] Periksa aturan grammar/valensi yang saat ini membaca petunjuk seperti `prefiks di-`, `prefiks ber-`, `sufiks -kan`, dan `sufiks -i`.
- [ ] Tentukan kebutuhan gramatikal yang benar-benar masih diperlukan tanpa bergantung pada analisis imbuhan.
- [ ] Rancang sumber informasi pengganti hanya jika ada perilaku parser yang terbukti membutuhkannya; jangan memindahkan analyzer ke tool lain.
- [ ] Ubah Parser agar mengenali bentuk turunan melalui pencocokan bentuk lengkap dan mengambil lemma/POS dari indeks turunan.
- [ ] Hapus pembacaan pola imbuhan dari jalur Parser setelah ketergantungan grammar diselesaikan.
- [ ] Pertahankan penanganan reduplikasi hanya untuk bentuk lengkap yang terdaftar, sesuai perilaku yang sudah didukung.
- [ ] Tambahkan atau sesuaikan tes untuk bentuk dasar, bentuk turunan, bentuk turunan berimbuhan, reduplikasi terdaftar, unknown, dan benturan token.
- [ ] Pastikan hasil Parser tetap menyediakan kontrak yang dibutuhkan Semantic Interpreter dan modul hilir.

**Kriteria selesai:** Parser tidak membaca atau menafsirkan metadata pola imbuhan. Semua bentuk turunan yang tercatat dikenali melalui pencocokan bentuk lengkap; grammar yang telah didukung tetap berfungsi tanpa analyzer imbuhan tersembunyi.

## Tahap 4 — Sederhanakan loader dan data kamus

- [ ] Ubah validator/loader agar menerima struktur turunan minimal `pos` sesuai kontrak yang disepakati.
- [ ] Hapus kewajiban field `pola` dari validasi setelah seluruh pemakai pola dihapus atau diganti secara teruji.
- [ ] Migrasikan seluruh entri turunan di `data/kamus.json` dengan menghapus field `pola`, tanpa mengubah lemma, POS, atau daftar bentuk turunannya.
- [ ] Periksa bahwa tidak ada bentuk turunan yang hilang, berubah ejaan, atau berpindah lemma selama migrasi.
- [ ] Jalankan validator kamus dan tes loader.
- [ ] Periksa file data turunan lain atau fixture tes yang masih menggunakan format lama.

**Kriteria selesai:** kamus kanonis dan seluruh fixture yang relevan memakai kontrak turunan baru; jumlah dan identitas lemma, POS, serta bentuk turunan tidak berubah akibat migrasi.

## Tahap 5 — Pusatkan seluruh pengenalan kata pada Parser

- [ ] Periksa setiap modul runtime yang melakukan token lookup, pencarian lemma, pemetaan POS, atau analisis imbuhan.
- [ ] Alihkan kebutuhan pengenalan kata modul hilir ke keluaran Parser melalui kontrak yang eksplisit.
- [ ] Hapus pencarian lemma/POS duplikat dari Semantic Interpreter jika terbukti tidak dibutuhkan untuk tugas semantiknya.
- [ ] Pastikan Intent Recognition tidak melakukan analisis leksikal yang mengulang Parser.
- [ ] Pastikan Dialog Manager dan Answer Tool tidak memiliki jalur pengenalan kata mandiri.
- [ ] Periksa tokenizer dan normalizer agar tetap menjalankan tugas pemisahan/normalisasi, bukan mengambil alih fungsi Parser.
- [ ] Tambahkan tes integrasi yang membuktikan modul hilir menerima hasil Parser dan tidak melakukan analisis kata tandingan.
- [ ] Pastikan token unknown tetap diteruskan secara eksplisit; modul hilir tidak boleh diam-diam menebak lemma atau POS.

**Kriteria selesai:** dalam runtime percakapan hanya Parser yang bertanggung jawab mengenali kata dan memetakan lemma/POS. Modul lain menggunakan hasil Parser sesuai tugas masing-masing tanpa pencarian leksikal atau morfologi yang tumpang tindih.

## Tahap 6 — Evaluasi dan putuskan status field makna leksikal

- [ ] Telusuri semua pembacaan field `makna` dari kamus, termasuk Semantic Interpreter, loader, diagnostik, dokumentasi, dan tes.
- [ ] Bedakan gloss/arti leksikal pada entri kamus dari representasi makna kalimat yang dibangun Semantic Interpreter.
- [ ] Tentukan apakah field `makna` saat ini benar-benar memengaruhi keputusan, interpretasi, atau jawaban runtime, atau hanya diteruskan sebagai metadata.
- [ ] Jika tidak ada fungsi runtime yang memerlukannya, rancang penghapusan atau penonaktifan field tersebut secara terpisah dari migrasi pola imbuhan.
- [ ] Jika masih ada pemakai yang sah, dokumentasikan tujuan dan kontrak pemakaiannya; jangan menyebutnya sebagai pemahaman makna jika sistem belum melakukan pemilihan sense atau penalaran leksikal.
- [ ] Perbarui loader, data, dan tes hanya setelah keputusan eksplisit dibuat.
- [ ] Pastikan penghapusan metadata leksikal tidak menghapus atau mengubah representasi semantik kalimat yang memang dibutuhkan Answer Tool.

**Kriteria selesai:** status field `makna` diputuskan berdasarkan bukti pemakaian aktual. Jika dihapus, seluruh pemakai telah ditangani dan tes regresi membuktikan struktur semantik serta jawaban tidak rusak.

## Tahap 7 — Putuskan penghentian analyzer lama

- [ ] Pastikan tidak ada jalur runtime chatbot yang mengimpor atau memanggil `src.morphological_analyzer`.
- [ ] Pindahkan kebutuhan diagnostik yang masih relevan ke laporan berbasis keluaran Parser, atau hentikan diagnostik lama jika tidak lagi diperlukan.
- [ ] Perbarui atau hapus skrip eksperimen yang masih membandingkan Parser dengan Morphological Analyzer.
- [ ] Periksa seluruh tes yang secara langsung menguji analyzer lama dan tentukan apakah tes tersebut sudah tidak relevan atau perlu diganti dengan tes Parser.
- [ ] Cari ulang seluruh repository untuk memastikan tidak ada import, pemanggilan, dokumentasi aktif, atau dependensi tersembunyi yang tersisa.
- [ ] Hapus modul analyzer dan tes khususnya hanya setelah semua pemakai ditangani dan penghapusan disetujui berdasarkan hasil audit.
- [ ] Jika modul dipertahankan sementara untuk kompatibilitas atau riset, tandai jelas sebagai non-runtime/legacy dan cegah penggunaannya pada pipeline chatbot.

**Kriteria selesai:** analyzer lama tidak menjadi bagian dari runtime dan tidak ada tool lain yang menjalankan fungsi pengenalan kata duplikat. Keputusan penghapusan permanen atau retensi legacy tercatat dengan alasan dan bukti.

## Tahap 8 — Pengujian regresi dan verifikasi runtime

- [ ] Jalankan seluruh tes unit Parser, loader, normalizer, tokenizer, dan modul hilir yang terdampak.
- [ ] Jalankan seluruh tes integrasi pipeline dan chatbot.
- [ ] Uji bentuk dasar dan turunan yang sudah ada tanpa menambah lemma atau turunan baru.
- [ ] Uji contoh bentuk dengan perubahan huruf seperti `menyamakan` dan bentuk turunan seperti `mendamaikan` sebagai bentuk lengkap yang terdaftar.
- [ ] Uji bentuk turunan yang tidak terdaftar dan pastikan sistem tidak mengarang lemma.
- [ ] Uji kalimat yang sebelumnya bergantung pada petunjuk imbuhan untuk valensi/voice; pastikan perilaku yang memang didukung tidak mengalami regresi.
- [ ] Pastikan status unknown, tanda baca, dan reduplikasi terdaftar tetap konsisten.
- [ ] Jalankan GitHub Actions pada commit implementasi yang tepat dan catat hasilnya.
- [ ] Setelah CI kode lulus, lakukan uji percakapan interaktif melalui Termux dan catat input serta respons aktual pada dokumen rekap pengujian.

**Kriteria selesai:** seluruh regresi yang relevan lulus pada CI commit terbaru; uji interaktif mengonfirmasi perilaku pengenalan kata dan percakapan tetap berjalan. Kegagalan yang belum selesai dicatat, bukan ditutupi atau dianggap lulus.

## Tahap 9 — Sinkronisasi dokumentasi dan penutupan

- [ ] Perbarui dokumentasi arsitektur agar alur aktual menempatkan Parser sebagai pusat pengenalan kata.
- [ ] Perbarui dokumentasi kamus dan format data turunan.
- [ ] Perbarui dokumentasi Parser tentang pencocokan bentuk lengkap dan pemetaan lemma/POS.
- [ ] Tandai dokumentasi Morphological Analyzer sebagai dihentikan/legacy atau hapus jika modulnya sudah dihapus.
- [ ] Perbarui diagram pipeline agar tidak lagi menyatakan Morphological Analyzer sebagai tahap runtime terpisah.
- [ ] Catat file yang diubah, commit, hasil CI, hasil uji interaktif, dan keputusan akhir field `makna`.
- [ ] Pastikan checklist ini dan rekap pengujian mencerminkan status aktual, bukan rencana.
- [ ] Tutup pekerjaan hanya setelah seluruh kriteria penerimaan tahap yang disepakati terpenuhi.

**Kriteria selesai keseluruhan:** pengenalan kata runtime terpusat di Parser; kamus hanya menyimpan informasi kata yang benar-benar diperlukan; tidak ada analyzer atau lookup leksikal duplikat pada tool lain; dokumentasi dan pengujian sesuai implementasi aktual.

---

## Aturan pelaksanaan

- Semua perubahan kode dan dokumen dilakukan melalui GitHub pada branch `main`; GitHub Actions digunakan untuk verifikasi.
- Termux hanya digunakan untuk menjalankan dan menguji chatbot setelah CI kode terkait lulus.
- Kerjakan tahap secara berurutan. Jangan menghapus analyzer, field `pola`, atau field `makna` sekaligus sebelum dependensi masing-masing ditelusuri.
- Tambahkan tes sebelum atau bersama perubahan perilaku; jangan mengubah kode hanya untuk membuat satu contoh lulus jika dapat merusak kasus sebelumnya.
- Jangan mengubah jumlah lemma, POS, atau isi bentuk turunan tanpa kebutuhan yang terbukti dan persetujuan eksplisit.
- Checklist ini terpisah dari checklist penggabungan GRU.
