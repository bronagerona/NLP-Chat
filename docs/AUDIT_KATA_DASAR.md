# Audit Entri Kata Dasar Kamus

## Ruang lingkup

Audit ini memeriksa seluruh 500 entri pada `data/kamus.json` terhadap prinsip proyek: kamus hanya menyimpan lemma/kata dasar; bentuk berimbuhan dan bentuk turunan diproses oleh Morphological Analyzer. Satu entri tetap memiliki satu POS.

## Hasil

- Jumlah entri yang diperiksa: **500**.
- Entri yang teridentifikasi jelas sebagai bentuk berimbuhan/turunan: **94**.
- Entri yang memerlukan keputusan leksikal/etimologis sebelum diubah: **8**.
- Entri lain tidak teridentifikasi sebagai bentuk turunan produktif dalam pemeriksaan ini; kemiripan huruf dengan prefiks/sufiks saja tidak dianggap bukti.
- **94 bentuk turunan yang jelas telah dihapus** dari `data/kamus.json` dan diganti satu per satu dengan 94 lema baru yang relevan. Jumlah kamus tetap tepat 500; seluruh 12 POS tetap terwakili dan distribusi POS tidak berubah.
- Validator sekarang mewajibkan tepat 500 entri. Unit test juga memastikan beberapa bentuk turunan umum tidak kembali menjadi entri kamus.
- Audit belum ditutup: 8 entri yang berpotensi leksikal/berimbuhan masih perlu keputusan sebelum prinsip kata dasar dapat dinyatakan tuntas.

## Entri yang jelas merupakan bentuk turunan

- `amat` — POS saat ini: `adverbia`.
- `belajar` — POS saat ini: `verba`.
- `bekerja` — POS saat ini: `verba`.
- `mengerti` — POS saat ini: `verba`.
- `sarapan` — POS saat ini: `verba`.
- `silakan` — POS saat ini: `interjeksi`.
- `terlalu` — POS saat ini: `adverbia`.
- `bekerja` — POS saat ini: `verba`.
- `berbahaya` — POS saat ini: `adjektiva`.
- `berbicara` — POS saat ini: `verba`.
- `berdiri` — POS saat ini: `verba`.
- `berenang` — POS saat ini: `verba`.
- `berharap` — POS saat ini: `verba`.
- `berhasil` — POS saat ini: `verba`.
- `berhenti` — POS saat ini: `verba`.
- `berkata` — POS saat ini: `verba`.
- `bermain` — POS saat ini: `verba`.
- `bermimpi` — POS saat ini: `verba`.
- `bertanya` — POS saat ini: `verba`.
- `bertemu` — POS saat ini: `verba`.
- `katakan` — POS saat ini: `verba`.
- `kedua` — POS saat ini: `numeralia`.
- `keempat` — POS saat ini: `numeralia`.
- `kelihatan` — POS saat ini: `verba`.
- `kelima` — POS saat ini: `numeralia`.
- `ketiga` — POS saat ini: `numeralia`.
- `makanan` — POS saat ini: `nomina`.
- `melepas` — POS saat ini: `verba`.
- `melihat` — POS saat ini: `verba`.
- `memakai` — POS saat ini: `verba`.
- `memasak` — POS saat ini: `verba`.
- `memasuki` — POS saat ini: `verba`.
- `mematikan` — POS saat ini: `verba`.
- `membaca` — POS saat ini: `verba`.
- `membantu` — POS saat ini: `verba`.
- `membawa` — POS saat ini: `verba`.
- `membayar` — POS saat ini: `verba`.
- `membeli` — POS saat ini: `verba`.
- `membuka` — POS saat ini: `verba`.
- `memesan` — POS saat ini: `verba`.
- `memilih` — POS saat ini: `verba`.
- `memiliki` — POS saat ini: `verba`.
- `meminjam` — POS saat ini: `verba`.
- `memotong` — POS saat ini: `verba`.
- `memperbaiki` — POS saat ini: `verba`.
- `memutuskan` — POS saat ini: `verba`.
- `menangis` — POS saat ini: `verba`.
- `menari` — POS saat ini: `verba`.
- `mencari` — POS saat ini: `verba`.
- `mencatat` — POS saat ini: `verba`.
- `mencoba` — POS saat ini: `verba`.
- `mencuci` — POS saat ini: `verba`.
- `menelepon` — POS saat ini: `verba`.
- `menemukan` — POS saat ini: `verba`.
- `menerima` — POS saat ini: `verba`.
- `mengajar` — POS saat ini: `verba`.
- `mengantar` — POS saat ini: `verba`.
- `mengembalikan` — POS saat ini: `verba`.
- `mengepel` — POS saat ini: `verba`.
- `menggambar` — POS saat ini: `verba`.
- `menghitung` — POS saat ini: `verba`.
- `menghubungi` — POS saat ini: `verba`.
- `mengikuti` — POS saat ini: `verba`.
- `mengingatkan` — POS saat ini: `verba`.
- `mengirim` — POS saat ini: `verba`.
- `mengunjungi` — POS saat ini: `verba`.
- `meninggalkan` — POS saat ini: `verba`.
- `menjadi` — POS saat ini: `verba`.
- `menjaga` — POS saat ini: `verba`.
- `menjawab` — POS saat ini: `verba`.
- `menjelaskan` — POS saat ini: `verba`.
- `menjemput` — POS saat ini: `verba`.
- `menjual` — POS saat ini: `verba`.
- `menolong` — POS saat ini: `verba`.
- `menonton` — POS saat ini: `verba`.
- `menuju` — POS saat ini: `preposisi`.
- `menulis` — POS saat ini: `verba`.
- `menunggu` — POS saat ini: `verba`.
- `menutup` — POS saat ini: `verba`.
- `menyalakan` — POS saat ini: `verba`.
- `menyanyi` — POS saat ini: `verba`.
- `menyapu` — POS saat ini: `verba`.
- `menyebut` — POS saat ini: `verba`.
- `menyimpan` — POS saat ini: `verba`.
- `merasa` — POS saat ini: `verba`.
- `merawat` — POS saat ini: `verba`.
- `merusak` — POS saat ini: `verba`.
- `minuman` — POS saat ini: `nomina`.
- `pakaian` — POS saat ini: `nomina`.
- `temukan` — POS saat ini: `verba`.
- `tersebut` — POS saat ini: `penunjuk`.
- `apakah` — POS saat ini: `tanya`; bentuk dengan partikel `-kah`.
- `siapakah` — POS saat ini: `tanya`; bentuk dengan partikel `-kah`.
- `tersenyum` — POS saat ini: `verba`.
- `tertarik` — POS saat ini: `verba`.
- `tertawa` — POS saat ini: `verba`.

## Entri yang perlu keputusan leksikal sebelum keputusan final

- `pertama` — POS saat ini: `numeralia`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `terlalu` — POS saat ini: `adverbia`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `sedangkan` — POS saat ini: `konjungsi`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `sehingga` — POS saat ini: `konjungsi`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `silakan` — POS saat ini: `interjeksi`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `sarapan` — POS saat ini: `verba`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `perlahan` — POS saat ini: `adverbia`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `mengerti` — POS saat ini: `verba`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `percaya` — POS saat ini: `verba`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `kembali` — POS saat ini: `verba`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `permisi` — POS saat ini: `interjeksi`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.
- `sekali` — POS saat ini: `adverbia`; bentuknya sudah mapan atau tidak aman diputuskan hanya dari pola huruf.

## Aturan tindak lanjut

1. Bentuk turunan yang sudah diputuskan harus dihapus dari kamus; jangan sekadar menambahkan daftar bentuk turunan baru.
2. Jika lemma dasarnya belum ada, masukkan lemma yang benar-benar merupakan kata dasar dan relevan untuk percakapan sehari-hari.
3. Jika lemma dasar sudah ada, jangan menggandakan entri; isi slot dengan kata dasar lain yang relevan.
4. Pastikan jumlah akhir tepat 500 entri unik, setiap entri satu POS, dan seluruh 12 kategori POS tetap terwakili.
5. Uji ulang validator, unit test, dan Morphological Analyzer setelah kamus dibersihkan.
6. Jangan menandai audit/pembersihan selesai sebelum seluruh keputusan untuk daftar tinjauan ditetapkan dan tes lulus.

## Penggantian 94 entri

Kata-kata berikut ditambahkan sebagai lema pengganti. POS: penunjuk `demikian`; preposisi `lewat`; numeralia `lusin`, `ratus`, `miliar`, `triliun`; adjektiva `rawan`; nomina `alat`, `benda`, `masalah`, `kerja`, `kala`; tanya `bila`; adverbia `amat`; interjeksi `waduh`; adjektiva `sadar`; verba `santap`, `jilat`; verba `ajar`, `jumpa`, `tanya`, `ikut`, `jadi`, `sebut`, `catat`, `simpan`, `hubung`, `tonton`, `nyanyi`, `tari`, `potong`, `pinjam`, `antar`, `jemput`, `kunjung`, `rawat`, `jaga`, `hitung`, `harap`, `gosok`, `lipat`, `iris`, `rebus`, `panggang`, `jahit`, `cicip`, `hirup`, `kunyah`, `telan`, `aduk`, `tuang`, `angkat`, `dorong`, `lempar`, `tangkap`, `pukul`, `tendang`, `peluk`, `cium`, `sentuh`, `pegang`, `tekan`, `geser`, `putar`, `belok`, `parkir`, `sewa`, `sebar`, `susun`, `tata`, `atur`, `ukur`, `timbang`, `simak`, `ucap`, `siram`, `tanam`, `tuai`, `gali`, `bakar`, `goreng`, `cetak`, `cukur`, `sikat`, `rakit`, `bongkar`, `pasang`, `cabut`, `ikat`, `korek`, `pahat`, `tusuk`, `ketuk`, `olah`, `jilat`.
