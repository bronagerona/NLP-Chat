# Audit Valensi Verba yang Belum Terklasifikasi — Tahap 19

## Tujuan dan batas

Audit ini memeriksa verba ber-POS `verba` dalam `data/kamus.json` yang belum tercantum dalam daftar `_VERBA_TRANSITIF_DASAR`, `_VERBA_INTRANSITIF_DASAR`, atau kelompok aturan khusus konstruksi/pelengkap di `src/parser.py` (termasuk `jadi`, `ada`, dan verba modal).

Audit bersifat read-only terhadap kamus dan kode. Label di bawah adalah **kandidat analisis**, bukan perubahan valensi yang sudah diterapkan. Contoh kalimat merupakan usulan diagnostik untuk pengujian berikutnya, bukan bukti bahwa parser saat ini sudah mendukungnya.

## Hasil hitung ulang

- Jumlah lema POS verba dalam kamus: **177**
- Transitif/ambitransitif yang tercantum setelah Batch C4: **139**
- Intransitif yang sudah tercantum setelah Batch C3: **29**
- Konstruksi khusus yang ditangani terpisah: **2** (`jadi`, `ada` eksistensial)
- Belum terklasifikasi setelah Batch C4: **0**

Jumlah diverifikasi dengan membaca kamus dan menghitung selisih terhadap kedua set valensi Parser serta aturan `jadi`. Tidak ada perubahan pada 550 lema atau POS.

## Daftar 36 lema dan status audit awal

| Lema | Status audit | Catatan dan contoh diagnostik |
|---|---|---|
| `buru` | Terverifikasi transitif pada cakupan parser | `Aku memburu orang.` dipetakan ke lemma `buru` dan menghasilkan S-P-O pada pipeline. |
| `buang` | Terverifikasi transitif pada cakupan parser | `Aku membuang barang.` dipetakan ke lemma `buang` dan menghasilkan S-P-O pada pipeline. |
| `gulung` | Terverifikasi transitif pada cakupan parser | `Aku menggulung baju.` dipetakan ke lemma `gulung` dan menghasilkan S-P-O pada pipeline. |
| `hapus` | Terverifikasi transitif pada cakupan parser | `Aku menghapus nama.` dipetakan ke lemma `hapus` dan menghasilkan S-P-O pada pipeline. |
| `hirup` | Terverifikasi menerima objek | `Aku hirup angin.` dan `Aku menghirup angin.` menghasilkan S-P-O; bentuk berimbuhan dipetakan ke lemma `hirup`. `angin` tersedia sebagai nomina kamus. |
| `hubung` | Terverifikasi transitif pada cakupan parser | `Aku menghubungi teman.` dipetakan melalui prefiks dan sufiks ke lemma `hubung`, lalu menghasilkan S-P-O. |
| `ketik` | Terverifikasi menerima objek | `Aku ketik nama.` menghasilkan S-P-O melalui `parse_teks`. |
| `kejar` | Terverifikasi menerima objek | `Anak kejar bola.` menghasilkan S-P-O melalui `parse_teks`. |
| `lipat` | Terverifikasi menerima objek | `Aku melipat baju.` dipetakan ke lemma `lipat` dan menghasilkan S-P-O. |
| `panjat` | Terverifikasi menerima objek | `Aku memanjat pohon.` dipetakan ke lemma `panjat` dan menghasilkan S-P-O. |
| `periksa` | Terverifikasi menerima objek | `Guru memeriksa buku.` dipetakan ke lemma `periksa` dan menghasilkan S-P-O. |
| `rancang` | Terverifikasi menerima objek | `Aku merancang rumah.` dipetakan ke lemma `rancang` dan menghasilkan S-P-O. |
| `susul` | Terverifikasi menerima objek | `Aku menyusul teman.` dipetakan ke lemma `susul` dan menghasilkan S-P-O. |
| `tukar` | Terverifikasi menerima objek | `Aku menukar buku.` dipetakan ke lemma `tukar` dan menghasilkan S-P-O. |
| `ucap` | Terverifikasi menerima objek | `Aku mengucap nama.` dipetakan ke lemma `ucap` dan menghasilkan S-P-O. |
| `unduh` | Terverifikasi menerima objek | `Aku mengunduh buku.` dipetakan ke lemma `unduh` dan menghasilkan S-P-O. |
| `unggah` | Terverifikasi menerima objek | `Aku mengunggah surat.` dipetakan ke lemma `unggah` dan menghasilkan S-P-O. |
| `bilang` | Terverifikasi menerima objek isi nominal; klausa isi belum didukung | `Aku bilang nama.` menghasilkan S-P-O; klausa setelah `bahwa` tetap sebagian. |
| `jumpa` | Terverifikasi: dasar transitif, bentuk `ber-` intransitif | `Aku jumpa teman.` menghasilkan S-P-O; `Aku berjumpa dengan teman.` menghasilkan S-P-K dan `Aku berjumpa teman.` tidak membentuk O. |
| `terbang` | Terverifikasi: dasar intransitif, turunan `-kan` transitif | `Dia terbang.` menghasilkan S-P; `Aku menerbangkan orang.` menghasilkan S-P-O; `Orang diterbangkan oleh aku.` menghasilkan pasif S-P-A. |
| `ada` | Terverifikasi sebagai konstruksi eksistensial khusus | `Ada buku.` → P-S; `Ada buku di meja.` → P-S-K. Tidak diperlakukan sebagai S-P-O. |
| `naik` | Bentuk dasar intransitif pada cakupan teruji | `Aku naik.` → S-P; `Aku naik ke rumah.` → S-P-K. `Aku naik tangga.` masih sebagian; NP jalur tidak dipaksakan menjadi O. |
| `turun` | Bentuk dasar intransitif pada cakupan teruji | `Aku turun.` → S-P; `Aku turun ke rumah.` → S-P-K. `Aku turun tangga.` masih sebagian; NP jalur tidak dipaksakan menjadi O. |
| `tinggal` | Bentuk dasar intransitif; turunan `-kan` transitif | `Aku tinggal di rumah.` → S-P-K; `Aku meninggalkan rumah.` → S-P-O; pasif `Rumah ditinggalkan oleh aku.` → S-P-A. |
| `pikir` | Terverifikasi menerima objek nominal; klausa isi belum didukung | `Aku pikir masalah.` dan `Aku memikirkan masalah.` menghasilkan S-P-O; klausa setelah `bahwa` tetap sebagian. |
| `selesai` | Bentuk dasar intransitif; turunan `-kan` transitif | `Kerja selesai.` → S-P; `Aku menyelesaikan kerja.` → S-P-O; pasif `Kerja diselesaikan oleh aku.` → S-P-A. |
| `dapat` | Transitif pada makna memperoleh; modal masih terbatas | `Aku dapat uang.` dan `Aku mendapat uang.` → S-P-O. `Aku dapat tidur.` belum didukung sebagai konstruksi modal dan tidak membentuk O. |
| `mohon` | Terverifikasi menerima objek nominal; juga penanda permohonan | `Aku mohon uang.` menghasilkan S-P-O; `Mohon tunggu!` tetap dikenali sebagai perintah jenis permohonan. |
| `harap` | Terverifikasi menerima objek nominal; klausa isi belum didukung | `Aku harap uang.` dan `Aku mengharapkan uang.` menghasilkan S-P-O; klausa setelah `bahwa` tetap sebagian. |
| `ingin` | Verba modal/komplemen | Memerlukan pola pelengkap nominal atau klausa verbal: `Aku ingin tidur.`; bukan objek transitif biasa secara otomatis. |
| `mau` | Verba modal/komplemen | Mirip `ingin`; uji `Aku mau makan.` dan `Aku mau buku.`. |
| `bisa` | Modal kemampuan | Umumnya diikuti predikat/komplemen: `Aku bisa membaca.`; perlu aturan predikat bantu. |
| `harus` | Modal kewajiban | Umumnya diikuti predikat/komplemen: `Aku harus pergi.`; bukan objek langsung. |
| `perlu` | Modal/kebutuhan | Dapat diikuti nomina atau predikat: `Aku perlu buku.` / `Aku perlu tidur.`; memerlukan analisis fungsi komplemen. |
| `boleh` | Modal izin | Umumnya diikuti predikat/komplemen: `Kamu boleh pergi.`. |
| `hendak` | Modal/kehendak | Umumnya diikuti predikat/komplemen: `Aku hendak pergi.`. |

## Prioritas implementasi yang diusulkan

1. **Batch A — verba dengan kandidat objek nomina yang relatif jelas:** `buru`, `buang`, `gulung`, `hapus`, `hirup`, `hubung`, `ketik`, `kejar`, `lipat`, `panjat`, `periksa`, `rancang`, `susul`, `tukar`, `ucap`, `unduh`, `unggah`. Setiap lemma tetap harus lulus uji S-P dan S-P-O/negatif sesuai perilaku yang ditetapkan; daftar tidak boleh ditambah hanya dari dugaan.
2. **Batch B — kandidat intransitif:** `terbang` dan `jumpa`, setelah contoh frasa preposisional dan penolakan objek langsung dibuktikan.
3. **Tunda pola khusus:** `ada`, `naik`, `turun`, `tinggal`, `pikir`, `selesai`, `dapat`, `mohon`, `harap`, `bilang`, serta tujuh verba modal `ingin`, `mau`, `bisa`, `harus`, `perlu`, `boleh`, `hendak`. Kelompok ini memerlukan pemisahan makna, komplemen klausa, konstruksi eksistensial, atau perilaku turunan; jangan dimasukkan ke daftar valensi sederhana secara otomatis.

## Kesimpulan

Dari 36 lema yang belum terklasifikasi, 17 merupakan kandidat awal transitif dengan objek nomina yang relatif jelas, dua kandidat awal intransitif, satu memerlukan pola eksistensial, dan 16 memerlukan audit pola/komplemen lebih lanjut (termasuk `bilang`). Klasifikasi ini masih berupa prioritas kerja. Tidak ada perubahan kamus, parser, grammar, semantik, atau test dalam audit ini.


## Hasil verifikasi Batch A1

Lima lema berhasil dibuktikan menerima objek melalui `parse_teks` dan bentuk berimbuhan yang dipetakan oleh Morphological Analyzer:

| Lema | Contoh pipeline | Hasil |
|---|---|---|
| `buru` | `Aku memburu orang.` | S-P-O |
| `buang` | `Aku membuang barang.` | S-P-O |
| `gulung` | `Aku menggulung baju.` | S-P-O |
| `hapus` | `Aku menghapus nama.` | S-P-O |
| `hubung` | `Aku menghubungi teman.` | S-P-O |

Setiap contoh juga diuji tanpa objek (diterima sebagai pola S-P umum) dan dengan objek `xyz` yang tidak dikenal (hasil sebagian, tanpa O). Karena parser secara umum mengizinkan predikat tanpa objek, hasil S-P tersebut **tidak cukup untuk menyebut verba ambitransitif**. Klasifikasi yang dicatat hanya bahwa kelima lema dapat menerima objek pada contoh yang diuji.

CI run [46614765296](https://github.com/bronagerona/NLP-Chat/actions/runs/46614765296) lulus dengan 309 test. Jumlah daftar parser setelah Batch A1: 121 transitif/ambitransitif yang dapat menerima O, 24 intransitif, satu konstruksi khusus `jadi`, dan 31 lema belum terklasifikasi. `hirup` tetap ditunda sampai tersedia nomina objek yang cocok di kamus. Kamus tidak diubah.


## Hasil verifikasi Batch A2 dan A3

Batch A2 membuktikan bahwa `ketik`, `kejar`, `lipat`, `panjat`, `periksa`, dan `rancang` menerima objek pada contoh yang diuji. Bentuk berimbuhan `melipat`, `memanjat`, `memeriksa`, dan `merancang` dipetakan ke lemma dengan benar; `ketik` dan `kejar` diuji menggunakan bentuk lema langsung.

Batch A3 membuktikan bahwa `susul`, `tukar`, `ucap`, `unduh`, dan `unggah` menerima objek melalui bentuk berimbuhan `menyusul`, `menukar`, `mengucap`, `mengunduh`, dan `mengunggah`.

Setiap kandidat diuji dengan objek kamus, tanpa objek (S-P umum), dan objek unknown. Objek unknown tidak membentuk O. S-P tidak dipakai sebagai bukti ambitransitif. Total Batch A: 16 kandidat ditambahkan ke daftar verba yang menerima objek; `hirup` tetap ditunda karena tidak ada objek yang cocok di kamus. Setelah Batch A, daftar Parser memuat 132 transitif/ambitransitif yang menerima O, 24 intransitif, satu konstruksi khusus `jadi`, dan 20 belum terklasifikasi. CI run [46615034517](https://github.com/bronagerona/NLP-Chat/actions/runs/46615034517) sukses: 311 test, 0 gagal. Kamus tidak berubah.


## Hasil audit Batch B

Pengujian diagnostik menunjukkan dua kandidat ini tidak aman dimasukkan begitu saja ke daftar intransitif berbasis lemma:

- `terbang`: `Dia terbang.` menghasilkan S-P. Bentuk turunan `menerbangkan` dipetakan Morphological Analyzer ke lemma `terbang` dengan sufiks `-kan`, tetapi Parser belum mengizinkan O untuk lemma tersebut. Ini menunjukkan perubahan valensi akibat derivasi perlu direpresentasikan terpisah dari valensi lema dasar.
- `jumpa`: `Aku berjumpa dengan teman.` menghasilkan S-P-K, sedangkan `Aku jumpa teman.` belum didukung sebagai S-P-O. Bentuk ber- dan penggunaan dasar memerlukan pemisahan analisis yang lebih teliti.

Keduanya **ditunda**, bukan diklasifikasikan intransitif. Tidak ada perubahan daftar valensi Parser atau kamus. Test diagnostik lulus pada CI run [46615365929](https://github.com/bronagerona/NLP-Chat/actions/runs/46615365929): 312 test. Run awal [46615292706](https://github.com/bronagerona/NLP-Chat/actions/runs/46615292706) gagal hanya karena assertion test mengharapkan label sufiks persis, sementara analyzer mengembalikan label gabungan prefiks+sufiks; ekspektasi diperbaiki tanpa mengubah aturan morfologi.


## Implementasi valensi turunan — `terbang` dan `jumpa`

Parser kini membedakan valensi bentuk morfologis, bukan hanya lemma:

- `terbang` dasar diklasifikasikan intransitif. Bentuk turunan dengan sufiks `-kan` seperti `menerbangkan` dapat mengambil O; bentuk pasif `diterbangkan oleh ...` dikenali sebagai S-P-A. Bentuk dasar `terbang` tidak menerima O langsung.
- `jumpa` dasar diklasifikasikan dapat menerima O (`Aku jumpa teman.`). Bentuk dengan prefiks `ber-` seperti `berjumpa` tidak menerima O langsung dan menggunakan keterangan preposisional (`Aku berjumpa dengan teman.`).

Aturan dibatasi pada dua kontras yang diuji; tidak digeneralisasi ke semua lema atau semua sufiks. Setelah perubahan: 133 verba transitif/ambitransitif yang dapat menerima O, 25 intransitif, satu konstruksi khusus `jadi`, dan 18 belum terklasifikasi. Kamus tetap 550 lema. CI run [46615718845](https://github.com/bronagerona/NLP-Chat/actions/runs/46615718845) sukses: 312 test, 0 gagal.


## Hasil verifikasi Batch C1

Batch C1 memverifikasi enam lema tanpa memaksakan pola yang belum terbukti:

- `ada`: dibuat pola eksistensial terbatas `ada + frasa nominal (+ keterangan)`, menghasilkan P-S atau P-S-K. Ini konstruksi khusus, bukan valensi objek biasa.
- `naik` dan `turun`: bentuk dasar diuji sebagai S-P dan S-P-K dengan frasa preposisional. Frasa nomina jalur `tangga` masih berstatus sebagian; belum dinyatakan sebagai objek langsung.
- `tinggal` dan `selesai`: bentuk dasar dimasukkan ke daftar intransitif. Bentuk turunan bersufiks `-kan` (`meninggalkan`, `menyelesaikan`) dapat menerima O; bentuk pasif `ditinggalkan` dan `diselesaikan` dengan agen eksplisit juga dikenali.
- `dapat`: dimasukkan ke daftar yang dapat menerima O pada makna memperoleh (`dapat uang`, `mendapat uang`). Penggunaan modal `dapat + verba` tetap belum didukung dan tidak diperlakukan sebagai objek.

Kontrol negatif menggunakan objek unknown, bukan predikat tanpa objek, karena parser memang menerima pola S-P secara umum. CI run [46617550385](https://github.com/bronagerona/NLP-Chat/actions/runs/46617550385) lulus: 316 test, 0 gagal. Hitungan terbaru: 134 verba yang dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), dan 12 belum terklasifikasi. Kamus tetap 550 lema tanpa perubahan.


## Hasil verifikasi Batch C2

Empat lema berikut terbukti dapat menerima frasa nomina isi/objek yang tersedia di kamus:

- `pikir`: `Aku pikir masalah.` dan bentuk turunan `Aku memikirkan masalah.` menghasilkan S-P-O.
- `harap`: `Aku harap uang.` dan `Aku mengharapkan uang.` menghasilkan S-P-O.
- `mohon`: `Aku mohon uang.` menghasilkan S-P-O; fungsi khusus `Mohon tunggu!` sebagai perintah jenis permohonan tetap berjalan.
- `bilang`: `Aku bilang nama.` menghasilkan S-P-O.

Klausa isi seperti `Aku pikir bahwa kamu datang.`, `Aku harap bahwa kamu datang.`, dan `Aku bilang bahwa kamu datang.` tetap berstatus sebagian; parser tidak menyulap klausa menjadi O nominal. Kontrol negatif menggunakan token `xyz` yang tidak dikenal dan memastikan O tidak terbentuk. Contoh awal dengan `bantuan` gagal karena `bantuan` tidak ada dalam kamus 550 lema; diganti dengan `uang` yang memang ada, tanpa mengubah kamus. CI run [46617997843](https://github.com/bronagerona/NLP-Chat/actions/runs/46617997843) lulus: 318 test, 0 gagal. Setelah C2 (snapshot historis): 138 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), dan 8 belum terklasifikasi.


## Hasil verifikasi Batch C3 — verba modal

Ketujuh lema modal pada daftar sisa diuji melalui pipeline. Parser menggunakan kelompok aturan pelengkap khusus, bukan daftar valensi transitif/intransitif:

| Modal | Pelengkap verbal | Pelengkap nominal |
|---|---|---|
| `ingin` | `Aku ingin tidur.` | `Aku ingin buku.` |
| `mau` | `Aku mau makan.` | `Aku mau buku.` |
| `bisa` | `Aku bisa membaca.` | Tidak ditetapkan |
| `harus` | `Aku harus pergi.` | Tidak ditetapkan |
| `perlu` | `Aku perlu tidur.` | `Aku perlu buku.` |
| `boleh` | `Kamu boleh pergi.` | Tidak ditetapkan |
| `hendak` | `Aku hendak pergi.` | Tidak ditetapkan |

Semua pola yang diuji menghasilkan S-P-Pel. Pelengkap verbal tetap memiliki POS verba dan pada Semantic Interpreter diberi jenis `pelengkap_verbal`; pelengkap nominal hanya didukung untuk tiga modal yang ditandai. Modal tanpa pelengkap, pola nominal yang belum didukung, serta token unknown tidak dinaikkan menjadi cocok penuh dan tidak menghasilkan O. Uji negasi `Aku tidak bisa membaca.` memastikan `tidak` tetap menjadi bagian predikat modal.

Regresi awal mengungkap bahwa test umum untuk verba belum terklasifikasi masih memasukkan tujuh modal ini dalam daftar kandidat; test tersebut dikoreksi agar memeriksa verba yang benar-benar belum memiliki aturan khusus. Tidak ada perubahan kamus/POS. Setelah C4: 139 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), tujuh modal dengan aturan pelengkap khusus, dan tidak ada lema verba yang tertunda dalam audit ini. CI run [46621270862](https://github.com/bronagerona/NLP-Chat/actions/runs/46621270862) lulus: 323 test, 0 gagal.


## Hasil verifikasi Batch C4 — `hirup`

Audit seluruh 104 nomina kamus menemukan `angin` sebagai objek yang wajar untuk makna menghirup udara/angin; `air` tersedia juga tetapi bukan contoh utama yang dipakai untuk membuktikan valensi pada batch ini. Nomina seperti `udara` dan `asap` memang belum tersedia di kamus, tetapi ketiadaan keduanya tidak lagi menghalangi pengujian karena `angin` merupakan nomina kamus yang relevan.

Pipeline memverifikasi:
- `Aku hirup angin.` → S-P-O.
- `Aku menghirup angin.` → S-P-O; Morphological Analyzer memetakan `menghirup` ke lemma `hirup`.
- `Aku menghirup xyz.` → sebagian; token unknown tidak membentuk O.
- `Aku menghirup.` → S-P saja; pola umum S-P tidak dipakai sebagai bukti valensi transitif.

Karena contoh positif dengan nomina kamus dan bentuk turunan lulus, `hirup` ditambahkan ke `_VERBA_TRANSITIF_DASAR`. Tidak ada perubahan kamus atau aturan morfologi. Setelah C4: 139 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), tujuh modal dengan aturan pelengkap khusus, dan nol verba tersisa tanpa klasifikasi aturan parser dalam audit ini. CI run [46622075571](https://github.com/bronagerona/NLP-Chat/actions/runs/46622075571) lulus: 326 test, 0 gagal.
