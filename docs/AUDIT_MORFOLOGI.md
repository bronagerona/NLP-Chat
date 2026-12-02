# Audit Isi Kamus dan Morfologi

Tanggal: 3 Desember 2026

## Hasil perbaikan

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
