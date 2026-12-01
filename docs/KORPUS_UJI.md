# Korpus Kalimat Uji Pipeline

## Tujuan

Korpus ini adalah data pengujian terpisah untuk memeriksa alur tokenizer, normalizer, lexical analyzer, morphological analyzer, dan parser. Korpus bukan kamus dan tidak menjadi sumber lemma atau POS.

## Lokasi dan format

- Data: `tests/data/kalimat_uji_pipeline.json`
- Pengujian otomatis: `tests/test_pipeline_corpus.py`
- Setiap kasus memiliki `id`, `kategori`, `teks`, `status`, `pola`, dan `jenis`.
- `status`, `pola`, dan `jenis` adalah keluaran yang diharapkan dari parser.

## Cakupan awal

Korpus mencakup pola deklaratif S-P, S-P-O, S-P-K, S-P-Pel, dan S-P-O-K; bentuk berimbuhan yang harus kembali ke lemma kamus; negasi; normalisasi variasi informal; pertanyaan; perintah; kalimat majemuk; serta satu contoh token tidak dikenal yang harus dilaporkan sebagai kecocokan sebagian.

Semua kata yang diharapkan dikenali harus bersumber dari kamus 500 lema. Kasus negatif `mayur` sengaja dipakai untuk memastikan kata yang tidak ada tidak ditebak dan tidak ditambahkan ke kamus. Bentuk `membaca` menjadi contoh bentuk turunan yang diuji oleh Morphological Analyzer, bukan entri kamus.

## Menjalankan pengujian

Jalankan seluruh pengujian proyek dengan:

```bash
python -m unittest discover -s tests
```

Setiap penambahan kasus harus menyertakan alasan linguistik dan keluaran parser yang diharapkan. Jangan mengubah kamus hanya agar suatu kalimat uji lolos; periksa aturan atau pilih kalimat yang sesuai dengan kosakata yang tersedia.
