# Cakupan Morphological Analyzer

## Prinsip

- Kamus tetap berisi tepat 500 lema/kata dasar; bentuk berimbuhan atau bentuk ulang tidak ditambahkan ke kamus.
- Setiap kandidat hasil analisis harus cocok persis dengan entri kamus sebelum diterima.
- POS hasil analisis selalu diambil dari satu label POS lemma di kamus.
- Jika tidak ada kandidat yang cocok, token tetap `unknown`; analyzer tidak menebak.

## Reduplikasi

Didukung:
- Reduplikasi penuh identik dengan tanda hubung, misalnya `buku-buku`.
- Reduplikasi penuh dengan imbuhan/klitik pada salah satu atau kedua unsur, misalnya `berjalan-jalan`, `membaca-baca`, dan `buku-bukunya`.
- Setiap unsur dianalisis secara morfologis secara terpisah; penggabungan hanya dilakukan jika keduanya menghasilkan lemma kamus yang sama.
- POS hasil gabungan diambil dari satu entri lemma kamus.

Belum didukung:
- Reduplikasi berubah bunyi seperti `sayur-mayur`.
- Reduplikasi sebagian dan bentuk tanpa tanda hubung atau pola yang tidak sesuai tokenisasi.

Bentuk yang belum didukung tidak boleh dipaksakan menjadi lemma.

## Pencegahan false positive

- Kecocokan utuh dengan entri kamus selalu diprioritaskan sebelum aturan imbuhan.
- Seluruh 500 entri kamus diuji dan harus tetap menghasilkan dirinya sendiri sebagai lemma dengan status `kata_dasar`.
- Kata mandiri yang kebetulan diawali rangkaian mirip prefiks atau diakhiri rangkaian mirip sufiks tidak boleh dipotong jika cocok persis dengan kamus.
- Jika token tidak cocok dengan kamus dan tidak memiliki kandidat lemma yang terverifikasi, hasilnya tetap `unknown`.

## Morfofonemik prefiks nasal

Aturan kandidat pemulihan konsonan awal yang diuji:
- `mem-` dapat memulihkan `p` yang luluh.
- `men-` dapat memulihkan `t` yang luluh.
- `meng-` dapat memulihkan `k` yang luluh.
- `meny-` dapat memulihkan `s` yang luluh.
- Pola nasal yang konsonan awal dasarnya tetap dipertahankan juga diuji, misalnya bentuk dengan dasar berawalan `c`, `d`, `j`, `g`, dan `h`.

Pengujian mencakup bentuk turunan berlapis seperti `penulisan`, `pemukulan`, dan `penyusunan`. Kandidat tetap harus cocok persis dengan kamus.

## Batasan

Cakupan ini bukan parser morfologi lengkap Bahasa Indonesia. Analyzer belum mengklaim menangani seluruh variasi alomorf, perubahan fonem, bentuk serapan, bentuk tidak baku, atau ambiguitas leksikal. Jika aturan tidak menghasilkan lemma yang terverifikasi, hasilnya tetap `unknown`.

## Pengujian

Kasus uji berada di `tests/test_morphological_analyzer.py`, terpisah dari kamus. Kalimat atau bentuk uji tidak pernah dimasukkan sebagai entri kamus.

## Klitik

Didukung secara konservatif:
- Proklitik `ku-` dan `kau-` pada bentuk yang melekat, misalnya `kubaca` dan `kaubaca`.
- Enklitik `-ku`, `-mu`, dan `-nya`, misalnya `bukuku`, `rumahmu`, dan `bukunya`.
- Klitik pada bentuk berimbuhan diproses dengan melepas klitik terluar, lalu menelusuri imbuhan pada sisa bentuk.
- Sisa bentuk dapat diproses melalui beberapa lapis aturan; setiap tahap harus mengurangi panjang bentuk dan hasil akhir wajib cocok persis dengan lemma kamus.
- Kecocokan kata utuh di kamus tetap diprioritaskan; entri `ku`, `kau`, dan `mu` tidak dipotong.

## Kombinasi imbuhan bertingkat

Didukung secara terbatas melalui pencarian bertahap dengan batas maksimum tiga lapis transformasi. Contoh yang diuji:
- `memperbaiki` → `baik`
- `mempermainkan` → `main`
- `memperbaikinya` → `baik`

Urutan pelepasan klitik terluar diprioritaskan sebelum imbuhan pada bentuk tersisa. Semua jalur tetap dibatasi pada aturan yang terdaftar dan verifikasi lemma kamus. Batas kedalaman mencegah pencarian tanpa akhir dan menekan pemotongan berlebihan.

Bentuk yang tidak menghasilkan lemma terverifikasi tetap `unknown`. Implementasi ini belum mengklaim menyelesaikan seluruh variasi klitik, pemisahan morfem ambigu, atau semua kombinasi imbuhan bertingkat.
