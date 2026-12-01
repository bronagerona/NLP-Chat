# NLP-Chat

**NLP-Chat** adalah proyek pemrosesan bahasa alami (Natural Language Processing/NLP) untuk Bahasa Indonesia yang menggunakan pendekatan **rule-based**. Sistem bekerja berdasarkan kamus lema dan aturan linguistik yang eksplisit, sehingga proses analisis dapat ditelusuri dan diuji.

## Definisi Proyek

- Mengolah teks Bahasa Indonesia melalui tahapan tokenisasi, normalisasi, analisis leksikal, analisis morfologi, dan parsing.
- Menggunakan kamus tetap berisi 500 lema dengan 12 kategori part of speech (POS).
- Setiap lema memiliki tepat satu label POS.
- Bentuk berimbuhan dianalisis melalui aturan morfologi dan tidak disimpan sebagai entri kamus.
- Mengutamakan aturan yang eksplisit, konsisten, dan dapat diuji.

## Dokumen Proyek

- [Checklist Pengembangan](docs/CHECKLIST.md) — status dan tahapan pekerjaan proyek.
- [Rekap Pengujian](docs/REKAP_PENGUJIAN.md) — jumlah pengujian menurut tahap serta hasil CI.
