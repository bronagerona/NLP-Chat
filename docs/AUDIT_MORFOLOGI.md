# Audit Isi Kamus dan Morfologi

Tanggal: 3 Desember 2026

## Hasil perbaikan awal

Angka pada tabel berikut adalah snapshot setelah koreksi awal commit `02fa58bca57254db0de2ce95d4144db547d2057f`, sebelum penambahan turunan batch berikutnya. Angka terbaru tercatat pada bagian audit lanjutan di bawah.

Kamus diperbaiki pada commit `02fa58bca57254db0de2ce95d4144db547d2057f`.

| Pemeriksaan | Hasil |
|---|---:|
| Lemma inti | 551 |
| Lemma dengan turunan | 330 |
| Bentuk turunan | 1561 |
| Lemma tanpa turunan | 221 |
| Bentuk duplikat | 0 |
| Metadata POS/pola kosong | 0 |
| Variasi label pola | 51 |

## Perbaikan label pola

- 152 label tidak konsisten dirapikan, termasuk `me--kan` menjadi `me-kan` dan `di--kan` menjadi `di-kan`.
- Label khusus untuk pola yang memang berbeda tetap dipertahankan, misalnya `memper-kan`, `diper-kan`, `bel-`, `pel-`, dan `pel-an`.
- Label `mempe-kan` dan `dipe-kan` disederhanakan menjadi `me-kan` dan `di-kan`.

## Bentuk yang dihapus

Sebelas bentuk yang dinilai terlalu meragukan atau tidak produktif untuk kamus operasional dihapus:
- sepatu: persepatuan
- baju: baju-bajuan
- dapur: perdapuran
- kebun: mengebunkan, dikebunkan
- hapus: hapusan
- olah: terolah
- jilat: penjilatan
- sikat: sikatan
- kereta: kereta-keretaan
- kursi: kursi-kursian

Bentuk lain yang sempat ditandai tetapi masih masuk akal tetap dipertahankan untuk peninjauan kontekstual, misalnya `membuangi`, `dibuangi`, `terketuk`, dan `piringan`.

## Validasi struktural

- JSON berhasil dibaca ulang setelah perubahan.
- Semua turunan tetap memiliki POS dan pola.
- Tidak ditemukan bentuk turunan duplikat.
- Tidak ditemukan benturan bentuk turunan dengan lemma inti.
- Jumlah lemma inti tidak berubah; tidak ada lemma baru.
- Tidak ada perubahan pada Analyzer, Generator, Parser, atau komponen runtime.

## Batas audit

Perbaikan ini menyelesaikan inkonsistensi label yang jelas dan menghapus sejumlah bentuk yang meragukan. Ini belum merupakan verifikasi linguistik menyeluruh atas seluruh 1.565 bentuk. Bentuk yang bergantung pada konteks atau pemakaian khusus masih perlu ditinjau bertahap sebelum alat runtime disesuaikan.

## Audit lanjutan per 50 lemma

Dua rentang lemma telah ditinjau secara linguistik-operasional:
- Urutan 254–303: bentuk turunan diperiksa; beberapa bentuk seperti `pejalan`, `dimaui`, dan `tertaruh` ditahan untuk pengujian konteks, bukan langsung dihapus.
- Urutan 304–353: empat bentuk yang tidak tepat dihapus: `diajakkan` (ajak), `dikalah` (kalah), `tergagal` (gagal), dan `mempunyakan` (punya). Label `diperbolehkan` diperbaiki dari `di-kan` menjadi `di-per-kan`.


- Urutan 354–403: bentuk turunan diperiksa. Belum ada bentuk yang cukup pasti salah untuk langsung dihapus. Bentuk seperti `beruang`, `berayam`, `menahunkan`, `perotian`, dan `persayuran` ditahan untuk pengujian konteks dan ketepatan POS.

Validasi ulang setelah perubahan: 551 lemma inti, 330 lemma dengan turunan, 1.561 bentuk turunan, 221 lemma tanpa turunan, tanpa duplikasi, benturan lemma, atau metadata POS/pola yang kosong.

## Penambahan turunan — batch 50 lemma

- Commit kamus: `90d77f6310c3c5bf8d940a5346c255df323d641e`
- Ditambahkan turunan pada 50 lemma yang sebelumnya belum memiliki turunan.
- Jumlah bentuk turunan baru: 168.
- Lemma inti tidak ditambah atau diubah; hanya isi `turunan` pada lemma yang sudah ada.
- Pemeriksaan sebelum simpan: tidak ada benturan dengan lemma inti dan tidak ada bentuk turunan duplikat terhadap kamus yang sudah ada.
- Pola tetap memakai label sederhana milik sistem, bukan konvensi KBBI.
- Total terbaru: 551 lemma; 380 lemma memiliki turunan; 1729 bentuk turunan; 171 lemma belum memiliki turunan.

## Catatan CI batch 50 lemma

- Run untuk commit kamus `90d77f6310c3c5bf8d940a5346c255df323d641e` gagal pada 3 tes unit.
- Perbandingan dengan run commit sebelumnya `02fa58bca57254db0de2ce95d4144db547d2057f` menunjukkan dua kegagalan yang sama sudah ada sebelum batch ini: `test_klitik_di_luar_kombinasi_imbuhan_berlapis` dan `test_konfiks_ke_an`.
- Kegagalan ketiga berasal dari tes yang mengunci jumlah turunan pada angka 617. Jumlah tersebut sudah usang; tes diperbaiki agar memeriksa semua bentuk turunan yang dimuat, tanpa angka tetap. Perubahan tes ada pada commit `0e0971a31ef6146ff89de2524c5227c02fac7c9b`.
- Run CI untuk commit perbaikan tes belum tersedia saat catatan ini diperbarui. Dua kegagalan lama masih perlu ditangani terpisah.

## Audit ulang isi kamus — 3 Desember 2026

Pemeriksaan ulang dilakukan terhadap seluruh data pada `data/kamus.json`.

### Validasi struktural

- 551 lemma inti.
- 380 lemma memiliki turunan; 171 belum memiliki turunan.
- 1.729 bentuk turunan.
- Tidak ada lemma inti duplikat.
- Tidak ada bentuk turunan duplikat.
- Tidak ada bentuk turunan yang bertabrakan dengan lemma inti.
- Seluruh bentuk turunan memiliki satu POS dan satu label pola.
- Seluruh entri memiliki lemma, POS, makna, dan objek turunan yang valid.

### Koreksi POS

Ditemukan ketidakkonsistenan pada bentuk bilangan berawalan `ber-`. Bentuk-bentuk bilangan seperti `berpuluh-puluh` dan `beratus-ratus` sudah diberi POS `numeralia`, sedangkan bentuk bilangan sejenis masih diberi POS `verba`.

Sepuluh POS diperbaiki menjadi `numeralia`:
`berdua`, `bertiga`, `berempat`, `berlima`, `berenam`, `bertujuh`, `berdelapan`, `bersembilan`, `bersepuluh`, dan `bersebelas`.

Perubahan kamus: commit `836346461b39c53cc0c60f848a867bb84276f5a0`.

### Catatan audit lanjutan

- Bentuk seperti `kesegeraan`, `penumpulan`, dan `sepersembilan` perlu dinilai berdasarkan kelaziman serta kegunaan operasionalnya; tidak dihapus hanya karena jarang dipakai.
- Label pola yang tampak berbeda dari bentuk permukaan, misalnya kelompok `perawat`, `perebus`, `perakit`, dan `perancang`, tidak diubah secara otomatis. Label pola mengikuti konvensi internal proyek dan perlu diputuskan berdasarkan aturan yang benar-benar dipakai Analyzer/Generator, bukan disamakan begitu saja dengan istilah tata bahasa eksternal.
- Audit ini tidak menambah lemma inti dan tidak mengubah makna lemma.
- Pemeriksaan struktur dilakukan langsung; GitHub Actions tidak dijalankan karena tidak diperlukan untuk pemeriksaan data ini.

## Penyelesaian turunan lemma kosong — batch 1

Tujuh lemma yang memang memiliki bentuk turunan produktif telah dilengkapi tanpa menambah atau mengubah lemma inti:

- `aku`: `mengaku`, `mengakui`, `diakui`, `pengaku`, `pengakuan`, `keakuan`.
- `atas`: `mengatasi`, `diatasi`, `teratas`, `atasan`.
- `bawah`: `membawahi`, `dibawahi`, `bawahan`, `terbawah`.
- `dalam`: `mendalam`, `mendalami`, `didalami`, `pendalaman`, `kedalaman`, `terdalam`.
- `sampai`: `menyampaikan`, `disampaikan`, `penyampai`, `penyampaian`, `tersampaikan`.
- `selamat`: `menyelamatkan`, `diselamatkan`, `penyelamat`, `penyelamatan`, `keselamatan`, `selamatkan`.
- `maaf`: `memaafkan`, `dimaafkan`, `pemaaf`, `pemaafan`, `maafkan`.

Jumlah tambahan: 36 bentuk turunan. Bentuk yang tidak jelas atau tidak lazim tidak dipaksakan. Lemma kosong lainnya akan ditinjau bertahap dan dibiarkan kosong jika memang tidak mempunyai turunan yang wajar.

### Validasi setelah batch 1

- Jumlah lemma inti: 551.
- Lemma dengan turunan: 387.
- Lemma tanpa turunan: 164.
- Jumlah bentuk turunan: 1765.
- Duplikasi bentuk turunan: 0.
- Benturan dengan lemma inti: 0.
- Turunan tanpa POS/pola: 0.
- Entri inti tidak lengkap: 0.

Perubahan kamus: commit `ac5acc809a74cd4ed40cf13d89a2f800df84eb15`.

## Penyelesaian turunan lemma kosong — batch 2

Batch kedua melengkapi 25 lemma dengan 28 bentuk turunan yang lazim dan dapat dipertanggungjawabkan.

- `antara`: `perantara`, `perantaraan`, `mengantarai`, `diantarai`.
- `sekali`: `sekali-kali`.
- `sering`: `sering-sering`.
- `kadang`: `kadang-kadang`.
- `dulu`: `dulu-dulu`.
- `perlahan`: `perlahan-lahan`.
- `lagi`: `lagi-lagi`.
- `kapan`: `kapan-kapan`.
- `pertama`: `pertama-tama`.
- `adik`: `adik-adik`.
- `kakak`: `kakak-kakak`.
- `kampus`: `kampus-kampus`.
- `sungai`: `sungai-sungai`.
- `barang`: `barang-barang`.
- `meja`: `meja-meja`.
- `bola`: `bola-bola`.
- `pensil`: `pensil-pensil`.
- `pulpen`: `pulpen-pulpen`.
- `tas`: `tas-tas`.
- `garpu`: `garpu-garpu`.
- `pisau`: `pisau-pisau`.
- `bus`: `bus-bus`.
- `dapur`: `dapur-dapur`.
- `mama`: `mama-mama`.
- `papa`: `papa-papa`.

Bentuk reduplikasi menggunakan label pola internal `ulang`. Tidak ada lemma inti yang ditambahkan atau diubah.

### Validasi setelah batch 2

- Jumlah lemma inti: 551.
- Lemma dengan turunan: 412.
- Lemma tanpa turunan: 139.
- Jumlah bentuk turunan: 1793.
- Duplikasi lemma inti: 0.
- Duplikasi bentuk turunan: 0.
- Benturan dengan lemma inti: 0.
- Turunan tanpa POS/pola: 0.
- Entri inti tidak lengkap: 0.

Perubahan kamus: commit `4b3c66f980043b988515808a3c884b7a18143533`.

## Penyelesaian turunan lemma kosong — batch 3

Batch ketiga menambahkan 19 bentuk turunan pada 14 lemma:

- `dekat`: `mendekat`, `mendekati`, `didekati`, `pendekatan`, `kedekatan`, `terdekat`.
- `langit`: `melangit`.
- `selama`: `selamanya`.
- `sekitar`: `sekitarnya`.
- `semua`: `semuanya`.
- `agak`: `agak-agak`.
- `paling`: `paling-paling`.
- `cuma`: `cuma-cuma`.
- `kemarin`: `kemarin-kemarin`.
- `besok`: `besok-besok`.
- `nanti`: `nanti-nanti`.
- `mana`: `mana-mana`.
- `siapa`: `siapa-siapa`.
- `apa`: `apa-apa`.

Pola reduplikasi memakai label internal `ulang`; bentuk berklitik memakai label `-nya`. Tidak ada lemma inti yang ditambahkan.

### Validasi setelah batch 3

- Jumlah lemma inti: 551.
- Lemma dengan turunan: 426.
- Lemma tanpa turunan: 125.
- Jumlah bentuk turunan: 1812.
- Duplikasi lemma inti: 0.
- Duplikasi bentuk turunan: 0.
- Benturan dengan lemma inti: 0.
- Turunan tanpa POS/pola: 0.
- Entri inti tidak lengkap: 0.

Perubahan kamus: commit `aab851a8a0b87d2f5ea1ceeeb9b14a36824ccb35`.

## Penyelesaian turunan lemma kosong — batch 4

Batch keempat menambahkan 16 bentuk berklitik `-nya` yang lazim dipakai dari kata fungsi:

`darinya`, `padanya`, `dengannya`, `olehnya`, `tentangnya`, `untuknya`, `baginya`, `terhadapnya`, `tanpanya`, `sepertinya`, `daripadanya`, `setelahnya`, `sebelumnya`, `karenanya`, `saatnya`, dan `makanya`.

Bentuk-bentuk ini dicatat pada lemma asal masing-masing dengan pola internal `-nya`. Penambahan dibatasi pada bentuk yang lazim dan tidak diterapkan secara otomatis ke semua kata fungsi.

### Validasi setelah batch 4

- Jumlah lemma inti: 551.
- Lemma dengan turunan: 442.
- Lemma tanpa turunan: 109.
- Jumlah bentuk turunan: 1828.
- Duplikasi lemma inti: 0.
- Duplikasi bentuk turunan: 0.
- Benturan dengan lemma inti: 0.
- Turunan tanpa POS/pola: 0.
- Entri inti tidak lengkap: 0.

Perubahan kamus: commit `a0d0e6fb01806e5dafe46914383db5158dc9669c`.

## Penyelesaian turunan lemma kosong — batch 5

Batch kelima menambahkan tujuh bentuk reduplikasi yang lazim:

- `sana` → `sana-sini`.
- `kalau` → `kalau-kalau`.
- `bukan` → `bukan-bukan`.
- `jangan` → `jangan-jangan`.
- `belum` → `belum-belum`.
- `sedang` → `sedang-sedang`.
- `saja` → `saja-saja`.

Semua memakai pola internal `ulang`. Bentuk yang hanya mungkin dibuat secara teoritis tetapi tidak lazim tidak dipaksakan.

### Validasi setelah batch 5

- Jumlah lemma inti: 551.
- Lemma dengan turunan: 449.
- Lemma tanpa turunan: 102.
- Jumlah bentuk turunan: 1835.
- Duplikasi lemma inti: 0.
- Duplikasi bentuk turunan: 0.
- Benturan dengan lemma inti: 0.
- Turunan tanpa POS/pola: 0.
- Entri inti tidak lengkap: 0.

Perubahan kamus: commit `172e281f911df3fb438494ff4b292b6f914e4f98`.

## Audit lanjutan isi kamus — pemeriksaan bentuk dan kecocokan Analyzer

Pemeriksaan lanjutan dilakukan terhadap seluruh 1.835 bentuk turunan pada versi sebelum koreksi ini, dengan membandingkan bentuk permukaan, lemma induk, POS, label pola, dan perilaku pemrosesan tanda hubung pada Analyzer.

### Koreksi bentuk yang bukan turunan lemma tunggal

Dua entri dihapus dari peta turunan karena bukan bentuk turunan langsung dari lemma induknya dan tidak dapat diproses sebagai satu reduplikasi dari lemma yang sama oleh pipeline tokenisasi/Analyzer:

- `sana-sini` dari lemma `sana`: merupakan pasangan tetap yang menggabungkan `sana` dan `sini`, bukan turunan dari `sana` saja.
- `beramah-tamah` dari lemma `ramah`: bentuk berpasangan dengan unsur `tamah`; bukan reduplikasi langsung dari satu lemma `ramah`.

Kedua bentuk tersebut tidak diubah menjadi lemma baru. Penghapusan hanya menghapus relasi turunan yang tidak tepat.

Perubahan kamus: commit `ca0e76e038d11cb9cee449b221d9ceaeb43bdb50`.

### Validasi struktural setelah koreksi

- 551 lemma inti.
- 448 lemma memiliki turunan; 103 belum memiliki turunan.
- 1.833 bentuk turunan.
- Tidak ada lemma inti duplikat.
- Tidak ada bentuk turunan duplikat.
- Tidak ada benturan bentuk turunan dengan lemma inti.
- Tidak ada POS atau pola yang kosong/tidak dikenal dalam data.
- Semua entri inti memiliki lemma, POS, makna, dan objek turunan yang valid.

### Temuan kecocokan pola dengan Analyzer

- Kamus menggunakan 53 label pola internal.
- Pencocokan eksplisit bentuk turunan tetap menjadi jalur utama untuk mengembalikan lemma dan POS.
- Fungsi fallback `_aturan_dari_pola` belum mengenali seluruh label pola. Beberapa label seperti `ulang`, `-nya`, `se-`, `se-nya`, `bel-`, dan `-an-nya` belum menghasilkan uraian aturan yang spesifik; sebagian pola gabungan hanya terbaca sebagian.
- Ini tidak menyebabkan hilangnya pencocokan eksplisit bentuk turunan yang terdaftar, tetapi dapat membuat keterangan `imbuhan` generik atau tidak lengkap.
- Label kelompok `pe-`, `peng-`, `pem-`, `pen-`, serta pola turunannya masih menunjukkan pemakaian yang belum sepenuhnya seragam. Label tidak dinormalisasi otomatis karena konvensi pola harus mengikuti aturan internal proyek, bukan aturan KBBI atau tebakan berdasarkan ejaan.

### Status audit

Struktur data bersih setelah dua relasi turunan yang keliru dihapus. Audit linguistik untuk bentuk-bentuk yang jarang atau bergantung konteks—misalnya `pejalan`, `perotian`, `persayuran`, `dimaui`, dan `tertaruh`—masih perlu dilanjutkan secara bertahap. Tidak ada GitHub Actions yang dijalankan karena validasi ini dapat dilakukan langsung.

## Audit menyeluruh lanjutan — 3 Desember 2026

Seluruh 551 lemma ditinjau per rentang 50 entri, termasuk bentuk turunan, kecocokan lemma, POS, dan pola internal. Temuan yang cukup pasti langsung diperbaiki; bentuk yang masih bergantung konteks tidak diubah berdasarkan tebakan.

### Koreksi isi dan POS

- Menghapus `sana-sini` dari turunan `sana`: pasangan tetap dua kata berbeda, bukan turunan dari satu lemma.
- Menghapus `beramah-tamah` dari turunan `ramah`: bentuk berpasangan dengan unsur `tamah`, bukan reduplikasi dari lemma yang sama.
- Menghapus `beruang` dari turunan `uang`: bentuk yang paling dikenal adalah nomina nama hewan; pemetaan sebagai verba turunan `uang` berisiko salah mengklasifikasikan kata.
- Memperbaiki POS menjadi `adjektiva` untuk `berbeda`, `berair`, `berbatu`, `berangin`, `berbintang`, `berdaging`, `bergula`, dan `bermasalah`.
- Memperbaiki pola `penyatuan` dari `peng-an` menjadi `pe-an`.
- Menyelaraskan lima pola yang sebelumnya tidak cocok dengan konvensi internal: `perebus`, `perakit`, dan `perancang` menjadi `pe-`; `perebusan` dan `perancangan` menjadi `per-an`.
- Menyederhanakan 226 label variasi `peng-`, `pem-`, `pen-`, `peng-an`, `pem-an`, dan `pen-an` menjadi label internal yang lebih sederhana, yaitu `pe-` dan `pe-an`. Pengecualian khusus `pel-` dan `pel-an` tetap dipertahankan untuk keluarga `belajar/pelajar/pelajaran`.
- Pola `per-an` tetap dipertahankan sebagai kategori tersendiri, sesuai konvensi proyek, misalnya `perjalanan`, `perancangan`, dan `perebusan`.

Perubahan data pada rangkaian commit:
- `ca0e76e038d11cb9cee449b221d9ceaeb43bdb50`
- `5855c80039430259d7bd5d32ec8f6ad570f102dc`
- `e8316aa2246756fe269544e95b298434d7832500`
- `7b027bd9760a5cc5503ec18b2b9955b7e1569194`
- `d38453ac4be9dcc852909b2fef83388ede25da27`

### Validasi terbaru

- 551 lemma inti.
- 448 lemma memiliki turunan; 103 belum memiliki turunan.
- 1.832 bentuk turunan.
- 47 jenis label pola internal.
- Tidak ada lemma inti duplikat.
- Tidak ada bentuk turunan duplikat.
- Tidak ada benturan turunan dengan lemma inti.
- Tidak ada metadata POS/pola kosong atau POS di luar inventaris proyek.
- Semua entri inti memiliki lemma, POS, makna, dan objek turunan yang valid.

### Temuan yang masih perlu penanganan terpisah

- Analyzer masih belum memberi uraian aturan spesifik untuk beberapa pola, terutama `ulang`, `-nya`, `se-`, dan `bel-`; pencocokan eksplisit kamus tetap mengembalikan lemma dan POS, tetapi penjelasan `imbuhan` dapat menjadi generik.
- Bentuk seperti `dimaui`, `tertaruh`, `perotian`, `persayuran`, `berayam`, `penumpulan`, `kesegeraan`, dan `sepersembilan` masih ditahan untuk pemeriksaan kelaziman/konteks. Tidak dihapus hanya karena jarang.
- Audit ini tidak menambah lemma inti dan tidak mengubah makna lemma inti.
- Validasi dilakukan langsung; GitHub Actions tidak dijalankan karena tidak diperlukan untuk audit data.



## Audit bentuk permukaan untuk runtime tanpa Analyzer — 3 Desember 2026

CI setelah pemutusan Analyzer dari runtime menemukan lima bentuk permukaan yang dipakai oleh regression test tetapi belum tercatat secara eksplisit pada peta turunan. Kelima bentuk ditambahkan pada lemma yang sudah ada, tanpa menambah lemma inti:

- `baca` → `membaca` (POS `verba`, pola `me-`).
- `hubung` → `menghubungi` (POS `verba`, pola `me-i`).
- `dapat` → `mendapat` (POS `verba`, pola `me-`).
- `jemput` → `menjemputku` (POS `verba`, pola `me-ku`).
- `main` → `mempermainkan` (POS `verba`, pola `memper-kan`).

Pola `me-ku` menyatakan bentuk prefiks verbal yang diikuti enklitik `-ku`; bentuk permukaannya dicatat utuh agar Parser runtime cukup melakukan pencocokan kamus langsung. Tidak ada pemotongan atau tebakan imbuhan di runtime.

### Validasi data setelah penambahan

- 551 lemma inti; jumlah tidak berubah.
- 448 lemma memiliki turunan; 103 belum memiliki turunan.
- 1.837 bentuk turunan (bertambah lima).
- 48 jenis label pola internal.
- Tidak ada duplikasi lemma/bentuk turunan, benturan lemma-turunan, atau metadata POS/pola yang kosong.

Analyzer tetap berada di luar runtime percakapan. Penyesuaian pada modul Analyzer hanya menjaga fungsi diagnostik mandiri dan pengujian kompatibilitas; Parser percakapan tidak memanggilnya.

**Status CI:** LULUS pada workflow #1648, commit kode `59909b0da6a9d62295631d1fb31a379aa1e8cd21`. Validasi kamus, 509 unit tests, dan replay korpus Answer Tool seluruhnya berhasil.


## Pembaruan jumlah lemma — 3 Desember 2026

Atas persetujuan pengguna, lemma `sendiri` ditambahkan ke kamus inti dengan POS `adverbia`. Bentuk turunannya yang didaftarkan: `sendirian`, `menyendiri`, `kesendirian`, dan `tersendiri`, masing-masing dengan satu POS dan pola internal. Jumlah lemma inti kini 552 (sebelumnya 551); jumlah lemma yang memiliki turunan dan jumlah bentuk turunan bertambah sesuai empat bentuk baru. Daftar kata inti `data/daftar_kata_kamus.txt` juga diperbarui.
