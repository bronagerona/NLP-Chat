# Audit Isi Kamus dan Morfologi

Tanggal: 3 Desember 2026

## Hasil perbaikan

Kamus diperbaiki pada commit `05885df0f4093ef999e354deefa5fc81ebd08e47`.

| Pemeriksaan | Hasil |
|---|---:|
| Lemma inti | 551 |
| Lemma dengan turunan | 330 |
| Bentuk turunan | 1565 |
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
