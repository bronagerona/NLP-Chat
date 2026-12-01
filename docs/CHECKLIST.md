# Checklist Pengembangan NLP-Chat
## Rule-Based Natural Language Processing Bahasa Indonesia

Dokumen ini menjadi peta kerja pengembangan proyek dari persiapan sampai rilis. Sistem dibangun menggunakan **aturan linguistik dan kamus**, bukan model machine learning atau neural network. Untuk pencatatan rutin progres dan hasil pengujian, cukup perbarui dokumen checklist ini dan `docs/REKAP_PENGUJIAN.md`; README tidak perlu diubah setiap kali ada perubahan jumlah atau status test.

## Prinsip desain

- [ ] Satu kata memiliki **tepat satu POS** (part of speech) di dalam kamus proyek.
- [ ] Bentuk kata diarahkan ke lemma/bentuk dasar melalui aturan morfologi.
- [ ] Setiap modul memiliki tugas yang jelas dan dapat diuji secara terpisah.
- [ ] Aturan dibuat bertahap; mulai dari pola sederhana yang sering dipakai.
- [ ] Jika suatu bentuk ambigu, tetapkan satu klasifikasi kanonis untuk proyek agar implementasi konsisten.
- [ ] Jangan menganggap frasa yang terdiri dari beberapa kata sebagai satu token, kecuali tokenizer memang mendukung pencocokan frasa.

## Alur pemrosesan

`Input pengguna → Tokenizer → Normalizer → Lexical Analyzer → Morphological Analyzer → Grammar Rules → Parser → Semantic Interpreter → Intent Recognition → Dialog Manager → Response Generator → Output`

---

## Tahap 1 — Persiapan proyek

- [x] Periksa struktur dan berkas yang sudah ada di repository.
- [ ] Tetapkan struktur direktori untuk kode sumber, data, pengujian, dan dokumentasi.
- [x] Tetapkan versi Python dan cara menjalankan aplikasi.
- [x] Buat README berisi tujuan proyek dan petunjuk instalasi/penggunaan.
- [ ] Pastikan setiap modul dapat dijalankan dan diuji secara terpisah.

**Kriteria selesai:** struktur proyek jelas, instruksi menjalankan proyek tersedia, dan perubahan dapat dilacak melalui Git.

## Tahap 2 — Kamus / lexicon

POS yang digunakan:

1. `nomina` — kata benda
2. `verba` — kata kerja
3. `adjektiva` — kata sifat
4. `adverbia` — kata keterangan
5. `pronomina` — kata ganti
6. `penunjuk` — kata penunjuk
7. `konjungsi` — kata hubung
8. `preposisi` — kata depan
9. `numeralia` — kata bilangan
10. `interjeksi` — kata seru
11. `partikel` — partikel
12. `tanya` — kata tanya

Checklist:

- [x] Tetapkan format data kamus yang konsisten.
- [x] Pastikan setiap entri memiliki satu label POS saja.
- [x] Periksa ejaan dan duplikasi kata.
- [x] Audit seluruh 500 entri dan dokumentasikan temuan di `docs/AUDIT_KATA_DASAR.md`.
- [x] Hapus 94 bentuk turunan yang sudah teridentifikasi jelas dan ganti dengan 94 lema; jumlah kamus tetap tepat 500.
- [x] Tinjau dan tetapkan delapan bentuk yang dipertahankan sebagai lema leksikal; dokumentasikan alasannya di laporan audit.
- [x] Perbarui validator agar menolak jumlah selain tepat 500 entri.
- [x] Periksa kata yang sebenarnya berupa frasa, misalnya entri yang mengandung spasi.
- [x] Pastikan tokenizer dan format kamus sepakat tentang cara menangani frasa.
- [x] Pastikan 12 kategori POS terwakili.
- [x] Tetapkan target tepat 500 entri kata dasar/lema leksikal yang berguna dalam percakapan sehari-hari.
- [x] Siapkan korpus kalimat uji terpisah untuk menguji pipeline; jangan jadikan kalimat uji sebagai kamus atau sumber kosakata.
- [x] Buat validasi otomatis untuk struktur JSON, label POS, dan duplikasi.

**Kriteria selesai:** kamus valid, konsisten, berisi tepat 500 lemma/kata dasar yang relevan, dan setiap kata memiliki tepat satu POS. **Status: 94 bentuk turunan telah dihapus, delapan lema leksikal telah ditinjau dan diputuskan, serta validator mewajibkan tepat 500 entri.**

## Tahap 3 — Tokenizer

- [x] Pisahkan kalimat menjadi token.
- [x] Tangani spasi berulang dan karakter baris baru.
- [x] Tangani tanda baca seperti titik, koma, tanda tanya, dan tanda seru.
- [x] Pertahankan bentuk token yang diperlukan untuk analisis berikutnya.
- [x] Tentukan perilaku untuk angka, singkatan, dan kata berhubung.
- [x] Tentukan apakah tanda baca menjadi token tersendiri.
- [x] Uji kalimat sederhana, kalimat dengan tanda baca, dan input kosong.

**Kriteria selesai:** kalimat dapat dipecah menjadi urutan token secara konsisten.

## Tahap 4 — Normalizer

- [x] Normalisasi huruf besar/kecil.
- [x] Pastikan spasi berlebih tidak menjadi token (ditangani oleh tokenizer).
- [x] Tetapkan aturan tanda baca: token tanda baca dipertahankan tanpa perubahan.
- [x] Buat pemetaan variasi informal yang didukung: `nggak`, `gak`, `enggak`, dan `ga` menjadi `tidak`.
- [x] Jangan mengubah kata lain jika perubahan dapat menghilangkan makna.
- [x] Simpan bentuk asli token pada hasil analisis.
- [x] Uji setiap aturan normalisasi dengan unit test.

**Kriteria selesai:** variasi penulisan yang ditargetkan dinormalisasi tanpa merusak informasi penting. **Status: selesai dan diuji.**

## Tahap 5 — Lexical Analyzer

- [x] Cari setiap token di kamus.
- [x] Kembalikan kata, lemma, dan satu POS yang ditetapkan.
- [x] Tandai token yang tidak ditemukan sebagai `unknown` atau status setara.
- [x] Bedakan tanda baca dari kata biasa.
- [x] Tentukan cara menangani kata asing dan nama diri: berstatus `unknown` kecuali tercatat di kamus.
- [x] Buat hasil analisis yang mudah dibaca modul selanjutnya.
- [x] Uji token yang ditemukan dan tidak ditemukan.

**Kriteria selesai:** setiap token memperoleh hasil pencarian leksikal yang konsisten. **Status: implementasi dan unit test selesai; validasi kamus dan seluruh unit test terverifikasi lulus pada CI commit `11562e8` (1 Desember 2026).**

## Tahap 6 — Morphological Analyzer

Bangun aturan morfologi secara bertahap.

- [x] Tetapkan prefiks awal: `me-`, variasi nasal `mem-`, `men-`, `meng-`, `meny-`, `menge-`, serta `ber-`, `ter-`, `di-`, `ke-`, `se-`, `pe-`, variasi nasal `pem-`, `pen-`, `peng-`, `peny-`, `penge-`, dan `per-`.
- [x] Tetapkan sufiks awal: `-kan`, `-i`, dan `-an`.
- [x] Tetapkan pola konfiks awal: `ke-...-an`, `pe-...-an`, `per-...-an`, dan `ber-...-an`.
- [x] Tangani reduplikasi penuh berformat kata-kata jika kedua unsur identik dan lemma tersedia di kamus; bentuk ulang berbeda (misalnya sayur-mayur) tidak ditebak.
- [x] Terapkan aturan peluluhan awal untuk pasangan prefiks nasal dan konsonan `p`, `t`, `k`, dan `s`, dengan verifikasi lemma di kamus.
- [x] Uji alomorf prefiks nasal yang mengalami peluluhan dan yang mempertahankan konsonan awal, termasuk bentuk sebelum vokal.
- [x] Pastikan kandidat hasil pemulihan morfofonemik hanya diterima jika cocok persis dengan lemma di kamus.
- [x] Kembalikan bentuk dasar/lemma, satu POS dari kamus, jenis analisis, dan informasi aturan imbuhan.
- [x] Tetapkan prioritas: kecocokan langsung dengan lemma kamus didahulukan; analisis imbuhan hanya dijalankan jika token tidak ditemukan secara utuh.
- [x] Hindari penghapusan imbuhan tanpa validasi kamus.
- [x] Buat unit test untuk kata dasar, prefiks, sufiks, konfiks, kombinasi imbuhan, peluluhan awal, tanda baca, dan kata yang tidak dikenal.
- [x] Uji seluruh 500 entri kamus agar tidak salah dipotong sebagai bentuk berimbuhan.
- [x] Uji kata mandiri yang bentuknya menyerupai kata berimbuhan dan bentuk palsu yang tidak boleh ditebak.
- [x] Kenali proklitik `ku-` dan `kau-` jika sisa bentuk dapat diverifikasi ke kamus.
- [x] Kenali enklitik `-ku`, `-mu`, dan `-nya` pada kata dasar maupun bentuk berimbuhan yang didukung.
- [x] Uji bentuk klitik palsu agar tidak dipaksakan menjadi lemma.
- [x] Dukung dan uji kombinasi imbuhan bertingkat melalui pencarian lemma bertahap dengan batas kedalaman.
- [x] Pastikan klitik terluar diproses sebelum imbuhan pada sisa bentuk.
- [x] Uji variasi prefiks nasal dengan konsonan awal dasar yang tetap dipertahankan.
- [x] Uji kombinasi prefiks nasal dan sufiks pada bentuk turunan bertingkat.
- [x] Kenali reduplikasi penuh berimbuhan jika kedua unsur menghasilkan lemma kamus yang sama.
- [x] Kenali reduplikasi sebagian berpola terbatas C-e-C jika hasilnya cocok persis dengan lemma kamus, termasuk bentuk dengan sufiks -an yang telah diuji.
- [x] Pastikan reduplikasi berimbuhan dengan lemma berbeda tidak digabung.

**Kriteria selesai:** cakupan imbuhan awal dapat memetakan bentuk yang didukung ke lemma kamus secara teruji. **Status: reduplikasi penuh identik dan pola morfofonemik nasal yang diuji telah diimplementasikan. Bentuk ulang berbeda, perubahan bunyi di luar cakupan aturan, serta pola yang memerlukan konteks leksikal tetap dinyatakan belum didukung; tidak ditebak.**

## Tahap 7 — Grammar Rules

Spesifikasi fungsi sintaksis, pola deklaratif dasar, negasi, pertanyaan, perintah, konjungsi, dan contoh batas dukungan telah didokumentasikan di `docs/GRAMMAR_RULES.md`. Ini belum merupakan implementasi grammar/parser.

- [x] Tetapkan simbol atau label untuk fungsi sintaksis: S (Subjek), P (Predikat), O (Objek), Pel (Pelengkap), dan K (Keterangan).
- [x] Definisikan pola kalimat dasar yang akan didukung.
- [x] Mulai dari pola sederhana seperti S-P, S-P-O, dan S-P-K.
- [x] Tetapkan aturan urutan kata dan kecocokan kategori.
- [x] Tentukan aturan untuk negasi, pertanyaan, perintah, dan penghubung antarklausa.
- [x] Catat batasan aturan dan contoh yang tidak didukung.
- [x] Buat contoh kalimat yang sesuai dan di luar cakupan untuk setiap pola.

**Kriteria selesai:** kumpulan aturan tata bahasa terdokumentasi dan memiliki contoh uji.

## Tahap 8 — Parser

Implementasi awal tersedia di `src/parser.py`, dengan dokumentasi cakupan di `docs/PARSER.md`.

- [x] Gunakan keluaran lexical analyzer dan morphological analyzer melalui pipeline parser.
- [x] Cocokkan urutan token dengan subset grammar rules yang telah ditetapkan.
- [x] Bentuk struktur kalimat atau representasi sintaksis.
- [x] Identifikasi subjek, predikat, objek, pelengkap, dan keterangan pada pola yang didukung.
- [x] Berikan status jika kalimat tidak cocok dengan aturan.
- [x] Tangani dan laporkan kalimat yang hanya cocok sebagian.
- [x] Uji pola deklaratif dasar yang sudah diimplementasikan: S-P, S-P-O, S-P-K, S-P-Pel, dan S-P-O-K.
- [x] Implementasikan serta uji pertanyaan subjek `siapa`, objek `apa`, waktu `kapan` di awal, dan pertanyaan ya/tidak sederhana.
- [x] Implementasikan serta uji lima pola perintah: langsung, larangan, permintaan, permohonan, dan ajakan.
- [x] Implementasikan serta uji kalimat majemuk dua klausa dengan `dan`, `atau`, `tetapi`, `karena`, `jika`, dan `kalau` pada pola yang didukung.
- [x] Implementasikan serta uji variasi negasi yang ditetapkan: `tidak`, `tak`, `belum`, `bukan`, dan `jangan`, termasuk penolakan negasi ganda dan posisi yang salah.
- [x] Tetapkan daftar verba transitif, intransitif, dan verba berpelengkap secara eksplisit; uji objek baru hanya dengan nomina yang tersedia di kamus.
- [x] Siapkan korpus uji pipeline terpisah dan jalankan seluruh kasusnya melalui `parse_teks` tanpa menjadikan korpus sebagai sumber entri kamus.
- [x] Evaluasi posisi koma pada kalimat majemuk dan tolak koma yang salah tempat serta rangkaian tanda baca penutup yang tidak didukung.
- [x] Uji verba ambitransitif umum `makan` dan `minum`: dapat membentuk S-P tanpa objek dan S-P-O dengan objek yang tersedia di kamus.
- [x] Audit daftar valensi: uji seluruh anggota transitif/intransitif, pastikan semua lema ber-POS verba tersedia di kamus, dan tahan verba yang belum diklasifikasikan agar tidak otomatis diberi objek.
- [x] Audit batch pertama lima lema intransitif (`jalan`, `mandi`, `hidup`, `mati`, `belok`) pada parser; pastikan kamus dan POS tidak berubah.
- [x] Audit batch kedua dua lema intransitif (`pindah`, `setuju`) pada parser; uji pola S-P dan pastikan nomina setelahnya tidak otomatis menjadi objek, tanpa mengubah kamus atau POS.
- [x] Audit batch ketiga dua lema intransitif (`kembali`, `kumpul`) pada parser; uji pola S-P dan pastikan nomina setelahnya tidak otomatis menjadi objek, tanpa mengubah kamus atau POS.
- [x] Audit batch keempat dua lema intransitif (`bicara`, `tari`) pada parser; uji bentuk `berbicara` dan `menari` melalui morfologi serta pastikan nomina setelah lemma tidak otomatis menjadi objek, tanpa mengubah kamus atau POS.
- [x] Audit verba `percaya` sebagai transitif/ambitransitif; uji pola S-P dan S-P-O melalui pipeline, tanpa mengubah kamus atau POS.
- [ ] Tunda audit valensi `nyanyi` sampai contoh objek alami dapat diuji dengan lema yang tersedia; kata `lagu` belum ada dalam kamus dan kamus tidak boleh diperluas tanpa persetujuan.
- [ ] Tunda audit valensi `main`: contoh objek alami seperti `bola` belum tersedia dalam kamus; bentuk turunan `mempermainkan orang` belum cukup untuk menetapkan valensi lema dasar. Jangan menambah entri kamus untuk keperluan audit ini.
- [ ] Lakukan audit valensi `parkir` melalui contoh kalimat yang seluruh lemmanya tersedia di kamus; tetapkan status berdasarkan bukti uji, bukan asumsi.

**Titik akhir Tahap 8:** Tahap ini baru dapat dinyatakan selesai setelah seluruh pola Grammar Rules yang disepakati memiliki pengujian, daftar valensi yang sudah diklasifikasikan telah diuji melalui pipeline, verba yang belum memiliki bukti tetap ditandai belum terklasifikasi atau ditunda secara eksplisit, seluruh pengujian regresi lulus, dan `docs/REKAP_PENGUJIAN.md` mencatat snapshot CI terbaru yang sama dengan status checklist.

**Kriteria selesai:** parser menangani seluruh pola yang disepakati dalam Grammar Rules, menghasilkan struktur yang benar, dan melaporkan kegagalan dengan jelas. **Status: fondasi parser, pola deklaratif, pertanyaan, perintah, kalimat majemuk terbatas, variasi negasi, aturan valensi verba eksplisit, korpus uji pipeline terpisah, dan validasi posisi koma telah diimplementasikan serta lulus CI; audit `nyanyi` dan `main` masih tertunda karena lema objek alami belum tersedia, sedangkan audit `parkir` masih direncanakan. Tahap 8 masih berlangsung.**

## Persiapan sebelum Tahap 9 — Prosedur Penerimaan Entri Kamus (Lexicon Admission)

Bagian ini menjadi prosedur tetap sebelum kamus menerima entri baru, baik satu kata maupun satu batch (misalnya 50 entri). Tujuannya menjaga kamus tetap berisi lema yang layak dan mencegah bentuk turunan, duplikasi, atau klasifikasi POS yang keliru masuk ke data utama.

- [ ] Tetapkan daftar calon entri dan alasan kebutuhan setiap kata.
- [x] Buat pemeriksa awal Lexicon Admission di scripts/lexicon_admission.py; pemeriksaan otomatis tidak pernah menulis ke kamus utama.
- [x] Buat unit test Lexicon Admission untuk struktur, POS, duplikasi, dan perlindungan data masukan (8 test method).
- [x] Tambahkan workflow CI khusus Lexicon Admission dan dokumentasi penggunaan di docs/LEXICON_ADMISSION.md.
- [x] Jalankan seluruh calon sebagai satu batch dan hasilkan laporan JSON serta Markdown yang diunggah sebagai artifact GitHub Actions.
- [x] Tambahkan uji otomatis untuk memastikan batch 50 calon diproses sekaligus dan jumlah/distribusi POS tercatat.
- [x] Jalankan 50 calon awal: 0 ditolak secara struktural/duplikasi dan 50 berstatus PERLU_TINJAUAN; belum ada yang otomatis diterima.
- [x] Buat penguji integrasi batch yang menggabungkan calon hanya ke salinan kamus di memori, lalu menguji pengenalan lemma/POS pada Lexical Analyzer dan Morphological Analyzer.
- [x] Uji kandidat pada pola dasar Parser yang didukung; bedakan kata yang dikenali tetapi pola sintaksisnya belum didukung.
- [x] Jalankan GitHub Actions untuk batch 50: 50/50 dikenali Lexical Analyzer, 50/50 dikenali Morphological Analyzer, 48/50 lulus pola Parser dan 2/50 dikenali sebagai konjungsi dengan pola Parser belum didukung.
- [x] Pastikan pengujian batch tidak mengubah kamus utama; jumlah tetap 500 entri.
- [x] Unggah laporan integrasi linguistik sebagai artifact bersama laporan Lexicon Admission.
- [x] Tambahkan heuristik peringatan bentuk yang cocok dengan pola `me-...-kan`; uji `melainkan` sebagai dugaan turunan dari `lain` dan pastikan `sekalipun` tidak salah ditandai oleh pola khusus tersebut.
- [x] Tampilkan jumlah dan alasan peringatan bentuk turunan dalam laporan Lexicon Admission tanpa melakukan penolakan otomatis berdasarkan heuristik.
- [x] Jalankan screening pola prefiks, sufiks, konfiks, dan pemulihan nasal terhadap seluruh 50 calon; hasil: 1 turunan terkonfirmasi (`melainkan`), 1 bentuk leksikal serangkai yang perlu keputusan (`sekalipun`), dan 48 tanpa indikasi otomatis.
- [x] Dokumentasikan dasar linguistik dan batas screening; jangan menganggap 48 hasil negatif sebagai bukti final bahwa semua calon adalah kata dasar.
- [ ] Periksa bahwa setiap calon merupakan lema/kata dasar atau lema leksikal mandiri, bukan bentuk berimbuhan, infleksi, atau bentuk turunan yang seharusnya ditangani Morphological Analyzer.
- [ ] Periksa ejaan, makna, relevansi untuk percakapan sehari-hari, dan bukti pemakaian; tandai calon yang meragukan untuk ditinjau, bukan langsung diterima.
- [x] Pastikan calon belum ada di kamus dan bukan duplikasi atau variasi ejaan yang tidak perlu (pemeriksaan otomatis awal; 50 calon lolos pemeriksaan konflik).
- [x] Tetapkan tepat satu POS berupa string valid untuk setiap calon pada format data; kelayakan klasifikasi linguistik tetap memerlukan tinjauan manusia.
- [ ] Tetapkan tepat satu POS dari 12 kategori proyek untuk setiap calon; jangan memberi satu kata lebih dari satu POS.
- [ ] Tinjau dampak terhadap aturan morfologi, grammar, parser, dan modul yang sudah ada tanpa menambahkan bentuk turunan ke kamus.
- [ ] Jalankan validator kamus dan seluruh regression test yang relevan setelah perubahan yang disetujui.
- [ ] Perbarui dokumentasi, jumlah entri, dan aturan validator secara konsisten hanya jika perubahan target jumlah kamus telah disetujui secara eksplisit.
- [ ] Masukkan entri ke `data/kamus.json` hanya setelah seluruh pemeriksaan dan persetujuan selesai; calon yang belum lolos tetap berada di daftar usulan terpisah.

**Kriteria selesai:** setiap entri baru memiliki dasar penerimaan yang jelas, satu POS, lolos validasi dan regression test, serta tidak melanggar prinsip kamus lema. **Catatan:** prosedur ini belum dijalankan dan tidak mengubah 500 entri kamus yang ada. Perubahan jumlah target kamus tidak terjadi otomatis; harus diputuskan terlebih dahulu.

---

## Tahap 9 — Semantic Interpreter

- [ ] Terima struktur hasil parser.
- [ ] Ambil makna/fungsi kata berdasarkan aturan dan data yang tersedia.
- [ ] Identifikasi pelaku, tindakan, objek, waktu, tempat, dan informasi relevan lainnya.
- [ ] Tangani negasi secara eksplisit.
- [ ] Tangani kata rujukan sederhana seperti `ini`, `itu`, `dia`, dan `mereka` sesuai konteks yang tersedia.
- [ ] Tentukan representasi makna internal yang konsisten.
- [ ] Uji kalimat dengan makna berbeda, termasuk kalimat negatif dan pertanyaan.

**Kriteria selesai:** informasi utama kalimat dapat diubah menjadi representasi terstruktur.

## Tahap 10 — Intent Recognition

- [ ] Tentukan daftar intent awal yang benar-benar diperlukan.
- [ ] Buat aturan/pola untuk sapaan, perkenalan, pertanyaan, permintaan, ucapan terima kasih, permintaan maaf, dan perpisahan.
- [ ] Hubungkan pola intent dengan hasil analisis sintaksis dan semantik.
- [ ] Tentukan prioritas jika beberapa aturan cocok.
- [ ] Sediakan intent `unknown` atau fallback.
- [ ] Buat contoh positif dan negatif untuk setiap intent.

**Kriteria selesai:** input yang didukung dapat dipetakan ke intent secara konsisten.

## Tahap 11 — Dialog Manager

- [ ] Simpan konteks percakapan yang memang diperlukan.
- [ ] Tentukan data apa yang perlu diingat selama satu sesi.
- [ ] Kelola giliran percakapan.
- [ ] Tentukan respons saat informasi pengguna belum lengkap.
- [ ] Hubungkan pertanyaan lanjutan dengan konteks sebelumnya.
- [ ] Tentukan kapan konteks harus direset.
- [ ] Uji percakapan multi-giliran.

**Kriteria selesai:** sistem dapat mengelola alur percakapan sederhana tanpa kehilangan konteks yang diperlukan.

## Tahap 12 — Response Generator

- [ ] Buat template respons untuk setiap intent.
- [ ] Isi template menggunakan data hasil semantic interpreter dan dialog manager.
- [ ] Variasikan respons secara terkontrol jika diperlukan.
- [ ] Buat fallback untuk input yang tidak dikenali.
- [ ] Pastikan respons tidak mengarang informasi yang tidak tersedia.
- [ ] Uji kecocokan respons dengan intent dan konteks.

**Kriteria selesai:** sistem menghasilkan respons yang sesuai dengan hasil analisis dan keadaan dialog.

## Tahap 13 — Antarmuka chatbot

- [ ] Buat antarmuka input dan output sederhana.
- [ ] Hubungkan antarmuka dengan pipeline NLP.
- [ ] Tampilkan respons dan pesan kesalahan dengan jelas.
- [ ] Pastikan aplikasi dapat menerima beberapa pesan dalam satu sesi.
- [ ] Pisahkan kode antarmuka dari logika NLP.
- [ ] Sediakan cara menjalankan chatbot secara lokal.

**Kriteria selesai:** pengguna dapat bercakap-cakap dengan sistem melalui antarmuka sederhana.

## Tahap 14 — Pengujian dan evaluasi

- [ ] Buat unit test untuk setiap modul.
- [x] Buat integration test untuk seluruh pipeline.
- [ ] Siapkan kumpulan kalimat uji sehari-hari.
- [ ] Uji variasi bahasa formal dan informal yang ditargetkan.
- [ ] Uji salah ketik dan kata yang tidak ada di kamus.
- [ ] Uji kalimat ambigu dan kalimat di luar cakupan.
- [ ] Catat hasil yang benar, salah, dan belum didukung.
- [x] Buat rekap jumlah test method berdasarkan tahap pemilik, termasuk file test, total, dan snapshot hasil CI di `docs/REKAP_PENGUJIAN.md`.
- [ ] Perbaiki aturan berdasarkan hasil pengujian, bukan tebakan.
- [ ] Jalankan seluruh test setiap kali ada perubahan penting.

**Kriteria selesai:** pengujian dapat dijalankan ulang dan hasilnya terdokumentasi.

## Tahap 15 — Optimasi dan rilis

- [ ] Rapikan kode dan hilangkan duplikasi aturan.
- [ ] Periksa pesan kesalahan dan logging.
- [ ] Pastikan struktur data mudah dipelihara.
- [ ] Perbarui README dan dokumentasi aturan.
- [ ] Catat keterbatasan sistem secara jujur.
- [ ] Buat versi/tag rilis setelah kriteria penerimaan terpenuhi.

**Kriteria selesai:** proyek dapat dijalankan orang lain mengikuti dokumentasi dan memiliki batas kemampuan yang jelas.

---

## Kriteria penerimaan akhir

- [ ] Kamus memiliki tepat 500 entri kata dasar yang telah diperiksa.
- [ ] Setiap entri memiliki tepat satu POS dari 12 kategori yang ditetapkan.
- [x] Tokenizer dan normalizer memiliki pengujian.
- [ ] Analisis leksikal dan morfologi berjalan untuk aturan yang didukung.
- [ ] Grammar rules dan parser menangani pola kalimat dasar.
- [ ] Semantic interpreter menghasilkan representasi informasi.
- [ ] Intent recognition, dialog manager, dan response generator terhubung.
- [ ] Chatbot dapat menjalankan percakapan sederhana.
- [ ] Unit test dan integration test lulus.
- [ ] README dan dokumentasi penggunaan tersedia.

## Urutan pengerjaan yang disarankan

Jangan langsung membuat chatbot lengkap. Kerjakan fondasinya lebih dulu:

1. Audit dan rapikan kamus.
2. Pastikan entri kamus berupa token yang sesuai dengan kemampuan tokenizer; tangani frasa multi-kata secara eksplisit.
3. Implementasikan tokenizer dan unit test.
4. Implementasikan normalizer dan unit test.
5. Lanjutkan ke lexical analyzer, lalu morphological analyzer.
6. Setelah fondasi stabil, bangun grammar rules dan parser.
7. Terakhir, bangun semantic interpreter sampai antarmuka chatbot.

> **Catatan:** Checklist ini adalah target pengembangan. Centang setiap pekerjaan hanya setelah implementasi dan pengujiannya benar-benar selesai.
