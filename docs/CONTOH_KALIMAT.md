# Contoh Kalimat Kamus

Dokumen ini mencatat cakupan contoh kalimat untuk 500 entri kamus. Setiap entri harus memiliki minimal satu kalimat Bahasa Indonesia sehari-hari yang memuat kata sasaran sebagai token utuh menurut tokenizer proyek.

## Format data

Data disimpan di `data/contoh_kalimat.json` dengan bentuk objek JSON: setiap key adalah kata kamus dan nilainya berupa daftar kalimat. Daftar memungkinkan penambahan beberapa konteks untuk kata yang berpotensi ambigu.

## Batch 1 — pronomina, penunjuk, dan konjungsi

**Cakupan:** 30 kata.

- Pronomina: `saya`, `aku`, `kamu`, `engkau`, `anda`, `dia`, `ia`, `beliau`, `kami`, `kita`, `mereka`, `kalian`.
- Penunjuk: `ini`, `itu`, `tersebut`, `sini`, `situ`, `sana`, `begini`, `begitu`.
- Konjungsi: `dan`, `atau`, `tetapi`, `tapi`, `karena`, `jika`, `kalau`, `apabila`, `sehingga`, `lalu`.

Semua 30 kata memiliki minimal satu contoh kalimat. Bentuk terikat `ku`, `kau`, dan `mu` belum dimasukkan karena perlu validasi khusus untuk klitik.

**Status batch 1:** 30 contoh ditambahkan; validator dan unit test disiapkan untuk memeriksa keberadaan kata sebagai token utuh. Batch ini belum menyelesaikan audit contoh untuk seluruh 500 kata.

## Batch 2 — kata tanya dan preposisi

**Cakupan:** 34 kata baru.

- Kata tanya: `apa`, `siapa`, `kapan`, `mana`, `mengapa`, `kenapa`, `bagaimana`, `berapa`, `apakah`, `siapakah`.
- Preposisi: `seperti`, `daripada`, `di`, `ke`, `dari`, `pada`, `dengan`, `oleh`, `tentang`, `untuk`, `bagi`, `dalam`, `atas`, `bawah`, `antara`, `menuju`, `terhadap`, `sampai`, `hingga`, `tanpa`, `sejak`, `selama`, `sekitar`, `dekat`.

Setiap kata memiliki minimal satu contoh kalimat. Untuk preposisi `di`, `ke`, dan `dari`, contoh menggunakan pemakaian terpisah sebagai kata depan, bukan imbuhan.

**Status batch 2:** 34 contoh ditambahkan. Total cakupan saat ini: 64 kata unik dari 500.

## Validasi

Jalankan:

```bash
python scripts/validate_contoh.py
python -m unittest discover -s tests -v
```

## Pekerjaan tersisa

- [ ] Tambahkan contoh kalimat untuk entri kamus yang belum tercakup.
- [ ] Tinjau kewajaran dan kealamian setiap contoh.
- [ ] Tambahkan contoh tambahan untuk kata yang memerlukan lebih dari satu konteks.


## Batch 3 — numeralia (kata bilangan)

**Cakupan:** 28 kata baru.

`satu`, `dua`, `tiga`, `empat`, `lima`, `enam`, `tujuh`, `delapan`, `sembilan`, `sepuluh`, `sebelas`, `belas`, `puluh`, `seratus`, `seribu`, `sejuta`, `nol`, `pertama`, `kedua`, `ketiga`, `keempat`, `kelima`, `banyak`, `sedikit`, `semua`, `beberapa`, `setiap`, `seluruh`.

Setiap kata memiliki minimal satu contoh kalimat. Kata `belas` dan `puluh` dicontohkan sebagai komponen bilangan yang muncul terpisah, misalnya dalam bilangan majemuk.

**Status batch 3:** 28 contoh ditambahkan. Total cakupan saat ini: 92 kata unik dari 500.


## Batch 4 — interjeksi dan partikel

**Cakupan:** 25 kata baru.

- Interjeksi: `halo`, `hai`, `hei`, `selamat`, `makasih`, `maaf`, `oke`, `wah`, `aduh`, `hore`, `permisi`, `silakan`, `astaga`, `ayo`, `yuk`.
- Partikel: `saja`, `aja`, `sih`, `dong`, `kok`, `deh`, `lah`, `kan`, `ya`, `pun`.

Setiap kata memiliki minimal satu contoh dalam kalimat sehari-hari. Contoh disusun mengikuti satu POS kanonis per entri di kamus.

**Status batch 4:** 25 contoh ditambahkan. Total cakupan saat ini: 117 kata unik dari 500.


## Batch 5 — adverbia (kata keterangan)

**Cakupan:** 46 kata baru.

`tidak`, `bukan`, `jangan`, `belum`, `tak`, `nggak`, `gak`, `enggak`, `ga`, `sudah`, `masih`, `sangat`, `sekali`, `agak`, `cukup`, `terlalu`, `lebih`, `paling`, `juga`, `hanya`, `cuma`, `selalu`, `sering`, `jarang`, `kadang`, `pernah`, `segera`, `hampir`, `sekarang`, `nanti`, `tadi`, `kemarin`, `besok`, `lusa`, `dulu`, `kini`, `mungkin`, `pasti`, `tentu`, `memang`, `langsung`, `perlahan`, `lagi`, `pula`, `terus`, `sungguh`.

Contoh menggunakan pemakaian sehari-hari dan mengikuti satu POS kanonis setiap kata di kamus. Variasi lisan seperti `nggak`, `gak`, dan `ga` tetap dicontohkan sebagai bentuk yang terdaftar secara terpisah.

**Status batch 5:** 46 contoh ditambahkan. Total cakupan saat ini: 163 kata unik dari 500.


## Batch 6 — adjektiva (kata sifat)

**Cakupan:** 77 kata baru.

`baru`, `benar`, `besar`, `kecil`, `baik`, `buruk`, `bagus`, `jelek`, `tinggi`, `rendah`, `panjang`, `pendek`, `lebar`, `sempit`, `tebal`, `tipis`, `berat`, `ringan`, `cepat`, `lambat`, `mudah`, `sulit`, `lama`, `tua`, `muda`, `panas`, `dingin`, `hangat`, `basah`, `kering`, `bersih`, `kotor`, `cantik`, `indah`, `jelas`, `enak`, `lezat`, `pahit`, `manis`, `asin`, `pedas`, `senang`, `sedih`, `gembira`, `marah`, `takut`, `lapar`, `haus`, `kenyang`, `capek`, `sakit`, `sehat`, `pintar`, `bodoh`, `rajin`, `malas`, `kaya`, `miskin`, `mahal`, `murah`, `penuh`, `kosong`, `sama`, `beda`, `jauh`, `bahagia`, `kesal`, `bosan`, `ramai`, `sepi`, `aman`, `berbahaya`, `kuat`, `lemah`, `gelap`, `terang`, `khawatir`.

Setiap kata diberi contoh kalimat sehari-hari dan tetap menggunakan satu POS kanonis sesuai kamus.

**Status batch 6:** 77 contoh ditambahkan. Total cakupan saat ini: 240 kata unik dari 500.


## Batch 7A — verba (kata kerja), bagian 1

**Cakupan:** 30 kata pertama dari kelompok verba.

`terima`, `tolong`, `mohon`, `kembali`, `makan`, `minum`, `pergi`, `datang`, `pulang`, `tidur`, `bangun`, `duduk`, `berdiri`, `jalan`, `lari`, `melihat`, `lihat`, `dengar`, `bicara`, `katakan`, `jawab`, `baca`, `tulis`, `belajar`, `mengajar`, `bekerja`, `main`, `bermain`, `tahu`, `kenal`.

Contoh disusun dalam konteks percakapan dan kegiatan sehari-hari.

**Status batch 7A:** 30 contoh ditambahkan. Total cakupan saat ini: 270 kata unik dari 500.


## Batch 7B — verba (kata kerja), bagian 2

**Cakupan:** 30 kata berikutnya.

`ingin`, `mau`, `suka`, `cinta`, `benci`, `tertawa`, `menangis`, `beli`, `jual`, `bayar`, `beri`, `ambil`, `taruh`, `bawa`, `buka`, `tutup`, `masuk`, `keluar`, `naik`, `turun`, `mulai`, `selesai`, `berhenti`, `tunggu`, `cari`, `temukan`, `pikir`, `ingat`, `lupa`, `coba`.

Contoh menggunakan konteks kegiatan dan percakapan sehari-hari.

**Status batch 7B:** 30 contoh ditambahkan. Total cakupan saat ini: 300 kata unik dari 500.


## Batch 7C — verba (kata kerja), bagian 3

**Cakupan:** 30 kata berikutnya.

`buat`, `masak`, `cuci`, `mandi`, `pakai`, `ganti`, `tinggal`, `hidup`, `mati`, `tumbuh`, `kirim`, `minta`, `tolak`, `setuju`, `bantu`, `percaya`, `bilang`, `mengerti`, `paham`, `ajak`, `undang`, `panggil`, `pindah`, `pilih`, `kumpul`, `bertemu`, `menang`, `kalah`, `gagal`, `berhasil`.

Contoh menggunakan konteks kegiatan dan percakapan sehari-hari.

**Status batch 7C:** 30 contoh ditambahkan. Total cakupan saat ini: 330 kata unik dari 500.


## Batch 7D — verba (kata kerja), bagian 4

**Cakupan:** 30 kata berikutnya.

`bertanya`, `bermimpi`, `menolong`, `mengikuti`, `menjadi`, `ada`, `punya`, `memiliki`, `bisa`, `harus`, `perlu`, `boleh`, `dapat`, `hendak`, `kelihatan`, `berkata`, `menyebut`, `mencatat`, `menyimpan`, `menghubungi`, `menelepon`, `menonton`, `menyanyi`, `menari`, `berenang`, `menyapu`, `mengepel`, `mencuci`, `memasak`, `memotong`.

Contoh memakai konteks sehari-hari dan tetap mengikuti POS tunggal dalam kamus.

**Status batch 7D:** 30 contoh ditambahkan. Total cakupan saat ini: 360 kata unik dari 500.


## Batch 7E — verba (kata kerja), bagian 5

**Cakupan:** 30 kata berikutnya.

`membeli`, `menjual`, `membayar`, `memesan`, `meminjam`, `mengembalikan`, `membuka`, `menutup`, `menyalakan`, `mematikan`, `memperbaiki`, `merusak`, `membawa`, `mengantar`, `menjemput`, `mengirim`, `menerima`, `mencari`, `menemukan`, `memakai`, `melepas`, `mencoba`, `menunggu`, `membantu`, `istirahat`, `sarapan`, `memasuki`, `meninggalkan`, `mengunjungi`, `merawat`.

Contoh menggambarkan kegiatan rumah, sekolah, pekerjaan, dan interaksi sehari-hari.

**Status batch 7E:** 30 contoh ditambahkan. Total cakupan saat ini: 390 kata unik dari 500.


## Batch 7F — verba (kata kerja), bagian 6

**Cakupan:** 15 kata terakhir dari kelompok verba.

`menjaga`, `mengingatkan`, `menjelaskan`, `berbicara`, `menjawab`, `membaca`, `menulis`, `menggambar`, `menghitung`, `memilih`, `memutuskan`, `berharap`, `merasa`, `tertarik`, dan `tersenyum`.

Contoh memakai situasi sehari-hari di rumah, sekolah, dan lingkungan sekitar.

**Status batch 7F:** 15 contoh ditambahkan. Total cakupan saat ini: 405 kata unik dari 500.


## Batch 8 — konjungsi lanjutan

**Cakupan:** 16 konjungsi yang belum memiliki contoh.

`kemudian`, `serta`, `meskipun`, `walaupun`, `supaya`, `agar`, `bahwa`, `ketika`, `saat`, `setelah`, `sebelum`, `namun`, `sedangkan`, `padahal`, `maka`, dan `sementara`.

Contoh memakai hubungan antarklausa yang umum dalam percakapan dan tulisan sehari-hari.

**Status batch 8:** 16 contoh ditambahkan. Total cakupan saat ini: 421 kata unik dari 500.


## Batch 9 — nomina (kata benda), bagian 1

**Cakupan:** 30 nomina pertama dari daftar yang belum memiliki contoh.

`kasih`, `siang`, `malam`, `rumah`, `buku`, `nasi`, `nama`, `orang`, `anak`, `ibu`, `bapak`, `ayah`, `mama`, `papa`, `adik`, `kakak`, `teman`, `guru`, `murid`, `sekolah`, `kampus`, `kantor`, `pasar`, `toko`, `kota`, `desa`, `negara`, `dunia`, `bumi`, dan `langit`.

Contoh dibuat sebagai kalimat sehari-hari, bukan template dialog.

**Status batch 9:** 30 contoh ditambahkan. Total cakupan saat ini: 451 kata unik dari 500.


## Batch 10 — nomina (kata benda), bagian 2

**Cakupan:** 30 nomina berikutnya yang belum memiliki contoh.

`laut`, `sungai`, `gunung`, `hutan`, `pohon`, `bunga`, `daun`, `air`, `api`, `tanah`, `batu`, `hujan`, `angin`, `matahari`, `bulan`, `bintang`, `hari`, `minggu`, `tahun`, `waktu`, `jam`, `menit`, `detik`, `pagi`, `sore`, `makanan`, `minuman`, `kopi`, `teh`, dan `roti`.

Contoh berupa kalimat sehari-hari untuk menguji pengenalan kata dan POS, bukan template dialog.

**Status batch 10:** 30 contoh ditambahkan. Total cakupan saat ini: 481 kata unik dari 500.
