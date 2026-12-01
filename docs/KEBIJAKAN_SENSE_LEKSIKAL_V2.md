# Arsip Kebijakan Rancangan Sense Leksikal Lama — v2 (Nonaktif)

> **STATUS: ARSIP DESAIN LAMA — BUKAN KONTRAK IMPLEMENTASI.** Rancangan sense/lexeme terpisah di bagian historis dokumen ini sudah digantikan. Kontrak aktif hanya satu entri per lemma dengan tepat tiga field `lemma`, `pos`, `makna` langsung di `data/kamus.json`; satu lemma memiliki satu POS dan satu makna utama. Tidak ada sense ID, dataset semantik terpisah, pemilihan sense, atau verifikasi eksternal. Gunakan addendum sumber kebenaran tunggal di bawah ini sebagai aturan normatif.


## Addendum batas field lemma, POS, dan makna — 2026-12-01

Ketiga field memiliki fungsi dan batas konsumsi yang berbeda secara ketat:

- `lemma` adalah satu-satunya nilai yang menjadi anggota inventaris kosakata. Tokenizer, pencocokan kamus, morphological analyzer, dan Parser hanya boleh mengambil bentuk kata dari field ini.
- `pos` adalah label gramatikal yang melekat pada lemma tersebut; POS bukan kata/lemma tersendiri dan tidak diperlakukan sebagai token.
- `makna` adalah teks penjelas yang hanya dikonsumsi sebagai metadata semantik oleh Semantic Interpreter setelah lemma dikenali. Kata apa pun yang kebetulan tertulis di dalam gloss tidak otomatis menjadi entri kamus, kandidat token, atau lemma.

Loader tidak boleh meratakan seluruh nilai/teks dalam objek kamus menjadi inventaris kata. Perubahan gloss tidak boleh mengubah tokenisasi, hasil lookup lemma, jumlah entri, atau POS. Kata yang muncul di gloss hanya dapat dikenali sebagai lemma apabila kata itu mempunyai field `lemma` pada entri kanonisnya sendiri. Lexical Admission harus menulis ketiga field ke satu entri dan tidak pernah mengindeks isi `makna` sebagai kosakata.


## Addendum sumber kebenaran tunggal — 2026-12-01

Addendum ini menggantikan seluruh bagian dokumen yang masih menyebut dataset makna leksikal terpisah. Ketentuan lama yang menyebut `data/kamus.json` hanya menyimpan POS dan gloss disimpan sebagai riwayat desain, bukan aturan aktif.

1. `data/kamus.json` adalah satu-satunya sumber kebenaran untuk setiap entri leksikal. Satu entri memuat lemma, tepat satu POS kanonis, dan tepat satu string `makna` (gloss utama).
2. Tidak boleh ada file/dataset/schema/metadata kamus atau semantik leksikal terpisah yang perlu disinkronkan dengan `data/kamus.json`.
3. Makna adalah rumusan editorial internal tentang pemakaian utama yang lazim. Tidak ada sense kedua, daftar kandidat, status verifikasi, kewajiban KBBI, sumber eksternal, atau evidence refs.
4. Lexical Admission wajib menerima dan memvalidasi lemma, POS tunggal, serta `makna` dalam operasi penambahan entri yang sama. Entri tanpa makna ditolak; penambahan kata baru tidak memerlukan tahap backfill metadata terpisah.
5. Semantic Interpreter membaca makna dari entri kamus kanonis yang sama. Tidak boleh ada fallback ke dataset semantik eksternal/terpisah.
6. Jumlah kamus dipertahankan 550 lemma dan 12 POS selama migrasi ini. Tidak ada penambahan/penghapusan lemma atau perubahan POS.
7. Knowledge Base/Retrieval bukan sumber makna leksikal dan tetap tidak digunakan dalam runtime percakapan.
8. Migrasi 30 gloss yang telah dirumuskan dari dataset transisi ke `data/kamus.json`, penghapusan/pensiun modul/schema/validator terpisah, serta perubahan runtime dilakukan hanya pada butir 3.5.7 setelah audit dependensi dan tes.

### Bentuk entri normatif

Satu entri kamus secara konseptual berbentuk objek dengan field `lemma`, `pos`, dan `makna`. Bentuk JSON persisnya akan mengikuti migrasi yang kompatibel dengan seluruh konsumen kamus; tidak boleh mempertahankan dua sumber data.


**Status:** keputusan koreksi atas implementasi butir 3.5.
**Prinsip wajib:** tepat satu lemma → tepat satu POS → tepat satu makna utama.
**Cakupan:** dataset makna leksikal terpisah untuk 550 lemma kanonis NLP-Chat.

## 1. Sumber kebenaran

1. `data/kamus.json` adalah satu-satunya sumber kebenaran untuk daftar lemma dan satu POS proyek.
2. Lapisan semantik leksikal hanya boleh memuat lemma yang sudah ada di kamus. Tidak boleh menambah lemma atau POS kedua.
3. Setiap lemma memiliki tepat satu makna utama. Tidak ada multi-sense, homonim paralel, daftar kandidat makna, atau pemilihan antar-sense dalam model data proyek.
4. Makna utama dipilih sebagai makna yang paling lazim dan berguna dalam percakapan bahasa Indonesia sehari-hari.
5. Jika sebuah kata mempunyai makna lain, makna lain tersebut tidak dimasukkan sebagai sense tambahan. Sistem menggunakan satu makna utama yang stabil.
6. Makna/gloss disusun sebagai rumusan editorial internal berdasarkan pengetahuan linguistik umum. Pengisian tidak mensyaratkan pencarian atau verifikasi KBBI, korpus, atau sumber eksternal.
7. Lapisan ini adalah data linguistik, bukan Knowledge Base, bukan basis fakta dunia, dan bukan penyedia jawaban percakapan.

## 2. Identitas lemma dan POS

- Setiap record harus cocok tepat dengan satu key pada `data/kamus.json`.
- Field `pos` harus sama persis dengan POS kanonis dari kamus.
- Satu lemma hanya boleh muncul satu kali dalam dataset.
- ID lemma stabil dan mengikuti format `<lemma>#<pos>#1`.
- Tidak boleh membuat record kedua untuk lemma/POS yang sama, termasuk untuk homonim atau makna figuratif.

## 3. Kontrak satu makna utama

Setiap record lemma memiliki satu objek `sense` tunggal, bukan array `senses`.

Field makna:
- `sense_id`: ID stabil, format `<lexeme_id>:s1`.
- `gloss`: definisi ringkas dalam Bahasa Indonesia tentang makna yang paling lazim.
- `semantic_class`: daftar label kelas semantik bila berguna; boleh kosong.
- `argument_frames`: pola peran argumen bila sudah dapat dirumuskan; boleh kosong.
- `usage_constraints`: batas pemakaian yang relevan; boleh kosong.
- `lexical_relations`: relasi leksikal terpilih bila berguna; boleh kosong.
- `examples`: contoh buatan yang sederhana; boleh kosong.

Gloss harus:
- menyatakan makna inti, bukan sekadar mengulang lemma;
- ringkas, operasional, dan mudah dipahami;
- mengutamakan pemakaian umum dalam percakapan;
- tidak memasukkan fakta ensiklopedis, instruksi dialog, atau jawaban template;
- tidak mengklaim mencakup semua makna kata.

Contoh adalah contoh buatan proyek kecuali secara eksplisit dinyatakan lain. Jangan menyebut contoh buatan sebagai kutipan korpus.

## 4. Pemakaian oleh sistem

1. Untuk lemma yang dikenali, sistem mengambil satu makna utama secara langsung melalui lemma dan POS kanonis.
2. Tidak ada status `ambiguous` yang timbul karena beberapa sense dalam lemma yang sama.
3. Tidak ada `sense_candidates`, `evidence_refs`, atau `bukti_membedakan` dalam kontrak pemilihan makna.
4. Status unknown/undetermined hanya relevan bila token tidak dapat dipetakan ke lemma kanonis atau data maknanya belum tersedia; bukan karena kompetisi antar-sense.
5. Makna utama tidak boleh mengarang argumen yang tidak ada dalam parse, mengubah fungsi sintaksis, atau menambahkan fakta dunia.
6. Integrasi runtime tetap mengikuti antrean checklist tersendiri; koreksi data ini tidak otomatis mengaktifkan KB/Retrieval.

## 5. Pengisian 550 lemma

- Dataset diisi bertahap dalam batch kecil agar perubahan dapat diaudit dan tidak bergantung pada satu sesi percakapan panjang.
- Setiap batch hanya boleh menambahkan satu gloss utama untuk lemma yang belum terisi.
- Validator memeriksa cakupan, keunikan lemma, kecocokan POS, dan tepat satu objek sense per lemma.
- Target akhir butir pengisian adalah 550 dari 550 lemma, tanpa mengubah `data/kamus.json`.
- Kualitas gloss adalah rumusan linguistik internal yang dapat diperbaiki melalui Git history; tidak diberi klaim verifikasi KBBI.

## 6. Bentuk data normatif

```json
{
  "schema_version": 2,
  "lexemes": [
    {
      "lexeme_id": "makan#verba#1",
      "lemma": "makan",
      "pos": "verba",
      "sense": {
        "sense_id": "makan#verba#1:s1",
        "gloss": "Memasukkan makanan ke dalam tubuh untuk memperoleh energi dan zat gizi.",
        "semantic_class": [],
        "argument_frames": [],
        "usage_constraints": [],
        "lexical_relations": [],
        "examples": []
      }
    }
  ]
}
```

Tidak ada katalog sumber eksternal atau metadata verifikasi wajib. `semantic_class`, `argument_frames`, `usage_constraints`, `lexical_relations`, dan `examples` boleh kosong ketika belum diperlukan.

## 7. Batas dan larangan

- Jangan mengubah jumlah 550 lemma atau 12 kategori POS.
- Jangan membuat lebih dari satu POS atau satu makna utama untuk sebuah lemma.
- Jangan mengisi makna sekunder, homonim, atau perluasan figuratif sebagai sense tambahan.
- Jangan mewajibkan KBBI, korpus, bukti eksternal, atau proses verifikasi per lemma.
- Jangan mengintegrasikan Knowledge Base/Retrieval ke runtime.
- Jangan menyatakan gloss sebagai definisi resmi KBBI atau hasil verifikasi eksternal.


## Addendum penyederhanaan final: makna langsung, tanpa mekanisme sense — 2026-12-01

Addendum ini menggantikan istilah dan rancangan sense pada bagian lama dokumen. Bagian lama yang memakai istilah sense/lexeme/ID sense dipertahankan hanya sebagai riwayat desain dan bukan kontrak implementasi.

- Kamus hanya memiliki tiga field per entri: `lemma`, `pos`, dan `makna`.
- Setiap lemma memiliki tepat satu POS dan tepat satu makna utama. POS adalah label gramatikal; makna tidak menciptakan POS baru atau entri lemma tambahan.
- Tidak ada konsep operasional multi-sense, sense ID, sense candidates, sense ranking, sense disambiguation, homonim paralel, atau status ambiguous untuk makna leksikal.
- Semantic Interpreter mengambil satu teks `makna` langsung dari entri kamus setelah lemma dikenali. Ia menggabungkan makna kata dengan struktur kalimat; ia tidak memilih di antara beberapa makna kamus.
- Ambiguitas struktur sintaksis atau rujukan wacana, bila benar-benar muncul dan belum dapat diselesaikan, adalah persoalan berbeda dari makna leksikal. Jangan membuat mekanisme baru untuk mengatasinya tanpa bukti kebutuhan.
- Tidak ada field tambahan seperti contoh, relasi lemma, kelas semantik, fitur gramatikal, atau metadata sumber/verifikasi dalam entri kamus.

Bentuk kanonis satu-satunya: `lemma`, `pos`, `makna`. Makna disusun internal tanpa kewajiban KBBI atau sumber eksternal.
