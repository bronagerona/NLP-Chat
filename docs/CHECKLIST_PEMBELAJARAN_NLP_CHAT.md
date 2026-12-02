# Checklist Pembelajaran NLP-Chat

## Tujuan

Checklist ini menjadi panduan kerja aktif untuk menguji kemampuan NLP-Chat melalui **percakapan bebas**. Tujuannya mengukur kemampuan yang benar-benar terbukti, mencatat kegagalan, dan menentukan satu pengujian berikutnya tanpa mengulang pengujian yang sudah ditutup.

Fokus implementasi saat ini: **Answer Tool beserta integrasinya dengan komponen NLP sebelumnya**. Ini bukan kurikulum linguistik formal.

## Aturan penggunaan checklist

1. Kerjakan kemampuan dari urutan atas ke bawah. **Kemampuan terbuka pertama adalah pengujian berikutnya.**
2. Jangan mengulang kemampuan berstatus lulus kecuali ada perubahan kode yang relevan, regresi, atau alasan diagnostik yang jelas.
3. Satu contoh sukses hanya meluluskan pola dan kondisi yang benar-benar diuji; jangan menggeneralisasikannya ke seluruh variasi.
4. Sebelum pengujian, pastikan prasyarat dan kondisi konteksnya jelas. Catat percakapan aktual apa adanya.
5. Jika gagal, jangan langsung menandai lulus. Catat transkrip, telusuri komponen pemilik, perbaiki, tambahkan regression test, verifikasi CI pada commit yang tepat, lalu lakukan uji interaktif ulang.
6. Setelah satu kemampuan selesai dinilai, perbarui checklist dan dokumen hasil uji sebelum berpindah ke kemampuan berikutnya.
7. Jika kemampuan perlu dipecah, buat subbutir di bawah ID induknya. Pertahankan ID yang sudah ada.
8. Jangan menambah kemampuan hanya untuk memperbanyak cakupan. Tambahkan hanya jika percakapan nyata menunjukkan kemampuan berbeda yang belum tercakup.

## Status

- [ ] **Belum diuji**
- [~] **Gagal** — penyebab/perbaikan sedang ditangani.
- [R] **Diperbaiki** — menunggu uji interaktif ulang.
- [x] **Lulus** — didukung bukti percakapan dan kriteria yang ditetapkan.
- [—] **Di luar cakupan desain saat ini** atau tidak dapat diuji melalui antarmuka teks.

Status pada judul tiap kemampuan adalah status resmi kemampuan tersebut. Subbutir kriteria membantu penilaian dan bukan kemampuan tambahan yang dihitung terpisah.

## Batas desain yang wajib dihormati

- Kamus saat ini 551 lemma dan 12 POS; setiap lemma tepat satu POS dan satu makna dominan.
- Jangan menuntut atau menguji makna alternatif yang tidak tercatat sebagai makna utama.
- Answer Tool adalah satu-satunya pemilik pembentukan jawaban alami.
- Jawaban harus didasarkan pada fakta/bukti yang tersedia dari pipeline; sistem tidak boleh mengarang fakta.
- Parser, Morphological Analyzer, Semantic Interpreter, Dialog Manager, dan komponen lain tetap memegang tanggung jawab masing-masing.
- Knowledge Base dan Retrieval tidak digunakan dalam runtime percakapan.
- Tidak boleh membuat template dialog, bank kalimat, skrip percakapan, atau mesin pembentuk jawaban kedua.
- Kemampuan yang belum didukung dicatat sebagai keterbatasan atau pekerjaan pengembangan, bukan dianggap lulus.

## Checklist pengujian kemampuan percakapan

### 1. Pertanyaan dan pengambilan fakta

- [x] **AT-01 — Menjawab pertanyaan objek dengan pola objek ditanyakan di akhir.**
  - Percakapan uji: “Kamu baca buku.” → “Kamu baca apa?”
  - Kriteria lulus:
    - [x] Sistem menyimpan fakta dari pernyataan awal.
    - [x] Pertanyaan dikenali sebagai pertanyaan objek.
    - [x] Jawaban mengembalikan objek yang benar, yaitu “Buku”.
  - Bukti: uji interaktif Termux 2026-12-02, tercatat di [Dokumen Hasil Uji Percakapan](HASIL_UJI_PERCAKAPAN.md).
  - Catatan teknis: pengikatan pronomina “kamu” pada lawan bicara diperbaiki di CLI. CI untuk commit registrasi tes integrasi perlu diverifikasi; lihat catatan hasil uji. Kelulusan interaktif pola ini tidak boleh dianggap sebagai bukti CI yang belum selesai.

- [x] **AT-02 — Menjawab pertanyaan objek dengan pola “Apa yang + subjek + predikat?”.**
  - Percakapan uji: “Aku minum air.” → “Apa yang aku minum?”
  - Kriteria lulus:
    - [x] Sistem menyimpan fakta dari pernyataan awal.
    - [x] Parser dan Semantic Interpreter mengenali target pertanyaan sebagai objek.
    - [x] Answer Tool mengembalikan objek yang benar, yaitu “Air”, dengan bukti fakta.
    - [x] Jika fakta objek tidak tersedia, sistem tidak mengarang jawaban.
  - Bukti: uji interaktif Termux 2026-12-02 serta tes unit/integrasi; rincian commit dan CI tercatat di dokumen hasil uji.

- [x] **AT-03 — Menjawab pertanyaan pelaku dari fakta percakapan.**
  - Skenario uji: “Ibu baca buku.” → “Siapa yang baca buku?”
  - Kegagalan awal: pertanyaan tidak dapat dipahami oleh sistem.
  - Akar masalah yang ditemukan:
    - [x] Parser sebelumnya belum mengenali pola “siapa + yang + predikat + objek”.
    - [x] Answer Tool sebelumnya membandingkan token “siapa” dengan pelaku fakta, padahal pelaku adalah slot yang sedang ditanyakan.
  - Perbaikan sudah diterapkan pada Parser dan Answer Tool; regression test ditambahkan di ketiga lapisan.
  - Kriteria lulus:
    - [x] Sistem mengenali target pertanyaan sebagai pelaku.
    - [x] Jawaban mengambil pelaku dari fakta yang tepat, bukan objek atau pelengkap.
    - [ ] Jika pelaku tidak tersedia atau tidak dapat dipastikan, sistem abstain atau meminta klarifikasi yang relevan; kondisi ini belum diuji pada AT-03.
  - Bukti: CI sukses pada commit `e757fcad28f6996c1edcaea2a56480d38d47591d` dan uji interaktif Termux 2026-12-02 menghasilkan `Ibu.`. Kamus tidak diubah.

- [x] **AT-04 — Menjawab pertanyaan tindakan/predikat dari fakta percakapan.**
  - Skenario uji: “Ibu makan.” → “Ibu sedang apa?”
  - Kriteria lulus:
    - [x] Target pertanyaan dikenali sebagai predikat/tindakan.
    - [x] Jawaban mengembalikan tindakan dari fakta yang sesuai, yaitu “Makan”.
    - [x] Sistem tidak menukar tindakan dengan pelaku, objek, atau keadaan lain.
  - Bukti: uji interaktif Termux 2026-12-02; regression test Parser, Semantic Interpreter, dan Answer Tool; CI sukses pada commit `f106c183b6bb2a59d5c9c269df31d45aba91a3f3`.

- [x] **AT-05 — Menjawab pertanyaan lokasi dari fakta percakapan.**
  - Skenario uji: “Aku tidur di rumah.” → “dimana aku tidur?” → “Di rumah.”
  - Skenario abstention: setelah reset konteks, “dimana aku tidur?” → sistem menyatakan informasi lokasi belum tersedia dan tidak menebak.
  - Kriteria lulus:
    - [x] Target pertanyaan lokasi dikenali pada bentuk terpisah “di mana” dan bentuk gabung “dimana”.
    - [x] Jawaban mengambil lokasi yang benar dari fakta, yaitu “di rumah”.
    - [x] Jika lokasi tidak tersedia, sistem abstain dan tidak menebak.
  - Akar masalah variasi gabung ditemukan pada Tokenizer: “dimana” sebelumnya menjadi satu token, sedangkan Parser memerlukan token “di” + “mana”. Perbaikan Tokenizer disertai regression test tokenizer, parser, dan end-to-end.
  - Bukti uji interaktif Termux 2026-12-02: kedua skenario di atas lulus. CI seluruh job sukses pada commit d6bb83c52cc635264b00c99cac9cd24caf9bcf0d, run 46852947094 (validasi kamus, 460 unit test, replay korpus Answer Tool).

- [x] **AT-06 — Menjawab pertanyaan waktu dari fakta percakapan.**
  - Kriteria lulus:
    - [x] Target pertanyaan dikenali sebagai waktu.
    - [x] Jawaban mengambil waktu hanya jika fakta waktu tersedia.
    - [x] Jika tidak tersedia, sistem abstain dan tidak mengarang waktu.

- [x] **AT-07 — Menjawab pertanyaan pelengkap pada konstruksi verba modal yang diuji.**
  - Kriteria lulus:
    - [x] Target pertanyaan cocok dengan slot pelengkap yang tersedia.
    - [x] Jawaban mengambil pelengkap, bukan pelaku, objek, atau slot lain.
    - [x] Setelah reset tanpa fakta pelengkap, sistem abstain.
  - Batas bukti: yang diuji adalah pola “Aku ingin makan.” → “Aku ingin apa?”; pertanyaan penerima dan frame lain belum dinyatakan lulus.

### 2. Variasi bentuk dan struktur

- [x] **AT-08 — Menangani variasi urutan kata untuk target pertanyaan yang sama.**
  - Kriteria lulus:
    - [ ] Variasi yang diuji menghasilkan target semantik yang sama.
    - [ ] Jawaban tetap merujuk pada fakta yang sama.
    - [ ] Variasi yang belum didukung dicatat sebagai batas, bukan dianggap lulus.
  - Catatan: jangan mengulang pasangan pola AT-01/AT-02 yang sudah lulus; uji variasi baru.
  - Variasi baru yang diuji: “Kapan aku datang?” lulus pada AT-06, sedangkan “Aku datang kapan?” awalnya gagal.
  - Perbaikan Parser dan regression test Parser, Semantic Interpreter, serta integrasi Chatbot sudah diterapkan. CI sukses pada commit `75612f732d592d614feea41b72b55136a1e7bf81`, run [46857716131](https://github.com/bronagerona/NLP-Chat/actions/runs/46857716131).
  - Retest interaktif Termux 2026-12-02 lulus: “Aku datang besok.” → “Aku datang kapan?” → “Besok.” Variasi S-P-K mengambil nilai waktu dari fakta yang sama. AT-08 dinyatakan lulus untuk variasi yang diuji.

- [x] **AT-09 — Menangani bentuk berimbuhan yang didukung Morphological Analyzer.**
  - Kriteria lulus:
    - [x] Bentuk `membaca` dikenali sebagai turunan lemma `baca`.
    - [x] Informasi predikat/argumen tetap konsisten sampai Answer Tool.
    - [x] Jawaban tetap grounded pada fakta dan tidak mengubah makna.
  - Bukti interaktif Termux 2026-12-02: “Ibu membaca buku.” → “Ibu membaca apa?” → “Buku.” Sistem merealisasikan pernyataan sebagai “Ibu baca buku.” dan mengambil objek yang benar. Kelulusan dibatasi pada bentuk `membaca` dan pola pertanyaan objek yang diuji.

- [x] **AT-10 — Mempertahankan polaritas fakta negatif saat menjawab pertanyaan informasi.**
  - Kriteria lulus:
    - [x] Fakta negatif dikenali dan tidak disimpan sebagai fakta positif yang dapat mendukung jawaban.
    - [x] Fakta negatif tidak menghasilkan objek rekaan atau jawaban yang bertentangan.
    - [x] Fakta positif pembanding tetap dapat digunakan untuk menjawab pertanyaan objek.
  - Bukti interaktif Termux 2026-12-02: “Aku tidak makan.” → “Apa yang aku makan?” → informasi tidak tersedia; setelah reset, “Aku makan nasi.” → “Apa yang aku makan?” → “Nasi.” Kelulusan dibatasi pada pola negasi tidak dan pertanyaan objek yang diuji. Pertanyaan negatif dan penanda lain seperti belum/bukan belum dibuktikan.

### 3. Konteks percakapan dan rujukan

- [x] **AT-11 — Menjawab pertanyaan lanjutan dengan konteks multi-giliran.**
  - Kriteria lulus:
    - [x] Fakta dari beberapa giliran sebelumnya tetap dapat digunakan selama konteks aktif.
    - [x] Jawaban memilih nilai yang sesuai dengan predikat dan relasi yang ditanyakan.
    - [x] Pada rangkaian topik yang diuji, fakta dari peristiwa berbeda tidak tercampur; pertanyaan tanpa kecocokan dijawab dengan abstensi.
  - Bukti interaktif Termux 2026-12-02: dalam satu sesi, fakta “Aku datang besok”, “Aku minum nasi”, dan “Aku baca buku” masing-masing dapat dijawab setelah beberapa giliran. Kelulusan dibatasi pada rangkaian fakta dan subjek “aku” yang diuji. Kegagalan rujukan “kalian” dan “engkau” dicatat untuk AT-12.

### Bukti tambahan Parser — perluasan struktur kuantitas dan pertanyaan cara

- [x] Retest interaktif: `mereka makan bagaimana?` dikenali sebagai pertanyaan cara; Answer Tool abstain karena fakta cara yang cocok belum tersedia. Pengenalan struktur lulus, kemampuan menjawab cara belum terbukti.
- [x] Retest interaktif frasa objek kuantitatif: `mereka makan sedikit nasi`, `mereka minum sedikit air`, `mereka makan nasi sedikit`, `kalian makan banyak nasi`, dan `dia minum sedikit air` berhasil direalisasikan.
- Regression test Parser:
  - [x] Pertanyaan cara dengan `bagaimana` di akhir dikenali sebagai S-P-K.
  - [x] Frasa objek numeralia + nomina dikenali pada contoh `sedikit nasi` dan `dua buku`.
- CI commit `d53bfee6597254058c0aa4f060ebc35202866d1f`: sukses ([run 46865233322](https://github.com/bronagerona/NLP-Chat/actions/runs/46865233322)).
- Batas: pengenalan pertanyaan cara tidak membuktikan bahwa fakta cara tersedia untuk menjawabnya. Keterangan numeralia setelah predikat dan pewatas numeralia dalam frasa objek adalah fungsi sintaksis berbeda.

### Bukti tambahan Parser — variasi subjek dengan keterangan numeralia

- [x] `aku makan banyak`
- [x] `aku makan sedikit`
- [x] `kalian makan banyak`
- [x] `ia makan sedikit`
- [x] `engkau makan banyak`
- [x] `mereka makan sedikit`
- Bukti: retest interaktif Termux 2026-12-02; keenam kalimat deklaratif berhasil direalisasikan.
- Batas: hasil ini menguji pengenalan/realisasi deklaratif, bukan resolusi referen untuk pertanyaan lanjutan atau seluruh cakupan POS dan konstruksi.

- [R] **AT-12 — Menyelesaikan pronomina yang referennya sudah terikat.**
  - Kriteria lulus:
    - [ ] Pronomina merujuk pada entitas/lawan bicara yang benar sesuai konteks.
    - [ ] Pengikatan referen konsisten pada penyimpanan fakta dan pertanyaan.
    - [ ] Referen yang tidak diketahui tidak ditebak.
  - Catatan: keberhasilan pengikatan “kamu” pada skenario AT-01 menjadi bukti terbatas untuk skenario tersebut, bukan kelulusan umum AT-12.
  - Investigasi menemukan `engkau` dan `kau` belum diikat ke `addressee_id`; perbaikan dan regression test sudah dikirim; CI sukses, menunggu retest interaktif.
  - `kalian` memerlukan representasi peserta jamak; jangan mengikatnya ke satu identitas lawan bicara. `dia/ia/beliau` dan `mereka` harus bergantung pada anteseden/referen yang jelas.
  - Bukti dan rincian: [Dokumen Hasil Uji Percakapan](HASIL_UJI_PERCAKAPAN.md), bagian AT-12.

- [ ] **AT-13 — Memilih jawaban dari beberapa fakta dan referen.**
  - Kriteria lulus:
    - [ ] Sistem memilih fakta yang cocok berdasarkan pelaku, predikat, objek, dan konteks.
    - [ ] Fakta dari peristiwa atau referen berbeda tidak tercampur.
    - [ ] Jika ada lebih dari satu kandidat yang tidak dapat dibedakan, sistem tidak memilih secara acak.

- [ ] **AT-14 — Menangani pertanyaan ketika informasi yang diperlukan tidak tersedia.**
  - Kriteria lulus:
    - [ ] Sistem mengenali bahwa bukti yang diperlukan tidak tersedia.
    - [ ] Sistem abstain atau menyampaikan keterbatasan secara relevan.
    - [ ] Tidak ada fakta, lokasi, waktu, atau referen yang dikarang.
  - Catatan: abstention pernah muncul pada pengujian sebelumnya, tetapi baseline khusus Answer Tool perlu diuji dan dicatat.

### 4. Interaksi dan percakapan bebas

- [ ] **AT-15 — Menangani struktur pertanyaan yang tidak didukung atau tidak valid.**
  - Kriteria lulus:
    - [ ] Sistem tidak menghasilkan jawaban faktual palsu dari struktur yang gagal dianalisis.
    - [ ] Klarifikasi/abstention sesuai dengan informasi yang benar-benar hilang.
    - [ ] Kesalahan tidak ditutupi dengan tebakan atau dialog template.

- [ ] **AT-16 — Menangani percakapan sosial dan fungsi ujaran sederhana.**
  - Kriteria lulus:
    - [ ] Fungsi ujaran dikenali bila didukung komponen terkait.
    - [ ] Keluaran untuk pengguna tidak membocorkan metadata internal.
    - [ ] Respons alami hanya dinilai lulus jika benar-benar dihasilkan dan sesuai konteks; pengenalan label fungsi saja belum cukup.

- [ ] **AT-17 — Memahami permintaan, perintah, dan larangan.**
  - Kriteria lulus:
    - [ ] Maksud ujaran dibedakan dari pernyataan biasa.
    - [ ] Perintah, permintaan, dan larangan tidak tertukar.
    - [ ] Sistem tidak mengklaim telah melakukan tindakan dunia nyata yang tidak dijalankannya.

- [ ] **AT-18 — Menangani percakapan bebas yang menggabungkan beberapa kemampuan.**
  - Prasyarat: kemampuan dasar yang relevan sudah diuji.
  - Kriteria lulus:
    - [ ] Sistem menjaga fakta dan konteks saat topik/jenis ujaran berubah.
    - [ ] Jawaban tetap relevan dan tidak mengarang.
    - [ ] Kemampuan yang sebelumnya lulus tidak mengalami regresi.
    - [ ] Percakapan terasa koheren tanpa template, skrip, atau bank kalimat.

## Pengukuran kemajuan

Hitung berdasarkan **jumlah kemampuan (AT-ID)**, bukan jumlah subbutir kriteria atau jumlah contoh kalimat.

- **Cakupan kemampuan yang sudah dinilai** = jumlah AT berstatus [x], [~], atau [R] / seluruh AT yang didefinisikan. Laporkan juga kemampuan [—] secara terpisah.
- **Tingkat kelulusan kemampuan yang sudah diuji** = jumlah AT berstatus [x] / jumlah AT berstatus [x] atau [~]. Status [R] belum dihitung lulus.
- **Kegagalan terbuka** = jumlah AT berstatus [~] atau [R].
- **Cakupan regresi otomatis** = jumlah AT berstatus [x] yang memiliki regression test otomatis / jumlah AT berstatus [x] yang memang dapat diuji otomatis.
- Selalu tampilkan pembilang, penyebut, dan persentase. Jangan mencampur jumlah kemampuan, test case, test method, atau jumlah giliran percakapan.

## Dokumen pendamping

- [Dokumen Hasil Uji Percakapan](HASIL_UJI_PERCAKAPAN.md) — transkrip aktual, penilaian, akar masalah, perbaikan, regression test, CI, dan uji ulang.
- [Checklist Pengembangan NLP-Chat v2](CHECKLIST_V2.md) — arsip historis; bukan panduan kerja aktif untuk pembelajaran percakapan.

## Posisi kerja saat ini

**Pekerjaan aktif berikutnya: AT-12 — penyelesaian pronomina dan rujukan peserta.** Retest interaktif Parser untuk frasa objek kuantitatif telah lulus pada variasi yang tercatat. Pertanyaan cara di akhir telah dikenali, tetapi kemampuan menjawabnya belum terbukti karena fakta cara yang cocok belum tersedia.

AT-01 sampai AT-07 telah dinilai untuk pola yang tercatat. Jangan mengulangnya tanpa perubahan kode, regresi, atau kebutuhan diagnosis yang jelas.

## Siklus kerja

**Percakapan bebas → evaluasi → catat hasil → telusuri kegagalan → perbaiki komponen pemilik → regression test → CI → uji interaktif ulang → perbarui status → lanjut ke kemampuan berikutnya.**

Tidak ada audit berulang untuk kemampuan yang sudah ditutup tanpa alasan teknis yang spesifik.
