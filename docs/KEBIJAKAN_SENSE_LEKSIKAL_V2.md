# Kebijakan Makna Utama Leksikal — v2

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
