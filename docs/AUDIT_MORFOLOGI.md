# Audit dan Integrasi Morfologi NLP-Chat

Tanggal: 3 Desember 2026

## Status

Kamus morfologi terpisah sudah digabung ke `data/kamus.json`. Tidak ada lemma baru yang ditambahkan ke kamus inti.

| Data | Jumlah |
|---|---:|
| Lemma inti | 551 |
| Lemma yang memiliki turunan | 100 |
| Bentuk turunan | 617 |
| Bentuk turunan duplikat saat migrasi | 0 |
| Bentuk turunan yang bertabrakan dengan lemma inti | 0 |

File `data/kamus_morfologi.json` sudah dihapus setelah seluruh data turunannya dipindahkan.

## Struktur kamus

Setiap entri kamus tetap memiliki lemma, POS, dan makna. Field `turunan` menyimpan bentuk permukaan secara eksplisit. Setiap bentuk turunan memiliki POS sendiri dan label pola yang dipakai Analyzer untuk menjaga informasi imbuhan bagi Parser.

Contoh:

```json
{
  "lemma": "makan",
  "pos": "verba",
  "makna": "Memasukkan makanan ke dalam tubuh melalui mulut untuk memperoleh tenaga.",
  "turunan": {
    "memakan": {"pos": "verba", "pola": "me-"},
    "dimakan": {"pos": "verba", "pola": "di-"},
    "makanan": {"pos": "nomina", "pola": "-an"}
  }
}
```

Bentuk dasar hanya dicatat sebagai lemma. Bentuk turunan tidak dimasukkan sebagai lemma baru.

## Perilaku Analyzer

1. Memeriksa lemma dasar yang cocok persis.
2. Memeriksa bentuk turunan terdaftar secara persis.
3. Mengembalikan lemma induk dan POS milik bentuk permukaan tersebut.
4. Mempertahankan label imbuhan yang dibutuhkan Parser. Jika aturan lama dapat menemukan lemma induk yang sama, label hasil aturan itu dipakai; jika tidak, label dibentuk dari pola yang tercatat.
5. Untuk bentuk yang belum tercatat, aturan morfologi lama tetap menjadi fallback agar perilaku sistem yang sudah ada tidak langsung hilang.

Contoh penting: `makanan` dipetakan ke lemma `makan` dengan POS `nomina`, bukan mewarisi POS `verba` dari lemma induknya. Bentuk seperti `pemohon` juga diarahkan ke lemma yang tercatat, bukan hasil tebakan yang kebetulan cocok.

## Validasi dan pengujian

Dictionary Loader memvalidasi:
- bentuk turunan satu token dan huruf kecil;
- POS turunan termasuk kategori POS yang diizinkan;
- setiap turunan memiliki POS dan pola;
- bentuk turunan tidak bertabrakan dengan lemma inti;
- satu bentuk turunan tidak dimiliki lebih dari satu lemma.

Tes Analyzer memeriksa seluruh 617 bentuk turunan untuk memastikan lemma induk dan POS permukaannya sesuai data. Tes unit dan evaluasi Answer Tool berhasil pada commit `b4c49e5146fcc59f5a6d4729b6222c677bf31ac5`.

[GitHub Actions — CI berhasil](https://github.com/bronagerona/NLP-Chat/actions/runs/46991833533)

## Catatan kualitas data

Integrasi teknis tidak otomatis menjamin semua bentuk turunan tepat secara linguistik. Beberapa bentuk dari audit sebelumnya tetap perlu ditinjau secara bertahap, misalnya `ditari`, `dikalah`, `tergagal`, `membantukan`, dan `dimaui`. Tidak ada bentuk yang dihapus otomatis dalam pekerjaan integrasi ini.

## Batas pekerjaan

Pekerjaan ini menyatukan sumber data dan menghubungkan pencocokan bentuk terdaftar ke Analyzer. Ini belum mengubah sistem menjadi pembangkit kata; Generator tidak ditambahkan. Pengujian percakapan interaktif tetap menunggu pengujian langsung dari pengguna.
