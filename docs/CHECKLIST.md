# Checklist Pengembangan NLP-Chat
## Rule-Based Natural Language Processing Bahasa Indonesia

Dokumen ini menjadi peta kerja pengembangan proyek dari persiapan hingga peningkatan kemampuan percakapan. Sistem dibangun menggunakan **aturan linguistik dan kamus**, bukan model machine learning atau neural network. Untuk pencatatan rutin progres dan hasil pengujian, cukup perbarui dokumen checklist ini dan `docs/REKAP_PENGUJIAN.md`; README tidak perlu diubah setiap kali ada perubahan jumlah atau status test.

## Prinsip desain

- [ ] Satu kata memiliki **tepat satu POS** (part of speech) di dalam kamus proyek.
- [ ] Bentuk kata diarahkan ke lemma/bentuk dasar melalui aturan morfologi.
- [ ] Setiap modul memiliki tugas yang jelas dan dapat diuji secara terpisah.
- [ ] Aturan dibuat bertahap; mulai dari pola sederhana yang sering dipakai.
- [ ] Jika suatu bentuk ambigu, tetapkan satu klasifikasi kanonis untuk proyek agar implementasi konsisten.
- [ ] Jangan menganggap frasa yang terdiri dari beberapa kata sebagai satu token, kecuali tokenizer memang mendukung pencocokan frasa.
- [ ] Mesin NLP (kamus, morfologi, parser, semantik, intent, dan dialog manager) menjadi dasar utama percakapan; Knowledge Base bukan mesin utama pembentuk jawaban.
- [ ] Knowledge Base hanya boleh digunakan untuk sapaan/pembuka awal; percakapan berikutnya diproses dan direspons oleh sistem NLP.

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
- [x] Validator memeriksa minimal 500 entri tanpa mengunci jumlah tepat.
- [x] Periksa kata yang sebenarnya berupa frasa, misalnya entri yang mengandung spasi.
- [x] Pastikan tokenizer dan format kamus sepakat tentang cara menangani frasa.
- [x] Pastikan 12 kategori POS terwakili.
- [x] Tetapkan target awal 500 entri; perluas menjadi 550 setelah batch 50 lema baru disetujui.
- [x] Siapkan korpus kalimat uji terpisah untuk menguji pipeline; jangan jadikan kalimat uji sebagai kamus atau sumber kosakata.
- [x] Buat validasi otomatis untuk struktur JSON, label POS, dan duplikasi.

**Kriteria selesai:** kamus valid, konsisten, berisi lema/kata dasar yang relevan (550 entri saat ini), dan setiap kata memiliki tepat satu POS. **Status: 94 bentuk turunan telah dihapus, delapan lema leksikal telah ditinjau dan diputuskan, serta validator memeriksa minimal 500 entri tanpa mengunci jumlah tepat.**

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
- [x] Audit valensi `nyanyi` sebagai verba ambitransitif; uji S-P dan S-P-O dengan `lagu`, termasuk `menyanyi` dan `menyanyikan` melalui pipeline setelah perbaikan pemetaan morfologi dasar `ny-`.
- [x] Audit valensi `main` sebagai verba ambitransitif; uji S-P dan S-P-O dengan `bola`, bentuk `bermain`, serta `mempermainkan orang` melalui pipeline, tanpa mengubah kamus atau POS.
- [x] Audit valensi `parkir` sebagai verba ambitransitif; uji `Dia parkir mobil.`, `Dia parkir di rumah.`, dan bentuk berimbuhan `Dia memarkir mobil.` melalui pipeline, tanpa mengubah kamus atau POS.
- [x] Jalankan seluruh regresi setelah audit valensi `nyanyi` dan `main`; 176 test lulus pada CI.

**Titik akhir Tahap 8:** Tahap ini baru dapat dinyatakan selesai setelah seluruh pola Grammar Rules yang disepakati memiliki pengujian, daftar valensi yang sudah diklasifikasikan telah diuji melalui pipeline, verba yang belum memiliki bukti tetap ditandai belum terklasifikasi atau ditunda secara eksplisit, seluruh pengujian regresi lulus, dan `docs/REKAP_PENGUJIAN.md` mencatat snapshot CI terbaru yang sama dengan status checklist.

**Kriteria selesai:** parser menangani seluruh pola yang disepakati dalam Grammar Rules, menghasilkan struktur yang benar, dan melaporkan kegagalan dengan jelas. **Status: Tahap 8 selesai.** Seluruh pola yang disepakati, audit valensi, korpus uji pipeline, dan regresi telah diimplementasikan serta lulus CI. Sebanyak 22 verba yang belum memiliki bukti valensi tetap ditandai belum diklasifikasikan dan tidak diberi objek secara otomatis.

## Persiapan sebelum Tahap 9 — Penerimaan Entri Kamus (Lexicon Admission)

Penerimaan kandidat dilakukan secara batch. Tidak ada pemeriksaan web rutin atau screening morfologi tambahan. Kamus utama tidak berubah tanpa persetujuan.

- [x] Buat pemeriksa otomatis untuk format, jumlah, POS, dan duplikasi kandidat.
- [x] Jalankan pemeriksaan 50 kandidat sebagai satu batch dan hasilkan laporan.
- [x] Uji 50 kandidat pada Lexical Analyzer dan Morphological Analyzer menggunakan salinan kamus di memori.
- [x] Uji pola Parser yang didukung dan laporkan pola yang belum didukung secara terpisah.
- [x] Pastikan proses uji batch tidak mengubah kamus utama sebelum persetujuan integrasi (saat itu 500 entri).
- [x] Tinjau 50 kandidat sekaligus: kemandirian lema, ejaan, makna, relevansi, dan satu POS yang tepat.
- [x] Catat keputusan batch: seluruh 50 kandidat diterima.
- [x] Masukkan 50 lema yang disetujui ke kamus utama; total menjadi 550 entri.

**Kriteria selesai:** 50 kandidat telah ditinjau, disetujui, terintegrasi, dan dikenali alat linguistik. Validator serta regression test dijalankan setelah integrasi.

## Tahap 9 — Semantic Interpreter

Implementasi tersedia di `src/semantic_interpreter.py`, dengan dokumentasi representasi di `docs/SEMANTIC_INTERPRETER.md`.

- [x] Terima struktur hasil parser.
- [x] Ambil makna/fungsi kata berdasarkan aturan dan data yang tersedia.
- [x] Identifikasi pelaku, tindakan, objek, waktu, tempat, dan informasi relevan lainnya pada pola yang didukung.
- [x] Tangani negasi secara eksplisit: `tidak`, `tak`, `belum`, `bukan`, dan `jangan`.
- [x] Tandai rujukan pronominal sederhana seperti `dia` dan `mereka` sebagai belum terselesaikan jika konteks dialog belum tersedia; jangan menebak referennya.
- [x] Tetapkan representasi makna internal yang konsisten untuk pernyataan, pertanyaan, perintah, dan hubungan antarklausa.
- [x] Uji kalimat dengan makna berbeda, termasuk kalimat negatif, pertanyaan, perintah, keterangan, dan kalimat majemuk.

**Kriteria selesai:** informasi utama kalimat dapat diubah menjadi representasi terstruktur. **Status: Tahap 9 selesai untuk cakupan awal yang didukung parser. Rujukan pronominal belum diselesaikan lintas giliran karena Dialog Manager belum dibuat. Seluruh 192 test lulus pada CI.**

## Tahap 10 — Intent Recognition

Implementasi awal tersedia di `src/intent_recognition.py`, dengan dokumentasi pola dan prioritas di `docs/INTENT_RECOGNITION.md`.

**Peran tahap ini:** mengenali fungsi ujaran sebagai salah satu sinyal pemahaman. Label intent bukan perintah untuk memilih atau mengambil kalimat balasan tetap, dan tidak boleh menjadi satu-satunya dasar isi respons.

- [x] Tentukan kategori fungsi ujaran awal untuk membantu analisis percakapan.
- [x] Buat aturan/pola eksplisit untuk kategori yang saat ini didukung.
- [x] Hubungkan pengenalan pertanyaan dan perintah dengan hasil Parser serta predikat semantik yang relevan.
- [x] Tentukan prioritas aturan untuk frasa yang berpotensi tumpang tindih.
- [x] Sediakan status `unknown` jika fungsi ujaran belum dapat dikenali.
- [x] Uji contoh positif, negatif, prioritas pola, dan input tidak valid.
- [x] Audit kategori intent sosial dan tetapkan keputusan: `perkenalan`, `ucapan_terima_kasih`, `permintaan_maaf`, dan `perpisahan` tidak dipertahankan sebagai kategori intent tersendiri; `sapaan` hanya untuk pembuka awal; `pertanyaan`, `permintaan`, dan `unknown` menjadi sinyal analisis.
- [x] Hapus kategori sosial `perkenalan`, `ucapan_terima_kasih`, `permintaan_maaf`, dan `perpisahan` dari keluaran Intent Recognition; ungkapan tersebut tidak menjadi kategori intent tersendiri.
- [x] Batasi intent `sapaan` pada pembuka sesi (giliran pertama); giliran berikutnya tidak diklasifikasikan sebagai sapaan pembuka.
- [x] Uji kategori yang dipertahankan, pembatasan sapaan, fallback, prioritas pola, dan validasi input.

**Hasil audit dan implementasi (1 Desember 2026):** kategori yang dipertahankan adalah `sapaan` (hanya giliran pembuka), `pertanyaan`, `permintaan`, dan `unknown`. Kategori sosial lain dihapus dari keluaran Intent Recognition. Pembuktian bahwa Response Generator tidak memilih balasan berdasarkan label intent merupakan tanggung jawab Tahap 12, sehingga tidak dijadikan prasyarat penyelesaian modul Intent Recognition.

**Kriteria selesai:** Intent Recognition menghasilkan sinyal fungsi ujaran yang terbatas dan teruji; sapaan hanya dikenali pada pembuka sesi; kategori sosial tidak menjadi label intent tersendiri; dan label intent tidak memuat teks atau aturan pemilihan balasan. **Status: Tahap 10 selesai; 265 test method lulus pada CI commit `a221496` (workflow run `46598187144`).** Pengujian bahwa generator tidak memilih respons berdasarkan intent menjadi kriteria Tahap 12.

## Tahap 11 — Dialog Manager

Implementasi tersedia di `src/dialog_manager.py`, dengan aturan konteks dan batas dukungan di `docs/DIALOG_MANAGER.md`.

- [x] Simpan konteks percakapan yang memang diperlukan selama satu sesi.
- [x] Tetapkan data sesi: nomor giliran, riwayat maksimal 10 pesan, rujukan nominal aktif, topik predikat terakhir, dan intent terakhir.
- [x] Kelola giliran percakapan secara berurutan.
- [x] Tandai hasil semantik parsial sebagai `perlu_klarifikasi` tanpa mengarang pertanyaan atau jawaban.
- [x] Hubungkan subjek pronominal dengan subjek nominal eksplisit dari giliran sebelumnya hanya jika acuannya tersedia.
- [x] Lampirkan topik dan pelaku dari konteks sebelumnya pada pertanyaan lanjutan tanpa mengarang jawaban.
- [x] Sediakan reset konteks untuk memulai sesi baru.
- [x] Uji percakapan multi-giliran, riwayat terbatas, rujukan yang jelas/tidak jelas, pertanyaan lanjutan, reset, dan input tidak valid.

**Kriteria selesai:** sistem dapat mengelola konteks sesi sederhana, mempertahankan informasi relevan, dan tidak menebak rujukan yang tidak jelas. **Status: implementasi dan 12 test khusus Tahap 11 selesai; seluruh 222 test lulus pada CI commit `12232f3`.**

## Tahap 12 — Response Generator (perlu diganti: bukan dialog template)

Implementasi awal tersedia di `src/response_generator.py`; dokumentasi cakupan ada di `docs/RESPONSE_GENERATOR.md`.

**Keputusan arsitektur:** pendekatan template respons per intent, pemilihan satu kalimat tetap, dan fallback dialog yang hanya bergantung pada label intent bukan target proyek. Implementasi lama boleh menjadi catatan historis, tetapi harus digantikan oleh generator yang menyusun ujaran baru dari representasi makna dan konteks yang tersedia.

- [x] Hapus pemetaan satu intent ke satu kalimat respons sebagai jalur utama.
- [x] Uji bahwa perubahan label intent saja tidak menentukan isi respons: frame semantik yang sama menghasilkan realisasi yang sama untuk label `pertanyaan` dan `permintaan`. Variasi frame dan konteks yang lebih luas masih perlu ditambah.
- [x] Hapus kumpulan template dialog untuk tujuh intent awal dan fallback berbentuk dialog baku; sapaan pembuka tetap menjadi pengecualian yang diizinkan.
- [x] Gunakan frame semantik sebagai representasi internal awal, termasuk jenis ujaran, polaritas, pelaku, predikat, objek, pelengkap, dan keterangan.
- [x] Implementasikan realisasi komposisional awal dari unsur frame; cakupan variasi konstruksi bahasa masih perlu diperluas.
- [x] Gunakan konteks Dialog Manager untuk merespons giliran lanjutan dan rujukan pelaku pronominal yang dapat diselesaikan secara eksplisit; diuji melalui unit test generator dan percakapan pipeline dua giliran. Rujukan objek tetap tidak ditebak.
- [x] Klarifikasi awal menyebut peran semantik yang belum dikenali bila frame parsial menyediakan informasi tersebut; kasus frame tanpa makna meminta pengguna menjelaskan ulang.
- [x] Pertanyaan tanpa sumber jawaban tidak diberi fakta rekaan; generator menyatakan informasi jawaban belum tersedia.
- [x] Pertahankan sapaan sebagai satu-satunya respons pembuka tetap; kategori intent sosial lainnya tidak memiliki template.
- [x] Perluas uji kesetaraan respons ke variasi sintaksis lain dan gabungan variasi sintaksis dengan konteks multi-giliran. Bukti mencakup pasangan aktif-pasif beragen eksplisit, pasangan S-P-K/K-S-P, serta K-S-P pada giliran lanjutan dengan resolusi rujukan pelaku; pasif tanpa agen dan pola lain di luar cakupan tetap dinyatakan belum didukung.
- [x] Dukung variasi posisi keterangan depan pada pola deklaratif K-S-P (contoh `Di rumah aku tidur.`) dan buktikan kesetaraan frame/respons dengan pola S-P-K (`Aku tidur di rumah.`); uji juga bentuk K-S-P pada giliran lanjutan dengan rujukan pelaku yang dapat diselesaikan Dialog Manager (contoh `Anak makan.` lalu `Di rumah dia tidur.`). Parser tidak melewati token atau menebak peran; kamus tidak diubah. CI run `46601243608` lulus.
- [x] Normalkan kapitalisasi kata pertama pada keterangan saat direalisasikan setelah predikat agar variasi S-P-K dan K-S-P menghasilkan teks respons identik; regresi generator dan pipeline lulus pada CI run `46601243608`.
- [x] Pastikan token tambahan setelah pola K-S-P tidak dinaikkan menjadi kecocokan penuh; uji batas memastikan status parsial dan tidak membentuk peran objek. CI run `46601243608` lulus.
- [x] Audit dan dukung pasangan konstruksi aktif-pasif yang dapat dipetakan secara semantik tanpa menebak pelaku: pola parser S-P-A, pemetaan agen/pasien di Semantic Interpreter, realisasi respons setara, serta uji batas pasif tanpa agen. Kamus 550 lema tidak diubah; 266 test lulus pada CI workflow run `46600469017`.
- [x] Normalkan kapitalisasi realisasi peran semantik agar perbedaan kapitalisasi posisi awal pada kalimat aktif/pasif tidak membuat respons untuk makna setara menjadi berbeda; regresi generator dan pipeline lulus, 266 test pada CI workflow run `46600469017`.
- [x] Uji independensi isi respons dari label intent dan pastikan generator tidak mengakses Knowledge Base.

**Kriteria selesai:** respons dibentuk dari frame semantik dan konteks dialog secara komposisional; tidak ada jalur dialog template per intent; klarifikasi mengacu pada kekurangan analisis yang nyata; dan sistem tidak mengarang fakta. Implementasi lama serta 17 test historisnya bukan bukti bahwa kriteria baru ini sudah selesai. **Status: Tahap 12 selesai untuk cakupan komposisional dan variasi sintaksis yang telah diuji; ini bukan klaim bahwa percakapan bebas tanpa batas sudah tercapai.**

## Tahap 13 — Antarmuka chatbot

Implementasi tersedia di `src/chatbot.py`, `src/chat_interface.py`, dan titik masuk `run_chatbot.py`. Dokumentasi penggunaan ada di `docs/CHAT_INTERFACE.md`.

- [x] Buat antarmuka input dan output sederhana berbasis terminal.
- [x] Hubungkan antarmuka dengan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Response Generator.
- [x] Tampilkan respons serta kesalahan pemrosesan dengan jelas.
- [x] Terima beberapa pesan dalam satu sesi.
- [x] Pisahkan antarmuka terminal dari logika pipeline percakapan.
- [x] Sediakan perintah `python run_chatbot.py` untuk menjalankan chatbot secara lokal; `reset` memulai konteks baru dan `keluar` mengakhiri sesi.

**Kriteria selesai:** pengguna dapat bercakap-cakap melalui antarmuka terminal sederhana. **Status: selesai; 8 test khusus Tahap 13 lulus dan seluruh 247 test lulus pada CI commit `e1e1ebc`.**

## Tahap 14 — Pengujian dan evaluasi

Implementasi evaluasi awal tersedia di `tests/test_evaluation.py` dan dokumentasi `docs/EVALUASI.md`. Korpus tetap terpisah dari kamus.

- [x] Unit test tersedia untuk modul-modul yang sudah diimplementasikan; evaluasi lintas pipeline ditambahkan.
- [x] Integration test untuk seluruh pipeline.
- [x] Kumpulan kalimat uji sehari-hari tersedia di `tests/data/kalimat_uji_pipeline.json`.
- [x] Variasi bahasa informal yang memang didukung normalizer diuji kesetaraannya.
- [x] Salah ketik dan kata yang tidak ada di kamus diuji agar tidak ditebak otomatis.
- [x] Kasus batas cakupan diuji melalui status parser dan respons chatbot; evaluasi ambiguitas pragmatis yang lebih luas masih menjadi keterbatasan.
- [x] Rekap jumlah test method berdasarkan tahap, file, total, dan snapshot CI dicatat di `docs/REKAP_PENGUJIAN.md`.
- [x] Perubahan aturan harus didukung kasus regresi, bukan tebakan.
- [x] Seluruh test dijalankan ulang melalui CI.

**Kriteria selesai:** evaluasi awal dapat dijalankan ulang dan hasilnya terdokumentasi. **Status: selesai untuk cakupan evaluasi awal; 6 test khusus Tahap 14 dan 253 test keseluruhan lulus pada CI commit `0c24e1a`.** Ambiguitas pragmatis yang kompleks, typo correction, dan pengetahuan faktual belum didukung dan tidak diklaim selesai.
## Tahap 15 — Knowledge Base dan Knowledge Retrieval

Implementasi awal tersedia di `data/knowledge_base.json`, `src/knowledge_base.py`, dan `src/knowledge_retrieval.py`. Integrasi chatbot dilakukan melalui `src/chatbot.py` dan `src/response_generator.py`; dokumentasi ada di `docs/KNOWLEDGE_BASE.md`.

- [x] Tetapkan skema data Knowledge Base untuk fakta/definisi, identitas, kategori, dan sumber.
- [x] Buat penyimpanan Knowledge Base terpisah dari `data/kamus.json`; penambahan pengetahuan tidak mengubah jumlah lema atau POS kamus.
- [x] Buat mekanisme pencarian pengetahuan berdasarkan representasi pertanyaan yang tersedia.
- [x] Tetapkan aturan relevansi dan ambang kecocokan; hasil yang tidak cukup cocok harus dinyatakan tidak ditemukan.
- [x] Pastikan setiap fakta dapat ditelusuri ke sumbernya dan sistem tidak mengarang fakta ketika sumber tidak tersedia.
- [x] Hubungkan hasil retrieval ke Response Generator tanpa mengubah tanggung jawab modul linguistik.
- [x] Uji pencarian yang berhasil, tidak ditemukan, ambigu, dan jawaban yang bersumber; uji integrasi melalui chatbot.
- [x] Dokumentasikan format penambahan, pembaruan, dan pemeliharaan pengetahuan.

**Kriteria selesai:** chatbot dapat mengambil dan menyampaikan pengetahuan yang tersedia beserta sumbernya, serta menolak mengarang jawaban ketika tidak ada hasil yang memadai. **Status: Tahap 15 selesai secara implementasi dan pengujian teknis. Knowledge Base saat ini memuat tiga record tentang proyek NLP-Chat; retrieval berbasis kata kunci dengan ambang kecocokan 0,5. Namun, berdasarkan keputusan arsitektur terbaru, Knowledge Base tidak digunakan sebagai jalur utama untuk menjawab pertanyaan atau percakapan; penggunaannya dibatasi untuk sapaan/pembuka awal. Mekanisme retrieval faktual yang sudah dibuat dipertahankan sebagai modul terpisah, tetapi tidak boleh mengambil alih respons percakapan. Sebanyak 15 test terkait Tahap 15 lulus pada CI.**
## Tahap 16 — Penghapusan Dialog Template dan Penguatan Mesin Percakapan NLP

Fokus tahap ini adalah mengganti generator template dengan mesin respons komposisional. Pertahankan kamus 550 lema dan modul linguistik yang sudah selesai; jangan mengulang atau mengubah pekerjaan tersebut tanpa temuan uji yang membenarkannya.

- [x] Audit alur `src/chatbot.py` dan `src/response_generator.py`; temuan: generator masih memilih template tetap; frame semantik dan konteks dialog belum membentuk isi respons. Laporan: `docs/AUDIT_ALUR_RESPONS.md`.
- [x] Pisahkan Knowledge Retrieval dari jalur percakapan utama; chatbot tidak mengambil jawaban pertanyaan dari Knowledge Base.
- [x] Pertahankan Knowledge Base dan Knowledge Retrieval sebagai modul terpisah, tidak dipakai sebagai mesin jawaban percakapan.
- [x] Audit Tahap 10: pastikan intent hanya menjadi sinyal fungsi ujaran dan bukan kunci pemilihan kalimat balasan; kategori sosial lama telah dihapus dari keluaran Intent Recognition dan sapaan dibatasi pada pembuka sesi.
- [x] Hapus seluruh pemetaan intent-ke-template dan fallback dialog tetap dari `src/response_generator.py`; sapaan pembuka tetap menjadi satu-satunya pengecualian.
- [x] Bangun generator respons komposisional berdasarkan frame semantik: pelaku, predikat, objek, pelengkap, keterangan, polaritas, jenis ujaran, serta hubungan antarklausa yang tersedia. Hubungan dua klausa direalisasikan melalui konjungsi dan relasi yang diberikan Semantic Interpreter.
- [x] Integrasikan konteks Dialog Manager untuk kesinambungan topik, rujukan pronominal, dan giliran lanjutan yang dapat dipastikan.
- [x] Buat klarifikasi spesifik dari unsur yang belum terurai, bukan dari satu template klarifikasi untuk semua kondisi.
- [x] Pastikan sistem membedakan penyusunan bahasa dari pengetahuan faktual; jangan menghasilkan fakta yang tidak didukung.
- [x] Perbarui `docs/RESPONSE_GENERATOR.md` agar menjelaskan arsitektur baru dan menghapus dokumentasi template sebagai perilaku yang diharapkan.
- [x] Perbarui unit dan integration test untuk menguji komposisi respons, ketergantungan konteks, variasi bentuk ujaran, hubungan antarklausa, klarifikasi spesifik, dan ketiadaan pemilihan template.
- [x] Integration test memastikan chatbot tidak mengambil jawaban percakapan dari Knowledge Base; 268 test lulus pada CI commit `94b0245` (workflow run `46594184412`).
- [x] Pastikan perubahan pemisahan Knowledge Base tidak mengubah kamus 550 lema atau POS; 268 test regresi lulus pada CI commit `94b0245` (workflow run `46594184412`).

**Kriteria selesai:** tidak ada dialog template per intent pada jalur percakapan; respons disusun dari pemahaman semantik dan konteks yang tersedia; klarifikasi terarah; fakta tidak dikarang; kamus 550 lema tetap utuh; dan seluruh regresi lulus CI. **Status: Tahap 16 selesai untuk cakupan rule-based yang telah diuji; pengujian percakapan bebas dilanjutkan pada Tahap 17.**

## Tahap 17 — Pengujian Percakapan Bebas

Pengujian ini mengukur kemampuan sistem memahami dan menanggapi percakapan baru, bukan kecocokan dengan dialog yang disimpan.

- [x] Susun korpus percakapan multi-giliran asli pada `tests/data/percakapan_bebas.json`; skema memuat teks giliran dan status parser/semantik, tanpa menyimpan teks respons atau mengambil record Knowledge Base. Struktur diuji oleh `tests/test_free_conversation.py`.
- [x] Uji variasi susunan kalimat dalam korpus melalui `Chatbot`; seluruh status parser dan semantik pada setiap giliran cocok dengan ekspektasi korpus, termasuk pola K-S-P, pertanyaan, negasi, majemuk, permintaan, dan token unknown.
- [x] Uji respons untuk pernyataan, pertanyaan lanjutan berbasis topik, tanggapan, negasi, permintaan, dan klarifikasi melalui pipeline chatbot; respons dinilai dari isi semantik yang relevan, bukan pencocokan dialog baku.
- [x] Pastikan penanda negasi pada frame semantik direalisasikan dalam teks klausa sederhana (misalnya `Aku tidak makan.` tetap memuat `tidak`), bukan hanya diberi label negatif; regresi unit dan pipeline lulus pada CI run `46602649818`.
- [x] Uji rujukan pelaku pronominal pada giliran lanjutan (termasuk K-S-P) dan kesinambungan topik pada pertanyaan berikutnya; referen `dia` diselesaikan ke `Anak`, sedangkan pertanyaan tetap memakai topik `baca` tanpa mengarang fakta.
- [x] Uji bahwa sistem membentuk respons dari frame semantik dan konteks, bukan mengambil jawaban dialog dari Knowledge Base; uji pertanyaan lanjutan di korpus serta regresi chatbot untuk pertanyaan umum/proyek memastikan jalur retrieval tidak dipanggil.
- [x] Catat hasil parser/semantik, kesinambungan konteks, kualitas respons, isolasi Knowledge Base, dan batas dukungan secara terpisah pada `docs/FREE_CONVERSATION_EVALUATION.md`.
- [x] Tambahkan regresi untuk kegagalan realisasi kapitalisasi K-S-P, hilangnya penanda negasi sederhana, serta kesetaraan hubungan antarklausa; seluruhnya lulus CI.
- [x] Perbarui `docs/REKAP_PENGUJIAN.md` berdasarkan CI terverifikasi: 278 test lulus, validasi kamus lulus, workflow run `46602835381`.

**Kriteria selesai:** kemampuan percakapan bebas dalam cakupan rule-based yang disepakati telah diuji lintas giliran; batas dukungan dan hasilnya terdokumentasi, serta seluruh regresi lulus CI. **Status: Tahap 17 selesai untuk lima sesi dan jenis interaksi yang diuji; ini bukan klaim percakapan bebas tanpa batas.**

## Tahap 18 — Pengembangan Lanjutan Kemampuan Percakapan

Tahap ini berfokus pada peningkatan kemampuan memahami dan merespons variasi percakapan Bahasa Indonesia berdasarkan pipeline NLP yang sudah ada. **Tahap ini bukan tahap rilis.** Tidak ada pembuatan versi/tag rilis. Kamus utama tetap 550 lema dan tidak boleh diubah tanpa persetujuan eksplisit.

- [x] **Audit cakupan pipeline terhadap kamus 550 lema.** Petakan lema/POS yang sudah dan belum dapat digunakan secara tepat oleh morfologi, parser, dan semantik. Catat temuan berdasarkan hasil uji; jangan mengubah data/kamus.json.
  - Hasil: laporan docs/AUDIT_CAKUPAN_PIPELINE.md mencatat distribusi 12 POS, cakupan tiap lapisan, aturan morfologi, pola parser, batas semantik/konteks, serta ketidaksesuaian dokumentasi. Kamus tidak diubah.
- [x] **Identifikasi dan lengkapi pola bahasa yang belum didukung.** Prioritaskan pola morfologi dan sintaksis yang dapat dibangun dari lema yang sudah ada; setiap pola baru harus memiliki contoh positif, negatif, dan batas dukungan.
  - Kriteria: aturan yang dipilih terdokumentasi dan memiliki unit test pipeline; sistem menolak atau menandai pola di luar cakupan tanpa menebak.
  - [x] Audit prioritas pola tanya yang dapat dibangun dari lema kamus yang sudah ada; ruang lingkup dan kasus negatif dicatat di `docs/AUDIT_POLA_BAHASA_TAHAP_18_2.md`. Audit ini belum mengubah implementasi.
  - [x] Implementasikan dan uji pertanyaan waktu `bila`, alasan `mengapa/kenapa`, cara `bagaimana`, serta lokasi/tujuan/asal `di/ke/dari mana` melalui pipeline parser dan semantik. Pertanyaan jumlah `berapa` tetap ditunda.
  - [x] Uji alur Chatbot untuk pertanyaan baru: respons harus menyebut target yang dipahami dan menyatakan informasi belum tersedia tanpa mengarang jawaban atau mengambilnya dari Knowledge Base.
  - [x] Implementasikan pertanyaan jumlah dengan `berapa` pada pola S-P-O `verba transitif + berapa + nomina`; uji kasus positif/negatif, target semantik `jumlah`, dan respons Chatbot tanpa angka rekaan atau retrieval Knowledge Base.
- [x] **Tingkatkan pemahaman semantik dan konteks antargiliran.** Gunakan temuan audit untuk memperbaiki peran semantik, rujukan, topik, atau kesinambungan konteks yang memang belum tertangani.
  - Kriteria: perilaku baru dibuktikan dengan pengujian multi-giliran; referen atau makna yang ambigu tidak dipaksakan.
  - [x] Cegah resolusi pronomina pelaku jika giliran sebelumnya memuat lebih dari satu entitas nominal eksplisit (misalnya subjek dan objek); pertahankan resolusi bila hanya ada satu kandidat yang jelas.
    - Kriteria: uji multi-giliran positif untuk satu referen, uji negatif untuk dua entitas, dan pastikan respons tidak mengganti pronomina dengan referen yang ambigu.
  - [x] Batasi rujukan pronominal pada konteks subjek yang masih berkesinambungan; jangan gunakan referen lama setelah giliran perantara yang tidak menyediakan subjek atau memutus kesinambungan.
    - Kriteria: uji bahwa referen tidak melompati giliran tanpa makna/subjek, serta uji bahwa rantai pronomina yang jelas tetap dapat berlanjut.
  - [x] Batasi pewarisan topik pada pertanyaan eliptis yang benar-benar membutuhkan konteks langsung; jangan bawa topik lama melewati pesan perantara atau menimpa topik pertanyaan lengkap.
    - Kriteria: uji pertanyaan eliptis setelah giliran perantara tanpa topik, serta pastikan pertanyaan lengkap menggunakan predikatnya sendiri meski sesi memiliki topik sebelumnya.
- [x] **Perluas korpus pengujian percakapan bebas.** Tambahkan sesi dan variasi struktur ujaran yang tidak bergantung pada teks respons baku maupun Knowledge Base.
  - Kriteria: korpus menjalankan percakapan melalui Chatbot, memeriksa status parser/semantik, konteks, dan relevansi respons; korpus tidak menjadi sumber jawaban.
  - [x] Tambahkan sesi multi-giliran untuk rujukan ambigu, rantai pronomina, putusnya kesinambungan setelah pesan perantara, dan pertanyaan lengkap/eliptis; perluas validasi status korpus bila dibutuhkan.
    - Kriteria: semua giliran dijalankan melalui Chatbot; ekspektasi parser/semantik akurat; test memeriksa perilaku konteks dan isi respons tanpa menyimpan teks respons baku atau mengambil jawaban dari Knowledge Base.
- [x] **Verifikasi generator respons tetap komposisional.** Uji variasi makna dan struktur baru agar respons dibangun dari frame semantik serta konteks, bukan template intent atau retrieval Knowledge Base.
  - Kriteria: pengujian membuktikan isi respons mengikuti frame/konteks, tidak memilih balasan dari label intent, dan tidak mengarang fakta yang tidak tersedia.
  - [x] Perluas uji kontrak generator dengan beberapa frame berbeda pada label intent yang sama, satu frame pada label intent berbeda, serta frame pertanyaan dengan konteks eliptis; pastikan tidak ada akses/retrieval Knowledge Base.
    - Kriteria: perubahan frame mengubah isi sesuai peran semantik; perubahan label intent saja tidak mengubah isi; konteks hanya memengaruhi topik saat disediakan secara sah; pertanyaan tanpa fakta tetap menyatakan informasi belum tersedia.
- [x] **Sinkronkan dokumentasi cakupan yang kedaluwarsa.** Koreksi jumlah lema pada docs/MORFOLOGI.md dan jumlah verba belum terklasifikasi pada docs/PARSER.md serta docs/REKAP_PENGUJIAN.md berdasarkan audit.
  - Kriteria: angka sesuai dengan data/kamus.json dan daftar valensi aktual di src/parser.py; tidak ada perubahan pada kamus atau aturan NLP.

**Kriteria selesai:** kemampuan tambahan yang dipilih berdasarkan audit telah diimplementasikan dan diuji melalui pipeline serta percakapan multi-giliran; seluruh regresi lulus CI; keterbatasan yang tersisa dicatat. Tahap ini tidak menetapkan target rilis dan tidak mengizinkan perubahan kamus tanpa persetujuan.

---

## Tahap 19 — Pendalaman Cakupan Valensi Verba

Tahap ini melanjutkan peningkatan kemampuan percakapan dengan meninjau verba yang belum memiliki klasifikasi valensi eksplisit pada Parser. Kamus tetap 550 lema dan tidak boleh diubah tanpa persetujuan eksplisit. Tidak ada sasaran rilis.

- [x] **Audit verba yang belum terklasifikasi valensinya.** Periksa daftar verba yang belum masuk klasifikasi transitif/ambitransitif, intransitif, atau verba berpelengkap; tentukan bukti penggunaan dari aturan linguistik dan korpus uji yang tersedia.
  - Kriteria: daftar lema diverifikasi terhadap kamus dan daftar valensi Parser; tiap lema diberi status audit (cukup bukti, perlu contoh tambahan, atau belum dapat diputuskan); tidak ada klasifikasi atau perubahan kode yang ditebak.
  - Hasil: `docs/AUDIT_VALENSI_VERBA_TAHAP_19.md` mencatat 36 lema yang belum terklasifikasi, status audit, contoh diagnostik, dan prioritas implementasi. Audit read-only; kamus dan kode tidak berubah.
- [x] **Verifikasi kandidat Batch A valensi transitif.** Uji kandidat dengan frasa objek nomina yang tersedia di kamus; bedakan transitif dan ambitransitif berdasarkan bukti pola S-P-O serta kemungkinan S-P.
  - [x] Batch A1: uji `buru`, `buang`, `gulung`, `hapus`, `hirup`, dan `hubung` melalui `parse_teks`; gunakan nomina kamus, uji pola objek dan batas S-P, serta catat kandidat yang tertunda.
    - Hasil: `buru`, `buang`, `gulung`, `hapus`, dan `hubung` lulus S-P-O melalui bentuk berimbuhan dan kontrol objek unknown; S-P juga lulus sebagai pola umum, tetapi tidak dijadikan bukti ambitransitif. `hirup` ditunda karena belum tersedia nomina objek yang cocok di kamus. CI run `46614765296`: 309 test lulus.
  - [x] Batch A2: uji `ketik`, `kejar`, `lipat`, `panjat`, `periksa`, dan `rancang` dengan kriteria pipeline yang sama.
    - Hasil: keenam lema menghasilkan S-P-O melalui `parse_teks`; `lipat`, `panjat`, `periksa`, dan `rancang` juga diuji melalui bentuk berimbuhan. Uji S-P dan kontrol objek unknown lulus.
  - [x] Batch A3: uji `susul`, `tukar`, `ucap`, `unduh`, dan `unggah` dengan kriteria pipeline yang sama.
    - Hasil: kelima lema menghasilkan S-P-O melalui bentuk berimbuhan; uji S-P dan kontrol objek unknown lulus.
  - [x] Pastikan setiap klasifikasi valensi ditopang contoh positif dan kontrol negatif; jangan menyamakan S-P yang diterima parser dengan bukti ambitransitif tanpa analisis leksikal.
  - Hasil Batch A: 16 dari 17 kandidat dapat menerima objek pada contoh pipeline dan ditambahkan ke daftar parser. `hirup` ditunda karena nomina objek yang cocok belum tersedia di kamus. Penerimaan S-P tidak dipakai untuk klaim ambitransitif.
  - Kriteria: hanya lemma yang lulus pengujian positif/negatif ditambahkan ke daftar eksplisit Parser; kandidat yang tidak terbukti tetap ditunda; tidak ada perubahan kamus.
- [x] Koreksi ekspektasi uji morfologi Batch B agar menerima label aturan gabungan prefiks dan sufiks yang memang dikembalikan analyzer; tidak mengubah aturan morfologi. CI ulang run `46615365929` lulus.
- [x] **Audit Batch B kandidat `terbang` dan `jumpa`.** Uji bentuk dasar dan bentuk turunan/berimbuhan untuk membedakan valensi lema dasar dari perubahan valensi akibat derivasi.
  - Hasil: `terbang` membentuk S-P pada bentuk dasar, tetapi `menerbangkan` dipetakan ke lemma `terbang` dan belum dapat membentuk O karena parser belum menangani perubahan valensi oleh `-kan`. `berjumpa dengan teman` membentuk S-P-K, sedangkan `jumpa teman` belum didukung sebagai O. Keduanya ditunda dari daftar valensi sederhana; perlu audit khusus valensi turunan dan variasi leksikal.
  - Kriteria: uji S-P, frasa preposisional, objek langsung, dan bentuk turunan seperti `menerbangkan`/`berjumpa`; jangan masukkan ke daftar intransitif jika pola turunan mengubah valensi atau bukti masih ambigu. Catat batas dukungan dan pertahankan kamus.
- [x] **Audit perubahan valensi akibat derivasi imbuhan.** Telaah pola yang mengubah valensi lema dasar, termasuk `terbang` → `menerbangkan` dan `jumpa`/`berjumpa`; tentukan representasi valensi berbasis bentuk turunan agar satu lema tidak dipaksa memiliki satu valensi untuk semua bentuk.
  - Kriteria: uji positif/negatif pada Morphological Analyzer dan Parser, bedakan valensi lema dasar dari valensi hasil derivasi, dan jangan mengubah kamus.
  - [x] Implementasikan kontras `terbang`/`menerbangkan`: bentuk dasar intransitif, bentuk turunan `-kan` transitif; uji aktif, pasif, dan kontrol negatif.
  - [x] Implementasikan kontras `jumpa`/`berjumpa`: bentuk dasar dapat menerima objek, bentuk `ber-` memakai konstruksi intransitif/preposisional; uji bentuk positif dan negatif.
  - [x] Pastikan daftar valensi dasar dan aturan valensi turunan tidak tumpang tindih secara keliru; jalankan seluruh regresi dan dokumentasikan hitungan baru.
  - Hasil: `terbang` dasar masuk daftar intransitif, bentuk berimbuhan `-kan` dapat menerima O dan dikenali pasif `di-...-kan`; `jumpa` dasar menerima O, sedangkan `berjumpa` tidak menerima O langsung dan memakai K preposisional. CI run `46615718845`: 312 test lulus.
- [x] **Audit 18 lema verba yang masih belum terklasifikasi setelah Batch A dan B.** Kerjakan per kelompok konstruksi agar valensi dasar, objek, pelengkap, dan modal tidak dicampur.
  - Hasil akhir Tahap 19: seluruh 18 lema sisa telah ditinjau melalui Batch C1–C4. Setelah `hirup` terbukti menerima objek `angin`, rekap valensi menjadi 139 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), dan tujuh modal dengan aturan pelengkap khusus; tidak ada lema verba tersisa tanpa kelompok aturan parser pada audit ini. Kamus tetap 550 lema.
  - [x] Batch C1: audit `ada`, `naik`, `turun`, `tinggal`, `selesai`, dan `dapat`, termasuk konstruksi eksistensial, gerak, polisemis, serta bentuk turunan.
    - [x] Tetapkan pola eksistensial terbatas `ada + FN (+ K)` tanpa menyamakannya dengan S-P-O.
    - [x] Verifikasi `naik` dan `turun` pada S-P dan S-P-K; tahan klaim valensi objek untuk frasa nomina jalur yang masih ambigu.
    - [x] Verifikasi `tinggal` dan `selesai` sebagai bentuk dasar intransitif serta bentuk turunan `-kan` yang dapat menerima objek.
    - [x] Verifikasi `dapat` pada makna memperoleh dengan objek nomina; pastikan penggunaan modal diikuti verba tidak salah dibaca sebagai O.
    - [x] Koreksi kontrol negatif Batch C1: pola S-P diterima parser secara umum, jadi gunakan objek tidak dikenal untuk menguji bahwa O tidak terbentuk; jangan menganggap predikat tanpa objek sebagai kegagalan. CI run `46617550385` lulus.

  - [x] Batch C2: audit `pikir`, `mohon`, `harap`, dan `bilang`, bedakan objek nomina dari pelengkap isi/klausa dan fungsi penanda permohonan.
    - [x] Uji `pikir`, `mohon`, `harap`, dan `bilang` dengan frasa nomina yang benar-benar tersedia di kamus sebagai calon isi/objek.
    - [x] Uji bentuk turunan berimbuhan yang dapat dipetakan ke lema, termasuk `memikirkan`, `memohon`, dan `mengharapkan`. `memohon` tidak ditambahkan sebagai bentuk terverifikasi karena belum dibuktikan pemetaan morfologinya; cakupan positif mencakup `memikirkan` dan `mengharapkan`.
    - [x] Pastikan klausa isi setelah `bahwa` tidak salah dibaca sebagai objek nomina atau S-P-O; pertahankan status sebagian jika klausa belum didukung.
    - [x] Pertahankan fungsi `mohon` sebagai penanda permohonan pada konstruksi perintah `Mohon tunggu!`.
    - [x] Sinkronkan Grammar Rules, dokumentasi Parser, audit valensi, dan rekap dengan hasil C2 setelah seluruh tes lulus. CI run `46617997843` lulus.
    - [x] Koreksi contoh C2 yang memakai `bantuan` karena lema tersebut tidak tersedia di kamus; gunakan nomina yang benar-benar ada seperti `uang` dan jangan mengubah kamus.

  - [x] Batch C3: audit `ingin`, `mau`, `bisa`, `harus`, `perlu`, `boleh`, dan `hendak` sebagai verba/modal dengan pelengkap.
    - [x] Audit pemetaan morfologi dan POS ketujuh lema langsung dari kamus; jangan mengubah kamus atau menganggap POS verba otomatis menentukan fungsi objek.
    - [x] Uji pelengkap verbal pada pola seperti `Aku ingin tidur.`, `Aku mau makan.`, `Aku bisa membaca.`, `Aku harus pergi.`, `Kamu boleh pergi.`, dan `Aku hendak pergi.`.
    - [x] Uji `perlu` dan `mau` dengan pelengkap nominal serta verbal; bedakan komplemen nomina dari objek transitif biasa jika bukti sintaksis belum cukup.
    - [x] Tambahkan kontrol negatif: predikat modal tanpa pelengkap, token unknown setelah modal, urutan kata yang salah, dan frasa yang tidak boleh dipaksakan menjadi O.
    - [x] Tentukan representasi sintaksis yang tepat untuk konstruksi modal (misalnya P kompleks dengan unsur pelengkap atau Pel) berdasarkan bukti parser; jangan menambahkan klasifikasi transitif/intransitif sederhana tanpa dasar.
    - [x] Sinkronkan Grammar Rules, dokumentasi Parser, audit valensi, test, dan rekap hanya setelah perilaku dipastikan lewat pipeline dan seluruh CI lulus.
    - [x] Koreksi regresi test umum verba belum terklasifikasi agar tujuh verba modal yang kini ditangani melalui aturan pelengkap khusus tidak lagi dianggap kandidat tanpa klasifikasi; pertahankan pemeriksaan bahwa verba lain tetap tidak otomatis menerima O.
    - Kriteria penerimaan: ketujuh lema diuji; dukungan parsial dinyatakan jujur; unknown tidak dilewati; tidak ada O palsu; kamus tetap 550 lema dan POS tidak berubah.
  - [x] Batch C4: tinjau ulang `hirup` hanya jika tersedia nomina objek kamus yang sesuai; jika tidak, pertahankan status ditunda tanpa mengubah kamus.
    - [x] Audit seluruh nomina kamus untuk kandidat objek yang wajar; prioritaskan `angin` dan `air`, dan jelaskan batas makna/contoh.
    - [x] Uji pemetaan morfologi `menghirup` ke lemma `hirup` melalui pipeline, tanpa menambah lema atau aturan morfologi khusus yang belum terbukti.
    - [x] Uji kalimat positif dengan objek nomina kamus dan kontrol negatif dengan objek unknown serta pola tanpa objek; jangan menyamakan S-P dengan bukti transitif.
    - [x] Tambahkan `hirup` ke daftar transitif hanya jika morfologi dan S-P-O terbukti pada contoh yang wajar; jika tidak, dokumentasikan alasan penundaan.
    - Kriteria penerimaan: keputusan didukung hasil CI; tidak ada O palsu; kamus tetap 550 lema dan POS tidak berubah.
  - Kriteria: setiap keputusan dibuktikan lewat pipeline dan kontrol negatif; pola eksistensial/modal/pelengkap tidak dipaksa menjadi S-P-O; kandidat tanpa bukti tetap ditunda; kamus tidak berubah.


  
**Kriteria selesai tahap audit:** laporan audit memuat daftar verba, alasan klasifikasi sementara, kekurangan bukti, serta usulan urutan implementasi. Audit tidak mengubah kamus, parser, atau aturan NLP.

---

## Kriteria penerimaan akhir

- [x] Kamus memiliki 550 entri kata dasar yang telah diperiksa (target awal 500 telah diperluas melalui batch yang disetujui).
- [x] Setiap entri memiliki tepat satu POS dari 12 kategori yang ditetapkan.
- [x] Tokenizer dan normalizer memiliki pengujian.
- [ ] Analisis leksikal dan morfologi berjalan untuk aturan yang didukung.
- [ ] Grammar rules dan parser menangani pola kalimat dasar.
- [x] Semantic interpreter menghasilkan representasi informasi untuk pola yang didukung.
- [ ] Intent recognition dan Dialog Manager terhubung sebagai pendukung pemahaman percakapan, bukan pemilih dialog template.
- [ ] Response Generator membentuk respons komposisional dari frame semantik dan konteks, tanpa pemetaan intent-ke-kalimat.
- [ ] Chatbot dapat menjalankan percakapan multi-giliran dalam cakupan rule-based yang diuji.
- [x] Knowledge Base terpisah dari kamus dan tidak menjadi mesin jawaban percakapan; retrieval faktual tetap modul terpisah.
- [x] Unit test dan integration test lulus pada CI commit `94b0245` untuk pemisahan Knowledge Base (workflow run `46594184412`); kelulusan ini tidak menandai generator komposisional selesai.
- [ ] README dan dokumentasi penggunaan tersedia.

## Urutan pengerjaan yang disarankan

Jangan langsung membuat chatbot lengkap. Kerjakan fondasinya lebih dulu:

1. Audit dan rapikan kamus.
2. Pastikan entri kamus berupa token yang sesuai dengan kemampuan tokenizer; tangani frasa multi-kata secara eksplisit.
3. Implementasikan tokenizer dan unit test.
4. Implementasikan normalizer dan unit test.
5. Lanjutkan ke lexical analyzer, lalu morphological analyzer.
6. Setelah fondasi stabil, bangun grammar rules dan parser.
7. Bangun semantic interpreter, intent recognition sebagai pendukung pemahaman, dialog manager, lalu response generator komposisional tanpa dialog template; hubungkan ke antarmuka chatbot.
8. Pertahankan Knowledge Base dan Knowledge Retrieval sebagai modul terpisah; jangan jadikan retrieval mesin jawaban percakapan.
9. Uji percakapan bebas lintas giliran, audit keterbatasan, lalu tingkatkan kemampuan NLP berdasarkan temuan uji. Rilis bukan sasaran Tahap 18.

> **Catatan:** Checklist ini adalah target pengembangan. Centang setiap pekerjaan hanya setelah implementasi dan pengujiannya benar-benar selesai.


## Koreksi rekap pengujian setelah Tahap 19 Batch C3

- [x] Perbarui snapshot CI, tabel jumlah test per tahap, daftar jumlah test per file, dan total pada `docs/REKAP_PENGUJIAN.md` berdasarkan seluruh definisi `test_*` aktual di repository.
- [x] Pisahkan penambahan test Tahap 18 dan Tahap 19 dari jumlah historis tahap pemilik agar tidak terjadi hitung ganda; pertahankan catatan historis CI sebagai riwayat, bukan snapshot terkini.
- [x] Verifikasi jumlah test method hasil hitung ulang sama dengan jumlah test yang benar-benar lulus pada GitHub Actions; 323 test lulus pada workflow run `46621270862`.
- [x] Pastikan perubahan hanya menyentuh dokumentasi; kamus, kode NLP, dan test tidak berubah.

**Kriteria selesai:** snapshot, tabel per tahap, tabel per file, penjumlahan total, dan catatan CI konsisten dengan repository serta workflow terbaru. CI kode run `46621270862` berstatus `completed / success`; validasi kamus lulus, 318 test lulus, 0 gagal. Perubahan koreksi hanya menyentuh `docs/CHECKLIST.md` dan `docs/REKAP_PENGUJIAN.md`.


- [x] Perbarui snapshot dan alokasi test method setelah Batch C3: 323 test lulus, 0 gagal pada workflow run `46621270862`.
- [x] Catat lima test baru pada rekap per tahap dan per file; jumlah file pengujian tetap 19.
