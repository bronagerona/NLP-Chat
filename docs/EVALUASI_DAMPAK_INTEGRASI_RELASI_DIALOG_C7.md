# Evaluasi Dampak Integrasi Relasi Dialog (C7)

## Tujuan

Membandingkan ketersediaan metadata relasi antargiliran sebelum dan sesudah integrasi C6 dengan 18 skenario sintetis yang sama. Evaluasi ini mengukur kemampuan mengenali kandidat relasi secara konservatif, bukan kualitas redaksi jawaban.

## Metode

- Skenario: `data/dialog/uji_relasi_bahasa_alami.json` (18 pasangan).
- Implementasi runtime yang diuji: `src/dialog_relation.py`, dipanggil melalui Dialog Manager dan Answer Tool.
- Evaluator: `scripts/evaluate_dialog_relation_runtime.py`.
- Tes: `tests/test_evaluate_dialog_relation_runtime.py`.
- Baseline: runtime sebelum C6 belum menyediakan metadata relasi antargiliran eksplisit. Karena itu, metadata relasi tersedia pada 0 dari 18 skenario.
- Pasca-integrasi: classifier runtime yang sama memproses 18 pasangan dan membandingkan status konservatifnya dengan ekspektasi probe.

## Hasil

| Ukuran | Sebelum integrasi | Sesudah integrasi |
|---|---:|---:|
| Skenario yang sama | 18 | 18 |
| Skenario dengan metadata relasi | 0 | 10 |
| Kecocokan status konservatif terhadap ekspektasi probe | Tidak tersedia | 18/18 |

Distribusi status sesudah integrasi:

| Status | Jumlah |
|---|---:|
| `candidate_structure` | 5 |
| `context_dependent` | 4 |
| `ambiguous_structure` | 1 |
| `insufficient_evidence` | 7 |
| `not_parseable` | 1 |

Makna hasil:
- Lima kasus menghasilkan kandidat struktur relasi.
- Empat kasus hanya context-dependent berdasarkan petunjuk yang sempit.
- Satu kasus tetap ambigu antara penolakan dan penyangkalan.
- Tujuh kasus tidak memiliki evidence cukup; satu kasus tidak dapat diparse untuk penilaian konteksnya.
- Tidak ada kasus yang dipaksa menjadi relasi pasti ketika evidence tidak cukup.

## Regresi dan batas

- CI pada [run 47368694411](https://github.com/bronagerona/NLP-Chat/actions/runs/47368694411) sukses: 619 unit test, 16/16 kasus relasi abstrak, 18/18 probe bahasa alami, evaluasi sebelum/sesudah, dan replay Answer Tool berhasil.
- Tidak ditemukan regresi pada rangkaian tes dan replay yang dijalankan CI.
- Integrasi C6 hanya menambahkan metadata evidence pada Response Plan. Isi dan redaksi respons sengaja tidak berubah. Karena itu, **peningkatan naturalness atau kualitas kalimat jawaban belum diukur dan tidak diklaim**.
- Baseline 0 metadata berarti fitur tersebut belum tersedia, bukan bahwa chatbot lama selalu gagal memahami relasi dalam semua percakapan.
- Skenario bersifat sintetis dan terbatas; hasil 18/18 bukan akurasi dunia nyata atau bukti bahwa seluruh sembilan relasi katalog telah tervalidasi.

## Kesimpulan

C6 meningkatkan keterlihatan evidence relasi dialog: dari 0 menjadi 10 skenario dengan kandidat relasi pada set uji yang sama, sambil mempertahankan 8 kasus tanpa kandidat sebagai insufficient/not_parseable. Peningkatan ini terbatas pada representasi konteks dan metadata keputusan. Evaluasi kualitas respons alami tetap menjadi pekerjaan terpisah dan tidak boleh disimpulkan dari angka ini.

Artefak evaluasi: `scripts/evaluate_dialog_relation_runtime.py`. Laporan ini tidak memuat teks korpus dan tidak digunakan sebagai data runtime.
