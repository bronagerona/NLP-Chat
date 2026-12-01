# Cakupan Morphological Analyzer

## Prinsip

- Kamus tetap berisi tepat 500 lema/kata dasar; bentuk berimbuhan atau bentuk ulang tidak ditambahkan ke kamus.
- Setiap kandidat hasil analisis harus cocok persis dengan entri kamus sebelum diterima.
- POS hasil analisis selalu diambil dari satu label POS lemma di kamus.
- Jika tidak ada kandidat yang cocok, token tetap `unknown`; analyzer tidak menebak.

## Reduplikasi

Didukung:
- Reduplikasi penuh identik dengan tanda hubung, misalnya `buku-buku`.
- Tokenizer menghasilkan tiga token (`buku`, `-`, `buku`); analyzer menggabungkannya menjadi satu hasil dengan lemma `buku`.
- Penggabungan hanya dilakukan jika bentuk dasarnya tersedia di kamus.

Belum didukung:
- Reduplikasi berubah bunyi seperti `sayur-mayur`.
- Reduplikasi sebagian dan bentuk ulang yang mendapat imbuhan.
- Bentuk tanpa tanda hubung atau pola yang tidak sesuai tokenisasi.

Bentuk yang belum didukung tidak boleh dipaksakan menjadi lemma.

## Morfofonemik prefiks nasal

Aturan kandidat pemulihan konsonan awal yang diuji:
- `mem-` dapat memulihkan `p` yang luluh.
- `men-` dapat memulihkan `t` yang luluh.
- `meng-` dapat memulihkan `k` yang luluh.
- `meny-` dapat memulihkan `s` yang luluh.

Analyzer juga menguji bentuk nasal yang tidak memerlukan pemulihan konsonan, misalnya bentuk yang dasarnya diawali vokal. Semua kandidat tetap harus cocok persis dengan kamus.

## Batasan

Cakupan ini bukan parser morfologi lengkap Bahasa Indonesia. Analyzer belum mengklaim menangani seluruh variasi alomorf, perubahan fonem, bentuk serapan, bentuk tidak baku, atau ambiguitas leksikal. Jika aturan tidak menghasilkan lemma yang terverifikasi, hasilnya tetap `unknown`.

## Pengujian

Kasus uji berada di `tests/test_morphological_analyzer.py`, terpisah dari kamus. Kalimat atau bentuk uji tidak pernah dimasukkan sebagai entri kamus.
