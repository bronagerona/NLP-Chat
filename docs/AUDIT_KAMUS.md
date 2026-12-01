# Audit Kualitas Kamus NLP-Chat

Dokumen ini mencatat pemeriksaan dan keputusan normalisasi leksikon. Prinsip proyek tetap: **satu token memiliki tepat satu POS kanonis**.

## Pemeriksaan yang sudah dilakukan

- Jumlah entri setelah koreksi: 500.
- Semua key berupa satu token tanpa whitespace.
- Semua key menggunakan huruf kecil.
- Semua entri memiliki satu nilai POS berupa string.
- Semua nilai POS termasuk dalam 12 kategori yang disepakati.
- Tidak ada key JSON duplikat (juga diperiksa oleh validator).

## Koreksi yang diterapkan

| Entri sebelumnya | Tindakan | Alasan |
|---|---|---|
| `dimana` | Dihapus | Bentuk baku ditulis terpisah: `di mana`; token `mana` sudah ada sebagai kata tanya. |
| `kemana` | Dihapus | Bentuk baku ditulis terpisah: `ke mana`; token `mana` sudah ada. |
| `darimana` | Dihapus | Bentuk baku ditulis terpisah: `dari mana`; token `mana` sudah ada. |
| `terima` (interjeksi) | Diubah menjadi `verba` | Kata ini berfungsi sebagai verba secara mandiri; ungkapan `terima kasih` akan dikenali sebagai rangkaian token pada tahap intent/frasa. |
| `kasih` (interjeksi) | Diubah menjadi `nomina` | Dipilih sebagai POS kanonis untuk pemakaian mandiri bermakna rasa sayang/kasih. |
| `siang` (verba) | Diubah menjadi `nomina` | Menamai bagian waktu dalam penggunaan umum. |
| `malam` (verba) | Diubah menjadi `nomina` | Menamai bagian waktu dalam penggunaan umum. |

## Entri inti yang ditambahkan

- `kamar` — nomina
- `pintu` — nomina
- `meja` — nomina

Tiga entri ini menggantikan tiga bentuk gabungan tidak baku yang dihapus, sehingga jumlah kamus tetap 500.

## Catatan linguistik dan batas audit

- POS dalam proyek ini adalah label operasional yang sengaja dibuat tunggal, bukan klaim bahwa kata tersebut tidak pernah memiliki fungsi lain dalam bahasa alami.
- Beberapa kata Bahasa Indonesia memang dapat berfungsi sebagai lebih dari satu kelas kata bergantung konteks. Untuk menyederhanakan mesin aturan, proyek memilih satu POS kanonis per entri.
- Audit ini merupakan putaran koreksi awal. Pemeriksaan seluruh ejaan, kelaziman kosakata, dan ketepatan semua klasifikasi POS masih perlu dilakukan bertahap dengan contoh kalimat.
- Bentuk frasa seperti `terima kasih`, `di mana`, `ke mana`, dan `dari mana` tidak dimasukkan sebagai key satu token. Pengenalan frasa dilakukan oleh modul intent atau phrase matcher di tahap berikutnya.

## Audit batch 1 — kata hubung dan kata depan

Batch ini memeriksa dua kata yang sebelumnya ditempatkan pada kategori konjungsi, tetapi dipilih sebagai preposisi kanonis agar fungsi yang paling relevan untuk pola frasa nominal lebih konsisten.

| Entri | POS sebelumnya | POS kanonis | Contoh penggunaan | Alasan |
|---|---|---|---|---|
| `seperti` | konjungsi | preposisi | `Wajahnya seperti ibunya.` | Menghubungkan unsur pembanding dengan frasa nominal; dipilih sebagai preposisi untuk skema satu-POS. |
| `daripada` | konjungsi | preposisi | `Rumah ini lebih besar daripada rumah itu.` | Menandai pembanding dalam konstruksi perbandingan; dipilih sebagai preposisi kanonis. |

**Status batch 1:** dua keputusan POS diperbarui dan diberi unit test. Ini belum berarti seluruh kategori konjungsi/preposisi atau seluruh 500 entri selesai diaudit.

## Audit batch 2 — numeralia dan kuantitas

Batch ini meninjau kata bilangan tentu, bilangan bertingkat, komponen bilangan, dan penanda kuantitas. Tidak ada perubahan kamus pada batch ini karena klasifikasi yang ada sudah sesuai dengan keputusan POS kanonis proyek.

| Entri | POS kanonis | Contoh penggunaan | Catatan |
|---|---|---|---|
| `satu`, `dua` | numeralia | `Saya punya dua buku.` | Bilangan tentu. |
| `sebelas`, `belas` | numeralia | `Ada dua belas orang.` | `belas` dipertahankan sebagai komponen bilangan yang muncul sebagai token terpisah. |
| `puluh` | numeralia | `Ada tiga puluh kursi.` | Komponen pembentuk bilangan puluhan. |
| `pertama`, `kedua` | numeralia | `Ini kesempatan pertama.` | Bilangan tingkat/urutan. |
| `banyak`, `sedikit` | numeralia | `Banyak orang datang.` | Kuantitas tak tentu. |
| `semua`, `beberapa`, `setiap`, `seluruh` | numeralia | `Semua siswa hadir.` | Penanda jumlah/cakupan; dipilih sebagai numeralia dalam skema POS proyek. |

**Status batch 2:** 13 entri diperiksa dan dipertahankan; unit test ditambahkan untuk memastikan semuanya tetap berlabel `numeralia`. Tidak ada perubahan jumlah atau isi entri kamus.


## Audit batch 3 — pronomina dan kata penunjuk

Batch ini meninjau 15 pronomina dan 8 kata penunjuk. Seluruh entri dipertahankan karena label POS-nya konsisten dengan skema kanonis proyek; tidak ada perubahan pada kamus.

| Kelompok | Entri yang ditinjau | POS kanonis | Contoh penggunaan |
|---|---|---|---|
| Pronomina persona | `saya`, `aku`, `kamu`, `engkau`, `anda`, `dia`, `ia`, `beliau`, `kami`, `kita`, `mereka`, `kalian` | pronomina | `Saya melihat mereka.` |
| Pronomina terikat | `ku`, `kau`, `mu` | pronomina | `Bukuku` mengandung bentuk `-ku`; `kaubawa` dan `rumahmu` menunjukkan bentuk terikat yang perlu ditangani pada tahap morfologi. |
| Penunjuk | `ini`, `itu`, `tersebut` | penunjuk | `Buku itu milik saya.` |
| Penunjuk tempat/deiksis | `sini`, `situ`, `sana` | penunjuk | `Letakkan tas di sini.` |
| Penunjuk cara/keadaan | `begini`, `begitu` | penunjuk | `Jangan lakukan begitu.` |

**Catatan implementasi:** `ku`, `kau`, dan `mu` dapat melekat pada kata lain sebagai klitik/unsur terikat. Tokenizer saat ini belum memisahkan klitik dari bentuk yang dilekatinya. Pemisahan dan analisis bentuk terikat ditunda ke tahap morphological analyzer; hal ini tidak mengubah keputusan satu POS kanonis per entri.

**Status batch 3:** 23 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci label POS pronomina dan penunjuk. Jumlah kamus tetap 500.


## Audit batch 4 — interjeksi, kata ingkar, dan partikel

Batch ini meninjau 36 entri yang berkaitan dengan ungkapan, permintaan, penyangkalan, larangan, dan partikel percakapan. Sebelas entri mendapat penyesuaian POS kanonis; jumlah entri kamus tetap 500.

| Kelompok | Entri | POS kanonis | Contoh penggunaan dan alasan |
|---|---|---|---|
| Interjeksi | `halo`, `hai`, `hei`, `selamat`, `makasih`, `maaf`, `oke`, `wah`, `aduh`, `hore`, `permisi`, `silakan`, `astaga`, `ayo`, `yuk` | interjeksi | Ungkapan sapaan, reaksi, permintaan perhatian, atau ajakan seperti `Halo, apa kabar?` dan `Wah, bagus!`. |
| Verba permintaan/bantuan | `tolong`, `mohon` | verba | Dipilih sebagai verba karena menyatakan tindakan meminta bantuan atau memohon, misalnya `Tolong buka pintu.` dan `Saya mohon bantuan.`. |
| Kata ingkar/larangan | `tidak`, `bukan`, `jangan`, `belum`, `tak`, `nggak`, `gak`, `enggak`, `ga` | adverbia | Menandai penyangkalan, negasi, atau larangan, misalnya `Saya tidak tahu`, `Itu bukan milik saya`, dan `Jangan pergi`. Bentuk percakapan dipetakan ke kelas kanonis yang sama. |
| Partikel | `saja`, `aja`, `sih`, `dong`, `kok`, `deh`, `lah`, `kan`, `ya`, `pun` | partikel | Memberi penegasan, nuansa, pembatasan, atau penekanan dalam ujaran, misalnya `Diam saja`, `Ayo dong`, dan `Saya pun setuju`. |

**Keputusan POS:** sembilan bentuk negasi/larangan dipindahkan dari `partikel` ke `adverbia`. `tolong` dan `mohon` dipindahkan dari `interjeksi` ke `verba`. Keputusan ini merupakan penyederhanaan operasional untuk skema satu-POS proyek; fungsi pragmatis dalam kalimat tetap dapat dikenali oleh aturan tingkat frasa/intent.

**Status batch 4:** 36 entri diperiksa, 11 label POS disesuaikan, dan unit test ditambahkan untuk mengunci seluruh kelompok. Jumlah kamus tetap 500.


## Audit batch 5 — adverbia dan kata terkait

Batch ini meninjau 49 entri yang semula berlabel `adverbia`. Tiga entri dipindahkan ke POS yang lebih sesuai sebagai label kanonis; 46 entri tetap `adverbia`. Jumlah kamus tetap 500.

| Kelompok | Entri | POS kanonis | Contoh penggunaan dan alasan |
|---|---|---|---|
| Negasi/aspek | `tidak`, `bukan`, `jangan`, `belum`, `tak`, `nggak`, `gak`, `enggak`, `ga`, `sudah`, `masih`, `pernah` | adverbia | Menandai negasi, larangan, atau aspek/waktu: `Saya belum makan`, `Dia sudah pulang`. |
| Derajat/jumlah/fokus | `sangat`, `sekali`, `agak`, `cukup`, `terlalu`, `lebih`, `paling`, `juga`, `hanya`, `cuma` | adverbia | Menjelaskan tingkat atau fokus: `sangat cepat`, `lebih dekat`, `hanya satu`. |
| Frekuensi/keberlangsungan | `selalu`, `sering`, `jarang`, `kadang`, `lagi`, `pula`, `terus`, `sungguh` | adverbia | Menjelaskan frekuensi, pengulangan, atau penegasan: `Saya sering membaca`, `Dia datang lagi`. |
| Waktu | `segera`, `hampir`, `sekarang`, `nanti`, `tadi`, `kemarin`, `besok`, `lusa`, `dulu`, `kini` | adverbia | Menandai waktu atau kedekatan waktu: `Saya berangkat besok`, `Kerjakan sekarang`. |
| Kepastian/cara | `mungkin`, `pasti`, `tentu`, `memang`, `langsung`, `perlahan` | adverbia | Menjelaskan kepastian atau cara: `Mungkin dia datang`, `Jalan perlahan`. |
| Dialihkan ke adjektiva | `benar`, `baru` | adjektiva | Dipilih berdasarkan penggunaan sifat yang sangat umum: `jawaban benar`, `baju baru`. |
| Dialihkan ke verba | `kembali` | verba | Dipilih berdasarkan penggunaan tindakan/pergerakan: `Dia kembali ke rumah`. |

**Keputusan POS:** `benar` dan `baru` dipindahkan dari `adverbia` ke `adjektiva`; `kembali` dipindahkan dari `adverbia` ke `verba`. Kata-kata lain dipertahankan sebagai `adverbia`. Ini adalah pilihan POS kanonis untuk kebutuhan mesin aturan, bukan pernyataan bahwa kata-kata tersebut tidak dapat memiliki fungsi lain dalam konteks berbeda.

**Status batch 5:** 49 entri diperiksa, 3 label POS disesuaikan, 46 label dipertahankan, dan unit test ditambahkan untuk seluruh keputusan. Jumlah kamus tetap 500.


## Audit batch 6 — adjektiva

Batch ini meninjau seluruh 76 entri yang berlabel `adjektiva`. Semua entri dipertahankan sebagai adjektiva kanonis; tidak ditemukan salah klasifikasi yang cukup jelas untuk mengubah label dalam skema satu-POS proyek. Jumlah entri kamus tetap 500.

| Kelompok makna | Entri | Contoh penggunaan |
|---|---|---|
| Ukuran/dimensi | `besar`, `kecil`, `tinggi`, `rendah`, `panjang`, `pendek`, `lebar`, `sempit`, `tebal`, `tipis` | `Rumah itu besar.`, `Jalannya sempit.` |
| Bobot/kecepatan/kemudahan | `berat`, `ringan`, `cepat`, `lambat`, `mudah`, `sulit` | `Tas ini berat.`, `Soalnya mudah.` |
| Usia/waktu dan suhu | `baru`, `lama`, `tua`, `muda`, `panas`, `dingin`, `hangat` | `Bajunya baru.`, `Airnya dingin.` |
| Kondisi/kebersihan/penampilan | `basah`, `kering`, `bersih`, `kotor`, `cantik`, `indah`, `bagus`, `jelek` | `Lantainya bersih.`, `Pemandangannya indah.` |
| Kejelasan/rasa | `jelas`, `enak`, `lezat`, `pahit`, `manis`, `asin`, `pedas` | `Penjelasannya jelas.`, `Makanannya pedas.` |
| Perasaan/kebutuhan fisik | `senang`, `sedih`, `gembira`, `marah`, `takut`, `lapar`, `haus`, `kenyang`, `capek`, `sakit`, `sehat`, `bahagia`, `kesal`, `bosan` | `Saya senang.`, `Dia sedang lapar.` |
| Sifat/kemampuan/status | `benar`, `baik`, `buruk`, `pintar`, `bodoh`, `rajin`, `malas`, `kaya`, `miskin`, `mahal`, `murah` | `Jawaban itu benar.`, `Anak itu rajin.` |
| Jumlah/relasi/jarak/suasana | `penuh`, `kosong`, `sama`, `beda`, `jauh`, `ramai`, `sepi`, `aman`, `berbahaya`, `kuat`, `lemah`, `gelap`, `terang` | `Gelasnya penuh.`, `Tempat itu aman.` |

**Keputusan POS:** seluruh entri tetap `adjektiva`. Beberapa kata seperti `cepat`, `lama`, `jelas`, `sama`, dan `terang` dapat muncul dengan fungsi lain menurut konteks; untuk kamus ini dipilih fungsi sifat yang paling berguna sebagai POS kanonis. `dekat` tidak termasuk batch ini karena sudah ditetapkan sebagai `preposisi` pada kamus proyek.

**Status batch 6:** 76 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci semua label. Jumlah kamus tetap 500.


## Audit batch 7 — verba

Batch ini meninjau 166 entri yang semula berlabel `verba`. Sebanyak 165 entri dipertahankan sebagai verba kanonis dan satu entri dipindahkan ke `adjektiva`. Jumlah entri kamus tetap 500.

| Kelompok | Entri | Contoh penggunaan |
|---|---|---|
| Aktivitas dasar dan gerak | `makan`, `minum`, `pergi`, `datang`, `pulang`, `tidur`, `bangun`, `duduk`, `berdiri`, `jalan`, `lari`, `masuk`, `keluar`, `naik`, `turun`, `pindah` | `Saya makan.`, `Mereka pulang.` |
| Komunikasi dan pengetahuan | `melihat`, `lihat`, `dengar`, `bicara`, `katakan`, `jawab`, `baca`, `tulis`, `tahu`, `kenal`, `pikir`, `ingat`, `lupa`, `mengerti`, `paham`, `bertanya`, `berkata`, `menjelaskan` | `Dia membaca buku.`, `Saya paham.` |
| Keinginan/perasaan/interaksi | `ingin`, `mau`, `suka`, `cinta`, `benci`, `percaya`, `setuju`, `minta`, `tolak`, `ajak`, `undang`, `panggil`, `berharap`, `merasa` | `Saya ingin belajar.`, `Mereka setuju.` |
| Transaksi dan benda | `beli`, `jual`, `bayar`, `beri`, `ambil`, `taruh`, `bawa`, `buka`, `tutup`, `kirim`, `simpan`, `catat`, `pakai`, `ganti`, `pinjam`, `pesan` | `Tolong buka pintu.`, `Saya membeli buku.` |
| Kegiatan rumah dan keseharian | `buat`, `masak`, `cuci`, `mandi`, `istirahat`, `sarapan`, `menyapu`, `mengepel`, `memotong`, `memasak`, `mencuci` | `Ibu memasak nasi.`, `Kami sarapan.` |
| Perubahan, hasil, dan keadaan | `mulai`, `selesai`, `berhenti`, `tumbuh`, `hidup`, `mati`, `menjadi`, `menang`, `kalah`, `gagal`, `berhasil`, `kembali`, `ada`, `punya`, `memiliki` | `Acara mulai.`, `Dia berhasil.` |
| Bentuk berimbuhan | `melihat`, `bekerja`, `bermain`, `menolong`, `mengikuti`, `menerima`, `mengembalikan`, `memperbaiki`, `mengunjungi`, `mengingatkan`, `menghitung`, `memutuskan`, `tersenyum` | `Mereka bekerja.`, `Dia tersenyum.` |
| Modalitas/kemampuan | `bisa`, `harus`, `perlu`, `boleh`, `dapat`, `hendak`, `mau`, `ingin` | `Kamu boleh pergi.`, `Saya harus belajar.` |

### Daftar lengkap verba kanonis yang diuji

Daftar berikut adalah sumber acuan lengkap untuk 165 verba yang dipertahankan. Daftar ini disamakan dengan kamus dan unit test agar tidak ada entri yang hanya tercatat sebagian dalam tabel kelompok di atas.

`terima`, `tolong`, `mohon`, `kembali`, `makan`, `minum`, `pergi`, `datang`, `pulang`, `tidur`, `bangun`, `duduk`, `berdiri`, `jalan`, `lari`, `melihat`, `lihat`, `dengar`, `bicara`, `katakan`, `jawab`, `baca`, `tulis`, `belajar`, `mengajar`, `bekerja`, `main`, `bermain`, `tahu`, `kenal`, `ingin`, `mau`, `suka`, `cinta`, `benci`, `tertawa`, `menangis`, `beli`, `jual`, `bayar`, `beri`, `ambil`, `taruh`, `bawa`, `buka`, `tutup`, `masuk`, `keluar`, `naik`, `turun`, `mulai`, `selesai`, `berhenti`, `tunggu`, `cari`, `temukan`, `pikir`, `ingat`, `lupa`, `coba`, `buat`, `masak`, `cuci`, `mandi`, `pakai`, `ganti`, `tinggal`, `hidup`, `mati`, `tumbuh`, `kirim`, `minta`, `tolak`, `setuju`, `bantu`, `percaya`, `bilang`, `mengerti`, `paham`, `ajak`, `undang`, `panggil`, `pindah`, `pilih`, `kumpul`, `bertemu`, `menang`, `kalah`, `gagal`, `berhasil`, `bertanya`, `bermimpi`, `menolong`, `mengikuti`, `menjadi`, `ada`, `punya`, `memiliki`, `bisa`, `harus`, `perlu`, `boleh`, `dapat`, `hendak`, `kelihatan`, `berkata`, `menyebut`, `mencatat`, `menyimpan`, `menghubungi`, `menelepon`, `menonton`, `menyanyi`, `menari`, `berenang`, `menyapu`, `mengepel`, `mencuci`, `memasak`, `memotong`, `membeli`, `menjual`, `membayar`, `memesan`, `meminjam`, `mengembalikan`, `membuka`, `menutup`, `menyalakan`, `mematikan`, `memperbaiki`, `merusak`, `membawa`, `mengantar`, `menjemput`, `mengirim`, `menerima`, `mencari`, `menemukan`, `memakai`, `melepas`, `mencoba`, `menunggu`, `membantu`, `istirahat`, `sarapan`, `memasuki`, `meninggalkan`, `mengunjungi`, `merawat`, `menjaga`, `mengingatkan`, `menjelaskan`, `berbicara`, `menjawab`, `membaca`, `menulis`, `menggambar`, `menghitung`, `memilih`, `memutuskan`, `berharap`, `merasa`, `tertarik`, `tersenyum`

**Keputusan POS:** `khawatir` dipindahkan dari `verba` ke `adjektiva` karena dalam penggunaan umum kata ini menyatakan keadaan/perasaan sebagai sifat, misalnya `Saya khawatir.` Entri lain dipertahankan sebagai verba kanonis sesuai skema satu-POS proyek. Kata seperti `selesai`, `hidup`, `mati`, `suka`, dan `cinta` dapat memiliki fungsi lain dalam konteks berbeda; label di kamus tetap dipilih satu untuk kebutuhan aturan.

**Status batch 7:** 166 entri diperiksa, 1 label POS disesuaikan, 165 label dipertahankan, dan unit test ditambahkan untuk mengunci seluruh keputusan. Jumlah kamus tetap 500.


## Audit batch 8 — nomina

Batch ini meninjau seluruh 76 entri yang berlabel `nomina`. Semua entri dipertahankan sebagai nomina kanonis; tidak ditemukan salah klasifikasi yang cukup jelas untuk mengubah label. Jumlah kamus tetap 500.

| Kelompok makna | Entri | Contoh penggunaan |
|---|---|---|
| Keluarga dan manusia | `orang`, `anak`, `ibu`, `bapak`, `ayah`, `mama`, `papa`, `adik`, `kakak`, `teman`, `guru`, `murid` | `Guru itu datang.`, `Adik membaca buku.` |
| Tempat dan lingkungan sosial | `rumah`, `sekolah`, `kampus`, `kantor`, `pasar`, `toko`, `kota`, `desa`, `negara`, `dunia` | `Rumah saya dekat sekolah.`, `Pasar ramai.` |
| Alam dan benda alam | `bumi`, `langit`, `laut`, `sungai`, `gunung`, `hutan`, `pohon`, `bunga`, `daun`, `air`, `api`, `tanah`, `batu`, `hujan`, `angin`, `matahari`, `bulan`, `bintang` | `Air sungai jernih.`, `Bunga itu indah.` |
| Waktu | `siang`, `malam`, `hari`, `minggu`, `tahun`, `waktu`, `jam`, `menit`, `detik`, `pagi`, `sore` | `Kami pulang sore.`, `Malam ini dingin.` |
| Makanan dan minuman | `makanan`, `minuman`, `kopi`, `teh`, `roti`, `ikan`, `ayam`, `daging`, `sayur`, `buah`, `telur`, `susu`, `gula`, `garam`, `nasi` | `Saya membeli roti.`, `Ibu memasak sayur.` |
| Benda dan konsep sehari-hari | `buku`, `nama`, `uang`, `harga`, `barang`, `pakaian`, `kamar`, `pintu`, `meja` | `Buku ada di meja.`, `Harga barang itu murah.` |
| Konsep abstrak | `kasih` | `Kasih ibu sepanjang masa.` |

**Keputusan POS:** seluruh entri dipertahankan sebagai `nomina`. Kata `kasih` dipilih sebagai nomina dengan makna rasa sayang; bentuk verbal percakapan seperti `kasih tahu` tidak mengubah POS kanonis tunggal yang dipilih untuk entri ini. `siang` dan `malam` dipertahankan sebagai nomina karena menamai bagian waktu. Kata `makanan` dan `minuman` adalah nomina turunan yang menamai sesuatu yang dikonsumsi.

**Status batch 8:** 76 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci semua label. Jumlah kamus tetap 500.


## Audit batch 9 — kata tanya

Batch ini meninjau seluruh 10 entri yang berlabel `tanya`. Seluruh kata dipertahankan sebagai kategori `tanya`, karena fungsi utamanya adalah membentuk pertanyaan atau meminta informasi.

| Kelompok | Entri | Contoh penggunaan |
|---|---|---|
| Menanyakan benda, identitas, waktu, tempat, alasan, cara, dan jumlah | `apa`, `siapa`, `kapan`, `mana`, `mengapa`, `kenapa`, `bagaimana`, `berapa` | `Apa kabar?`, `Siapa namamu?`, `Kapan kamu pulang?`, `Di mana rumahmu?`, `Bagaimana caranya?` |
| Bentuk tanya berimbuhan | `apakah`, `siapakah` | `Apakah kamu sudah makan?`, `Siapakah orang itu?` |

**Keputusan POS:** semua 10 entri dipertahankan sebagai `tanya`. Bentuk `apakah` dan `siapakah` tetap masuk kategori tanya dalam skema POS tunggal proyek ini; tidak dipecah menjadi beberapa POS. Bentuk multi-kata seperti `di mana`, `ke mana`, dan `dari mana` tidak ditambahkan sebagai entri kamus karena kamus hanya menyimpan token tunggal.

**Status batch 9:** 10 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci seluruh label. Jumlah kamus tetap 500.


## Audit batch 10 — konjungsi dan preposisi

Batch ini meninjau 50 entri: 26 konjungsi dan 24 preposisi. Dua entri (`seperti` dan `daripada`) sudah diperiksa pada batch 1; 48 entri lainnya ditinjau pada batch ini. Semua label dipertahankan; tidak ada perubahan pada kamus.

### Konjungsi (26)

| Kelompok fungsi | Entri | Contoh |
|---|---|---|
| Penambahan dan pilihan | `dan`, `atau`, `tetapi`, `tapi`, `serta` | `Saya dan kamu belajar.`, `Teh atau kopi?` |
| Sebab, syarat, akibat, dan tujuan | `karena`, `jika`, `kalau`, `apabila`, `sehingga`, `lalu`, `supaya`, `agar` | `Saya pulang karena hujan.`, `Jika sempat, saya datang.` |
| Waktu dan urutan | `bahwa`, `ketika`, `saat`, `setelah`, `sebelum`, `lalu`, `kemudian` | `Setelah makan, kami pergi.`, `Dia datang lalu duduk.` |
| Pertentangan dan penjelasan | `kemudian`, `serta`, `meskipun`, `walaupun`, `namun`, `sedangkan`, `padahal`, `maka`, `sementara` | `Saya ingin pergi, tetapi hujan.`, `Dia diam, padahal tahu.` |

### Preposisi (24)

| Fungsi | Entri | Contoh |
|---|---|---|
| Tempat dan arah | `seperti`, `daripada`, `di`, `atas`, `bawah`, `antara`, `menuju` | `Buku di meja.`, `Kami pergi ke pasar.` |
| Hubungan dan sasaran | `ke`, `dari`, `pada`, `dengan`, `oleh`, `tentang`, `untuk`, `terhadap` | `Surat dari ibu.`, `Hadiah untuk adik.` |
| Batas, rentang, dan ketiadaan | `menuju`, `terhadap`, `sampai`, `hingga`, `tanpa`, `sejak`, `selama`, `sekitar`, `dekat` | `Toko buka sampai malam.`, `Dia pergi tanpa payung.` |

**Keputusan POS:** seluruh entri dipertahankan sesuai kategori saat ini. Kata yang bisa muncul dalam fungsi lain, seperti `saat`, `setelah`, `sebelum`, `sampai`, `hingga`, dan `selama`, diberi satu POS kanonis berdasarkan penggunaan penghubung atau pengantar frasa yang umum. Kata `atas` dan `bawah` dipertahankan sebagai preposisi kanonis dalam pola seperti `di atas` dan `di bawah`. Tidak ada entri multi-kata yang ditambahkan.

**Status batch 10:** 50 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci semua label. Jumlah kamus tetap 500.


## Audit batch 11 — numeralia

Batch ini meninjau 15 entri numeralia yang belum tercakup dalam batch 2: `tiga`, `empat`, `lima`, `enam`, `tujuh`, `delapan`, `sembilan`, `sepuluh`, `seratus`, `seribu`, `sejuta`, `nol`, `ketiga`, `keempat`, `kelima`.

| Kelompok | Entri | Contoh penggunaan |
|---|---|---|
| Bilangan pokok | `nol`, `tiga`, `empat`, `lima`, `enam`, `tujuh`, `delapan`, `sembilan`, `sepuluh`, `seratus`, `seribu`, `sejuta` | `Ada tiga buku.`, `Harganya seratus rupiah.` |
| Bilangan tingkat | `ketiga`, `keempat`, `kelima` | `Dia mendapat juara ketiga.` |

**Keputusan POS:** seluruh 15 entri dipertahankan sebagai `numeralia`. Bentuk `nol` menyatakan nilai bilangan, sedangkan `seratus`, `seribu`, dan `sejuta` menyatakan bilangan pokok. Bentuk `ketiga`, `keempat`, dan `kelima` menyatakan urutan. Semuanya tetap satu token dan satu POS sesuai rancangan kamus.

**Status batch 11:** 15 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci semua label. Jumlah kamus tetap 500.

## Langkah audit berikutnya

- [ ] Tinjau seluruh 500 entri dengan contoh kalimat.
- [ ] Tinjau kembali kata yang POS kanonisnya masih meragukan.
- [ ] Tambahkan contoh uji untuk setiap kategori POS.
- [ ] Jalankan validator dan unit test setelah setiap perubahan kamus.
