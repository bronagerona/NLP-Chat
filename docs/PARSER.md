# Parser — Tahap 8

## Tujuan

Parser mengubah keluaran Morphological Analyzer menjadi struktur fungsi sintaksis berdasarkan aturan tertulis di `docs/GRAMMAR_RULES.md`. Parser tidak mengubah kamus, POS, atau lemma.

## Antarmuka

- `parse(hasil_morfologi)`: menerima urutan hasil Morphological Analyzer.
- `parse_teks(teks, kamus)`: menjalankan tokenizer, normalizer, lexical analyzer, morphological analyzer, lalu parser.

Hasil memiliki:
- `status`: `cocok`, `sebagian`, atau `tidak_cocok`.
- `pola`: pola yang cocok penuh, atau `null` jika tidak ada.
- `jenis_kalimat`: `deklaratif` atau jenis pertanyaan yang didukung.
- `unsur`: daftar S/P/O/Pel/K, masing-masing berisi token dan lemma.
- `alasan`: keterangan kegagalan atau `null` jika cocok.

## Cakupan implementasi awal

- S berupa satu pronomina/nomina, dengan penunjuk setelah nomina.
- P berupa verba/adjektiva; `tidak` dan `belum` dapat menjadi bagian P.
- S-P.
- S-P-O hanya untuk verba transitif yang secara eksplisit dibatasi pada `baca` dan `bawa`.
- S-P-K dengan adverbia atau frasa preposisional.
- S-P-Pel untuk pola verba `jadi` + nomina.
- S-P-O-K.
- Tanda baca di akhir kalimat diabaikan dari unsur sintaksis.
- Token `unknown` tidak dilewati atau ditebak.

## Belum didukung

Pertanyaan dengan kata tanya selain pola subjek `siapa`, objek `apa`, dan waktu `kapan` di awal; perintah; kalimat majemuk/konjungsi; variasi negator selain `tidak` dan `belum`, frasa nominal kompleks, inversi, elipsis, dan penentuan objek untuk verba di luar daftar terbatas belum didukung oleh parser awal. Kecocokan parsial dilaporkan sebagai `sebagian`, bukan dipaksakan menjadi cocok penuh.

Negasi nominal sederhana `bukan + nomina` didukung hanya sebagai predikat akhir, misalnya `Dia bukan guru.`; konstruksi nominal lain belum didukung.\n\nDaftar verba transitif adalah aturan valensi sintaksis pada parser, bukan entri atau daftar kata turunan di kamus. Cakupannya akan diperluas hanya melalui aturan yang terdokumentasi dan pengujian.
