# NLP-Chat

**NLP-Chat adalah mesin pemahaman dan percakapan Bahasa Indonesia yang dikembangkan untuk menjadi kecerdasan percakapan karakter dalam game simulasi kehidupan.** Proyek ini bukan ditujukan sebagai chatbot umum.

Tujuan akhirnya adalah mendukung karakter virtual—misalnya suami dan istri—yang menjalani aktivitas secara mandiri, berinteraksi, dan membangun percakapan berdasarkan situasi serta konteks dunia simulasi. Pemain berperan sebagai pengamat kehidupan karakter.

## Arah dan tujuan proyek

NLP-Chat dikembangkan dengan pendekatan **rule-based** dan komponen linguistik yang eksplisit. Sistem dirancang agar proses pemahaman bahasa dan keputusan percakapannya dapat ditelusuri, diuji, dan diperbaiki.

Fokus pengembangannya meliputi:

- Memahami percakapan Bahasa Indonesia sehari-hari melalui pipeline NLP.
- Mengolah struktur kalimat, makna leksikal, dan konteks percakapan.
- Mendukung dialog multi-giliran yang relevan dengan situasi karakter.
- Menjadi mesin percakapan yang nantinya dapat diintegrasikan dengan game simulasi kehidupan berbasis HTML.
- Menyediakan jejak pengujian dan log percakapan sebagai bahan evaluasi serta perbaikan sistem.

## Prinsip desain

- **Bukan chatbot serbaguna:** kemampuan sistem diarahkan pada kebutuhan interaksi karakter di dalam simulasi.
- **Tanpa dialog template:** ucapan karakter harus dihasilkan secara dinamis melalui NLP-Chat. Game boleh mengelola kondisi, tujuan, aktivitas, dan peristiwa dunia, tetapi tidak boleh memasok dialog siap pakai, skrip percakapan, atau bank kalimat.
- **Kamus eksplisit:** kamus memiliki 550 lemma dan 12 kategori POS. Setiap lemma memiliki tepat satu POS dan satu makna utama.
- **Pemisahan tanggung jawab:** game mengelola dunia simulasi dan aktivitas karakter; NLP-Chat menangani pemahaman serta pembentukan percakapan.
- **Dapat dievaluasi:** percakapan, hasil analisis, dan kegagalan perlu dapat ditinjau untuk membentuk pengujian regresi.

## Tahapan pengembangan

1. Menyelesaikan dan memperkuat fondasi pipeline NLP-Chat.
2. Menguji percakapan secara interaktif melalui Termux setelah pemeriksaan otomatis di GitHub Actions lulus.
3. Mengevaluasi kesinambungan dialog, konteks, dan kemampuan percakapan berdasarkan skenario kehidupan sehari-hari.
4. Mengintegrasikan NLP-Chat dengan game simulasi kehidupan suami-istri berbasis HTML.
5. Menggunakan log dialog dan peristiwa simulasi sebagai bahan evaluasi berkelanjutan.

Integrasi game merupakan tujuan pengembangan berikutnya; README ini tidak menyatakan bahwa game atau integrasi tersebut sudah selesai.

## Mesin neural lokal (opsional)

Joni dapat memakai model GGUF lokal melalui `llama-server` sebagai pembangkit bahasa, sementara parser, interpretasi semantik, Dialog Manager, dan Answer Tool tetap berjalan di NLP-Chat. Adapter memakai pustaka standar Python dan API kompatibel OpenAI; tidak memerlukan SentencePiece, paket Python tambahan, atau kompilasi.

Jalankan `llama-server` di satu sesi Termux, lalu jalankan antarmuka Joni di sesi lain:

```bash
JONI_NEURAL_ENDPOINT=http://127.0.0.1:8080/v1/chat/completions python -m src.chat_interface
```

Jika endpoint tidak diatur atau server gagal diakses, NLP-Chat otomatis memakai Answer Tool yang sudah ada. Perintah `reset` menghapus konteks dialog dan riwayat model untuk sesi tersebut. Model lokal tidak diunduh atau disimpan oleh proyek.


### Percakapan langsung dengan Gemma dan pembelajaran Joni

Untuk ngobrol langsung dengan Gemma tanpa melewati parser, Dialog Manager, dan
Answer Tool setiap giliran, jalankan:

```bash
JONI_NEURAL_ENDPOINT=http://127.0.0.1:8080/v1/chat/completions python -m src.gemma_direct_chat
```

Sesi percakapan berjalan di Joni dengan generator Gemma lokal. Ketik
`belajar` setelah percakapan selesai untuk menyimpan pengalaman dialog lengkap
(user dan assistant) ke `conversation_examples`, sekaligus mengekstrak fakta
eksplisit dari pesan pengguna melalui Parser dan Semantic Interpreter. Data
tersimpan di `~/.nlp-chat/conversation_memory.json`, dibatasi hingga 90 MiB.
Contoh dialog dideduplikasi berdasarkan isi percakapan. Perintah `reset`
menghapus konteks sesi berjalan, bukan pengalaman yang sudah dipelajari.

Setiap perintah `belajar` memproses paling banyak sepuluh pesan dari sesi
tersebut. Selain menyimpan arsip dialog dan fakta semantik, Joni memperbarui
student language model mini berbasis neural network yang ditulis dengan
pustaka standar Python. Bobot dan kosakata disimpan di
`~/.nlp-chat/student_model.json`, sehingga batch berikutnya melanjutkan
checkpoint sebelumnya. Proses ini berjalan lokal menggunakan CPU dan tidak
memanggil Gemma saat pelatihan.

Student saat ini masih prototipe prediksi token berikutnya, bukan model
percakapan matang. Ia belum dipakai sebagai pembangkit jawaban utama Joni;
kemampuan generasinya perlu dievaluasi dan ditingkatkan sebelum menggantikan
Gemma. Gemma masih menjadi generator jawaban saat endpoint aktif.

## Dokumen proyek

- [Checklist Pembelajaran NLP-Chat](docs/CHECKLIST_PEMBELAJARAN_NLP_CHAT.md) — peta kemampuan percakapan, status pengujian, dan pengendali agar pengujian tidak berulang.
- [Checklist Pembelajaran Dialog](docs/CHECKLIST_PEMBELAJARAN_DIALOG.md) — tahapan pengembangan, integrasi, evaluasi, dan pengukuran pemanfaatan bank dialog Joni.
- [Hasil Uji Percakapan](docs/HASIL_UJI_PERCAKAPAN.md) — transkrip aktual, evaluasi, akar masalah, perbaikan, regression test, dan bukti CI.
- `docs/CHECKLIST_V2.md` dan `docs/REKAP_PENGUJIAN_V2.md` — arsip historis, bukan panduan kerja aktif.
