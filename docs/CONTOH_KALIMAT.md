# Contoh Kalimat Kamus

Dokumen ini mencatat cakupan contoh kalimat untuk 500 entri kamus. Setiap entri harus memiliki minimal satu kalimat Bahasa Indonesia sehari-hari yang memuat kata sasaran sebagai token utuh menurut tokenizer proyek.

## Format data

Data disimpan di `data/contoh_kalimat.json` dengan bentuk objek JSON: setiap key adalah kata kamus dan nilainya berupa daftar kalimat. Daftar memungkinkan penambahan beberapa konteks untuk kata yang berpotensi ambigu.

## Batch 1 — pronomina, penunjuk, dan konjungsi

**Cakupan:** 30 kata.

- Pronomina: `saya`, `aku`, `kamu`, `engkau`, `anda`, `dia`, `ia`, `beliau`, `kami`, `kita`, `mereka`, `kalian`.
- Penunjuk: `ini`, `itu`, `tersebut`, `sini`, `situ`, `sana`, `begini`, `begitu`.
- Konjungsi: `dan`, `atau`, `tetapi`, `tapi`, `karena`, `jika`, `kalau`, `apabila`, `sehingga`, `lalu`.

Semua 30 kata memiliki minimal satu contoh kalimat. Bentuk terikat `ku`, `kau`, dan `mu` belum dimasukkan karena perlu validasi khusus untuk klitik.

**Status batch 1:** 30 contoh ditambahkan; validator dan unit test disiapkan untuk memeriksa keberadaan kata sebagai token utuh. Batch ini belum menyelesaikan audit contoh untuk seluruh 500 kata.

## Validasi

Jalankan:

```bash
python scripts/validate_contoh.py
python -m unittest discover -s tests -v
```

## Pekerjaan tersisa

- [ ] Tambahkan contoh kalimat untuk entri kamus yang belum tercakup.
- [ ] Tinjau kewajaran dan kealamian setiap contoh.
- [ ] Tambahkan contoh tambahan untuk kata yang memerlukan lebih dari satu konteks.
