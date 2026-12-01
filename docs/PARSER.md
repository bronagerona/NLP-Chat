# Parser — Tahap 8

## Tujuan

Parser mengubah keluaran Morphological Analyzer menjadi struktur fungsi sintaksis berdasarkan aturan tertulis di `docs/GRAMMAR_RULES.md`. Parser tidak mengubah kamus, POS, atau lemma.

## Antarmuka

- `parse(hasil_morfologi)`: menerima urutan hasil Morphological Analyzer.
- `parse_teks(teks, kamus)`: menjalankan tokenizer, normalizer, lexical analyzer, morphological analyzer, lalu parser.

Hasil memiliki:
- `status`: `cocok`, `sebagian`, atau `tidak_cocok`.
- `pola`: pola yang cocok penuh, atau `null` jika tidak ada.
- `jenis_kalimat`: `deklaratif`, jenis pertanyaan, atau jenis perintah yang didukung.
- `unsur`: daftar S/P/O/Pel/K, masing-masing berisi token dan lemma.
- `alasan`: keterangan kegagalan atau `null` jika cocok.

## Cakupan implementasi awal

- S berupa satu pronomina/nomina, dengan penunjuk setelah nomina.
- P berupa verba/adjektiva; `tidak`, `tak`, dan `belum` dapat menjadi bagian P.
- S-P.
- S-P-O hanya untuk verba dalam daftar transitif eksplisit di `src/parser.py`, antara lain `baca`, `bawa`, `lihat`, `dengar`, `tulis`, `beli`, `ambil`, `buka`, `cari`, `buat`, `masak`, `makan`, `minum`, `terima`, `jawab`, `tunggu`, `kenal`, `ingat`, `lupa`, `coba`, `ganti`, `minta`, `tolak`, `punya`, `suka`, `cinta`, `benci`, `ajak`, `undang`, `panggil`, `tanya`, `ikut`, `sebut`, `catat`, `simpan`, `gosok`, `cicip`, `kunyah`, `telan`, `korek`, dan `bangun`, dan `parkir`. Sebagian verba bersifat ambitransitif: dapat muncul tanpa objek maupun dengan objek, misalnya `makan`, `minum`, `bangun`, dan `parkir`; `parkir` diuji pada pola `Dia parkir mobil.`, `Dia parkir di rumah.`, dan `Dia memarkir mobil.`.
- S-P-K dengan adverbia atau frasa preposisional.
- S-P-Pel untuk pola verba `jadi` + nomina.
- Valensi verba ditetapkan secara eksplisit: daftar transitif dapat menerima O; daftar intransitif seperti `pergi`, `datang`, `pulang`, `tidur`, `duduk`, `lari`, `masuk`, `keluar`, `istirahat`, `jalan`, `mandi`, `hidup`, `mati`, `belok`, `pindah`, `setuju`, `kembali`, `kumpul`, `bicara`, dan `tari` tidak menerima O langsung pada cakupan ini.
- `nyanyi` diklasifikasikan sebagai verba ambitransitif: dapat membentuk S-P (`Aku menyanyi.`) dan S-P-O (`Aku menyanyikan lagu.`). Morphological Analyzer memetakan `menyanyi` dan `menyanyikan` ke lemma `nyanyi`; untuk dasar berawalan `ny-`, kandidat pemulihan `ny` diuji sebelum peluluhan `s` dan tetap wajib cocok dengan kamus.
- `main` diklasifikasikan sebagai verba ambitransitif: dapat membentuk S-P (`Aku bermain.`) dan S-P-O (`Aku bermain bola.`); bentuk `mempermainkan orang` juga diuji melalui pipeline dan dipetakan ke lemma `main`.

Verba yang belum tercantum dalam daftar valensi tidak otomatis diberi O; sisa nomina dilaporkan sebagai kecocokan sebagian. Pada audit setelah Tahap 19 Batch C4, 139 lema diklasifikasikan dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi` dan `ada` eksistensial), serta tujuh modal yang memakai aturan pelengkap khusus. Tidak ada lema verba kamus yang tersisa tanpa kelompok aturan parser dalam audit ini. Lema yang belum terklasifikasi sengaja tidak diberi valensi berdasarkan tebakan; pengujian memastikan token objek yang tidak dikenal tidak otomatis membentuk O. Uji otomatis memeriksa seluruh anggota kedua daftar, memastikan semua lemma ber-POS verba dalam kamus, dan memastikan kedua daftar tidak tumpang tindih.
- `jadi` tetap memiliki pola pelengkap nominal, bukan pola objek.
- S-P-O-K.
- K-S-P deklaratif dengan satu keterangan sederhana di depan, misalnya `Di rumah aku tidur.`; hanya jika diikuti S dan P yang dikenali dan tidak ada unsur tambahan setelah P.
- Tanda baca di akhir kalimat diabaikan dari unsur sintaksis; tanda seru mengaktifkan pengenalan pola perintah.
- Perintah langsung di awal: `Baca buku!` (P-O); subjek orang kedua dianggap tersirat.
- Larangan: `Jangan makan!` (P).
- Permintaan: `Tolong baca buku!` (P-O).
- Permohonan: `Mohon tunggu!` (P).
- Ajakan: `Ayo pergi!` (P).
- Pada pola perintah, penanda `jangan`, `tolong`, `mohon`, dan `ayo` dikelompokkan bersama predikat untuk menjaga label fungsi yang tersedia; POS kamus tidak diubah.
- Kalimat majemuk setara dua klausa: `dan`, `atau`, dan `tetapi`; masing-masing klausa harus cocok dengan pola sederhana yang sudah didukung.
- Kalimat majemuk bertingkat sebab: klausa utama diikuti `karena` dan klausa sebab; koma opsional hanya boleh tepat sebelum `karena` pada cakupan awal.
- Pada kalimat majemuk setara, koma opsional hanya boleh tepat sebelum konjungsi; koma di dalam klausa atau setelah konjungsi membuat hasil tidak cocok penuh.
- Kalimat majemuk bertingkat syarat: `jika` atau `kalau` di awal, diikuti klausa syarat, koma, lalu klausa utama.
- Hasil majemuk memakai pola `MAJEMUK` dan menyimpan analisis tiap klausa pada properti `klausa`; konjungsi dan hubungan antarklausa dicatat terpisah dari fungsi S/P/O/Pel/K.
- Token `unknown` tidak dilewati atau ditebak.

## Pertanyaan jumlah

Parser mendukung pertanyaan jumlah dengan pola S-P-O ketika verba transitif diikuti frasa objek `berapa + nomina`, misalnya `Kamu punya berapa buku?`. Penanda `berapa` harus langsung mendahului nomina yang dikenali dan pola ditandai sebagai `pertanyaan_jumlah`. Frasa tersebut tidak diterima setelah verba intransitif.

## Konstruksi pasif yang didukung

Parser mengenali pola pasif beragen eksplisit `S-P-A`, misalnya `Surat ditulis oleh aku.`. Predikat harus dikenali Morphological Analyzer sebagai bentuk berprefiks `di-` dengan lemma verba transitif yang tersedia. Frasa `oleh + nomina/pronomina` disimpan sebagai unsur `A` (agen), dan hasil parser diberi penanda `suara: pasif`.

Pasif tanpa agen eksplisit, misalnya `Surat ditulis.`, menghasilkan status `sebagian`; parser tidak menyamakan pasien dengan pelaku. Bentuk lain di luar pola tersebut belum diklaim didukung.

## Belum didukung

Pertanyaan dengan kata tanya selain pola subjek `siapa`, objek `apa`, waktu yang didukung, alasan/cara/lokasi/tujuan/asal, serta jumlah pada pola S-P-O `berapa + nomina`; perintah di luar lima pola di atas; kalimat majemuk dengan lebih dari satu konjungsi, klausa eliptis, dan bentuk di luar pola yang didukung; negasi ganda, negator di posisi yang salah, dan konstruksi di luar pola yang ditetapkan, frasa nominal kompleks, inversi selain pola K-S-P yang disebutkan, elipsis, dan penentuan objek untuk verba di luar daftar transitif eksplisit belum didukung oleh parser awal. Verba yang dapat bersifat ambitransitif dicatat dalam daftar transitif karena dapat menerima objek, tetapi tetap boleh membentuk S-P tanpa objek. Kecocokan parsial dilaporkan sebagai `sebagian`, bukan dipaksakan menjadi cocok penuh.

Negasi nominal sederhana `bukan + nomina` didukung hanya sebagai predikat akhir, misalnya `Dia bukan guru.`. `tidak` dan `tak` didukung sebelum predikat verbal/adjektival; `belum` juga didukung sebelum predikat. `jangan` hanya didukung sebagai penanda larangan dalam pola perintah bertanda seru. Negasi ganda dan posisi negator yang tidak sesuai ditolak sebagai kecocokan penuh. 

Daftar verba transitif adalah aturan valensi sintaksis pada parser, bukan entri atau daftar kata turunan di kamus. Cakupannya akan diperluas hanya melalui aturan yang terdokumentasi dan pengujian.


## Korpus pengujian pipeline

Kumpulan kalimat lintas modul disimpan terpisah dari kamus di `tests/data/kalimat_uji_pipeline.json` dan dijalankan oleh `tests/test_pipeline_corpus.py`. Cakupan serta cara menjalankannya dijelaskan di `docs/KORPUS_UJI.md`. Korpus menguji keluaran pipeline, termasuk bentuk berimbuhan yang dipetakan ke lemma kamus dan token tidak dikenal yang tidak boleh ditebak.


## Pertanyaan tambahan — Tahap 18.2

Parser mendukung kata tanya awal `bila` (waktu), `mengapa`/`kenapa` (alasan), `bagaimana` (cara), serta frasa `di mana` (lokasi), `ke mana` (tujuan), dan `dari mana` (asal), jika diikuti klausa sederhana S-P yang lengkap. Kata/frasa tanya menjadi unsur K dan jenis pertanyaan disimpan secara eksplisit. Klausa inti yang tidak lengkap tetap berstatus `sebagian`. Pertanyaan jumlah dengan `berapa`, kata tanya di akhir, inversi, dan elipsis belum didukung.


### Penambahan valensi — Tahap 19 Batch A1

Lima lemma `buru`, `buang`, `gulung`, `hapus`, dan `hubung` ditambahkan ke daftar verba yang dapat menerima objek setelah pengujian pipeline bentuk berimbuhan: `memburu orang`, `membuang barang`, `menggulung baju`, `menghapus nama`, dan `menghubungi teman`. Masing-masing menghasilkan pola S-P-O dan lemma yang benar. Kontrol objek unknown menghasilkan status sebagian dan tidak membentuk O.

Parser juga menerima pola S-P tanpa objek untuk contoh-contoh tersebut karena S-P merupakan pola umum. Hal ini tidak dipakai sebagai bukti ambitransitif; klasifikasi yang dibuktikan di sini hanya kemampuan menerima objek. `hirup` ditunda karena belum ada nomina objek yang sesuai di kamus. CI run `46614765296`: 309 test lulus.


### Penambahan valensi — Tahap 19 Batch A

Setelah pengujian positif/negatif melalui `parse_teks`, 16 kandidat ditambahkan ke daftar verba yang dapat menerima O: `buru`, `buang`, `gulung`, `hapus`, `hubung`, `ketik`, `kejar`, `lipat`, `panjat`, `periksa`, `rancang`, `susul`, `tukar`, `ucap`, `unduh`, dan `unggah`. `hirup` ditunda karena nomina objek yang cocok belum tersedia di kamus.

Pengujian mencakup bentuk lema dan bentuk berimbuhan yang didukung Morphological Analyzer, pola S-P-O, pola S-P tanpa objek, serta kontrol objek unknown. S-P tidak dipakai sebagai bukti ambitransitif karena pola S-P tersedia secara umum. Setelah Batch A: 132 verba tercantum sebagai transitif/ambitransitif yang dapat menerima O, 24 intransitif, satu konstruksi khusus `jadi`, dan 20 belum terklasifikasi. CI run `46615034517`: 311 test lulus.


### Batas valensi turunan — Tahap 19 Batch B

Valensi tidak selalu aman ditetapkan hanya dari lemma dasar. Uji `Dia terbang.` menghasilkan S-P, tetapi `menerbangkan` dipetakan ke lemma `terbang` dengan sufiks `-kan` dan bentuk berobjek masih berstatus sebagian. Uji `Aku berjumpa dengan teman.` menghasilkan S-P-K, sedangkan `Aku jumpa teman.` belum didukung sebagai O. Karena itu `terbang` dan `jumpa` tetap belum diklasifikasikan dalam daftar valensi sederhana sampai parser dapat membedakan valensi bentuk turunan/imbuhan dari valensi lema dasar.


### Valensi berbasis bentuk turunan

Parser tidak hanya melihat lemma untuk dua pola yang telah diuji:

- `terbang` dasar adalah intransitif. Jika hasil morfologi memuat sufiks `-kan`, bentuknya dapat mengambil O (`menerbangkan orang`); bentuk pasif `diterbangkan oleh aku` juga dikenali.
- `jumpa` dasar dapat mengambil O (`Aku jumpa teman.`), tetapi bentuk dengan prefiks `ber-` (`Aku berjumpa dengan teman.`) memakai konstruksi intransitif dengan K preposisional dan tidak menerima O langsung.

Aturan ini eksplisit dan terbatas pada dua lema tersebut. Tidak ada generalisasi otomatis untuk verba lain. Jumlah terbaru: 133 transitif/ambitransitif, 25 intransitif, satu pola khusus `jadi`, 18 belum terklasifikasi; kamus tetap 550 lema.


### Tahap 19 Batch C1 — valensi dan konstruksi khusus

- `ada` memiliki konstruksi eksistensial terbatas `ada + FN (+ K)` dengan pola P-S/P-S-K.
- `naik` dan `turun` diuji pada S-P dan S-P-K; NP jalur seperti `tangga` belum dipaksakan menjadi O.
- `tinggal` dan `selesai` adalah intransitif pada bentuk dasar, sedangkan bentuk turunan bersufiks `-kan` dapat mengambil O dan dikenali dalam pola pasif yang diuji.
- `dapat` dapat mengambil O pada makna memperoleh; penggunaan modal `dapat + verba` tetap belum didukung dan tidak membentuk O.
- Setelah C1: 134 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), dan 12 belum terklasifikasi. Kamus tetap 550 lema.
- CI run [46617550385](https://github.com/bronagerona/NLP-Chat/actions/runs/46617550385): 316 test lulus, 0 gagal.


### Tahap 19 Batch C2 — verba isi nominal

Lema `pikir`, `mohon`, `harap`, dan `bilang` kini dapat menerima frasa nomina isi/objek yang dikenali kamus. Uji bentuk turunan `memikirkan` dan `mengharapkan` juga berhasil dipetakan ke lemma masing-masing. `Mohon tunggu!` tetap dikenali sebagai perintah jenis permohonan. Klausa isi setelah `bahwa` masih di luar cakupan dan harus berstatus sebagian, bukan O nominal. Hitungan terbaru: 138 verba dapat menerima O, 29 intransitif, dua konstruksi khusus, dan 8 belum terklasifikasi. Kamus tetap 550 lema.


### Tahap 19 Batch C3 — verba modal dan pelengkap

Tujuh lema `ingin`, `mau`, `bisa`, `harus`, `perlu`, `boleh`, dan `hendak` ditangani melalui aturan pelengkap modal khusus, bukan dimasukkan ke daftar transitif atau intransitif sederhana.

- Pelengkap verbal didukung untuk ketujuh modal, misalnya `Aku ingin tidur.`, `Aku bisa membaca.`, dan `Aku harus pergi.`.
- Pelengkap nominal dibatasi pada `ingin`, `mau`, dan `perlu`, misalnya `Aku mau buku.` dan `Aku perlu buku.`.
- Struktur direpresentasikan sebagai S-P-Pel. Pelengkap verbal tetap bertipe verba; Semantic Interpreter menandainya sebagai `pelengkap_verbal`, bukan entitas nominal atau objek.
- Modal tanpa pelengkap yang didukung, modal diikuti token unknown, dan konstruksi yang tidak cocok tetap parsial. Tidak ada O otomatis.
- Negasi sebelum modal tetap menjadi bagian P, misalnya `Aku tidak bisa membaca.`.

Setelah C3: 138 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), tujuh modal dengan aturan pelengkap khusus, dan satu lema belum terklasifikasi (`hirup`). Kamus tetap 550 lema. CI run [46621270862](https://github.com/bronagerona/NLP-Chat/actions/runs/46621270862): 323 test lulus, 0 gagal.


### Tahap 19 Batch C3 — verba modal

Tujuh verba modal `ingin`, `mau`, `bisa`, `harus`, `perlu`, `boleh`, dan `hendak` memakai aturan pelengkap khusus, bukan daftar transitif/intransitif. Pelengkap verbal ketujuh modal dan pelengkap nominal untuk `ingin`, `mau`, serta `perlu` diuji sebagai S-P-Pel. Pelengkap verbal tetap bertipe verba; token unknown atau modal tanpa pelengkap yang dikenali tidak dipaksa menjadi cocok penuh atau O. Negasi `tidak` sebelum modal tetap menjadi bagian P. Cakupan ini terbatas pada pola yang diuji.

### Tahap 19 Batch C4 — valensi `hirup`

Lema `hirup` ditambahkan ke daftar verba yang dapat menerima O setelah `Aku hirup angin.` dan `Aku menghirup angin.` menghasilkan S-P-O. Bentuk `menghirup` dipetakan oleh Morphological Analyzer ke lemma `hirup`. Kontrol `Aku menghirup xyz.` tetap sebagian tanpa O, sedangkan `Aku menghirup.` hanya menghasilkan S-P. Kamus tetap 550 lema. Setelah C4, 139 verba dapat menerima O, 29 intransitif, dua konstruksi khusus, dan tujuh modal dengan aturan pelengkap khusus. CI run [46622075571](https://github.com/bronagerona/NLP-Chat/actions/runs/46622075571): 326 test lulus, 0 gagal.
