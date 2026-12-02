# Checklist Pembelajaran NLP-Chat

> Dokumen kerja aktif untuk mengarahkan pengujian melalui percakapan bebas. Fokus implementasi saat ini: **Answer Tool beserta integrasinya dengan hasil komponen NLP sebelumnya**. Dokumen ini bukan kurikulum linguistik formal dan bukan pengganti batas arsitektur proyek.

## Tujuan

Menguji apakah NLP-Chat dapat memahami dan menanggapi percakapan Bahasa Indonesia yang wajar, bertahap, dan bervariasi. Pengujian dimulai dari kemampuan sederhana, lalu berkembang berdasarkan percakapan nyata. Setiap kemampuan yang terbukti dicatat agar tidak diuji berulang tanpa alasan.

## Batas desain yang wajib dihormati

- Kamus tetap 550 lemma dan 12 POS; setiap lemma tepat satu POS dan satu makna dominan.
- Jangan menuntut atau menguji makna alternatif yang tidak tercatat sebagai sense utama.
- Answer Tool menjadi satu-satunya pemilik pembentukan jawaban alami.
- Answer Tool menjawab berdasarkan fakta/bukti yang diberikan pipeline; tidak mengarang fakta.
- Parser, Morphological Analyzer, Semantic Interpreter, Dialog Manager, dan komponen lain tetap memegang tanggung jawab masing-masing.
- Knowledge Base dan Retrieval tidak digunakan dalam runtime percakapan.
- Tidak membuat template dialog, bank kalimat, atau mesin pembentuk jawaban kedua.
- Materi yang belum didukung dicatat sebagai keterbatasan atau pekerjaan pengembangan, bukan dianggap lulus.

## Status

- [ ] Belum diuji
- [~] Gagal; penyebab atau perbaikannya sedang ditangani
- [R] Sudah diperbaiki; menunggu pengujian ulang
- [x] Lulus berdasarkan bukti percakapan dan kriteria yang ditentukan
- [—] Di luar cakupan desain saat ini / tidak dapat diuji pada antarmuka teks

Status hanya berlaku untuk kemampuan dan variasi yang tertulis pada baris tersebut. Satu contoh sukses tidak otomatis meluluskan seluruh kategori.

## Cara mengukur

Untuk setiap kemampuan:
1. Catat tujuan, prasyarat, percakapan uji, dan jawaban yang diharapkan.
2. Uji melalui antarmuka chatbot dalam satu sesi bila konteks percakapan diperlukan.
3. Nilai ketepatan pemahaman, pemilihan fakta, isi jawaban, penggunaan konteks, dan abstention bila relevan.
4. Jika gagal, simpan transkrip persis, telusuri komponen penyebab, perbaiki, tambahkan regression test, jalankan CI pada commit perbaikan, lalu minta pengujian interaktif ulang.
5. Setelah lulus, tandai [x], tautkan bukti di dokumen hasil uji, dan jangan mengulang tes identik kecuali ada perubahan kode, regresi, atau alasan diagnostik.
6. Setelah kemampuan lulus, lanjut ke variasi baru atau kemampuan berikutnya. Jangan mengulang audit yang sudah ditutup.

### Metrik kemajuan

- **Cakupan** = kemampuan berstatus [x], [~], atau [R] dibagi seluruh kemampuan yang sudah didefinisikan. Kemampuan [—] dilaporkan terpisah.
- **Kelulusan** = kemampuan [x] dibagi seluruh kemampuan yang sudah diuji (status [x] atau [~]); kemampuan [R] belum dihitung sebagai lulus.
- **Kegagalan terbuka** = jumlah kemampuan berstatus [~] atau [R].
- **Regresi otomatis** = jumlah kemampuan [x] yang memiliki regression test otomatis / jumlah kemampuan [x] yang memang dapat diuji otomatis.
- Laporkan jumlah pembilang dan penyebut bersama persentase. Jangan menyamakan jumlah contoh uji, kemampuan, test method, dan test case.

## Checklist kemampuan percakapan

Fokus urutan dapat berubah mengikuti temuan. Tambahkan baris baru hanya jika percakapan mengungkap kemampuan atau variasi yang belum terwakili.

| ID | Kemampuan yang diuji | Kriteria lulus ringkas | Status | Bukti / catatan |
|---|---|---|---|---|
| AT-01 | Menjawab pertanyaan objek dengan pola subjek–predikat–objek lalu pertanyaan objek di akhir (mis. “Kamu baca buku” → “Kamu baca apa?”) | Mengembalikan objek yang benar dari fakta percakapan sebelumnya | [x] | Uji interaktif tercatat 2026-12-02; lihat dokumen hasil uji. CI untuk commit registrasi tes perlu diverifikasi |
| AT-02 | Menjawab pertanyaan objek dengan pola “Apa yang + subjek + predikat?” | Mengembalikan objek yang benar dari fakta percakapan sebelumnya | [x] | Uji interaktif tercatat 2026-12-02; lihat dokumen hasil uji. CI untuk commit registrasi tes perlu diverifikasi |
| AT-03 | Menjawab pertanyaan pelaku dari fakta percakapan | Menjawab pelaku yang tepat, tidak menukar peran | [ ] | Belum diuji dalam rangkaian pembelajaran baru |
| AT-04 | Menjawab pertanyaan tindakan/predikat dari fakta percakapan | Mengembalikan tindakan/keadaan yang tepat | [ ] | Belum diuji |
| AT-05 | Menjawab pertanyaan lokasi dari fakta percakapan | Mengembalikan lokasi yang tepat; abstain bila tidak tersedia | [ ] | Belum diuji dalam rangkaian pembelajaran baru |
| AT-06 | Menjawab pertanyaan waktu dari fakta percakapan | Mengembalikan waktu yang tepat; abstain bila tidak tersedia | [ ] | Belum diuji |
| AT-07 | Menjawab pertanyaan penerima atau pelengkap lain yang didukung frame | Memilih argumen yang ditanyakan secara tepat | [ ] | Belum diuji |
| AT-08 | Menangani variasi urutan kata untuk pertanyaan dengan target sama | Jawaban tetap benar untuk variasi yang didukung parser | [ ] | Perlu inventaris variasi yang ditemukan melalui percakapan |
| AT-09 | Menangani bentuk berimbuhan yang berhasil dianalisis pipeline | Jawaban menggunakan fakta yang sama tanpa mengubah tanggung jawab analisis morfologi | [ ] | Uji setelah prasyarat morfologi tersedia |
| AT-10 | Menjawab pertanyaan negatif / fakta yang dinegasikan | Tidak membalik polaritas atau menyatakan fakta yang bertentangan | [ ] | Belum diuji |
| AT-11 | Menjawab pertanyaan lanjutan dengan konteks multi-giliran | Menggunakan fakta relevan dari giliran sebelumnya | [ ] | Belum diuji secara menyeluruh |
| AT-12 | Menyelesaikan pronomina yang referennya sudah terikat | Menggunakan referen yang benar dan tidak menebak referen tak dikenal | [ ] | Belum diuji menyeluruh pada Answer Tool |
| AT-13 | Memilih jawaban dari beberapa fakta dan referen | Tidak mencampur fakta, pelaku, objek, atau sesi | [ ] | Belum diuji |
| AT-14 | Menangani pertanyaan dengan informasi tidak tersedia | Abstain secara tepat; tidak mengarang | [ ] | Pernah ada perilaku abstention pada pengujian sebelumnya; perlu baseline khusus Answer Tool |
| AT-15 | Menangani pertanyaan yang tidak didukung atau struktur tidak valid | Tidak menghasilkan jawaban faktual palsu; klarifikasi/abstain sesuai kontrak | [ ] | Belum diuji |
| AT-16 | Percakapan sosial dan fungsi ujaran sederhana | Mengenali fungsi ujaran dan memberi respons yang sesuai melalui mekanisme yang tersedia | [ ] | Fungsi terima kasih pernah dikenali; belum dievaluasi sebagai kemampuan percakapan utuh |
| AT-17 | Permintaan, perintah, dan larangan | Memahami maksud dan batas tindakan yang didukung | [ ] | Belum diuji |
| AT-18 | Percakapan bebas yang menggabungkan beberapa kemampuan yang telah lulus | Menjaga akurasi fakta dan konteks tanpa merusak kemampuan yang telah terbukti | [ ] | Dilakukan setelah kemampuan komponennya tersedia |

## Aturan menambah dan menutup kemampuan

- Setiap baris memiliki ID tetap. Jangan mengganti ID hanya karena urutan pengujian berubah.
- Pecah baris menjadi sub-ID bila satu kemampuan ternyata memiliki variasi yang berbeda secara material.
- Jangan menambah jumlah kemampuan secara retroaktif untuk membuat persentase tampak lebih baik atau lebih buruk; catat alasan perubahan cakupan.
- Status [x] memerlukan bukti percakapan aktual. Untuk perbaikan kode, catat pula regression test dan hasil CI pada commit yang tepat.
- Jika CI belum selesai atau belum diverifikasi, tulis status CI secara eksplisit; jangan menyatakan seluruh pekerjaan teknis selesai.
- Kemampuan yang tidak sesuai batas kamus satu-sense tidak boleh dijadikan kriteria kegagalan.

## Dokumen pendamping

- [Dokumen Hasil Uji Percakapan](HASIL_UJI_PERCAKAPAN.md) — transkrip, evaluasi, akar masalah, perbaikan, regression test, CI, dan retest.
- `docs/CHECKLIST_V2.md` — arsip historis; bukan panduan kerja aktif.

## Siklus kerja

**Percakapan bebas → evaluasi → catat hasil → telusuri kegagalan → perbaiki komponen pemilik → regression test → CI → uji interaktif ulang → tandai status → lanjut.**

Tidak ada audit berulang untuk kemampuan yang sudah ditutup tanpa alasan teknis yang spesifik.
