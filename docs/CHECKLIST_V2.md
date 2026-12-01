# Checklist Pengembangan NLP-Chat v2
## Peta Pengembangan Sistem NLP dan Percakapan

Dokumen ini adalah peta kerja lanjutan setelah pekerjaan awal yang tercatat pada `docs/CHECKLIST.md`. **V2 tidak menggunakan nomor tahap baru**. Pengembangan dikelompokkan berdasarkan subsistem dan masalah yang perlu dituntaskan; urutan kerja ditentukan dari audit, ketergantungan teknis, dan bukti kegagalan pengujian.

Dokumen ini tidak menggantikan checklist historis. Status pekerjaan baru dicatat di sini. Setiap pekerjaan baru atau perbaikan tambahan wajib ditambahkan sebagai butir checklist **sebelum implementasi**. Butir hanya boleh dicentang setelah implementasi selesai dan kriteria penerimaan serta CI terkait lulus.

## Urutan kerja yang disepakati

Checklist ini memiliki dua lapisan yang berbeda:
- **Urutan prioritas** di bawah menentukan pekerjaan yang dikerjakan berikutnya berdasarkan ketergantungan.
- **Peta subsistem** A–J di bawah menyimpan seluruh ruang lingkup, kriteria penerimaan, dan backlog teknis. Huruf bagian adalah pengelompokan, bukan urutan tahap atau rilis.

| Urutan | Fokus kerja | Mengacu ke | Ketergantungan / alasan |
|---:|---|---|---|
| 0 | Tata kelola, baseline, dan isolasi KB | Prinsip; H; Riwayat selesai | Batas arsitektur dan baseline harus jelas sebelum perubahan |
| 1 | Evaluasi dan anotasi gold | G | Siapkan cara mengukur perubahan sebelum mengubah perilaku sistem |
| 2 | Finalisasi kontrak frame dan rancangan data semantik leksikal | A dan B | Sepakati struktur data sebelum implementasi |
| 3 | Pengembangan Semantic Interpreter | B | Bergantung pada kontrak frame dan data semantik yang disetujui |
| 4 | Pengembangan Dialog Manager | E | Menggunakan frame dan status rujukan yang konsisten |
| 5 | Pengembangan Response Generator | F | Merealisasikan frame/konteks yang telah stabil |
| 6 | Perluasan Parser dan Morphological Analyzer berbasis kegagalan korpus | C dan D | Perubahan harus terukur dengan anotasi/evaluasi; boleh dilakukan per kasus yang terisolasi |
| 7 | Integrasi pipeline dan penguatan end-to-end | H | Setelah kontrak antar-modul dan perilaku inti stabil |
| 8 | Sinkronisasi dokumentasi | I | Mengikuti hasil implementasi dan CI, bukan mendahului |
| 9 | Evaluasi kebutuhan ekspansi kamus | J | Paling akhir; hanya jika bukti menunjukkan lema memang hilang |

**Pekerjaan aktif terdekat:** menyelesaikan peninjauan linguistik dan keputusan desain frame/data semantik, sambil mematangkan anotasi gold. Dataset gold saat ini masih draf; tes integritas yang lulus belum berarti anotasi sudah menjadi gold final.

## Prinsip tetap proyek

- Pengembangan lanjutan dicatat dalam v2 tanpa membuat Tahap 20 atau nomor tahap pengganti.
- Repository tetap menggunakan `main` sebagai sumber kebenaran; tidak membuat branch khusus untuk peta kerja ini.
- Percakapan lanjutan harus dibangun dari hasil pipeline NLP dan konteks, bukan pemilihan dialog template berdasarkan intent.
- Knowledge Base dan Retrieval diisolasi sepenuhnya dari runtime percakapan, termasuk sapaan/pembuka awal. Tidak ada pemanggilan, fallback, pencarian, atau pemilihan dialog dari KB. (Audit call path dan tes otomatis lulus.)
- Modul dan data Knowledge Base/Retrieval dipertahankan sebagai komponen legacy nonaktif; jangan dihapus tanpa audit dan persetujuan eksplisit.
- Kamus `data/kamus.json` dipertahankan tepat 550 lema dan 12 POS; perubahan hanya melalui persetujuan eksplisit dan prosedur penerimaan lema.
- Data semantik per lema, jika dikembangkan, harus menjadi lapisan leksikal-semantik terpisah; bukan menjejalkan definisi ke kamus POS atau menjadikan Knowledge Base mesin percakapan.
- Token, makna, relasi, dan fakta yang tidak didukung data/aturan tidak boleh ditebak. Sistem harus mempertahankan status parsial/tidak diketahui atau meminta klarifikasi.
- Setiap perubahan kode disertai uji unit/integrasi/regresi yang relevan dan diverifikasi melalui GitHub Actions sebelum dinyatakan selesai.
- Setiap hasil pengujian dicatat di `docs/REKAP_PENGUJIAN_V2.md`; jumlah test method, jumlah test yang dieksekusi, dan hasil CI tidak boleh dicampuradukkan.

## Status awal peta v2

- [x] Buat peta pengembangan v2 yang tidak bergantung pada nomor tahap.
- [x] Pisahkan daftar pekerjaan sistem dari rekap hasil pengujian.
- [x] Lakukan baseline ulang atas branch `main`: commit, jumlah test method aktual, jumlah test yang dieksekusi, dan status CI terbaru.
- [x] Cocokkan seluruh butir v2 dengan implementasi aktual melalui audit baca-saja; temuan dan batas audit dicatat dalam `docs/AUDIT_PENGEMBANGAN_V2.md`.
- [x] Buat laporan audit pengembangan v2 beserta rekomendasi prioritas di `docs/AUDIT_PENGEMBANGAN_V2.md`.

## Riwayat pekerjaan dan keputusan yang sudah diselesaikan

### Baseline dan audit awal
- [x] Membuat checklist v2 dan rekap pengujian terpisah; tidak membuat Tahap 20.
- [x] Audit baca-saja arsitektur, pipeline, cakupan kamus, dan area pengembangan; hasil ada di `docs/AUDIT_PENGEMBANGAN_V2.md`.
- [x] Menyusun protokol evaluasi kualitas; belum ada klaim skor kualitas.
- [x] Menyusun draf rancangan frame semantik v2 dan skema data semantik leksikal; belum disetujui sebagai spesifikasi implementasi.

### Isolasi Knowledge Base
- [x] Mengisolasi Knowledge Base/Retrieval dari runtime percakapan, termasuk sapaan awal; menambahkan tes guard. File/data/tes KB dipertahankan sebagai legacy nonaktif.
- [x] Memperbarui dokumentasi arsitektur dan rekap untuk keputusan isolasi penuh.

### Anotasi gold dan integritas data evaluasi
- [x] Membuat enam record anotasi gold awal dari korpus; dataset tetap draf.
- [x] Mengaudit dan merevisi label yang belum didukung; fungsi sintaksis dipisahkan dari peran semantik dan negasi dipisahkan dari predikat leksikal.
- [x] Menambahkan enam metode tes integritas dataset dan kesesuaian status/fungsi sintaksis terhadap Parser aktual.
- [x] Memperbaiki gold_004 agar sesuai keluaran Parser parsial; tidak mengubah Parser/runtime.

Laporan audit anotasi: `docs/TINJAUAN_ANOTASI_GOLD_V2.md`.
- [x] Merapikan struktur checklist v2: urutan prioritas diletakkan di awal; prinsip tetap dipisahkan dari item kerja; pekerjaan selesai dipindahkan ke riwayat; backlog tetap dikelompokkan per subsistem.

## A. Fondasi semantik leksikal

**Tujuan:** membuat sistem memiliki representasi makna kata yang dapat dipakai secara komposisional oleh pipeline, tanpa mengubah kamus lema+POS yang sekarang.

- [ ] Audit kebutuhan makna leksikal pada 550 lema berdasarkan contoh percakapan dan kegagalan nyata; jangan mengisi makna secara massal tanpa spesifikasi.
- [x] Buat dokumen rancangan skema data semantik leksikal terpisah dari `data/kamus.json` dan Knowledge Base; tetapkan struktur sense, identitas, kelas semantik, dan status verifikasi. (Draf ditinjau; persetujuan implementasi masih terpisah.)
- [ ] Tetapkan jenis informasi yang boleh disimpan: sense/makna, kelas semantik, pola valensi atau kerangka argumen, pembatasan pemakaian, dan relasi leksikal bila memang diperlukan.
- [ ] Tetapkan aturan identitas lema, kemungkinan banyak sense, ambiguitas, dan status data yang belum diverifikasi.
- [ ] Tetapkan kontrak akses data semantik untuk Morphological Analyzer, Parser, Semantic Interpreter, dan Response Generator; setiap modul hanya menerima informasi yang dibutuhkannya.
- [ ] Buat prototipe terbatas pada sampel lema yang dipilih dari kasus uji; jangan mengubah 550 entri kamus.
- [ ] Uji bahwa data semantik membantu interpretasi kalimat dan tidak otomatis menghasilkan fakta dunia nyata yang tidak tersedia.
- [ ] Dokumentasikan skema, validasi, batas cakupan, dan contoh di dokumen khusus.

**Kriteria penerimaan:** skema terpisah, tervalidasi, memiliki sampel terkurasi, dipakai melalui kontrak yang jelas, tidak mengubah kamus/KB, dan terbukti meningkatkan hasil uji semantik tanpa menebak.

## B. Semantic Interpreter

## Pekerjaan tinjauan desain semantik (sebelum spesifikasi final)

- [x] Tinjau rancangan frame semantik dan skema semantik leksikal v2 untuk konsistensi lintas modul; tetapkan keputusan desain yang aman untuk dijadikan spesifikasi, serta catat keputusan yang masih membutuhkan bukti linguistik.
  - Kriteria: fungsi sintaksis, peran semantik, dan rujukan wacana dipisahkan; struktur klausa dan relasi antarklausa tidak hilang; status unknown/ambigu/parsial eksplisit; data semantik leksikal tidak menjadi KB atau mesin jawaban; kompatibilitas frame v1 dan migrasi dijelaskan.
  - Batas: pekerjaan ini hanya mematangkan dokumen desain. Tidak mengubah kode, kamus 550 lema, atau Knowledge Base.

**Tujuan:** meningkatkan ketepatan pemetaan struktur sintaksis menjadi representasi makna.

- [ ] Audit frame semantik saat ini: aktor, predikat, objek, pelengkap, keterangan, polaritas, modalitas, jenis ujaran, dan relasi antarklausa.
- [ ] Identifikasi informasi sintaksis yang hilang atau berubah ketika parser mengirim hasil ke Semantic Interpreter.
- [x] Buat dokumen spesifikasi kontrak frame semantik: inventaris field saat ini, asal informasi, pemisahan fungsi sintaksis dari peran semantik, dan aturan kompatibilitas. (Draf ditinjau; persetujuan implementasi masih terpisah.)
- [ ] Definisikan representasi peran semantik yang konsisten dan bedakan fungsi sintaksis dari peran semantik.
- [ ] Perluas penanganan negasi, modalitas, aspek/waktu, kuantifikasi, dan cakupan negasi berdasarkan pola yang benar-benar didukung.
- [ ] Perluas interpretasi relasi antarklausa dan pertahankan hubungan antarperistiwa tanpa meratakannya menjadi satu predikat.
- [ ] Tetapkan penanganan ambiguitas: beberapa interpretasi, interpretasi parsial, atau tidak diketahui; jangan memilih referen/makna tanpa bukti.
- [ ] Integrasikan data semantik leksikal setelah skemanya disetujui.
- [ ] Tambahkan uji positif, negatif, ambigu, parsial, dan regresi untuk setiap kemampuan baru.

**Kriteria penerimaan:** frame mempertahankan informasi penting dari parser, membedakan fungsi sintaksis/peran semantik, dan memberi status eksplisit pada ambiguitas atau informasi yang tidak tersedia.

## C. Parser dan cakupan tata bahasa

**Tujuan:** memperluas pemahaman struktur kalimat alami secara terukur, bukan sekadar menambah daftar pola tanpa bukti.

- [ ] Audit pola parser yang sudah didukung dan daftar pola yang masih parsial/tidak didukung; sinkronkan dokumentasi dengan implementasi aktual.
- [ ] Buat inventaris korpus untuk frasa nomina yang lebih kompleks, pewatas, numeralia, preposisi, dan urutan unsur.
- [ ] Evaluasi variasi urutan kalimat dan inversi yang umum; tetapkan pola yang didukung serta batasnya.
- [ ] Kembangkan analisis kalimat majemuk lebih dari dua klausa dan relasi klausa bertingkat secara bertahap.
- [ ] Evaluasi konstruksi pasif, termasuk pasif tanpa agen eksplisit, tanpa mengubah hasil parsial menjadi analisis lengkap secara keliru.
- [ ] Kembangkan pertanyaan yang belum tercakup, termasuk pertanyaan dengan frasa panjang dan unsur yang berpindah posisi.
- [ ] Evaluasi elipsis dan fragmen percakapan; gunakan konteks hanya bila rujukannya dapat dibuktikan.
- [ ] Pastikan objek/pelengkap tidak dibentuk hanya karena ada nomina setelah verba; gunakan valensi dan bukti sintaksis-semantik.
- [ ] Uji seluruh penambahan melalui Parser dan pipeline lengkap, termasuk kontrol negatif dan token unknown.

**Kriteria penerimaan:** setiap pola baru memiliki spesifikasi, contoh positif/negatif, hasil struktur yang benar, status parsial yang tepat, dan regresi CI lulus.

## D. Morphological Analyzer

**Tujuan:** memperluas analisis bentuk kata Bahasa Indonesia dengan tetap konservatif dan terverifikasi.

- [ ] Audit bentuk turunan yang gagal pada korpus percakapan; kelompokkan berdasarkan pola morfologi, bukan menebak dari daftar kata.
- [ ] Evaluasi afiksasi bertingkat, alomorf, peluluhan, klitik, reduplikasi, dan bentuk tidak baku yang sering muncul.
- [ ] Bedakan kegagalan morfologi dari kata yang memang belum tersedia di kamus.
- [ ] Tetapkan aturan penerimaan hasil analisis: hasil harus mengarah ke lema yang valid dan POS tunggal; kandidat ambigu tetap tidak dipaksakan.
- [ ] Uji bentuk benar, bentuk mirip/palsu, lemma yang menyerupai afiks, dan bentuk yang tidak ada di kamus.
- [ ] Jangan menambah atau mengubah lema kamus sebagai jalan pintas tanpa persetujuan.

**Kriteria penerimaan:** bentuk yang didukung dipetakan dengan benar; bentuk yang tidak didukung/ambigu tetap unknown atau parsial; tidak ada false positive baru pada regresi.

## E. Dialog Manager dan pemahaman konteks

**Tujuan:** membuat percakapan multi-giliran dapat mempertahankan topik dan rujukan secara tepat tanpa mengarang.

- [ ] Audit kebijakan konteks saat ini, termasuk batas 10 pesan, resolusi subjek, dan penggunaan konteks giliran sebelumnya.
- [ ] Rancang dan uji resolusi pronomina objek serta rujukan selain subjek, dengan syarat kandidat referen tunggal dan jelas.
- [ ] Evaluasi rujukan jamak, beberapa kandidat referen, pergantian topik, dan percakapan multi-entitas.
- [ ] Evaluasi elipsis/fragmen sebagai lanjutan konteks; jangan melengkapi informasi jika konteks tidak cukup.
- [ ] Tetapkan kapan konteks dipertahankan, diperbarui, dibatalkan, atau perlu klarifikasi.
- [ ] Pastikan pertanyaan lengkap memakai predikat/isi kalimatnya sendiri dan tidak ditimpa topik lama.
- [ ] Uji isolasi antar-sesi, reset, pesan unknown/parsial, dan konteks yang ambigu.

**Kriteria penerimaan:** rujukan diselesaikan hanya jika jelas, konteks tidak bocor antar-sesi, topik berganti dengan benar, dan sistem meminta klarifikasi pada kasus ambigu.

## F. Response Generator

**Tujuan:** menghasilkan respons dari frame semantik dan konteks secara komposisional, bukan dari tabel dialog template berbasis intent.

- [ ] Audit realisasi frame saat ini untuk pernyataan, pertanyaan, perintah/permintaan, negasi, modalitas, dan relasi antarklausa.
- [ ] Perluas realisasi struktur semantik kompleks dengan mempertahankan peran, polaritas, modalitas, dan relasi.
- [ ] Kembangkan variasi susunan kalimat yang tetap setia pada makna; variasi tidak boleh mengubah isi frame.
- [ ] Integrasikan konteks Dialog Manager tanpa menambahkan referen atau fakta yang tidak tersedia.
- [ ] Tetapkan strategi respons untuk pertanyaan yang tidak memiliki informasi jawaban: jelaskan batas pengetahuan atau minta klarifikasi, bukan membuat jawaban faktual.
- [ ] Pastikan label intent hanya menjadi metadata/sinyal fungsi ujaran dan bukan pemilih kalimat balasan tetap.
- [ ] Pertahankan sapaan/pembuka awal sebagai pengecualian yang diizinkan.
- [ ] Uji kesetiaan makna antara frame masukan dan respons yang dihasilkan.

**Kriteria penerimaan:** respons berasal dari frame/konteks, mempertahankan makna dan batas pengetahuan, tidak memakai template intent sebagai mesin jawaban, dan lulus evaluasi perilaku.

## G. Evaluasi percakapan bebas dan kualitas respons

## Pekerjaan anotasi gold awal

- [ ] Susun subset anotasi gold terkurasi dari korpus percakapan yang ada, dengan satu record per giliran dan target terpisah untuk struktur sintaksis, frame semantik, konteks/rujukan, serta kriteria kesetiaan respons.
  - Kriteria: setiap label dapat ditelusuri ke teks dan konteks; fungsi sintaksis tidak disamakan dengan peran semantik; unknown/ambigu/parsial/tidak tersedia dibedakan; tidak ada teks jawaban baku; sampel positif, negatif/parsial, dan rujukan kontekstual tercakup.
  - Batas: hanya data evaluasi; jangan mengubah kamus 550 lema, Knowledge Base, kode runtime, atau korpus percakapan sumber. Anotasi harus ditandai sebagai draf sampai ditinjau.

## Audit konsistensi anotasi gold awal

- [x] Audit enam record anotasi gold terhadap sumber korpus, keluaran/kontrak Parser dan Semantic Interpreter, serta aturan rujukan Dialog Manager; perbaiki label yang mengunci peran semantik tanpa bukti. (Hasil: `docs/TINJAUAN_ANOTASI_GOLD_V2.md`; dataset direvisi ke schema_version 2. CI data dan dokumentasi lulus.)
  - Kriteria: fungsi sintaksis P/S/O dicatat terpisah dari peran semantik; kandidat peran yang belum tervalidasi tidak diperlakukan sebagai gold; penanda negasi tidak digabung ke lema predikat; konteks tiap record sesuai urutan giliran dan sesi; status parsial/ambigu/unknown tetap eksplisit.
  - Batas: hanya memperbaiki data evaluasi dan dokumentasi tinjauan. Tidak mengubah kode runtime, kamus 550 lema, korpus sumber, atau Knowledge Base. Dataset tetap berstatus draf sampai ditinjau secara linguistik.
- [x] Tambahkan tes otomatis integritas anotasi gold v2 dan kesesuaian status/fungsi sintaksis terhadap Parser aktual pada enam record. (6 metode tes baru; CI akhir 333 tes lulus.)
  - Kriteria: file JSON terbaca; ID unik; field wajib tersedia; versi/status draf konsisten; fungsi P/S/O sesuai hasil Parser; label peran yang belum divalidasi tetap kosong; kasus unknown dan rujukan ambigu tidak berubah menjadi analisis pasti.
  - Batas: tes ini memvalidasi struktur dataset dan kesesuaian Parser, bukan mengklaim akurasi peran semantik, resolusi konteks, atau kualitas respons. Tidak mengubah kode runtime, kamus, korpus sumber, atau Knowledge Base.
- [x] Koreksi anotasi gold_004 berdasarkan perilaku Parser aktual: token unknown menyebabkan parser mengembalikan status parsial tanpa unsur sintaksis yang dikenali. (Tidak mengubah Parser; anotasi kini tidak mengklaim S/P yang tidak dikembalikan.)
  - Kriteria: jangan mencatat S/P atau klausa yang tidak dikembalikan Parser; simpan token unknown sebagai unresolved pada tingkat ujaran; tes integritas membandingkan struktur yang benar-benar tersedia.
  - Batas: koreksi anotasi dan tes saja; jangan mengubah Parser atau melonggarkan assertion.

**Tujuan:** mengukur kemampuan nyata, bukan hanya memastikan pipeline tidak error atau menghasilkan teks.

- [x] Susun protokol baseline evaluasi untuk kualitas frame semantik, resolusi konteks, dan kesetiaan respons; inventarisasikan korpus serta bukti uji yang sudah ada sebelum menambah atau mengubah perilaku sistem. (Dokumen: docs/PROTOKOL_EVALUASI_KUALITAS_V2.md; belum ada klaim skor kualitas karena anotasi gold belum tersedia.)
  - Kriteria: dimensi penilaian terpisah, label gold yang dapat diaudit, aturan penilaian unknown/parsial/ambigu, dan format pelaporan yang bisa dibandingkan; dokumen tidak menyimpan jawaban template untuk ditiru.
  - Batas: tahap ini mendokumentasikan protokol dan baseline yang benar-benar tersedia; tidak mengklaim kualitas yang belum diukur dan tidak mengubah kode/kamus/KB.

- [ ] Audit korpus percakapan yang ada dan perluas menjadi skenario multi-giliran yang mewakili percakapan alami.
- [ ] Tambahkan anotasi target untuk parser, frame semantik, rujukan konteks, dan kriteria isi respons; jangan menyimpan jawaban template yang harus diulang.
- [ ] Buat penilaian kesetiaan respons terhadap frame semantik, ketepatan konteks, relevansi, dan penanganan ketidakpastian.
- [ ] Tambahkan skenario multi-topik, perubahan topik, rujukan ambigu, pertanyaan lanjutan, koreksi pengguna, dan percakapan dengan unknown.
- [ ] Ukur false positive: sistem mengaku memahami struktur/makna padahal bukti tidak cukup.
- [ ] Pisahkan metrik parser, semantik, konteks, dan kualitas respons; jangan menyatukannya menjadi satu angka kelulusan.
- [ ] Dokumentasikan batas evaluasi dan contoh kegagalan yang belum terselesaikan.
- [ ] Jalankan evaluasi berkala pada seluruh korpus dan bandingkan hasil sebelum/sesudah perubahan.

**Kriteria penerimaan:** evaluasi mencakup struktur, makna, konteks, dan kualitas respons; hasil dapat dibandingkan dan kegagalan dapat ditelusuri; klaim kemampuan tidak melebihi bukti uji.

## H. Integrasi pipeline dan arsitektur

## Keputusan arsitektur: isolasi penuh Knowledge Base

- [x] Audit seluruh entry point/runtime call path dan tes regresi untuk memastikan Knowledge Base/Retrieval tidak digunakan pada giliran pertama maupun percakapan lanjutan. (Tes AST pada modul runtime inti dan regresi perilaku lulus.)
  - Kriteria: tidak ada import/pemanggilan KB atau Retrieval pada runtime chatbot/response generator; sapaan awal juga dibentuk tanpa KB; tidak ada fallback ke dialog/answer record; tes otomatis menjaga batas isolasi.
  - Batas: jangan menghapus file, data, atau tes KB lama pada pekerjaan ini. Pertahankan sebagai komponen legacy nonaktif; perubahan/penghapusan terpisah memerlukan audit dan persetujuan.
  - Prinsip: percakapan dibangun oleh pipeline NLP dan kamus, bukan sistem dialog template.

- [ ] Audit kontrak data antar-modul dari Tokenizer hingga Response Generator; catat ketergantungan tersembunyi dan informasi yang hilang.
- [ ] Pastikan pipeline utama menggunakan NLP dan konteks sebagai dasar percakapan lanjutan.
- [x] Audit semua call path Knowledge Base/Retrieval dan buktikan tidak ada jalur jawaban lanjutan yang menggunakannya. (Audit diperluas: tidak digunakan pada giliran pertama maupun lanjutan.)
- [ ] Pertahankan modul KB/Retrieval secara terpisah sampai ada audit dan persetujuan khusus untuk perubahan.
- [ ] Pastikan fallback, exception, input kosong, unknown, dan hasil parsial tidak merusak sesi.
- [ ] Tambahkan uji integrasi end-to-end untuk kombinasi morfologi, sintaksis, semantik, konteks, dan realisasi respons.
- [ ] Dokumentasikan kontrak input/output setiap modul dan urutan pipeline yang aktual.

**Kriteria penerimaan:** alur aktual sesuai arsitektur yang disepakati, tidak ada kebocoran jalur KB ke percakapan lanjutan, dan uji integrasi lintas modul lulus.

## I. Dokumentasi dan konsistensi proyek

- [ ] Perbarui README yang masih menyebut 500 lema menjadi fakta terkini 550 lema dan 12 POS.
- [ ] Perbarui judul dan isi `docs/FREE_CONVERSATION_EVALUATION.md` yang masih menyebut Tahap 17 agar sesuai dengan cakupan evaluasi saat ini tanpa menciptakan tahap baru.
- [ ] Audit `docs/PARSER.md`, `docs/GRAMMAR_RULES.md`, `docs/MORFOLOGI.md`, `docs/SEMANTIC_INTERPRETER.md`, `docs/DIALOG_MANAGER.md`, dan `docs/RESPONSE_GENERATOR.md` terhadap kode terkini.
- [ ] Tandai dengan jelas kemampuan yang sudah diuji, kemampuan parsial, dan kemampuan yang belum didukung.
- [ ] Sinkronkan dokumen v2 dengan hasil implementasi dan CI setelah setiap pekerjaan yang relevan.

**Kriteria penerimaan:** tidak ada klaim jumlah kamus, kemampuan, atau status pengujian yang bertentangan dengan repository dan CI.

## J. Tata kelola kamus dan kosakata

- [ ] Pertahankan kamus utama pada 550 lema selama pengembangan fondasi sistem, kecuali ada persetujuan eksplisit.
- [ ] Kumpulkan bukti token unknown dari korpus nyata dan kelompokkan menurut frekuensi serta fungsi linguistik.
- [ ] Bedakan kebutuhan lema baru dari kebutuhan aturan morfologi, normalisasi, nama diri, atau data semantik.
- [ ] Jika perlu ekspansi, ajukan batch kandidat melalui prosedur Lexicon Admission dan minta persetujuan sebelum mengubah kamus.
- [ ] Audit satu POS per lema, ejaan, duplikasi, dan regresi seluruh pipeline setelah setiap batch yang disetujui.

**Kriteria penerimaan:** tidak ada perubahan kamus tanpa persetujuan; setiap ekspansi berbasis bukti dan lulus validasi serta regresi.

## Aturan pelaksanaan dan penutupan pekerjaan

1. Pilih satu butir yang paling prioritas berdasarkan audit dan ketergantungan.
2. Tambahkan subbutir yang lebih spesifik ke dokumen ini **sebelum** implementasi jika pekerjaan belum dirinci.
3. Catat baseline dan skenario uji pada `docs/REKAP_PENGUJIAN_V2.md`.
4. Implementasikan perubahan langsung di GitHub pada `main`.
5. Jalankan GitHub Actions; periksa hasil workflow dan commit yang benar-benar diuji.
6. Perbarui rekap pengujian dengan hasil aktual.
7. Centang checklist hanya jika kriteria penerimaan butir terpenuhi dan CI sukses.
8. Jika muncul pekerjaan tambahan, buat butir checklist baru sebelum mengerjakannya.
9. Jangan menyatakan seluruh peta v2 selesai hanya karena satu subsistem selesai. Jangan membuat rilis/tag tanpa persetujuan.

## Catatan batas

Peta v2 adalah inventaris dan urutan kerja yang dapat berkembang, bukan janji bahwa semua kemampuan sudah tersedia. Kamus 550 lema dan 12 POS saat ini belum cukup untuk menjamin percakapan bebas tentang semua topik. Pengembangan sistem, data semantik, dan evaluasi harus berjalan berdasarkan bukti; ekspansi kamus bukan solusi otomatis untuk setiap kegagalan.
