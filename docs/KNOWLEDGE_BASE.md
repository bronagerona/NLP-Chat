> **Status arsitektur saat ini (pembaruan 2026-12-01):** Dokumen ini adalah dokumentasi historis komponen Knowledge Base/Retrieval dari Tahap 15, bukan petunjuk runtime saat ini. Keputusan proyek terbaru mengisolasi sepenuhnya KB dan Retrieval dari chatbot, termasuk sapaan awal dan percakapan lanjutan. Komponen, data, dan tes lamanya dipertahankan sebagai legacy nonaktif; tidak boleh dipanggil sebagai sumber jawaban, pencarian, fallback, atau pemilih dialog.

# Knowledge Base dan Retrieval — Tahap 15

## Tujuan

Knowledge Base menyimpan pengetahuan faktual yang dapat digunakan chatbot untuk menjawab pertanyaan. Penyimpanan ini **terpisah dari** `data/kamus.json`:

- `data/kamus.json` adalah lexicon: lema dan satu POS untuk setiap entri.
- `data/knowledge_base.json` adalah basis pengetahuan: record berisi topik, kata kunci, jawaban, dan sumber.

Menambahkan atau mengubah pengetahuan tidak menambah, menghapus, atau mengubah POS lema kamus.

## Format record

Setiap record memiliki:

- `id`: identitas unik.
- `title`: judul topik.
- `keywords`: kata kunci untuk pencarian.
- `answer`: jawaban yang telah disusun.
- `source`: tipe, path/referensi, dan deskripsi sumber.

Berkas memiliki `version` agar perubahan skema dapat dikelola secara eksplisit. `src/knowledge_base.py` memuat dan memvalidasi struktur serta ID unik.

## Retrieval awal

`src/knowledge_retrieval.py` melakukan pencarian deterministik:
1. Token pertanyaan dinormalisasi memakai Tokenizer dan Normalizer proyek.
2. Kata umum pertanyaan diabaikan.
3. Kata yang tersisa dibandingkan dengan keywords setiap record.
4. Skor dihitung sebagai jumlah kata cocok dibagi jumlah kata penting dalam pertanyaan.
5. Hasil di bawah ambang 0.5 dinyatakan `tidak_ditemukan`.
6. Jika beberapa record memiliki skor tertinggi yang sama, hasil dinyatakan `ambigu`; sistem meminta klarifikasi.
7. Jika satu record memenuhi ambang dan menjadi hasil tertinggi tunggal, record dikembalikan bersama sumbernya.

Metode ini sengaja sederhana dan dapat diaudit. Ini bukan semantic search, embedding, atau pemahaman sinonim. Kata kunci perlu dipelihara secara eksplisit dan sebaiknya spesifik terhadap topik; kata umum seperti nama bahasa atau negara tidak boleh menjadi satu-satunya alasan sebuah record cocok.

## Integrasi chatbot

Chatbot menjalankan retrieval untuk intent `pertanyaan`. Response Generator:
- menyampaikan jawaban hanya jika record ditemukan;
- menampilkan path sumber di bawah jawaban;
- meminta klarifikasi jika hasil ambigu;
- tetap menggunakan respons aman jika pengetahuan tidak ditemukan.

Hasil parser parsial tidak menghalangi jawaban jika pertanyaan cocok dengan record bersumber. Namun retrieval tidak mengubah hasil parser atau mengklaim bahwa analisis sintaksis berhasil.

## Pengetahuan awal

Basis data awal berisi tiga record tentang proyek itu sendiri: pendekatan NLP-Chat, jumlah lema kamus, dan cara menjalankan chatbot. Sumbernya adalah berkas repository.

## Batas dan pekerjaan lanjutan

- Cakupan fakta masih terbatas pada proyek NLP-Chat.
- Pencarian memakai overlap kata kunci; belum memahami sinonim, parafrasa, atau relasi semantik.
- Ambang 0.5 adalah nilai awal dan perlu dievaluasi dengan korpus pertanyaan.
- Setiap fakta baru harus diperiksa dan diberi sumber yang dapat ditelusuri.
- Retrieval belum menjelajah web atau membuat fakta baru.
