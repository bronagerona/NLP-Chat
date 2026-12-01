# Lexicon Admission

## Tujuan
Memeriksa usulan lema baru secara batch tanpa mengubah `data/kamus.json`. Kamus utama tetap berisi lema yang disetujui, dengan tepat satu POS per lema.

## Alur sederhana
1. Siapkan daftar kandidat di `kamus/kandidat_lema.json`.
2. Jalankan satu pemeriksaan batch untuk format, jumlah, POS, dan duplikasi.
3. Jalankan uji integrasi batch pada Lexical Analyzer, Morphological Analyzer, dan pola Parser yang didukung.
4. Tinjau kandidat sebagai satu kelompok: pastikan lema mandiri, ejaan dan makna tepat, relevan, serta POS-nya sesuai.
5. Putuskan diterima, ditolak, atau ditunda. Minta persetujuan sebelum mengubah kamus utama.

Tidak ada pencarian web rutin, heuristik imbuhan, atau vonis otomatis tentang status kata dasar. Jika ada kata yang meragukan, tandai untuk pembahasan manusia dalam tinjauan batch.

## Pemeriksaan otomatis
- Struktur JSON dan jumlah kandidat sesuai.
- Setiap lema satu token huruf kecil.
- Setiap kandidat memiliki tepat satu POS dari 12 kategori proyek.
- Tidak ada duplikasi dalam daftar atau konflik dengan kamus utama.
- Laporan menampilkan status, alasan, dan distribusi POS.

## Uji integrasi linguistik
`scripts/candidate_linguistic_integration.py` menambahkan kandidat hanya ke salinan kamus di memori, lalu menguji:
- Lexical Analyzer: lema dan POS dikenali.
- Morphological Analyzer: lema persis dikenali tanpa dipotong sebagai imbuhan.
- Parser: pola dasar yang memang didukung diuji; pola yang belum didukung dilaporkan terpisah dari kata yang tidak dikenal.

Hasil batch 50 saat ini: 50/50 dikenali Lexical Analyzer, 50/50 dikenali Morphological Analyzer, 48 pola Parser didukung, dan 2 konjungsi dikenali tetapi pola sintaksisnya belum didukung.

## Menjalankan lokal
```bash
python scripts/lexicon_admission.py
python scripts/candidate_linguistic_integration.py --output artifacts/laporan_integrasi_linguistik.json
python -m unittest tests.test_lexicon_admission -v
python -m unittest tests.test_candidate_linguistic_integration -v
```

GitHub Actions menjalankan seluruh batch dan mengunggah laporan JSON/Markdown sebagai artifact. Workflow tidak mengubah kamus utama dan tidak menyetujui kandidat secara otomatis.
