# Kebijakan Identitas Lema, Sense, dan Verifikasi Gloss — v2

**Status:** keputusan desain untuk butir 1.3; menjadi dasar rancangan skema pada butir 1.6. Belum ada data sense runtime atau implementasi.
**Cakupan:** identitas lema, granularitas sense, ambiguitas, status verifikasi, dan asal gloss.
**Batas:** tidak mengubah `data/kamus.json`, Parser, Semantic Interpreter, Knowledge Base/Retrieval, korpus, atau anotasi gold.

## 1. Prinsip sumber kebenaran

1. `data/kamus.json` tetap menjadi sumber kebenaran untuk **keberadaan lema dan satu POS proyek**. Lapisan semantik leksikal hanya merujuk lema yang sudah ada; tidak menambah lema atau mengubah POS.
2. Lapisan semantik leksikal adalah data linguistik, bukan Knowledge Base, bukan basis fakta dunia, dan bukan penyedia jawaban percakapan.
3. Satu lema dapat memiliki beberapa sense. Sense adalah unit makna leksikal yang cukup stabil untuk membedakan penggunaan, bukan setiap variasi konteks.
4. Tidak ada sense, gloss, kelas semantik, atau kerangka argumen yang boleh dikarang hanya untuk mengisi skema. Nilai yang belum didukung harus kosong/berstatus belum diverifikasi.
5. Data hanya boleh memengaruhi penetapan peran semantik di runtime bila sense berstatus `verified`; status lain hanya untuk kurasi dan evaluasi.

## 2. Identitas lema dan lexeme

- `lemma` harus sama persis dengan bentuk lema kanonis pada `data/kamus.json` (huruf kecil, bentuk dasar sesuai kamus proyek).
- `pos` harus sama persis dengan satu POS yang tercatat untuk lema tersebut. Lapisan ini tidak boleh mengoreksi atau memberi POS kedua.
- `lexeme_id` adalah ID stabil untuk satu unit leksikal. Format rekomendasi: `<lemma>#<pos>#<nomor>`, misalnya `makan#verba#1`. ID tidak berubah ketika gloss atau urutan data diperbarui dan tidak boleh dipakai ulang.
- Jika satu bentuk lema/POS memiliki dua homonim yang secara leksikal tidak berhubungan, keduanya dapat menjadi dua record lexeme dengan lemma dan POS sama tetapi `lexeme_id` berbeda. Pemisahan homonim memerlukan bukti leksikografis/linguistik, bukan tebakan otomatis.
- Nama diri, singkatan, bentuk turunan, frasa multi-kata, dan token unknown tidak otomatis dimasukkan sebagai lema. Statusnya mengikuti kebijakan kamus dan Lexicon Admission yang terpisah.

## 3. Granularitas dan identitas sense

- Setiap lexeme memiliki satu atau lebih sense. `sense_id` stabil dan unik dalam repository; format rekomendasi: `<lexeme_id>:s<nomor>`, misalnya `makan#verba#1:s1`.
- Nomor sense hanya bertambah. Menambahkan sense baru tidak boleh mengubah ID sense lama atau menomori ulang sense yang sudah dipakai.
- Buat sense terpisah jika ada perbedaan makna leksikal yang konsisten dan relevan bagi interpretasi, misalnya perbedaan kelas semantik, kerangka argumen/peran, batas seleksi peserta, atau parafrasa inti yang tidak dapat disatukan tanpa kehilangan informasi.
- Pertahankan dalam satu sense jika perbedaannya hanya variasi konteks, register, intensitas, atau nuansa yang tidak mengubah perilaku semantik yang dibutuhkan sistem.
- Makna figuratif/konvensional dapat menjadi sense terpisah jika didukung pemakaian berulang dan memiliki makna yang cukup stabil. Pemakaian kreatif satu kali tidak otomatis menjadi sense.
- Ungkapan idiomatik atau kolokasi tidak otomatis menjadi sense lema tunggal; perlu kebijakan frasa tersendiri bila kelak didukung parser.
- Jika bukti belum dapat memutuskan apakah dua pemakaian merupakan satu sense atau dua sense, simpan sebagai kandidat belum diputuskan; jangan pilih secara paksa.

## 4. Aturan pemilihan sense dan ambiguitas

Setiap predikat/mention leksikal yang membutuhkan sense menyimpan:
- `sense_id`: ID sense yang dipilih, atau null;
- `sense_status`: `selected`, `undetermined`, atau `ambiguous`;
- `sense_candidates`: daftar ID kandidat hanya untuk status ambiguous, jika kandidat memiliki dukungan;
- `evidence_refs`: rujukan bukti yang mendukung pilihan.

Aturan:
1. Pilih sense hanya jika konteks sintaksis, kerangka argumen, konstruksi, dan konteks wacana cukup membedakan satu kandidat.
2. Jika beberapa sense masih mungkin dan masing-masing didukung, gunakan `ambiguous`; jangan pilih sense paling sering tanpa bukti distribusi yang relevan.
3. Jika tidak ada sense terverifikasi atau bukti tidak cukup, gunakan `undetermined`.
4. Sense draft/reviewed tidak boleh diperlakukan sebagai sense terpilih yang pasti oleh runtime.
5. Sense yang dipilih tidak boleh menciptakan argumen yang tidak hadir, memperbaiki parse yang gagal, atau menambah fakta dunia.

## 5. Kebijakan gloss

- Gloss ditulis ringkas dalam Bahasa Indonesia dan menjelaskan makna inti sense secara operasional.
- Gloss merupakan **rumusan editorial proyek sendiri**, bukan salinan definisi kamus. Jika merujuk definisi sumber, catat sumbernya dan parafrasekan; jangan menyalin definisi panjang atau contoh berhak cipta.
- Satu gloss harus cukup membedakan sense berdekatan. Hindari gloss melingkar yang hanya mengulang lema.
- Gloss bukan respons chatbot dan tidak boleh berisi instruksi dialog, fakta ensiklopedis, atau jawaban template.
- Jika makna belum dapat dirumuskan tanpa spekulasi, gloss tetap null dan sense tidak dapat berstatus verified.

## 6. Hierarki sumber dan bukti

Gunakan beberapa jenis bukti dengan fungsi yang berbeda:

1. **KBBI Daring resmi** — rujukan utama untuk lema, kelas kata, dan definisi leksikografis Bahasa Indonesia. Catat entri/URL dan tanggal akses. KBBI Daring dikelola Badan Pengembangan dan Pembinaan Bahasa; isi KBBI dilindungi hak cipta, sehingga definisi tidak disalin mentah ke repository.
2. **Korpus Indonesia (Koin) dan korpus terkurasi** — bukti pemakaian nyata, pola kolokasi, variasi konteks, dan contoh autentik. Korpus membantu menguji penggunaan, tetapi frekuensi kemunculan saja tidak menetapkan definisi atau sense.
3. **Karya linguistik/kamus khusus yang kredibel** — bukti tambahan untuk terminologi, kelas semantik, valensi, dan pembedaan sense. Catat bibliografi/URL/edisi/halaman.
4. **Korpus proyek dan contoh buatan yang ditinjau** — bukti kecocokan dengan konstruksi yang benar-benar didukung NLP-Chat. Contoh buatan harus diberi label `constructed`, bukan diklaim sebagai kutipan korpus.
5. **Usulan internal** — hanya kandidat awal; tidak cukup untuk status verified tanpa pemeriksaan terhadap sumber lain atau peninjauan linguistik yang terdokumentasi.

KBBI dan Koin memiliki fungsi berbeda: KBBI menjadi rujukan leksikografis, sedangkan Koin menjadi bukti penggunaan berbasis korpus. Jangan menganggap salah satunya menggantikan yang lain.

## 7. Status verifikasi dan jejak audit

Status yang diperbolehkan:
- `draft`: kandidat baru; belum diperiksa.
- `reviewed`: gloss/sense telah diperiksa terhadap bukti, tetapi belum memenuhi semua syarat verifikasi atau masih perlu validasi.
- `verified`: definisi, identitas, POS, dan bukti memadai; boleh dipakai oleh runtime sesuai kerangka argumennya.
- `rejected`: kandidat ditolak; disimpan dalam riwayat kurasi bila diperlukan agar tidak diajukan ulang tanpa alasan baru.
- `deprecated`: pernah dipakai tetapi dinonaktifkan; ID lama tidak dihapus atau digunakan ulang.

Untuk setiap sense, simpan sekurang-kurangnya:
- jenis sumber, judul/penerbit atau identitas korpus;
- URL atau identitas bibliografi/record;
- tanggal akses atau versi/edisi sumber;
- bagian/entri/halaman atau ID contoh yang menjadi bukti;
- catatan alasan pembedaan sense;
- status verifikasi dan catatan tinjauan.

Identitas pribadi peninjau tidak diwajibkan dalam data semantik; bila perlu audit kontribusi, gunakan metadata commit Git. Perubahan status harus tercatat di Git history.

## 8. Bentuk data konseptual

Bentuk ini rekomendasi untuk spesifikasi skema berikutnya, bukan file runtime yang dibuat pada butir ini:

```json
{
  "schema_version": 1,
  "lexemes": [
    {
      "lexeme_id": "makan#verba#1",
      "lemma": "makan",
      "pos": "verba",
      "senses": [
        {
          "sense_id": "makan#verba#1:s1",
          "gloss": null,
          "semantic_class": [],
          "argument_frames": [],
          "usage_constraints": [],
          "lexical_relations": [],
          "examples": [],
          "verification": {
            "status": "draft",
            "evidence_refs": [],
            "review_note": null
          }
        }
      ]
    }
  ],
  "sources": []
}
```

- `lexemes` berupa daftar agar homonim dengan ejaan dan POS sama dapat dipisahkan tanpa menduplikasi/mengubah kamus utama.
- `sources` menjadi katalog rujukan; setiap bukti memakai ID sumber yang stabil.
- `semantic_class`, `argument_frames`, `usage_constraints`, dan `lexical_relations` boleh kosong. Pengisian bertahap harus mengikuti bukti dan taksonomi peran semantik yang disepakati pada butir 1.2.
- Contoh tidak boleh menjadi dialog atau jawaban template.

## 9. Keputusan desain butir 1.3

Arahan pengguna untuk melanjutkan setelah urutan kerja dan rekomendasi dijelaskan ditafsirkan sebagai persetujuan atas kebijakan konservatif berikut:
1. Identitas lema mengikuti tepat satu entri lemma/POS di `data/kamus.json`; identitas lexeme dan sense memiliki ID stabil terpisah.
2. Satu lema dapat memiliki banyak sense; homonim yang terbukti dapat dipisah menjadi lexeme terpisah dengan lemma/POS sama.
3. Sense dipisah berdasarkan perbedaan makna yang stabil dan relevan bagi interpretasi, bukan setiap variasi konteks.
4. Pemilihan sense memiliki status eksplisit dan boleh tetap ambiguous/undetermined.
5. Gloss ditulis sebagai parafrasa editorial proyek, tidak menyalin definisi sumber.
6. KBBI Daring resmi menjadi rujukan leksikografis utama; Koin/korpus terkurasi menjadi bukti penggunaan; sumber linguistik kredibel dan korpus proyek menjadi bukti pendukung.
7. Hanya status verified boleh digunakan runtime; status dan evidence refs wajib diaudit.

## 10. Sumber rujukan kebijakan

- KBBI VI Daring, Tentang Kami: https://kbbi.kemendikdasmen.go.id/Beranda/TentangKami
- KBBI VI Daring, Beranda (status pemutakhiran dan pengelola): https://kbbi.kemendikdasmen.go.id/Beranda/Index
- Badan Pengembangan dan Pembinaan Bahasa, layanan Korpus Indonesia (Koin): https://badanbahasa.kemendikdasmen.go.id/layanan
- Badan Pengembangan dan Pembinaan Bahasa, Laporan Kinerja 2023 (deskripsi Koin sebagai korpus dari berbagai sumber tulis/lisan): https://pusbanglin.kemendikdasmen.go.id/sakip/65_Laporan_Kinerja_Tahun_2023.pdf

**Batas pekerjaan:** butir 1.3 menetapkan kebijakan desain. Tidak menambah entri/sense, tidak membuat file data runtime, tidak mengubah kamus 550 lema/12 POS, tidak mengubah KB/Retrieval, kode, parser, anotasi gold, atau korpus. Butir 1.3 dapat dicentang sebagai keputusan desain; butir 1.4–1.6 tetap harus diselesaikan sebelum spesifikasi implementasi disahkan.
