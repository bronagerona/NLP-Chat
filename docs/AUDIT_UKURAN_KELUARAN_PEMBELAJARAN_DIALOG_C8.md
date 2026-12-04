# Audit Ukuran Keluaran Pembelajaran Dialog (C8)

## Ruang lingkup

Audit ini menghitung keluaran yang terkait langsung dengan pembelajaran dialog: folder kerja lokal `~/indo_gru_learning` dan seluruh file repository sebagai batas atas konservatif. Repository dihitung seluruhnya, bukan hanya file dialog, sehingga angka repository juga mencakup kode dan dokumentasi yang tidak termasuk data pembelajaran.

Korpus sumber asli `~/storage/downloads/indo_gru_corpus.txt` (sekitar 422 MB) adalah input yang dipertahankan di lokasi asal, bukan keluaran turunan dan tidak disalin ke folder kerja atau repository.

## Hasil pengukuran

| Komponen | Ukuran |
|---|---:|
| Folder kerja lokal (pengukuran terakhir yang tercatat) | 30.025.553 byte |
| Seluruh file repository `main` (163 file, Git tree lengkap) | 2.417.330 byte |
| **Total konservatif** | **32.442.883 byte** |
| Total dalam MiB | **30,94 MiB** |
| Batas keras | 100.000.000 byte |
| Sisa terhadap batas keras | 67.557.117 byte |
| Target data utama | 90 MiB |
| Sisa terhadap target 90 MiB | 61.928.957 byte |

Pengukuran repository diambil dari Git tree `main` pada commit `ce1e3274507d3fa79bb71d6ea663a7b29fd75aea`, dengan 163 file dan tanpa tree terpotong. Ukuran folder lokal memakai pengukuran terakhir yang tersedia dari eksekusi penuh di Termux; sesi ini tidak memiliki akses langsung untuk mengukur ulang filesystem Termux.

## Pembersihan GitHub Actions artifacts

Sebelum pembersihan, terdapat 57 Actions artifacts dengan total 235.927.191 byte:
- 9 artefak `gru-android-weights-v1`: 229.466.529 byte.
- 2 artefak `joni-gru-android-arm64`: 6.305.958 byte.
- 46 artefak `laporan-lexicon-admission`: 154.704 byte.

Pembersihan berhasil melalui workflow sementara [run 47369695633](https://github.com/bronagerona/NLP-Chat/actions/runs/47369695633). Sebanyak 55 artefak duplikat/laporan regenerable dihapus:
- 8 salinan bobot GRU Epoch 2 yang berulang dihapus; satu artefak bobot dipertahankan tanpa perubahan.
- 1 build Android lama dihapus; build sampling Android terbaru dipertahankan.
- 46 laporan Lexicon Admission lama dihapus karena dapat dibuat ulang dari workflow.

Sesudah pembersihan, tersisa 2 artifacts dengan total **28.665.132 byte (27,33 MiB)**. Penghematan terukur: **207.262.059 byte (sekitar 197,65 MiB)**. Workflow pembersihan sementara juga dihapus dari repository setelah sukses. Tidak ada file sumber, bobot Epoch 2 yang dipertahankan, atau build Android terbaru yang diubah.

## Kesimpulan

Berdasarkan keluaran pembelajaran dialog yang terukur dan seluruh isi repository sebagai batas atas, totalnya sekitar **30,94 MiB**, jauh di bawah target 90 MiB maupun batas keras 100 MB. Korpus sumber 422 MB tidak diduplikasi. Actions artifacts GRU dan lexicon admission dicatat terpisah dan tidak diubah.

Catatan verifikasi: ukuran folder lokal adalah pengukuran terakhir yang tercatat, bukan pengukuran langsung baru pada perangkat. Bila folder lokal berubah setelah pengukuran tersebut, total perlu dihitung ulang.
