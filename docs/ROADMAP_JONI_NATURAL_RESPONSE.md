# Peta Pengembangan Respons Alami Joni

**Status:** peta kerja berdasarkan kode dan laporan yang diperiksa pada 4 Desember 2026.

## 1. Temuan yang sudah didukung

### Analisis korpus lokal

Laporan agregat saat ini mencakup 95.043 kandidat pasangan. Angka-angka ini hanya menggambarkan bentuk permukaan:

- 19.320 kandidat memiliki tanda tanya pada tuturan kedua.
- 50.685 tuturan kedua berisi paling banyak dua kata.
- 10.019 tuturan kedua diawali kata yang mungkin merupakan pengakuan/konfirmasi.
- 12.068 kandidat memiliki kata negasi pada awal salah satu tuturan.

Kandidat berasal dari pemisah `./`; identitas pembicara dan hubungan semantik tidak diketahui. Karena itu, angka tersebut tidak boleh dianggap sebagai jumlah dialog tanya-jawab, jawaban pendek, atau konfirmasi yang benar. Korpus tetap offline dan bukan sumber kalimat runtime.

### Kesenjangan runtime yang telah tercatat

Evaluasi Answer Tool v2 menyatakan:
- Jawaban faktual berbasis bukti sudah tersedia untuk beberapa struktur pertanyaan.
- Respons terhadap pernyataan/perintah masih dapat mengulang atau memparafrasakan masukan.
- Balasan sosial belum selalu terbentuk.
- Klarifikasi belum selalu menunjuk unsur yang belum dipahami.
- Topik dari klausa majemuk belum selalu dipertahankan.
- Kealamian bahasa belum memiliki penilaian independen.

### Pemeriksaan implementasi saat ini

`src/response_generator.py` masih memiliki konstruksi frasa tetap, misalnya pembuka untuk pertanyaan tujuan, pengakuan pernyataan, dan alasan batas persona. Konstruksi itu bukan bank dialog dari korpus, tetapi tetap membatasi variasi dan dapat terasa seperti template. Ini perlu ditangani secara eksplisit; jangan menambah konstruksi kalimat tetap baru secara diam-diam.

## 2. Prinsip yang tidak boleh dilanggar

1. Tidak membuat dialog template, daftar balasan siap pakai, atau pemetaan intent-ke-kalimat tanpa izin eksplisit pengguna.
2. Tidak mengklaim kalimat yang ditentukan sebelumnya sebagai generasi alami.
3. Jawaban faktual harus bersumber dari fakta dan provenance yang tersedia.
4. Jangan mengarang keinginan, pengalaman, tubuh fisik, atau preferensi Joni yang belum ditetapkan.
5. Korpus tidak menjadi bank jawaban, data kamus, atau data runtime.
6. Tidak memakai model neural saat runtime.
7. Semua keluaran pembelajaran tetap di bawah batas keras 100 MB; target data utama maksimal 90 MiB.
8. Tidak meminta penilaian manual satu per satu terhadap puluhan ribu kandidat.

## 3. Arah arsitektur

- **Parser:** menghasilkan struktur sintaksis.
- **Semantic Interpreter:** menghasilkan frame makna dan jenis tindak tutur sejauh dapat dikenali.
- **Dialog Manager:** menyimpan fakta, identitas peserta, rujukan, urutan kejadian, dan topik yang didukung konteks.
- **Answer Tool:** menentukan tujuan komunikatif dan isi semantik respons berdasarkan ujaran, konteks, persona, serta bukti.
- **Realisasi bahasa:** menyusun ujaran dari struktur semantik secara komposisional. Ia tidak boleh memilih kalimat siap pakai atau menyisipkan fakta baru.

Response Plan harus tetap membawa tujuan, tindak tutur, konten semantik, dan bukti—bukan kalimat akhir.

## 4. Urutan pekerjaan berikutnya

### Tahap A — Audit batas antara keputusan dan realisasi

Petakan seluruh cabang Answer Tool dan realisasi bahasa: masukan semantik, keputusan yang dibuat, konten yang dihasilkan, serta frasa tetap yang masih tertanam. Hasil audit berupa tabel kemampuan dan keterbatasan, tanpa mengubah perilaku runtime.

### Tahap B — Tetapkan kontrak keputusan respons

Pastikan Answer Tool dapat membedakan secara umum:
- menjawab pertanyaan informasi;
- menanggapi pernyataan;
- menanggapi permintaan/perintah;
- mengajukan pertanyaan balik yang relevan;
- mengakui atau menolak berdasarkan makna;
- meminta klarifikasi ketika informasi memang kurang;
- tidak memberi balasan leksikal bila tidak ada respons yang dapat dibenarkan.

Daftar ini adalah kategori kemampuan, bukan daftar kalimat. Setiap keputusan harus memiliki alasan semantik/kontekstual yang dapat diperiksa.

### Tahap C — Uji kemampuan, bukan hafalan kalimat

Perluas evaluasi menggunakan skenario yang menguji relasi antargiliran, pergantian peserta, pertanyaan balik, konteks, koreksi, penolakan, dan elipsis. Ukur ketepatan tujuan dan isi respons secara terpisah dari kealamian realisasi. Jangan menggunakan kalimat korpus sebagai target runtime.

### Tahap D — Perbaiki mekanisme umum

Perbaikan dilakukan pada representasi tindak tutur, pemilihan isi respons, pemeliharaan konteks, dan realisasi komposisional. Satu perubahan harus meningkatkan satu kelompok kemampuan, bukan hanya menghafal satu contoh.

## 5. Batas interpretasi laporan korpus

Laporan 95.043 kandidat hanya memberi petunjuk distribusi bentuk. Ia belum cukup untuk menyimpulkan jenis dialog yang sebenarnya. Untuk sementara, jangan membuat aturan runtime atau target evaluasi semantik dari hitungan tersebut. Analisis lanjutan harus tetap agregat dan tidak menyalin tuturan ke laporan.

## 6. Langkah aktif

Langkah aktif berikutnya adalah **Audit Tahap A**. Audit harus memeriksa implementasi aktual sebelum ada perubahan runtime. Tidak ada dialog template baru yang boleh dibuat selama audit.
