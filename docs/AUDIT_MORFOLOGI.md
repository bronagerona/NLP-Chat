# Audit Isi Kamus dan Morfologi

Tanggal: 3 Desember 2026

## Status sumber data

Audit dilakukan pada `data/kamus.json`, commit/blob SHA `1ab519405b6db98758e1e3a2bdc367f3ff8917de`. Kamus inti tidak diubah selama audit ini.

| Pemeriksaan | Hasil |
|---|---:|
| Total lemma inti | 551 |
| Lemma dengan turunan | 331 |
| Bentuk turunan | 1576 |
| Lemma tanpa turunan | 220 |
| Bentuk turunan duplikat | 0 |
| Bentuk turunan yang bertabrakan dengan lemma inti | 0 |
| Turunan tanpa POS atau pola | 0 |

## Temuan

### 1. Struktur teknis relatif konsisten

- Semua 551 entri memiliki satu nilai POS pada tingkat lemma.
- Setiap bentuk turunan menyimpan POS dan pola sendiri.
- Tidak ditemukan bentuk turunan ganda yang dimiliki lebih dari satu lemma.
- Tidak ditemukan bentuk turunan yang sama dengan lemma inti.
- Tidak ditemukan metadata turunan yang kosong.

### 2. Label pola tidak konsisten

Ditemukan 58 variasi label pola. Beberapa label memakai tanda hubung ganda atau format tidak seragam, misalnya:

- `me--kan` untuk `menjalankan`, `memberikan`, dan `mengerjakan`
- `di--kan` untuk `dijalankan`, `diberikan`, dan `dikerjakan`
- `memper--kan` dan `diper--kan`
- `mempe--kan` dan `dipe--kan`
- `- an` (ada spasi)
- label seperti `bel-`, `pel-`, dan `pel-an` bercampur dengan label awalan lain.

Ini perlu diseragamkan sesuai label operasional sederhana yang disepakati. Bentuk permukaan tidak boleh diubah hanya demi menyeragamkan label.

### 3. Bentuk turunan perlu audit linguistik

Lolos pemeriksaan JSON dan duplikasi tidak berarti bentuknya benar atau lazim. Ada beberapa contoh yang patut ditinjau:

- `sikatan`, `penyikat`, `penyikatan` dari `sikat`
- `korekan`, `pengorek`, `pengorekan` dari `korek`
- `terketuk` dari `ketuk`
- `terolah` dari `olah`
- `penjilatan` dari `jilat`
- `persepatuan` dari `sepatu`
- `baju-bajuan` dari `baju`
- `piringan` dari `piring`
- `mengebunkan` dan `dikebunkan` dari `kebun`
- `membuangi` dan `dibuangi` dari `buang`
- `menerbangi` dan `diterbangi` dari `terbang`
- `hapusan` dari `hapus`
- `memobilisasi` dan `mobilisasi` yang perlu diperiksa hubungan maknanya dengan lemma `mobil`.

Daftar ini adalah kandidat pemeriksaan, bukan klaim bahwa seluruh bentuk tersebut pasti salah. Audit lanjutan perlu memutuskan: pertahankan, perbaiki POS/pola, atau hapus.

### 4. POS lemma dan cakupan turunan

Distribusi POS lemma:
- pronomina: 15
- penunjuk: 8
- konjungsi: 28
- preposisi: 24
- tanya: 9
- numeralia: 28
- interjeksi: 15
- verba: 177
- nomina: 104
- adverbia: 50
- partikel: 10
- adjektiva: 83

Banyak lemma fungsi (pronomina, konjungsi, preposisi, partikel, interjeksi, dan adverbia) memang wajar tidak memiliki turunan. Untuk verba, nomina, dan adjektiva, entri kosong perlu diperiksa per kata; tidak boleh dipaksa diberi turunan yang tidak lazim.

## Catatan proses batch kelima

Audit proses menemukan kesalahan cakupan pada pekerjaan batch kelima: daftar 50 lemma yang dipilih tidak sama dengan seluruh lemma yang dimodifikasi. Sebelas lemma awal merupakan lemma yang sudah pernah ditinjau, sementara beberapa entri di luar daftar terpilih ikut menerima turunan karena data tambahan diproses tanpa pembatasan pada daftar batch. Karena itu, angka “50 lemma diperiksa” pada laporan batch sebelumnya tidak dapat dianggap valid. Perubahan kamus tetap tersimpan, tetapi perlu ditinjau berdasarkan entri yang benar-benar berubah sebelum melanjutkan batch berikutnya.

## Keputusan

- Tidak mengubah atau menambah lemma inti.
- Tidak mengubah Analyzer, Generator, Parser, atau komponen runtime selama audit kamus.
- Hentikan penambahan batch baru sampai kandidat bermasalah dan label pola ditinjau.
- Setelah audit kualitas selesai, baru siapkan kamus final untuk penyesuaian alat.
