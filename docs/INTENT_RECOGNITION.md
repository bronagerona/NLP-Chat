# Intent Recognition — Tahap 10

## Tujuan

Intent Recognition mengenali fungsi ujaran sebagai sinyal tambahan bagi pemahaman percakapan. Modul ini tidak bertugas menyusun balasan, memilih kalimat, atau mengakses Knowledge Base.

## Antarmuka

`kenali_intent(teks, hasil_parser=None, hasil_semantik=None, giliran=0)`

Parameter `giliran` adalah nomor giliran sesi sebelum pesan baru diproses:
- `0`: pesan pembuka; sapaan awal dapat dikenali sebagai `sapaan`.
- `1` atau lebih: sapaan tidak lagi diklasifikasikan sebagai intent pembuka.

Hasil berupa mapping:
- `status`: `dikenali` atau `unknown`.
- `intent`: `sapaan`, `pertanyaan`, `permintaan`, atau `unknown`.
- `bukti`: token atau jenis kalimat yang menjadi dasar keputusan.
- `alasan`: keterangan aturan yang cocok.

## Kategori yang dipertahankan

| Intent | Fungsi dan pola yang didukung |
|---|---|
| `sapaan` | Sapaan pembuka pada giliran pertama, misalnya `halo`, `hai`, atau `selamat pagi/siang/sore/malam`. |
| `pertanyaan` | Jenis pertanyaan yang dikenali parser; tanda tanya juga menjadi sinyal pertanyaan jika struktur belum dikenali. |
| `permintaan` | Awalan `tolong`, `mohon`, `minta`; perintah permintaan dari Parser; atau predikat `minta` dari Semantic Interpreter. |
| `unknown` | Tidak ada pola fungsi ujaran yang didukung. |

Ungkapan perkenalan, terima kasih, permintaan maaf, dan perpisahan tidak dibuat sebagai kategori intent tersendiri. Ungkapan tersebut tetap merupakan masukan percakapan yang diproses pipeline, bukan pemicu kategori sosial khusus.

## Prioritas aturan

1. Sapaan pembuka hanya jika `giliran == 0`.
2. Permintaan berdasarkan penanda awal, jenis perintah dari Parser, atau predikat `minta` dari Semantic Interpreter.
3. Pertanyaan berdasarkan jenis pertanyaan dari Parser atau tanda tanya.
4. Selain pola tersebut, hasilnya `unknown`.

## Hubungan dengan parser dan semantic interpreter

- Jenis pertanyaan dari Parser menjadi bukti utama untuk intent pertanyaan.
- Tanda tanya dapat menghasilkan intent pertanyaan meskipun struktur kalimat belum didukung; hasil ini tidak menyatakan parser berhasil.
- Penanda perintah permintaan dari Parser dan predikat `minta` dari Semantic Interpreter menjadi bukti intent permintaan.
- Kata `tolong` sebagai predikat dalam kalimat deklaratif, misalnya `Aku tolong dia.`, tidak otomatis dianggap sebagai permintaan.
- Sapaan hanya dikenali sebagai pembuka awal berdasarkan nomor giliran sesi.

## Batas dukungan

- Ini adalah cakupan intent awal, bukan pemahaman semua variasi percakapan.
- Variasi ungkapan yang belum tercantum dikembalikan sebagai `unknown`.
- Tidak ada inferensi emosi atau tujuan tersirat.
- Intent bukan representasi lengkap makna dan bukan penentu isi kalimat balasan.
- Generator respons dan pembuktian bahwa generator tidak memilih balasan berdasarkan label intent diuji pada Tahap 12.

## Pengujian

`tests/test_intent_recognition.py` menguji kategori yang dipertahankan, pembatasan sapaan pada giliran pertama, ungkapan sosial yang tidak menjadi kategori intent tersendiri, fallback, prioritas pola, penggunaan hasil parser/semantik, serta validasi input.
