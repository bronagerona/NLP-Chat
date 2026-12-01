# Keputusan strategi kompatibilitas dan migrasi frame v1 ke v2

**Status:** keputusan desain butir 1.5; belum merupakan implementasi.  
**Cakupan:** kontrak keluaran Semantic Interpreter dan konsumen runtime yang saat ini memakai frame v1.  
**Batas:** tidak mengubah kode runtime, data kamus, data semantik, maupun Knowledge Base.

## 1. Kondisi aktual yang menjadi dasar

Frame v1 belum memiliki penanda versi eksplisit. Semantic Interpreter menghasilkan struktur lama dengan **jenis**, **suara**, **pelaku**, **predikat**, **objek**, **pelengkap**, **keterangan**, serta field opsional seperti **target_pertanyaan**, **kuantitas**, **jenis_perintah**, dan **hubungan** antarklausa.

Konsumen yang harus dijaga selama migrasi:

- **Dialog Manager** membaca struktur **pelaku**, **objek**, **predikat.lemma**, **jenis**, dan status/isi rujukan pronominal. Dialog Manager juga menyimpan ringkasan giliran, intent, topik, serta rujukan aktif dalam konteks.
- **Response Generator** membaca **jenis**, **pelaku**, **predikat.lemma**, **objek**, **pelengkap**, **keterangan**, **polaritas**, **negasi**, **target_pertanyaan**, dan struktur **hubungan** antarklausa. Ia juga menerima label intent sebagai metadata fungsi ujaran.
- **Chatbot/pipeline** meneruskan hasil Semantic Interpreter ke Dialog Manager dan Response Generator. Pengujian unit dan integrasi yang mengunci bentuk v1 merupakan konsumen kompatibilitas tambahan.

Frame v1 tidak menyimpan semua informasi yang diwajibkan v2. Di antaranya: fungsi sintaksis asal yang konsisten, peran semantik yang tervalidasi, ID klausa stabil, sense leksikal, status rujukan terstruktur, cakupan negasi, modalitas, aspek/waktu, kuantifikasi yang lengkap, serta provenance per unsur. Beberapa informasi telah hilang sebelum frame v1 terbentuk dan tidak dapat dipulihkan hanya dengan mengganti nama field.

## 2. Keputusan utama

**Gunakan migrasi bertahap dengan adapter eksplisit; jangan mengganti bentuk v1 secara langsung dan jangan melakukan migrasi massal sekaligus.**

Ketentuan wajib:

1. **Bekukan kontrak v1 sebagai kontrak legacy.** Selama masih ada konsumen v1, nama field dan perilaku yang sudah dipakai tidak boleh diubah diam-diam.
2. **Frame v2 harus memiliki schema_version: 2.** Versi harus dinyatakan eksplisit. Modul tidak boleh menebak versi hanya dari keberadaan satu field.
3. **Sediakan adapter satu arah v1→v2 untuk kompatibilitas sementara.** Adapter menjadi batas yang jelas bagi data v1 yang masih harus diterima oleh komponen v2.
4. **Adapter bersifat konservatif dan loss-aware.** Ia hanya mengisi informasi yang benar-benar dapat diturunkan dari v1. Informasi yang hilang, tidak pasti, atau tidak dapat dibuktikan diberi status belum ditentukan/unknown; tidak boleh ditebak.
5. **Pertahankan payload v1 asal sebagai provenance/legacy source** selama masa transisi agar asal nilai dapat diaudit. Adapter tidak boleh mengubah objek sumber.
6. **Jangan memaksa konversi v2→v1 yang lossy.** Bila konsumen lama belum dapat memakai v2, pertahankan jalur v1 pada batas konsumen tersebut atau gunakan facade kompatibilitas hanya untuk subset yang terbukti ekuivalen. Kegagalan representasi harus eksplisit, bukan diisi dengan nilai rekaan.
7. **Migrasikan produsen dan konsumen satu per satu.** Semantic Interpreter dapat mulai menyediakan frame v2 setelah spesifikasi implementasi disahkan; Dialog Manager, Response Generator, dan pipeline dipindahkan secara berurutan dengan regresi untuk tiap batas.
8. **Jangan melakukan dual-write tanpa aturan konsistensi.** Selama masa transisi, satu representasi menjadi sumber untuk satu jalur pemrosesan pada satu waktu. Jika v1 dan v2 sama-sama tersedia untuk observabilitas, keduanya harus diturunkan dari sumber yang sama dan diuji konsistensinya; keduanya tidak boleh diedit terpisah.
9. **Hapus dukungan v1 hanya setelah tidak ada konsumen, fixture, atau pengujian yang bergantung padanya**, dan bukti pencarian dependensi serta seluruh regresi telah dicatat.

## 3. Batas pemetaan adapter v1→v2

Adapter bukan Semantic Interpreter baru dan bukan tempat menebak semantik. Pemetaan awal yang diperbolehkan:

| Informasi v1 | Perlakuan di v2 |
|---|---|
| jenis / suara | Pertahankan sebagai informasi legacy/provenance; petakan ke fitur v2 hanya jika definisinya ekuivalen dan terdokumentasi. |
| predikat.lemma dan kategori | Salin sebagai kandidat predikat; sense tetap belum ditentukan kecuali ada data sense terverifikasi dan bukti pemilihan. |
| predikat.polaritas | Salin polaritas yang memang dinyatakan v1. |
| predikat.negasi | Pertahankan penanda negasi; cakupan negasi tetap unknown bila v1 tidak menyediakannya. |
| pelaku, objek, pelengkap, keterangan | Pertahankan konten kata/lemma dan jenis field legacy. Jangan menganggap pelaku selalu semantic agent atau objek selalu patient/theme. Fungsi sintaksis dan peran semantik v2 tetap belum ditentukan jika tidak tersedia bukti. |
| target_pertanyaan, kuantitas, jenis_perintah | Pindahkan hanya sebagai fitur ujaran/kuantifikasi yang maknanya sesuai; jangan mengarang argumen atau nilai yang hilang. |
| hubungan antarklausa | Pertahankan urutan dan relasi yang tersedia. ID klausa v2 dapat dibuat adapter sebagai ID teknis deterministik untuk struktur hasil konversi, bukan diklaim sebagai identitas linguistik yang berasal dari v1. |
| alasan/status parser atau semantik | Petakan ke status parse/semantik terpisah hanya jika asal statusnya jelas; status yang tidak dapat dipisahkan tetap dicatat sebagai keterbatasan legacy. |

Karena v1 telah meratakan atau tidak pernah merekam beberapa dimensi, adapter tidak dapat menjamin konversi semantik yang sepenuhnya ekuivalen. Data v1 yang kehilangan fungsi sintaksis, peran semantik, sense, atau cakupan tidak boleh diberi nilai v2 seolah-olah sudah diketahui.

## 4. Urutan migrasi yang disepakati

1. **Kunci fixture kontrak v1.** Simpan contoh keluaran aktual untuk pola yang sudah didukung sebagai regresi legacy.
2. **Implementasikan dan uji adapter v1→v2** setelah spesifikasi implementasi 1.6 disahkan. Uji pemetaan lossless, pemetaan parsial, unknown, ambiguitas, struktur majemuk, dan non-mutasi input.
3. **Perkenalkan keluaran v2 pada Semantic Interpreter** tanpa menghapus jalur v1 yang masih dibutuhkan. Jalur/versi harus eksplisit dan tidak mengubah perilaku default sebelum integrasi siap.
4. **Migrasikan Dialog Manager** agar membaca kontrak v2; pertahankan uji regresi perilaku konteks dan rujukan yang sebelumnya benar.
5. **Migrasikan Response Generator** agar merealisasikan frame v2 secara komposisional; intent tetap metadata, bukan pemilih template dialog.
6. **Migrasikan Chatbot/pipeline dan seluruh pengujian** ke kontrak v2. Uji alur v1 yang masih didukung melalui adapter selama masa transisi.
7. **Audit dependensi v1 dan tutup kompatibilitas** hanya setelah seluruh konsumen runtime dan pengujian berpindah, tidak ada pemakaian v1 tersisa, serta hasil CI dan evaluasi kualitas mendukung penghapusan.

Langkah-langkah implementasi tersebut merupakan pekerjaan berikutnya pada spesifikasi 1.6 dan antrean implementasi sesudahnya; butir 1.5 ini hanya menetapkan keputusan migrasi.

## 5. Strategi regresi dan rollback

- Pertahankan fixture dan tes kontrak v1 selama masa transisi.
- Tambahkan tes kontrak v2 yang memeriksa versi, field wajib, tipe, status unknown/ambiguous, dan perbedaan null dengan list kosong.
- Uji adapter dengan contoh positif, negatif, parsial, unknown, ambigu, dan majemuk; periksa bahwa adapter tidak mengubah input.
- Uji konsumen v1 yang belum dimigrasikan serta konsumen v2 yang sudah dimigrasikan secara terpisah.
- Uji bahwa versi yang tidak dikenal atau struktur yang tidak valid ditolak secara eksplisit, bukan ditafsirkan sebagai v1/v2 secara heuristik.
- Karena frame saat ini merupakan objek runtime dan bukan format penyimpanan percakapan permanen yang sedang dimigrasikan, tidak diperlukan migrasi arsip/data historis pada keputusan ini.
- Selama v1 masih dipertahankan, rollback dilakukan dengan mengembalikan jalur runtime ke implementasi v1 yang masih teruji dan membatalkan perubahan integrasi v2 terkait. Jangan menghapus adapter/fixture v1 sebelum periode transisi selesai.

## 6. Kriteria selesai butir 1.5

- Strategi adapter dan migrasi bertahap ditetapkan.
- Konsumen v1 yang wajib dijaga telah diidentifikasi.
- Batas konversi lossless/lossy dan aturan unknown/ambiguous dinyatakan.
- Urutan migrasi, regresi, dan rollback ditetapkan.
- Tidak ada perubahan runtime, kamus, atau data semantik dalam pekerjaan desain ini.

**Status hasil:** keputusan desain 1.5 terdokumentasi. Implementasi adapter dan migrasi runtime belum dilakukan dan tidak diklaim selesai.
