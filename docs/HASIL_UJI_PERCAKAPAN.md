# Dokumen Hasil Uji Percakapan NLP-Chat

> Dokumen aktif untuk menyimpan bukti percakapan nyata selama pembelajaran NLP-Chat. Fokus saat ini adalah Answer Tool dan integrasinya dengan pipeline. Checklist kemampuan berada di [Checklist Pembelajaran NLP-Chat](CHECKLIST_PEMBELAJARAN_NLP_CHAT.md).

## Aturan pencatatan

Setiap entri harus memuat tanggal, tujuan, prasyarat, transkrip persis, hasil yang diharapkan, evaluasi, status, dan tautan ke perubahan kode atau regression test bila ada. Bedakan hasil uji interaktif, hasil unit/integrasi otomatis, dan hasil CI. Ketiganya bukan bukti yang saling menggantikan.

Jangan mengubah transkrip agar tampak berhasil. Jika ada koreksi, simpan transkrip asli dan tambahkan catatan evaluasi. Jangan mengklaim CI lulus sebelum status workflow untuk commit yang tepat benar-benar selesai dengan sukses.

---

## Uji P-001 — Pertanyaan objek dalam dua pola susunan

**Tanggal:** 2026-12-02  
**Fokus:** Answer Tool — mengambil objek dari fakta percakapan sebelumnya.  
**Status percakapan:** Lulus untuk dua pola yang diuji.  
**Status CI integrasi:** Belum terverifikasi pada saat dokumen ini dibuat.

### Tujuan

Memastikan sistem dapat:
1. Menyimpan fakta percakapan “kamu baca buku” dan menjawab pertanyaan objek “kamu baca apa?”.
2. Menyimpan fakta percakapan “aku minum air” dan menjawab bentuk pertanyaan fronted object “apa yang aku minum?”.
3. Mengembalikan objek yang benar, bukan sekadar mengulang kalimat atau menebak.

### Transkrip aktual dari pengujian Termux

```text
Kamu: kamu baca buku
Sistem: Kamu baca buku.
Kamu: kamu baca apa?
Sistem: Buku.
Kamu: aku minum air
Sistem: Aku minum air.
Kamu: apa yang aku minum?
Sistem: Air.
Kamu:
```

### Hasil evaluasi

| Kasus | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|
| Fakta “kamu baca buku” → “kamu baca apa?” | Buku | Buku. | Lulus |
| Fakta “aku minum air” → “apa yang aku minum?” | Air | Air. | Lulus |

Dua bentuk pertanyaan objek berhasil dijawab dengan objek yang sesuai fakta pada sesi yang sama. Bukti ini hanya meluluskan dua pola yang tercantum; belum membuktikan semua variasi pertanyaan objek, semua urutan kata, atau semua jenis argumen.

### Penelusuran teknis kasus “kamu baca apa?”

Kegagalan sebelumnya bukan disebabkan oleh pemilihan objek di Answer Tool, melainkan identitas lawan bicara tidak diteruskan dari antarmuka CLI. `Chatbot.kirim()` menerima `addressee_id`; Dialog Manager menggunakan informasi tersebut untuk mengikat pronomina `kamu`. Fact saver menolak klaim pronominal yang belum terselesaikan.

Perbaikan pada `src/chat_interface.py` meneruskan `addressee_id="sistem"` ketika memanggil `bot.kirim(teks, addressee_id="sistem")`. Tes integrasi CLI ditambahkan untuk memastikan fakta “Kamu baca buku” diikuti pertanyaan “Kamu baca apa?” menghasilkan “Sistem: Buku.”.

### Perubahan kode dan tes

- Perbaikan CLI: commit `e04199438ce32ea118e853f07d46c9de28bec630`.
- Koreksi penempatan kelas tes agar terdeteksi unittest: commit `052f2854e250127f7fd17af3c3f558ceb5196a08`.
- Tes integrasi: `ChatInterfaceParticipantTests.test_cli_mengikat_pronomina_kamu_ke_lawan_bicara_sistem`.
- Uji parser untuk pola `apa yang + S + P`: commit `7ed2c633bb2478378dc0e9ac9f478417649f3724`; CI run `46823392152` completed/success.
- Uji Semantic Interpreter untuk target objek, pelaku, predikat, dan pertanyaan: commit `5253aa06828b602af3232e89df1a37a994e7f7ba`; CI run `46823504037` completed/success.
- Uji Answer Tool untuk menjawab dari fakta dan abstain tanpa fakta: commit `b3afb6464da1c7580353185c221bf3b1efe41881`; CI run `46823510369` completed/success.

### Catatan batas desain

- `yang` diperlakukan sebagai penanda struktural oleh Morphological Analyzer, bukan lemma baru. Tidak ada penambahan kata pada kamus.
- Kamus tetap 550 lemma, 12 POS, satu POS dan satu makna dominan per lemma.
- Parser mengenali pola pertanyaan objek `apa yang + S + P` dan pola `S-P-apa` yang diuji.
- Parser menolak pola yang belum didukung seperti `Apa yang aku tidur?`; jangan menganggap semua predikat dapat mengisi pola transitif tersebut.

### Status CI yang perlu dipisahkan

Run berikut tercatat saat pemeriksaan sebelumnya dan belum boleh dianggap sukses tanpa pemeriksaan status akhirnya:

| Commit yang diverifikasi | Workflow run | Status terakhir yang tercatat |
|---|---:|---|
| `052f2854e250127f7fd17af3c3f558ceb5196a08` | 46824129574 | in_progress |
| `e04199438ce32ea118e853f07d46c9de28bec630` | 46824066986 | in_progress |
| `47cab68dce4883a9d102e894e9fffeedf531307f` | 46824723102 | queued |
| `8c9da95907cdec3479657409f5b40f7be0009aef` | 46824698798 | in_progress |

Status di atas adalah snapshot pemeriksaan terdahulu, bukan klaim status terkini. Sebelum menyatakan integrasi lulus CI, periksa kembali workflow untuk commit tes integrasi yang benar, terutama `052f2854e250127f7fd17af3c3f558ceb5196a08`.

### Kesimpulan

Dua pola pertanyaan objek telah lulus uji percakapan Termux pada 2026-12-02. Kemampuan ini dicatat pada checklist sebagai AT-01 dan AT-02. Jangan mengulang dua transkrip identik tanpa alasan; lanjutkan ke kemampuan baru. CI untuk integrasi CLI tetap harus diverifikasi sebelum menyatakan pekerjaan integrasi sepenuhnya selesai.

---

## Uji P-002 — Pertanyaan pelaku dengan pola siapa yang + predikat + objek

**Tanggal:** 2026-12-02  
**Fokus:** AT-03 — mengambil pelaku dari fakta percakapan.  
**Status percakapan awal:** Gagal.  
**Status setelah perbaikan:** Lulus pada uji interaktif Termux 2026-12-02.  
**Status CI:** Sukses pada commit `e757fcad28f6996c1edcaea2a56480d38d47591d`.

### Prasyarat

Semua kata leksikal pada contoh tersedia dalam kamus: ibu, baca, buku, dan siapa. Yang dikenali Morphological Analyzer sebagai penanda struktural, bukan lemma kamus. Tidak ada perubahan kamus.

### Transkrip aktual sebelum perbaikan

```text
Kamu: ibu baca buku
Sistem: Ibu baca buku.
Kamu: siapa yang baca buku?
Sistem: Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?
```

### Evaluasi dan akar masalah

Pernyataan ibu baca buku berhasil dipahami, tetapi pertanyaan pelaku gagal. Penelusuran kode menemukan dua hambatan:

1. Parser hanya mengenali pola siapa yang langsung diikuti predikat. Pola siapa yang + predikat + objek belum tersedia.
2. Answer Tool menganggap siapa sebagai nilai subjek yang harus sama dengan subjek pada fakta. Untuk target pertanyaan pelaku, subjek justru merupakan nilai yang sedang dicari sehingga pembandingan tersebut keliru.

Semantic Interpreter telah memiliki pemetaan jenis pertanyaan_subjek ke target pelaku; tidak diperlukan perubahan pada kamus maupun pemetaan target tersebut.

### Perbaikan dan regression test

- Parser: menambahkan pengenalan pola S-P-O untuk siapa yang + verba transitif + objek.
- Semantic Interpreter: ditambahkan tes bahwa frame menghasilkan target pelaku, predikat baca, dan objek buku.
- Answer Tool: pencocokan fakta tidak lagi mensyaratkan nilai subjek pertanyaan sama dengan subjek fakta ketika targetnya pelaku; nilai pelaku diambil dari fakta yang cocok dengan predikat dan objek yang ditanyakan. Pencocokan juga tidak mensyaratkan participant_id yang belum diketahui pada pertanyaan pelaku.
- Tes Answer Tool juga memuat fakta lain dengan predikat sama tetapi objek berbeda untuk memastikan fakta yang salah tidak terpilih.
- Regression test ditambahkan pada tests/test_parser.py, tests/test_semantic_interpreter.py, dan tests/test_answer_tool.py.

### Commit perubahan

- Parser helper: 323d3ed5173e54400508106cf4a0264338d24bd6
- Dispatch Parser: df79e23135918bc51eaf3dba6e0e71622788078d
- Pencocokan pelaku di Answer Tool: 633927485d7e42d16588f9bdd57092bb59616031
- Penyaringan objek dan participant_id pada pertanyaan pelaku: 82b76d02bb921bdbc560e5faf367da891ffd43d2
- Regression test untuk fakta dengan participant_id dan objek berbeda: 023f979685a067ddcb6729f4b27cb4e8af33f805
- Tes Parser: d0c52670d51e8416270f4179213506bf871f02b0
- Tes Semantic Interpreter: fb6673ace5413c4b71700ce65e13854d338ccb04
- Tes Answer Tool: 47d67872553ee11dc262b00000f4048c74306036

### Uji interaktif ulang setelah perbaikan

**Tanggal:** 2026-12-02  
**Versi lokal:** diperbarui melalui `git pull origin main` hingga commit `e757fcad28f6996c1edcaea2a56480d38d47591d`.  
**Transkrip aktual:**

```text
Kamu: ibu baca buku
Sistem: Ibu baca buku.
Kamu: siapa yang baca buku?
Sistem: Ibu.
```

**Evaluasi:** Lulus. Sistem mengenali pertanyaan pelaku dan mengambil nilai pelaku `Ibu` dari fakta yang baru disampaikan. Hasil sesuai target. Tidak ada perubahan kamus.

### Status validasi

- CI: seluruh job pada workflow untuk commit `e757fcad28f6996c1edcaea2a56480d38d47591d` sukses, termasuk validasi kamus, unit tests, dan replay korpus evaluasi Answer Tool.
- Uji interaktif Termux: lulus pada 2026-12-02 dengan transkrip di atas.
- AT-03 dinyatakan lulus untuk pola dan kondisi yang benar-benar diuji. Penanganan ketika pelaku tidak tersedia belum dibuktikan oleh uji interaktif AT-03 dan tidak diklaim lulus sebagai variasi terpisah.

---

## Uji P-003 — Pertanyaan tindakan/predikat dengan penanda aspek “sedang”

**Tanggal:** 2026-12-02  
**Fokus:** AT-04 — mengambil predikat dari fakta percakapan sebelumnya.  
**Status percakapan:** Lulus pada uji interaktif Termux 2026-12-02.  
**Status CI:** Sukses pada commit `f106c183b6bb2a59d5c9c269df31d45aba91a3f3`.

### Tujuan

Memastikan sistem memahami pertanyaan “Ibu sedang apa?” sebagai pertanyaan tentang predikat/tindakan, lalu mengambil tindakan dari fakta percakapan sebelumnya. Jawaban harus bersumber dari fakta, bukan tebakan atau dialog yang disiapkan.

### Prasyarat dan transkrip aktual

Kata “sedang” ditambahkan sebagai lemma adverbia ke kamus utama. Jumlah kamus berubah dari 550 menjadi 551 lemma; jumlah POS tetap 12.

```text
Kamu: ibu makan
Sistem: Ibu makan.
Kamu: ibu sedang apa?
Sistem: Makan.
Kamu:
```

### Evaluasi

| Kasus | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|
| Fakta “Ibu makan.” → “Ibu sedang apa?” | Makan | Makan. | Lulus |

Parser mengenali target pertanyaan sebagai predikat. Semantic Interpreter memisahkan penanda aspek “sedang” dari inti predikat. Answer Tool mencocokkan subjek dengan fakta sebelumnya dan mengembalikan predikat “makan”. Dengan demikian, jawaban tidak tertukar dengan pelaku atau argumen lain.

Kelulusan ini berlaku untuk pola dan kondisi yang benar-benar diuji; belum membuktikan seluruh variasi aspek, predikat, atau struktur pertanyaan.

### Perbaikan dan regression test

- Kamus: menambahkan lemma `sedang` sebagai adverbia dengan makna penanda tindakan/proses yang sedang berlangsung.
- Parser: mengenali pola subjek + penanda aspek + “apa” sebagai pertanyaan predikat; penanda aspek dipisahkan dari inti predikat.
- Semantic Interpreter: memisahkan aspek dari inti predikat dan menetapkan target semantik pertanyaan sebagai predikat.
- Answer Tool: mengambil nilai predikat dari fakta yang cocok; tidak mensyaratkan predikat yang belum diketahui pada pertanyaan; abstain bila fakta tidak tersedia dan meminta klarifikasi bila terdapat beberapa predikat berbeda yang sama-sama cocok.
- Regression test ditambahkan pada `tests/test_parser.py`, `tests/test_semantic_interpreter.py`, dan `tests/test_answer_tool.py`, termasuk kondisi tanpa fakta dan beberapa kandidat predikat.
- Tidak ada template dialog, bank kalimat, atau jalur jawaban khusus percakapan yang ditambahkan.

### Validasi

- CI untuk commit `f106c183b6bb2a59d5c9c269df31d45aba91a3f3` sukses pada seluruh job: validasi kamus, unit tests, dan replay korpus evaluasi Answer Tool.
- Workflow run: [46851508815](https://github.com/bronagerona/NLP-Chat/actions/runs/46851508815).
- Uji interaktif Termux: lulus pada 2026-12-02 dengan transkrip aktual di atas.
- Lexicon Admission tetap nonaktif otomatis dan hanya dapat dijalankan manual; penambahan lemma ini dilakukan langsung sesuai keputusan pengembangan.

### Kesimpulan

AT-04 dinyatakan lulus untuk pola “Ibu makan.” → “Ibu sedang apa?” berdasarkan uji interaktif dan regression test yang didukung CI. Lanjutkan ke AT-05 — pertanyaan lokasi.

---

## Uji P-004 — Pertanyaan lokasi dan variasi penulisan “di mana/dimana”

**Tanggal:** 2026-12-02  
**Fokus:** AT-05 — mengambil lokasi dari fakta percakapan sebelumnya.  
**Status:** Sebagian berhasil; variasi “dimana” gagal dan sedang diinvestigasi.

### Tujuan

Memastikan sistem mengambil lokasi dari fakta yang baru disampaikan, serta mencatat perbedaan hasil antara bentuk terpisah “di mana” dan bentuk gabung “dimana”.

### Transkrip aktual Termux

```text
Kamu: aku tidur di rumah
Sistem: Aku tidur di rumah.
Kamu: dimana aku tidur?
Sistem: Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?
Kamu: di mana aku tidur?
Sistem: Di rumah.
Kamu:
```

### Evaluasi

| Bentuk pertanyaan | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|
| “di mana aku tidur?” | Di rumah. | Di rumah. | Lulus untuk pola ini |
| “dimana aku tidur?” | Di rumah. | Tidak dapat membentuk makna pesan. | Gagal |

Sistem berhasil menyimpan fakta “Aku tidur di rumah” dan menjawab bentuk “di mana” dengan lokasi yang benar. Bentuk gabung “dimana” gagal sebelum jawaban fakta dapat dibentuk.

### Retest interaktif setelah perbaikan

```text
Kamu: mereka minum air kemudian makan nasi
Sistem: Mereka minum air kemudian makan nasi.
Kamu:
```

**Hasil:** Lulus. Subjek klausa pertama dipahami sebagai subjek tersirat klausa kedua dan tidak diulang dalam realisasi jawaban.

### Batas kesimpulan saat ini

- Bukti menunjukkan perbedaan pemrosesan antara ejaan terpisah dan gabung.
- Belum ada bukti yang cukup untuk menetapkan komponen penyebab. Jangan langsung menyimpulkan masalah ada pada tokenizer, Morphological Analyzer, Parser, atau Semantic Interpreter sebelum menelusuri alur token dan analisis untuk kedua bentuk.
- Kriteria abstention ketika lokasi tidak tersedia belum diuji.
- Karena itu AT-05 belum lulus penuh dan tetap berstatus [~].

### Hasil investigasi dan perbaikan

Perbandingan kode mengonfirmasi penyebab pada Tokenizer:

- Tokenizer sebelumnya hanya memisahkan kata berdasarkan batas whitespace, sehingga “dimana” menjadi satu token.
- Kamus sudah memiliki lemma “di” (preposisi) dan “mana” (kata tanya); tidak diperlukan entri baru.
- Parser telah mendukung urutan dua token preposisi + “mana” untuk pertanyaan lokasi, tujuan, dan asal.
- Karena itu, masalah bukan pada Answer Tool atau penyimpanan fakta; tokenisasi gagal menyediakan struktur yang dibutuhkan Parser.

**Perbaikan yang dibuat:**

- Tokenizer kini memisahkan bentuk gabung tepat “dimana”, “kemana”, dan “darimana” menjadi pasangan preposisi + “mana”.
- Kapitalisasi bentuk awal tetap dipertahankan pada token hasil pemisahan.
- Tidak ada perubahan pada kamus, Parser, Semantic Interpreter, atau Answer Tool.
- Regression test ditambahkan pada `tests/test_tokenizer.py` dan `tests/test_parser.py`.
- Regression test end-to-end ditambahkan pada `tests/test_chatbot.py`: fakta “Aku tidur di rumah.” diikuti pertanyaan “dimana aku tidur?” harus menghasilkan jawaban “Di rumah.” dengan bukti fakta yang sama.
- Tidak ada template dialog atau jalur jawaban khusus yang ditambahkan.

**Validasi otomatis:**

- CI untuk commit `7ce684fff21f8a14f5b55110fc5b78c61eff5d57` sukses untuk unit test parser.
- CI pada commit `20c6e275519ca1883fbb9f96a8b740e13428c5c6` gagal hanya karena assertion regression test membaca field `jawaban` sebagai string, padahal kontraknya adalah objek terstruktur; hasil respons aktual bukan penyebab kegagalan.
- Assertion diperbaiki agar memeriksa status jawaban, respons, dan bukti fakta. Validasi ulang pada commit berikutnya masih berjalan saat catatan ini dibuat.

**Status AT-05:** [R] — perbaikan selesai, menunggu CI final dan retest interaktif. Kriteria abstention saat lokasi tidak tersedia juga belum diuji.

### Langkah berikutnya

Setelah CI final sukses, lakukan uji interaktif untuk “dimana aku tidur?” setelah fakta lokasi disampaikan, lalu reset konteks dan tanyakan lokasi tanpa fakta untuk memastikan sistem abstain. Jangan mengulang AT-01 sampai AT-04 tanpa alasan teknis yang spesifik.


### Retest interaktif setelah perbaikan — lulus

**Tanggal:** 2026-12-02  
**Transkrip aktual Termux:**

```text
Kamu: aku tidur di rumah
Sistem: Aku tidur di rumah.
Kamu: dimana aku tidur?
Sistem: Di rumah.
Kamu: reset
Sistem: Konteks percakapan sudah direset.
Kamu: dimana aku tidur?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan lokasi terkait tidur; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu:
```

**Evaluasi:**

- Dengan fakta lokasi tersedia, bentuk gabung “dimana” menghasilkan jawaban “Di rumah.” yang sesuai dengan fakta.
- Setelah konteks direset, pertanyaan yang sama menghasilkan abstention dan tidak mengarang lokasi.
- Kedua kriteria yang sebelumnya belum diuji kini terbukti pada antarmuka interaktif.

**CI final:** sukses pada commit `d6bb83c52cc635264b00c99cac9cd24caf9bcf0d`, workflow run [46852947094](https://github.com/bronagerona/NLP-Chat/actions/runs/46852947094). Validasi kamus, 460 unit test, dan replay korpus Answer Tool seluruhnya sukses.

**Kesimpulan:** AT-05 dinyatakan **lulus** untuk skenario dan variasi yang diuji. Checklist diperbarui ke [x]. Pengujian berikutnya adalah AT-06 — pertanyaan waktu dari fakta percakapan.


## AT-06 — Pertanyaan waktu dari fakta percakapan

**Tanggal:** 2026-12-02  
**Status:** Lulus pada dua uji interaktif.

**Transkrip aktual Termux:**

```text
Kamu: aku datang besok
Sistem: Aku datang besok.
Kamu: kapan aku datang?
Sistem: Besok.
Kamu: reset
Sistem: Konteks percakapan sudah direset.
Kamu: kapan aku datang?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan waktu terkait datang; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu:
```

**Evaluasi:**

- Fakta deklaratif dengan keterangan waktu “besok” tersimpan dan dapat dipakai untuk menjawab pertanyaan “kapan”.
- Jawaban “Besok.” sesuai dengan keterangan waktu pada fakta percakapan.
- Setelah reset, fakta tidak lagi tersedia dan sistem abstain tanpa menebak.
- Tidak diperlukan perubahan kode atau kamus untuk skenario ini; pengujian memvalidasi alur yang sudah tersedia.
- Tidak ada template dialog, bank jawaban, atau jalur jawaban khusus yang ditambahkan.

**Kesimpulan:** AT-06 dinyatakan **lulus** untuk pola dan kondisi yang diuji. Pengujian berikutnya adalah AT-07 — penerima dan pelengkap.

## AT-07 — Pertanyaan pelengkap pada verba modal

**Tanggal:** 2026-12-02  
**Status:** Lulus untuk pola pelengkap verba modal yang diuji.

**Transkrip aktual Termux sebelum perbaikan:**

```text
Kamu: aku ingin makan
Sistem: Aku ingin makan.
Kamu: aku ingin apa?
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu:
```

**Diagnosis berdasarkan penelusuran kode:**

- Parser sudah mengenali verba modal seperti `ingin` dan memisahkan pelengkap verbal sebagai unsur `Pel` dalam pola deklaratif `S-P-Pel`.
- Semantic Interpreter sudah menyimpan peran `pelengkap` dan jenis pelengkap verbal.
- Dialog Manager sudah menyimpan nilai tersebut dalam fakta percakapan pada slot `complement`.
- Celah pertama: Parser belum memiliki pola pertanyaan `S-P-apa` untuk menanyakan pelengkap verba modal.
- Celah kedua: Answer Tool belum memetakan target `pelengkap` ke relasi fakta dan belum mengambil nilai dari slot `complement`.

**Perbaikan yang diterapkan:**

- Parser kini mengenali `aku ingin apa?` sebagai `pertanyaan_pelengkap`, dengan unsur S, P, dan Pel.
- Semantic Interpreter memetakan jenis pertanyaan tersebut ke target `pelengkap`.
- Answer Tool memetakan target ke relasi `pelengkap` dan mengambil nilai dari `complement` pada fakta yang cocok.
- Ditambahkan regression test pada Parser, Semantic Interpreter, Answer Tool, dan integrasi Chatbot.
- Uji integrasi memastikan nilai pelengkap dapat dijawab dari fakta percakapan dan setelah reset sistem menyatakan informasi tidak tersedia.
- Tidak ada perubahan kamus, template dialog, bank jawaban, atau cabang jawaban khusus.

**Bukti CI:** workflow run [46855792373](https://github.com/bronagerona/NLP-Chat/actions/runs/46855792373), commit `9d38c1e96d4a0e3e069668b988ba4d9872585e07`. Validasi kamus, unit test, dan replay korpus Answer Tool seluruh langkah job berhasil. Status akhir workflow masih dalam proses finalisasi saat catatan ini dibuat.

**Retest interaktif berikutnya:**

```text
Kamu: aku ingin makan
Sistem: Aku ingin makan.
Kamu: aku ingin apa?
Sistem: Makan.
Kamu: reset
Sistem: Konteks percakapan sudah direset.
Kamu: aku ingin apa?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan pelengkap terkait ingin; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu:
```

**Evaluasi retest interaktif Termux 2026-12-02:**

- Pertanyaan mengambil nilai pelengkap verbal `makan` dari fakta sebelumnya dan menghasilkan jawaban `Makan.`.
- Setelah reset, fakta dihapus dari konteks dan sistem abstain dengan target `pelengkap` terkait predikat `ingin`.
- Tidak ada informasi yang dikarang ketika fakta tidak tersedia.

**Kesimpulan:** AT-07 dinyatakan **lulus** untuk pola `S-P-Pel` dengan verba modal yang diuji. Pengujian berikutnya adalah AT-08 — variasi urutan kata.



## AT-08 — Variasi urutan kata pada pertanyaan waktu

**Tanggal:** 2026-12-02  
**Status:** Lulus setelah retest interaktif Termux.

### Transkrip aktual sebelum perbaikan

```text
Kamu: aku datang besok
Sistem: Aku datang besok.
Kamu: kapan aku datang?
Sistem: Besok.
Kamu: aku datang kapan?
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu:
```

### Evaluasi dan diagnosis

- Pertanyaan “Kapan aku datang?” menggunakan pola K-S-P dan sudah lulus pada AT-06.
- Pertanyaan “Aku datang kapan?” menggunakan pola S-P-K dan gagal dikenali.
- Pemeriksaan Parser menunjukkan pengenalan pertanyaan waktu hanya tersedia untuk kata tanya `kapan` di awal. Jalur keterangan akhir tidak menerima kata tanya sebagai unsur K.
- Komponen pemilik kegagalan adalah Parser. Target semantik waktu dan pengambilan slot waktu pada Semantic Interpreter dan Answer Tool sudah tersedia.

### Perbaikan dan regression test

- Parser ditambah pengenalan pola S-P-K dengan kata tanya `kapan` di akhir.
- Unsur S, P, dan K dipetakan sehingga Semantic Interpreter tetap menghasilkan target pertanyaan `waktu`.
- Regression test ditambahkan pada `tests/test_parser.py` dan `tests/test_semantic_interpreter.py`.
- Tes integrasi Chatbot ditambahkan untuk memastikan fakta “Aku datang besok.” diikuti “Aku datang kapan?” menghasilkan “Besok.” dari slot fakta waktu.
- Assertion lama pada tes fakta deklaratif di `tests/test_chatbot.py` dikoreksi: pernyataan deklaratif memang tidak memiliki hasil jawaban pertanyaan (`jawaban` bernilai `None`).
- Tidak ada perubahan kamus, Answer Tool, template dialog, bank jawaban, atau jalur jawaban khusus.

### Validasi otomatis

CI seluruh tahap sukses pada commit `75612f732d592d614feea41b72b55136a1e7bf81`, workflow run [46857716131](https://github.com/bronagerona/NLP-Chat/actions/runs/46857716131):
- Validasi kamus: sukses.
- Unit test: sukses.
- Replay evaluasi Answer Tool: sukses.

### Retest interaktif dan kesimpulan

### Retest interaktif AT-08 — variasi urutan S-P-K

**Tanggal:** 2026-12-02  
**Status:** Lulus pada retest interaktif Termux.

**Transkrip aktual:**

```text
Kamu: aku datang besok
Sistem: Aku datang besok.
Kamu: aku datang kapan?
Sistem: Besok.
```

**Evaluasi:**

- Fakta “Aku datang besok.” berhasil disimpan.
- Pertanyaan dengan kata tanya waktu di akhir kalimat (“Aku datang kapan?”) berhasil dikenali dan dijawab.
- Jawaban “Besok.” sesuai dengan slot waktu pada fakta yang sama.
- Hasil ini melengkapi bukti pola K-S-P (“Kapan aku datang?”) yang telah lulus pada AT-06; AT-08 menguji variasi urutan S-P-K, bukan mengulang pola yang sama.
- Kelulusan dibatasi pada variasi dan kondisi yang benar-benar diuji.

**Validasi:** perbaikan Parser dan regression test sebelumnya telah lolos CI pada commit `75612f732d592d614feea41b72b55136a1e7bf81`, workflow run [46857716131](https://github.com/bronagerona/NLP-Chat/actions/runs/46857716131). Retest interaktif setelah pembaruan lokal menghasilkan jawaban yang diharapkan.

**Kesimpulan:** AT-08 dinyatakan **lulus** untuk variasi S-P-K yang diuji. Pengujian berikutnya adalah AT-09 — bentuk berimbuhan yang didukung Morphological Analyzer.


## AT-09 — Bentuk kata berimbuhan

**Tanggal:** 2026-12-02  
**Status:** Lulus untuk bentuk dan pola yang diuji.

**Transkrip aktual Termux:**

```text
Kamu: ibu membaca buku
Sistem: Ibu baca buku.
Kamu: ibu membaca apa?
Sistem: Buku.
Kamu:
```

**Evaluasi:**

- Morphological Analyzer mengenali bentuk berimbuhan `membaca` sebagai lemma `baca`.
- Parser dan Semantic Interpreter mempertahankan struktur fakta dengan predikat dan objek yang sesuai.
- Dialog Manager menyimpan fakta percakapan yang dapat dipakai pada giliran berikutnya.
- Pertanyaan objek “Ibu membaca apa?” berhasil dijawab “Buku.” dari fakta sebelumnya.
- Bentuk permukaan pada respons deklaratif dinormalisasi menjadi “Ibu baca buku.”; ini sesuai dengan lemma yang dipakai pipeline, tetapi uji ini tidak membuktikan seluruh bentuk imbuhan atau seluruh variasi realisasi bahasa.
- Tidak ada perubahan kode atau kamus yang diperlukan untuk skenario ini. Tidak ada template dialog, bank jawaban, atau jalur jawaban khusus yang ditambahkan.

**Kesimpulan:** AT-09 dinyatakan **lulus** untuk bentuk `membaca` pada pola S-P-O dan pertanyaan objek yang diuji. Pengujian berikutnya adalah AT-10 — negasi.


## AT-10 — Negasi dan konsistensi polaritas fakta

**Tanggal:** 2026-12-02  
**Status:** Lulus untuk negasi `tidak` pada pernyataan dan pertanyaan objek yang diuji.

**Transkrip aktual Termux:**

```text
Sistem: Konteks percakapan sudah direset.
Kamu: aku tidak makan
Sistem: Aku tidak makan.
Kamu: apa yang aku makan?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu: reset
Sistem: Konteks percakapan sudah direset.
Kamu: aku makan nasi
Sistem: Aku makan nasi.
Kamu: apa yang aku makan?
Sistem: Nasi.
```

**Evaluasi:**

- Pernyataan “Aku tidak makan.” direalisasikan dengan negasi yang benar.
- Fakta negatif tidak dipakai sebagai fakta positif untuk menyimpulkan objek. Answer Tool abstain dan menyatakan informasi tidak tersedia.
- Setelah reset, fakta positif “Aku makan nasi.” dapat mendukung jawaban “Nasi.”
- Hasil ini konsisten dengan aturan Dialog Manager yang hanya menyimpan klaim deklaratif berpolaritas positif sebagai fakta percakapan yang dapat dipakai untuk menjawab.
- Tidak ada perubahan kode atau kamus yang diperlukan. Tidak ada template dialog, bank jawaban, atau jalur jawaban khusus yang ditambahkan.

**Temuan tambahan di luar kriteria AT-10:**

```text
Kamu: kalian makan nasi
Sistem: Kalian makan nasi.
Kamu: apa yang kalian makan?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.
```

Pernyataan dengan subjek “kalian” dapat direalisasikan, tetapi fakta itu belum dapat dipakai untuk menjawab pertanyaan dengan subjek yang sama. Ini dicatat sebagai temuan terbuka terkait resolusi/identitas peserta jamak, bukan sebagai kegagalan negasi. Perlu ditelusuri pada pengujian rujukan peserta berikutnya; tidak ada perbaikan yang dibuat pada AT-10.

**Batas kesimpulan:** AT-10 lulus hanya untuk penanda `tidak` pada pola yang diuji. Ini belum membuktikan penanda `belum`, `bukan`, pertanyaan negatif, atau seluruh konstruksi negasi.

**Kesimpulan:** AT-10 dinyatakan **lulus** dalam cakupan terbatas di atas. Pengujian berikutnya adalah AT-11 — konteks percakapan multi-giliran.


## AT-11 — Konteks percakapan multi-giliran

**Tanggal:** 2026-12-02  
**Status:** Lulus untuk rangkaian fakta dan subjek `aku` yang diuji.

**Bagian transkrip aktual Termux yang menjadi bukti:**

```text
Kamu: aku datang besok
Sistem: Aku datang besok.
Kamu: aku datang kapan?
Sistem: Besok.
Kamu: aku minum nasi
Sistem: Aku minum nasi.
Kamu: aku minum apa?
Sistem: Nasi.
Kamu: aku baca buku
Sistem: Aku baca buku.
Kamu: aku baca apa?
Sistem: Buku.
```

**Evaluasi:**

- Tiga fakta dari giliran yang berbeda berhasil dipakai untuk menjawab pertanyaan lanjutan dalam sesi yang sama.
- Jawaban masing-masing sesuai dengan slot fakta yang diminta: waktu `besok`, objek `nasi`, dan objek `buku`.
- Fakta dari peristiwa yang berbeda tidak saling tertukar pada rangkaian ini.
- Pertanyaan “nasi baca apa?” setelah fakta “Aku baca nasi.” menghasilkan abstensi, bukan mengambil objek dari fakta lain yang tidak cocok.
- Tidak ada perubahan kode atau kamus pada pengujian ini.

**Temuan tambahan untuk pengujian rujukan peserta (AT-12):**

- “Kalian makan buku.” dapat direalisasikan, tetapi “Kalian makan apa?” tidak mengambil objek dari fakta tersebut.
- “Engkau membaca buku.” dan “Engkau makan nasi.” dapat direalisasikan, tetapi pertanyaan “Engkau makan apa?” serta “Engkau memakan apa?” tetap abstain meskipun fakta baru saja dinyatakan.
- Ini menunjukkan perbedaan antara realisasi pernyataan dan pengikatan subjek pada penyimpanan/pencocokan fakta. Temuan tersebut belum didiagnosis sampai ke komponen penyebab dan tidak diperbaiki dalam AT-11.
- Ujaran seperti “aku makan enak”, “aku makan setelah kalian”, “kalian sementara makan”, “sementara kalian minum”, dan fragmen tanpa subjek “memakan nasi” menghasilkan klarifikasi atau abstensi. Kasus-kasus ini tidak dipakai sebagai bukti kelulusan AT-11 karena memerlukan analisis struktur/rujukan tersendiri.

**Batas kesimpulan:** AT-11 lulus untuk kesinambungan dan pemilihan fakta pada rangkaian multi-giliran dengan subjek `aku` yang diuji. Ini tidak membuktikan seluruh pronomina atau seluruh variasi struktur kalimat.

**Kesimpulan:** AT-11 dinyatakan **lulus dalam cakupan terbatas**. Pengujian berikutnya adalah AT-12 — penyelesaian pronomina dan rujukan peserta.


## Temuan Parser — Keterangan kuantitas numeralia

**Tanggal:** 2026-12-02  
**Asal temuan:** Uji percakapan bebas setelah AT-11.  
**Status:** Perbaikan kode dan regression test lulus CI; retest interaktif Termux menunggu.

### Transkrip aktual sebelum perbaikan

```text
Kamu: aku makan sedikit
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu: aku makan banyak
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
```

### Diagnosis

Kamus telah mengenali `sedikit` dan `banyak` sebagai numeralia, tetapi fungsi Parser `_frasa_keterangan()` hanya menerima adverbia atau frasa preposisional. Karena itu, numeralia yang berfungsi sebagai keterangan kuantitas setelah predikat tidak dapat membentuk unsur K.

### Perbaikan

- Parser kini menerima kelas POS `numeralia` sebagai keterangan sederhana, berdasarkan kelas gramatikal dan bukan daftar lemma tertentu.
- Regression test memeriksa kedua contoh “Aku makan sedikit.” dan “Aku makan banyak.” sebagai pola S-P-K serta memastikan unsur K tetap ber-POS numeralia.
- Tidak ada perubahan kamus, Semantic Interpreter, Answer Tool, atau template dialog.
- Cakupan perbaikan ini khusus keterangan numeralia sederhana; belum membuktikan semua fungsi numeralia atau seluruh variasi keterangan.

### Validasi otomatis

- Perubahan Parser: commit `c2e7bc9841183c0f7a0a73f1d1ad73ca4d633004`.
- Regression test: commit `84a2877b2a5be05759724d85c82076772a5e542d`.
- CI untuk commit regression test selesai dengan status sukses: [workflow run 46863379732](https://github.com/bronagerona/NLP-Chat/actions/runs/46863379732).
- Retest interaktif Termux masih diperlukan sebelum menyatakan contoh percakapan lulus.

### Langkah berikutnya

Perbarui lokal dari `main`, uji kedua kalimat tersebut, lalu lanjutkan pengembangan Parser berdasarkan variasi fungsi gramatikal yang ditemukan melalui percakapan bebas. Jangan menambahkan pengecualian khusus untuk kata individual.


### Retest interaktif Termux — keterangan kuantitas dan variasi subjek

**Tanggal:** 2026-12-02  
**Status:** Lulus untuk enam variasi deklaratif yang diuji.

**Transkrip aktual:**

```text
Kamu: aku makan banyak
Sistem: Aku makan banyak.
Kamu: aku makan sedikit
Sistem: Aku makan sedikit.
Kamu: kalian makan banyak
Sistem: Kalian makan banyak.
Kamu: ia makan sedikit
Sistem: Ia makan sedikit.
Kamu: engkau makan banyak
Sistem: Engkau makan banyak.
Kamu: mereka makan sedikit
Sistem: Mereka makan sedikit.
```

**Evaluasi:**

- Kedua numeralia `banyak` dan `sedikit` berhasil diproses sebagai keterangan pada kalimat deklaratif yang diuji.
- Variasi subjek mencakup `aku`, `kalian`, `ia`, `engkau`, dan `mereka`; seluruh enam kalimat berhasil direalisasikan.
- Hasil ini menunjukkan perluasan aturan keterangan numeralia tidak terbatas pada satu subjek.
- Bukti ini hanya mencakup realisasi kalimat deklaratif. Belum membuktikan pengikatan referen untuk pertanyaan lanjutan, seluruh pronomina, seluruh numeralia, atau seluruh fungsi keterangan.
- CI sebelumnya sukses pada commit regression test `84a2877b2a5be05759724d85c82076772a5e542d`; retest ini merupakan validasi interaktif tambahan, bukan perubahan kode baru.

**Kesimpulan:** Perbaikan keterangan numeralia dinyatakan lulus pada enam variasi deklaratif yang diuji.


## Temuan Parser — pertanyaan cara di akhir dan frasa objek kuantitatif

**Tanggal:** 2026-12-02  
**Asal temuan:** Uji percakapan bebas setelah perluasan keterangan numeralia.  
**Status:** Perbaikan kode, regression test, dan CI lulus; retest interaktif Termux menunggu.

### Transkrip aktual sebelum perbaikan

```text
Kamu: mereka makan sedikit
Sistem: Mereka makan sedikit.
Kamu: mereka makan bagaimana?
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu: mereka makan sedikit nasi
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
```

### Diagnosis

1. Pertanyaan cara di awal seperti “Bagaimana kamu pergi?” sudah didukung. Parser belum mengenali variasi kata tanya `bagaimana` di akhir dalam susunan S-P-K.
2. `_frasa_objek()` menerima frasa nominal dan pewatas adjektiva, tetapi belum menerima numeralia yang mendahului nomina. Karena itu, frasa objek “sedikit nasi” tidak terbentuk sebagai satu unsur O.

### Perbaikan

- Parser menambahkan pengenalan pertanyaan cara dengan `bagaimana` di akhir, berdasarkan pola S-P-K dan kelas kata tanya.
- Pembentukan frasa objek kini menerima numeralia + nomina, misalnya “sedikit nasi” dan “dua buku”; satu adjektiva setelah nomina juga tetap dapat menjadi bagian frasa tersebut.
- Regression test memeriksa “Mereka makan bagaimana?” sebagai pertanyaan cara S-P-K.
- Regression test memeriksa “Mereka makan sedikit nasi.” dan “Mereka makan dua buku.” sebagai frasa objek numeralia + nomina.
- Tidak ada perubahan kamus, Semantic Interpreter, Answer Tool, atau template dialog.

### Batas kesimpulan

- Parser yang mengenali “Mereka makan bagaimana?” belum berarti sistem memiliki fakta cara untuk menjawabnya. Pertanyaan cara tetap hanya dapat dijawab bila ada fakta yang cocok dengan relasi cara.
- “Sedikit” sebagai keterangan setelah predikat dan “sedikit nasi” sebagai pewatas kuantitas dalam frasa objek adalah dua fungsi sintaksis yang berbeda.
- Regression test otomatis tidak menggantikan retest interaktif Termux.

### Validasi otomatis

- Perubahan Parser: commit `516afbbcec8828698bf5616affbe02977b7fb5e1`.
- Regression test: commit `d53bfee6597254058c0aa4f060ebc35202866d1f`.
- CI untuk commit regression test selesai dengan status sukses: [workflow run 46865233322](https://github.com/bronagerona/NLP-Chat/actions/runs/46865233322).

### Langkah berikutnya

Perbarui lokal dari `main`, lalu uji ulang dua pola yang gagal di atas. Catat hasil aktual; jangan menyatakan kemampuan menjawab pertanyaan cara lulus hanya dari keberhasilan Parser mengenali bentuk pertanyaannya.


### Retest interaktif Termux — frasa objek kuantitatif dan pertanyaan cara

**Tanggal:** 2026-12-02  
**Status:** Frasa objek kuantitatif lulus pada variasi yang diuji; pertanyaan cara dikenali tetapi belum dapat dijawab dari fakta yang tersedia.

**Transkrip aktual:**

```text
Kamu: mereka makan sedikit
Sistem: Mereka makan sedikit.
Kamu: mereka makan bagaimana?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan cara terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu: mereka makan sedikit nasi
Sistem: Mereka makan sedikit nasi.
Kamu: mereka minum air
Sistem: Mereka minum air.
Kamu: mereka minum sedikit air
Sistem: Mereka minum sedikit air.
Kamu: mereka makan nasi sedikit
Sistem: Mereka makan nasi sedikit.
Kamu: kalian makan banyak nasi
Sistem: Kalian makan banyak nasi.
Kamu: dia minum sedikit air
Sistem: Dia minum sedikit air.
Kamu:
```

**Evaluasi:**

- Parser dan pipeline realisasi berhasil memproses frasa objek kuantitatif pada beberapa susunan yang diuji: numeralia sebelum nomina ("sedikit nasi", "sedikit air", "banyak nasi") dan numeralia setelah nomina ("nasi sedikit").
- Variasi predikat mencakup makan dan minum; variasi subjek mencakup mereka, kalian, dan dia.
- Pernyataan "Mereka makan bagaimana?" dikenali sebagai pertanyaan cara. Answer Tool abstain dengan menyatakan informasi cara belum tersedia. Ini bukan kegagalan pengenalan struktur, tetapi kemampuan menjawab pertanyaan cara belum terbukti karena belum ada fakta cara yang cocok.
- Fakta "Mereka makan sedikit." memuat keterangan kuantitas, bukan otomatis fakta cara. Jangan menyamakan relasi kuantitas dengan relasi cara atau menganggap "Sedikit" sebagai jawaban pertanyaan "bagaimana" tanpa dasar semantik.
- Hasil interaktif ini mengonfirmasi kedua perbaikan Parser pada variasi kalimat yang lebih luas, tetapi tidak membuktikan semua susunan frasa kuantitatif atau kemampuan menjawab pertanyaan cara.
- CI untuk kode dan regression test sebelumnya sukses pada commit d53bfee6597254058c0aa4f060ebc35202866d1f, workflow run [46865233322](https://github.com/bronagerona/NLP-Chat/actions/runs/46865233322). Tidak ada perubahan kode baru pada retest ini.

**Kesimpulan:** Retest interaktif untuk frasa objek kuantitatif dinyatakan lulus pada variasi yang tercantum. Pengenalan pertanyaan cara juga lulus, sedangkan pengambilan jawaban cara tetap belum terbukti dan perlu dinilai terpisah jika tersedia fakta cara yang sesuai. Setelah pencatatan ini, lanjutkan AT-12 — penyelesaian pronomina dan rujukan peserta.


## AT-12 — Penyelesaian pronomina dan rujukan peserta

**Tanggal:** 2026-12-02  
**Status:** Investigasi menemukan celah pengikatan pronomina orang kedua tunggal. Perbaikan kode, regression test, dan CI sukses; retest interaktif menunggu. Kemampuan pronomina jamak/orang ketiga masih terbuka.

### Temuan percakapan awal

```text
Kamu: kalian makan nasi
Sistem: Kalian makan nasi.
Kamu: apa yang kalian makan?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu: engkau membaca buku
Sistem: Engkau baca buku.
Kamu: engkau memakan nasi
Sistem: Engkau makan nasi.
Kamu: engkau makan apa?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.
```

### Diagnosis berdasarkan penelusuran kode

- Semantic Interpreter sudah menandai `engkau` sebagai `rujukan_pronominal`.
- Dialog Manager hanya mengikat `aku/saya` ke `speaker_id` dan `kamu/anda` ke `addressee_id`. `engkau` belum masuk kelompok orang kedua tunggal yang diikat ke lawan bicara.
- `_fakta_dari_pernyataan()` menolak fakta dengan pronomina yang belum terselesaikan dan belum memiliki `participant_id`. Karena itu, pernyataan dengan subjek `engkau` dapat direalisasikan, tetapi faktanya tidak masuk penyimpanan fakta percakapan.
- `engkau` dan `kau` bermakna orang kedua tunggal dalam kamus, sehingga keduanya dapat memakai identitas lawan bicara yang sama ketika `addressee_id` tersedia.
- `kalian` adalah orang kedua jamak. Model antarmuka saat ini hanya menyediakan satu `addressee_id`; mengikat `kalian` ke identitas tunggal lawan bicara akan mengubah makna. Kasus ini memerlukan representasi peserta kelompok atau strategi rujukan jamak yang eksplisit.
- `dia/ia` adalah orang ketiga dan tidak boleh otomatis disamakan dengan pembicara atau lawan bicara. Dialog Manager sudah memiliki mekanisme kandidat anteseden dari giliran sebelumnya; pengujian pengambilan fakta melalui rantai rujukan orang ketiga masih perlu dilakukan.

### Perbaikan terbatas yang diterapkan

- Dialog Manager kini mengikat `engkau` dan `kau`, selain `kamu` dan `anda`, ke `addressee_id` ketika identitas lawan bicara tersedia.
- Tidak ada perubahan kamus, Parser, Semantic Interpreter, atau Answer Tool.
- Regression test ditambahkan pada `tests/test_dialog_manager.py` untuk memastikan `engkau` dan `kau` memperoleh `participant_id` lawan bicara dan faktanya tersimpan.
- Regression test end-to-end ditambahkan pada `tests/test_chatbot.py`: “Engkau makan nasi.” diikuti “Engkau makan apa?” harus mengambil jawaban “Nasi.” dari fakta `turn-1`.
- Tidak ada template dialog, bank jawaban, atau jalur jawaban khusus yang ditambahkan.

### Validasi

- Perubahan Dialog Manager: commit `deeab1c132ffb8a4e8b65bc8b824e06b0dc21ab4`.
- Regression test Dialog Manager: commit `26b1c9287f46cb7b0b4e89dacacf9c284d5a91af`.
- Regression test end-to-end: commit `398cc9d4d0c11ac465ef0e22a07966b9b990d377`.
- CI untuk commit terakhir `398cc9d4d0c11ac465ef0e22a07966b9b990d377` selesai dengan status `completed/success`: [workflow run 46867249639](https://github.com/bronagerona/NLP-Chat/actions/runs/46867249639). Validasi kamus, unit tests, dan replay korpus Answer Tool sukses.
- Retest interaktif Termux untuk `engkau` masih menunggu.

### Cakupan yang masih terbuka

- `kalian`: rujukan orang kedua jamak belum memiliki representasi kelompok peserta yang aman.
- `dia/ia/beliau`: perlu pengujian bahwa anteseden yang jelas dipertahankan saat fakta disimpan dan dipakai pertanyaan lanjutan; konteks ambigu atau tanpa anteseden harus tetap tidak ditebak.
- `mereka`: rujukan orang ketiga jamak juga belum boleh dianggap terikat hanya dari bentuk katanya.

**Kesimpulan sementara:** perbaikan ini hanya menargetkan pengikatan orang kedua tunggal `engkau/kau`. AT-12 belum lulus keseluruhan. Setelah CI sukses, lakukan retest interaktif `engkau makan nasi` → `engkau makan apa?`, lalu lanjutkan pengujian rujukan jamak dan orang ketiga secara terpisah.


### Retest interaktif — subkasus `engkau` (2026-12-02)

```text
Kamu: engkau makan nasi
Sistem: Engkau makan nasi.
Kamu: engkau makan apa?
Sistem: Nasi.
Kamu: reset
Sistem: Konteks percakapan sudah direset.
Kamu: engkau makan apa?
Sistem: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan objek terkait makan; jawabannya tidak dapat dipastikan dari konteks saat ini.
Kamu: engkau makan banyak nasi
Sistem: Engkau makan banyak nasi.
Kamu: enngkau minum sedikit air
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
Kamu: engkau minum sedikit air
Sistem: Engkau minum sedikit air.
```

**Evaluasi retest:**
- `engkau makan nasi` lalu `engkau makan apa?` menghasilkan `Nasi.` — pengikatan `engkau` ke lawan bicara dan pengambilan fakta berhasil.
- Setelah reset, pertanyaan yang sama menghasilkan abstain karena fakta tidak tersedia — berhasil.
- Bentuk objek berkuantitas `banyak nasi` dan `sedikit air` berhasil direalisasikan bersama subjek `engkau`.
- `enngkau` (dua huruf `n` setelah `e`) gagal dikenali, sedangkan ejaan `engkau` berhasil. Ini dicatat sebagai uji ejaan salah yang belum didukung, bukan kegagalan subkasus pronomina baku.
- **Subkasus `engkau` dinyatakan lulus retest interaktif. AT-12 keseluruhan tetap terbuka** karena `kalian` serta rujukan orang ketiga belum selesai diuji dan ditangani.


## Uji percakapan — Kalimat majemuk dengan hubungan urutan waktu

**Tanggal:** 2026-12-02  
**Fokus:** Memahami dua klausa tindakan yang dihubungkan konjungsi urutan waktu.  
**Status uji interaktif awal:** Gagal.  
**Status perbaikan kode:** Sudah dikomit; menunggu validasi CI dan retest interaktif.

### Transkrip aktual sebelum perbaikan

```text
Kamu: saya makan nasi kemudian saya mandi
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu:
```

### Diagnosis

- Kamus sudah memiliki lemma `kemudian` dengan POS `konjungsi` dan makna penghubung peristiwa yang terjadi setelah peristiwa sebelumnya.
- Parser memiliki dukungan kalimat majemuk untuk beberapa konjungsi, tetapi belum memetakan `kemudian` maupun `lalu` ke hubungan urutan waktu. Karena itu dua klausa tidak berhasil dibentuk sebagai struktur majemuk.
- Semantic Interpreter sudah mempertahankan hubungan antarklausa secara umum, tetapi daftar kata waktu masih memuat `kemudian` meskipun kelas katanya di kamus adalah konjungsi. Entri tersebut dihapus agar klasifikasi mengikuti POS dan struktur.
- Answer Tool sudah dapat merealisasikan beberapa hubungan antarklausa, tetapi belum memiliki pemetaan hubungan urutan waktu untuk `kemudian` dan `lalu`.

### Perbaikan dan regression test

- Parser: mengenali `lalu` dan `kemudian` sebagai penghubung dua klausa berurutan dengan relasi semantik `urutan_waktu`.
- Semantic Interpreter: menghapus `kemudian` dari daftar kata keterangan waktu; makna urutan dibawa melalui struktur konjungsi antarklausa.
- Answer Tool: merealisasikan dua klausa dengan mempertahankan konjungsi dan urutan yang dinyatakan.
- Regression test ditambahkan untuk Parser, Semantic Interpreter, dan integrasi Chatbot. Cakupan tes mencakup `lalu` dan `kemudian`, serta kalimat aktual `Saya makan nasi kemudian saya mandi.`.
- Tidak ada perubahan kamus, tidak ada template dialog, dan tidak ada bank jawaban.

### Commit perubahan

- Parser: `2803714ae03019414cd041a4e3ab276afb12b5a0`
- Answer Tool: `32ffafc586a796947a5590866f88fc094ab7283a`
- Semantic Interpreter: `4bfcd6388a8b2a712d7090a46a04afe8f3b83e61`
- Regression test Parser: `20906ddc3ed2e30e6fa3efb6f34d79200377ff2f`
- Regression test Semantic Interpreter: `04195b127b3320e90655a12e77b483430401cde1`
- Regression test integrasi Chatbot: `33d8de49457aa640e43346d9daecbd911055e45e`

### Validasi dan langkah berikutnya

- CI untuk commit tes integrasi `33d8de49457aa640e43346d9daecbd911055e` selesai dengan status **completed/success**, workflow run **46868995743**: https://github.com/bronagerona/NLP-Chat/actions/runs/46868995743.
- Regression test Parser, Semantic Interpreter, dan integrasi Chatbot lulus dalam workflow tersebut.
- Retest interaktif Termux **lulus**. Transkrip aktual:

  ```text
  Kamu: saya makan nasi kemudian saya mandi
  Sistem: Saya makan nasi kemudian saya mandi.
  Kamu:
  ```
- Evaluasi: sistem memahami kedua klausa dan mempertahankan konjungsi serta urutan tindakan `kemudian` pada realisasi. Ini membuktikan pola kalimat yang diuji, bukan seluruh variasi kalimat majemuk.


## Uji percakapan — pelesapan subjek pada klausa kedua berurutan

**Tanggal:** 2026-12-02  
**Fokus:** Kalimat majemuk urutan waktu dengan subjek klausa kedua yang tidak diulang.  
**Status:** Lulus uji interaktif Termux setelah perbaikan; status CI untuk commit akhir belum terkonfirmasi.

### Transkrip aktual sebelum perbaikan

```text
Kamu: mereka minum air kemudian makan nasi
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
Kamu:
```

### Diagnosis

- Parser sebelumnya mensyaratkan setiap klausa pada kalimat majemuk cocok secara mandiri dengan pola lengkap.
- Klausa kedua `makan nasi` tidak memiliki subjek eksplisit, sehingga tidak cocok sebagai klausa mandiri.
- Pada hubungan urutan waktu `lalu/kemudian`, subjek klausa pertama dapat dilesapkan pada klausa berikutnya. Pengikatan ini hanya dilakukan ketika klausa pertama memiliki subjek eksplisit di posisi awal dan klausa kedua langsung dimulai dengan verba yang dikenali.
- Pelesapan ini adalah hubungan sintaksis di dalam satu kalimat, bukan tebakan identitas peserta dari percakapan lama.

### Perbaikan

- Parser mewariskan struktur subjek klausa pertama ke klausa kedua hanya pada hubungan urutan waktu yang memenuhi syarat tersebut, lalu menandai `subjek_tersirat`.
- Semantic Interpreter mempertahankan penanda tersebut pada frame tiap klausa.
- Answer Tool menggunakan penanda itu untuk tidak mengulang subjek saat merealisasikan klausa kedua; hasilnya tetap mempertahankan bentuk pelesapan pada kalimat sumber.
- Tidak ada perubahan kamus, template dialog, atau bank jawaban.

### Regression test dan commit

- Parser: `6fec7091420e26e9d943815197cfd3f81853e7d5`.
- Regression test Parser: `a8556b4df6f1ff36907de710d6feee6645bc7ec4`.
- Regression test Semantic Interpreter: `b4af1e37c4c132549ef3f984a2920a32487312bf`.
- Regression test Chatbot: `1130d7080ea0dfbda55fb7fb96f8d97c1fbd40bd`.
- Semantic Interpreter: `5b12e4642047ac9354896ddcd94b77f47e9a549e`.
- Answer Tool: `83905a6a867b08800bbc79069d192d695ba09e96`.
- CI untuk commit akhir belum dapat dikonfirmasi pada saat pencatatan ini.
- Retest interaktif Termux belum dilakukan.

### Batas kesimpulan

Perbaikan ini hanya mencakup pelesapan subjek pada klausa kedua dalam hubungan urutan waktu ketika subjek klausa pertama eksplisit di posisi awal dan klausa kedua dimulai dengan verba yang dikenali. Ini belum membuktikan pelesapan subjek pada konjungsi lain, klausa dengan subjek awal yang kompleks, atau pola majemuk lainnya.

---

## Uji P-0XX — Klausa syarat setelah klausa utama

**Tanggal:** 2026-12-02  
**Fokus:** Parser dan Semantic Interpreter — konstruksi bersyarat dengan klausa syarat di belakang.  
**Status uji interaktif:** Gagal pada transkrip awal; menunggu uji ulang setelah perbaikan.  
**Status unit/integrasi otomatis:** Lulus.  
**Status CI:** Sukses pada commit `83ff6342b5b6785a3f19f1c00b3d94ac23a0fc0c`.

### Transkrip aktual dari pengujian Termux

```text
Kamu: aku percaya kamu kalau kau makan nasi
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu:
```

### Diagnosis

Parser sebelumnya hanya mengenali `jika/kalau` ketika klausa syarat berada di depan dan diikuti koma, misalnya `Kalau kamu datang, aku pergi.`. Bentuk dengan klausa utama lebih dahulu (`Aku percaya kamu kalau kau makan nasi`) belum memiliki jalur pemisahan klausa. Akibatnya, struktur majemuk tidak terbentuk.

### Perbaikan

- Parser kini mengenali klausa syarat yang muncul sebelum maupun sesudah klausa utama.
- Jika syarat berada di belakang, parser menormalkan susunan frame menjadi kondisi lalu klausa utama. Ini memakai relasi semantik yang sama dengan bentuk syarat di depan; tidak menambah pola dialog atau respons khusus.
- Answer Tool merealisasikan frame tersebut melalui relasi `syarat` yang sudah ada. Bentuk realisasi kanonisnya menempatkan syarat di depan: `Kalau kau makan nasi, aku percaya kamu.`.

### Regression test dan CI

- Parser: `tests/test_parser.py::test_klausa_syarat_di_belakang_klausa_utama`.
- Semantic Interpreter: `tests/test_semantic_interpreter.py::test_klausa_syarat_di_belakang_dinormalisasi_ke_frame_kondisi_utama`.
- Integrasi Chatbot: `tests/test_chatbot.py::test_klausa_syarat_di_belakang_direalisasikan_dari_frame_semantik`.
- Perubahan parser: commit `a0a5e3c533efbd2c7781691ec5221fd5663c4c4c`.
- Regression parser: commit `95483e2fc4039017891facdd296d5556ec5c8d8c`.
- Regression semantik: commit `a53d7429a7ae2ede18b43cddc755f084b34a17ee`.
- Regression integrasi dan koreksi assertion tes: commit `83ff6342b5b6785a3f19f1c00b3d94ac23a0fc0c`.
- CI run `46881238933`: completed/success pada SHA yang sama.

### Batas evaluasi

Bukti otomatis mencakup dua bentuk tanda baca untuk contoh ini: tanpa koma dan dengan koma sebelum `kalau`. Uji interaktif Termux untuk contoh asli masih diperlukan. Kelulusan ini belum membuktikan seluruh variasi klausa bersyarat, konjungsi lain, atau klausa bertingkat yang lebih kompleks.

### Hasil uji ulang interaktif Termux

```text
Kamu: aku percaya kamu kalau kau makan nasi
Sistem: Kalau kau makan nasi, aku percaya kamu.
Kamu:
```

**Status uji interaktif:** Lulus untuk contoh yang diuji. Kalimat dengan klausa syarat di belakang berhasil dipahami dan direalisasikan menjadi bentuk kanonis dengan klausa syarat di depan. Cakupan tetap terbatas pada contoh ini; variasi lain belum otomatis terbukti.

## Uji percakapan — Subjek tersirat pada klausa kedua dengan konjungsi "dan"

**Tanggal:** 2026-12-02  
**Fokus:** Memahami dua tindakan dengan satu subjek yang tidak diulang pada klausa kedua.  
**Status uji interaktif awal:** Gagal; menunggu retest setelah perbaikan.  
**Transkrip aktual sebelum perbaikan:**

```text
Kamu: aku naik ke gunung dan makan daging
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
Kamu:
```

### Diagnosis

- Parser sudah mendukung subjek tersirat pada klausa kedua untuk hubungan urutan waktu (`lalu` dan `kemudian`), tetapi belum menerapkan pola yang sama pada hubungan penambahan dengan konjungsi `dan`.
- Klausa kedua `makan daging` tidak memiliki subjek eksplisit, sehingga gagal diparse secara mandiri.
- Perbaikan memperluas pewarisan subjek secara struktural untuk hubungan `penambahan`, dengan syarat klausa pertama cocok dan memiliki subjek eksplisit di awal serta klausa kedua dimulai dengan verba yang dikenali.
- Tidak ada dialog template atau cabang jawaban khusus. Parser membentuk struktur, Semantic Interpreter mempertahankan peran, dan Answer Tool merealisasikan makna yang terbentuk.

### Validasi

Tes regresi ditambahkan pada Parser, Semantic Interpreter, dan integrasi Chatbot untuk kalimat yang sama. Retest interaktif Termux masih diperlukan sebelum kemampuan ini dinyatakan lulus.

### Retest interaktif setelah perbaikan

```text
Kamu: aku naik ke gunung dan makan daging
Sistem: Aku naik ke gunung dan makan daging.
Kamu:
```

**Hasil:** Lulus untuk contoh ini. Sistem mempertahankan satu subjek yang sama pada dua klausa yang dihubungkan oleh `dan`, tanpa mengulang subjek pada klausa kedua.

**Batas kesimpulan:** Ini membuktikan pola yang diuji, bukan seluruh variasi kalimat majemuk dengan subjek tersirat.


## Uji percakapan — Larangan dengan interjeksi pembuka dan keterangan tujuan

**Tanggal:** 2026-12-02  
**Fokus:** Memahami konstruksi larangan tanpa tanda seru, interjeksi pembuka, dan frasa preposisional tujuan.  
**Status uji interaktif:** Gagal pada transkrip awal; menunggu retest setelah perbaikan.  
**Status CI:** Sukses pada commit kode/tes `857c41b59812a1d22e9fb0cdfaa78f59a64e1106` (workflow run `46884788531`). Validasi kamus, seluruh unit test, dan replay Answer Tool evaluation corpus berhasil.

### Transkrip aktual sebelum perbaikan

```text
Kamu: hei jangan main ke hutan
Sistem: Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?
Kamu:
```

### Diagnosis

- Seluruh lema yang digunakan sudah tersedia di kamus dengan POS yang sesuai: `hei` (interjeksi), `jangan` (adverbia), `main` (verba), `ke` (preposisi), dan `hutan` (nomina). Tidak diperlukan penambahan lema.
- Parser hanya mengaktifkan pengenalan perintah jika tanda baca akhir berupa tanda seru. Bentuk larangan yang jelas dengan penanda `jangan` tetapi tanpa tanda seru tidak masuk ke jalur perintah.
- Parser juga belum mengakomodasi interjeksi pembuka `hei` sebelum penanda larangan.
- Jalur perintah yang ada menerima objek, tetapi belum menerima keterangan tujuan berupa frasa preposisional seperti `ke hutan`.

### Perbaikan

- Parser mengenali interjeksi pembuka sebelum penanda larangan tanpa memasukkan seruan itu ke predikat.
- Penanda gramatikal `jangan` cukup untuk mengenali larangan meskipun tanda seru tidak ditulis.
- Konstruksi perintah kini dapat memuat keterangan preposisional setelah predikat, termasuk setelah objek jika ada.
- Semantic Interpreter tetap memakai analisis polaritas larangan dan klasifikasi keterangan tujuan yang sudah tersedia.
- Tidak ada perubahan kamus, template dialog, atau bank jawaban.

### Regression test dan commit

- Parser: `c94a1d2a2f94686a9d93b0f02068dc0a1b20e994`.
- Regression test Parser: `e8a4dd49341efd5d0923acf4dedb934ed97939c7`.
- Regression test Semantic Interpreter: `fe8835a7bee546d3879435f95f0f84b57ba22dd2`.
- Regression test integrasi Chatbot: `79f80d0250cd5697236f8a66f41103a337fce9a1`.

### Batas evaluasi

Perbaikan ini menargetkan larangan dengan penanda `jangan`, interjeksi pembuka, dan keterangan tujuan. Uji interaktif ulang diperlukan untuk memastikan perilaku di Termux. Ini belum membuktikan seluruh variasi perintah atau interjeksi.


### Validasi CI

Workflow run `46884788531` selesai dengan status **completed/success** pada commit `857c41b59812a1d22e9fb0cdfaa78f59a64e1106`: https://github.com/bronagerona/NLP-Chat/actions/runs/46884788531.

- Validasi kamus: sukses.
- Unit tests: sukses.
- Replay Answer Tool evaluation corpus: sukses.

**Retest interaktif Termux:** Menunggu hasil pengguna.


### Retest interaktif Termux — LULUS

**Transkrip aktual setelah perbaikan**

```text
Kamu: hei jangan main ke hutan
Sistem: jangan main ke hutan.
Kamu:
```

**Kesimpulan terbatas:** Sistem berhasil membentuk dan merealisasikan larangan dengan interjeksi pembuka `hei` serta keterangan tujuan `ke hutan`. Interjeksi pembuka tidak ikut diulang dalam kalimat hasil. Hasil ini membuktikan pola yang diuji tersebut; belum membuktikan semua variasi larangan, interjeksi, atau keterangan perintah.


## Uji percakapan — Permintaan sopan tanpa tanda seru dengan objek dan lokasi

**Tanggal:** 2026-12-02  
**Fokus:** Parser, Semantic Interpreter, dan realisasi Answer Tool untuk permintaan yang diawali penanda *tolong*, diikuti objek pronominal dan keterangan tempat.  
**Status uji awal:** Gagal.  
**Status perbaikan:** Kode dan regression test ditambahkan; menunggu CI dan retest interaktif.

### Transkrip aktual sebelum perbaikan

```text
Kamu: tolong jemput aku di rumah
Sistem: Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?
Kamu:
```

### Diagnosis

- Kamus telah memiliki `tolong` (verba), `jemput` (verba transitif), `aku` (pronomina), `di` (preposisi), dan `rumah` (nomina).
- Parser sudah mengenali `tolong` sebagai penanda jenis kalimat `permintaan`, serta sudah mendukung objek dan keterangan preposisional pada konstruksi perintah.
- Penyebab kegagalan adalah syarat tanda baca di `_parse_perintah`: hanya `larangan` yang boleh dikenali tanpa tanda seru. Akibatnya, permintaan sopan seperti `tolong ...` ditolak meskipun penandanya sudah eksplisit.
- Tidak diperlukan penambahan lema atau perubahan Answer Tool.

### Perbaikan dan regression test

- Parser kini menerima penanda gramatikal `tolong` dan `mohon` tanpa mewajibkan tanda seru. Perintah langsung dan ajakan tanpa penanda tetap mengikuti syarat sebelumnya.
- Regression test Parser memeriksa pola P-O-K serta lemma predikat, objek, dan keterangan tempat.
- Regression test Semantic Interpreter memeriksa jenis perintah, objek `aku`, dan keterangan `di rumah`.
- Regression test integrasi Chatbot memeriksa respons hasil realisasi untuk kalimat aktual.
- Tidak ada template dialog, bank jawaban, atau cabang jawaban khusus yang ditambahkan.

### Validasi

- Perubahan Parser: `4ab84ee54cf9d742117789fa821cd7fc88b78d99`.
- Regression test Parser: `612be06686b3fc509b158ee61abd3ec4ae6a8fd2`.
- Regression test Semantic Interpreter: `17f60297863c2a0326b39e0ebf4ef8af02ec00d6`.
- Regression test integrasi Chatbot: `0d24846ae54bf1b9915beef072c59a78476d6c74`.
- CI run `46886002952` selesai dengan status **completed/success** pada commit integrasi tersebut: https://github.com/bronagerona/NLP-Chat/actions/runs/46886002952.
- Retest interaktif Termux: menunggu hasil pengguna.

### Retest interaktif pengguna

**Status:** Lulus untuk contoh yang diuji.

```text
Kamu: tolong jemput aku di rumah
Sistem: tolong jemput aku di rumah.
Kamu:
```

Hasil ini mengonfirmasi bahwa kalimat permintaan sopan tanpa tanda seru dengan objek pronominal `aku` dan keterangan tempat `di rumah` berhasil dipahami dan direalisasikan pada pengujian interaktif.

### Batas evaluasi

Cakupan perbaikan ini adalah permintaan sopan yang ditandai `tolong` atau `mohon` tanpa tanda seru. Contoh `tolong jemput aku di rumah` telah lulus CI dan retest interaktif. Cakupan ini tidak otomatis membuktikan seluruh variasi permintaan dengan `tolong` atau `mohon`.


## Uji percakapan — Modal kewajiban dengan verba ber-enklitik dan keterangan tempat

**Tanggal:** 2026-12-02  
**Fokus:** Kalimat deklaratif dengan subjek `anda`, modal `harus`, verba berprefiks dan ber-enklitik `menjemputku`, serta keterangan tempat `di rumah`.  
**Status uji awal:** Gagal.  
**Status perbaikan:** Regression test ditambahkan; menunggu CI dan retest interaktif.

### Transkrip aktual sebelum perbaikan

```text
Kamu: anda harus menjemputku di rumah
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu:
```

### Diagnosis

- Kamus memiliki `anda` (pronomina), `harus` (verba), `jemput` (verba), `di` (preposisi), dan `rumah` (nomina).
- Morphological Analyzer telah mendukung kombinasi prefiks verba dan enklitik `-ku`; regression test baru memastikan bentuk aktual `menjemputku` diturunkan ke lemma `jemput` dengan metadata enklitik.
- Parser telah mengenali modal dan pelengkap verbal, tetapi setelah menemukan pelengkap modal ia langsung menolak token tersisa. Karena itu keterangan tempat yang mengikuti pelengkap, `di rumah`, membuat struktur dinyatakan sebagian.

### Perbaikan dan regression test

- Parser kini menerima satu keterangan sederhana setelah pelengkap modal verbal dan membentuk pola `S-P-Pel-K`.
- Regression test morfologi memeriksa lemma dan metadata enklitik `-ku` pada `menjemputku`.
- Regression test Parser, Semantic Interpreter, dan integrasi Chatbot memeriksa struktur, pelaku, modal, pelengkap verbal, keterangan tempat, dan realisasi kalimat aktual.
- Tidak ada perubahan kamus, template dialog, bank jawaban, atau cabang respons khusus.

### Validasi

- Parser: `4083a526702818a94c18c2640f7faa6208d11f06`.
- Regression test Parser: `36d7048efacd93b9c485373f30f1a8f249dc2ed3`.
- Regression test Morphological Analyzer: `817e29d9fb83397f437dbf4bc0db9e79ed7e1a2b`.
- Regression test Semantic Interpreter: `25bda06b1d2f639153ee8d79edb16be59c12717d`.
- CI awal pada integrasi Chatbot gagal hanya karena assertion mengharapkan huruf kecil `anda`, sementara kapitalisasi keluaran yang benar adalah `Anda`; 493 tes lainnya lulus dan satu tes ini mencapai pemeriksaan respons setelah Parser dan semantik lengkap. Assertion diperbaiki agar sesuai kapitalisasi keluaran.
- Koreksi assertion kapitalisasi pada tes integrasi Chatbot: `ae4e4de9ddd27f1b11b467f8b92a3ca8efb105df`.
- CI run `46887075774` selesai dengan status **completed/success** pada SHA yang sama: https://github.com/bronagerona/NLP-Chat/actions/runs/46887075774. Validasi kamus, unit tests, dan replay korpus Answer Tool berhasil.
- Retest interaktif Termux: **LULUS**. Transkrip aktual:

```text
Kamu: anda harus menjemputku di rumah
Sistem: Anda harus menjemputku di rumah.
Kamu:
```

- Kesimpulan terbatas: bentuk deklaratif dengan subjek `anda`, modal kewajiban `harus`, verba `menjemputku` (lemma `jemput`, enklitik `-ku`), dan keterangan tempat `di rumah` berhasil diproses dan direalisasikan. Ini belum membuktikan seluruh variasi modalitas, enklitik, atau keterangan.

### Batas evaluasi

Cakupan perbaikan ini adalah modal yang diikuti pelengkap verbal dan satu keterangan sederhana setelahnya. Tes morfologi membuktikan pengenalan bentuk `menjemputku` dan metadata enklitiknya; tes semantik memastikan bentuk permukaan dipertahankan pada pelengkap verbal. Ini belum membuktikan bahwa semua enklitik objek telah diangkat menjadi peran objek semantik terpisah atau bahwa seluruh variasi modal dan keterangan telah didukung.


## Uji P-0XX — Larangan dengan frasa preposisional bertingkat

**Tanggal:** 2026-12-02  
**Fokus:** Parser dan Semantic Interpreter — keterangan tempat dengan dua preposisi berurutan.  
**Status percakapan:** Gagal pada pengujian awal; menunggu retest setelah perbaikan.  
**Status CI:** Menunggu regression test dan workflow.

### Transkrip aktual dari pengujian Termux

```text
Kamu: jangan menyanyi di dekat ku
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu:
```

### Evaluasi

Kamus sudah memiliki lemma `jangan`, `nyanyi`, `di`, `dekat`, dan `ku`. Tidak ada lemma yang ditambahkan atau diubah. Penyebabnya adalah aturan parser untuk frasa preposisional hanya menerima satu preposisi yang langsung diikuti frasa nominal. Struktur `di + dekat + ku` belum didukung.

Perbaikan memperluas aturan secara struktural agar satu preposisi tambahan dapat muncul sebelum frasa nominal. Aturan ini berbasis POS, bukan daftar kata atau jalur dialog khusus. Regression test mencakup parser, semantic interpreter, dan pipeline Chatbot.

**Hasil yang diharapkan:** Kalimat dikenali sebagai larangan dengan keterangan tempat `di dekat ku`, tanpa mengubah kamus.

### Retest interaktif setelah perbaikan

```text
Kamu: jangan menyanyi di dekat ku
Sistem: jangan nyanyi di dekat ku.
```

**Hasil retest:** LULUS untuk kalimat yang diuji. Sistem mengenali larangan dan mempertahankan keterangan tempat `di dekat ku`. Bentuk verba direalisasikan sebagai lemma `nyanyi` sesuai normalisasi yang digunakan sistem.

**Batas kesimpulan:** Kelulusan ini hanya membuktikan konstruksi tersebut; tidak menggeneralisasi semua frasa preposisional bertingkat atau semua larangan.

---

## Uji P-NEW — Perbandingan pilihan dengan "daripada ... lebih baik ..."

**Tanggal:** 2026-12-02  
**Fokus:** Parser dan representasi semantik konstruksi perbandingan pilihan.  
**Status percakapan:** Gagal pada pengujian awal; perbaikan menunggu retest interaktif pengguna.  
**Status CI:** Menunggu hasil workflow untuk commit implementasi.

### Transkrip aktual pengujian awal

```text
Kamu: daripada makan, lebih baik minum
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
```

### Diagnosis

Kamus sudah memiliki `daripada` sebagai preposisi pembanding, `lebih` sebagai adverbia, `baik` sebagai adjektiva, serta verba `makan` dan `minum`. Kegagalan terjadi karena Parser belum memiliki konstruksi perbandingan pilihan dengan predikat verbal tanpa subjek eksplisit. Tidak diperlukan perubahan kamus.

### Perbaikan yang direncanakan

Parser membentuk hubungan antarklausa perbandingan dari pola gramatikal `daripada + verba, lebih + adjektiva + verba`. Semantic Interpreter mempertahankan kedua predikat dan relasi perbandingan. Answer Tool merealisasikan frame tersebut secara dinamis, bukan melalui template dialog.

### Hasil retest interaktif pengguna

```text
Kamu: daripada makan, lebih baik minum
Sistem: Daripada makan, lebih baik minum.
```

**Status retest interaktif:** LULUS untuk konstruksi yang diuji.  
**Kesimpulan terbatas:** Parser, representasi semantik, dan realisasi jawaban berhasil menangani pola `daripada + verba, lebih + adjektiva + verba` pada kalimat ini. Hasil ini tidak menyatakan semua pola perbandingan telah didukung.  
**Perbaikan sintaks setelah retest awal:** Ditemukan salah escape baris baru pada pemanggilan parser perbandingan; diperbaiki pada commit `c4e030c9dd3c127d5456e79e3f507710c147dce7`.


---

## Uji P-0XY — Hubungan hasil dengan "jadi" dan larangan keadaan

**Tanggal:** 2026-12-02  
**Fokus:** Parser, Semantic Interpreter, dan Answer Tool.  
**Status percakapan:** Gagal pada pengujian awal; menunggu retest interaktif pengguna.  
**Status CI:** LULUS pada commit akhir `a8a7cf5d25b079a73ba7759e55b95d8b4727c9d3` (run #1570).

### Transkrip aktual pengujian awal

```text
Kamu: aku cinta kamu, jadi jangan sedih ya
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
Kamu:
```

### Diagnosis

Semua lemma sudah tersedia di `data/kamus.json`; kamus tidak diubah.

Ada dua batas struktur yang menyebabkan kalimat gagal:
1. `jadi` tercatat sebagai verba dan sebelumnya hanya dikenali sebagai predikat pada pola `S-P-Pel`, belum sebagai penghubung hasil setelah klausa lengkap.
2. Parser larangan hanya menerima predikat verba. Klausa `jangan sedih ya` memakai predikat adjektiva `sedih` dan partikel akhir `ya`.

### Perbaikan

- Parser mengenali `jadi` sebagai penghubung hasil hanya pada posisi antarklausa setelah koma dan setelah klausa kiri yang lengkap. POS dan record kamus `jadi` tidak diubah; pemakaian verbal `jadi` tetap tersedia.
- Parser menerima larangan dengan predikat keadaan adjektiva serta mempertahankan partikel akhir yang ber-POS partikel.
- Semantic Interpreter tetap membentuk relasi antarklausa dari struktur parser.
- Answer Tool merealisasikan relasi hasil dengan konjungsi sumber `jadi`; tidak ada template dialog atau respons siap pakai.
- Regression test ditambahkan pada Parser, Semantic Interpreter, dan pipeline Chatbot.

**Commit implementasi:** Parser `590c49e8a7eae0f38c77f0c92946046183074a1c`; Answer Tool `16a53cbbd5bf791bbecb7d8ad53420655d1f53ae`.  
**Commit regression test Chatbot:** `958a67599851e27f7adbd7ed1b95f4d43013e94c`.

**Hasil yang diharapkan untuk retest:**
```text
Kamu: aku cinta kamu, jadi jangan sedih ya
Sistem: Aku cinta kamu, jadi jangan sedih ya.
```

**Batas kesimpulan:** Sampai pengguna mengirim hasil uji Termux, perbaikan ini baru memiliki regression test yang ditambahkan ke repositori; kelulusan interaktif belum terbukti. Dukungan yang dituju terbatas pada penghubung hasil `jadi` setelah koma dan larangan keadaan dengan partikel akhir.


### Catatan CI dan penyesuaian regression test

Run pertama (#1569) gagal pada satu assertion lama di tes larangan `menyanyi di dekat ku`: ekspektasi tes memakai bentuk permukaan `menyanyi`, sedangkan realisasi sistem memang menormalkan verba menjadi lemma `nyanyi`. Tidak ada kegagalan pada tes baru untuk hubungan `jadi` dan larangan keadaan. Assertion lama diselaraskan dengan perilaku normalisasi yang telah diuji pengguna.

- Commit penyesuaian assertion: `a8a7cf5d25b079a73ba7759e55b95d8b4727c9d3`.
- CI run #1570: **LULUS** — validasi kamus, unit tests, dan replay korpus Answer Tool semuanya berhasil.
- Tautan CI: https://github.com/bronagerona/NLP-Chat/actions/runs/46892898272

### Retest interaktif Termux — LULUS

**Transkrip aktual pengguna:**

```text
Kamu: aku cinta kamu, jadi jangan sedih ya
Sistem: Aku cinta kamu, jadi jangan sedih ya.
Kamu:
```

**Evaluasi:** Lulus untuk kalimat yang diuji. Sistem menghubungkan klausa pertama dengan hubungan hasil menggunakan `jadi`, lalu mengenali larangan dengan predikat keadaan `sedih` dan mempertahankan partikel akhir `ya`. Uji interaktif ini membuktikan konstruksi tersebut pada sesi Termux pengguna; tidak menggeneralisasi seluruh penggunaan `jadi`, semua predikat keadaan, atau semua partikel akhir.

**Status keseluruhan contoh:** Uji interaktif lulus dan CI run #1570 lulus pada commit `a8a7cf5d25b079a73ba7759e55b95d8b4727c9d3`. Kamus tidak diubah.


## Pemutusan Morphological Analyzer dari runtime (3 Desember 2026)

- Perubahan: `parse_teks` kini mencocokkan token langsung dengan lemma dan bentuk turunan yang terdaftar pada kamus kanonis. Parser menerima lemma dan POS dari entri kamus; pola turunan hanya dipakai sebagai petunjuk gramatikal minimum.
- Runtime `Chatbot` membangun indeks lemma/turunan dari record kamus yang sama. Tidak ada lagi pemanggilan `analisis_morfologi` pada jalur percakapan.
- Modul `src/morphological_analyzer.py` tidak dihapus. Fungsi diagnostik mandiri `main.analisis` masih dapat memakainya secara lazy, di luar runtime percakapan.
- Bentuk yang tidak tercatat di kamus kini tetap `unknown`; runtime tidak menebak lemma melalui aturan imbuhan/klitik. Reduplikasi hanya digabung jika bentuk lengkapnya terdaftar.
- Status: perubahan kode dan regression test ditambahkan; pengujian otomatis/CI dan uji interaktif Termux belum dinyatakan lulus sampai hasilnya diverifikasi.


## CI — Pemutusan Analyzer dan pencocokan turunan langsung (3 Desember 2026)

**Temuan CI awal:** Workflow #1643 menemukan 14 kegagalan setelah Parser runtime dialihkan ke pencocokan langsung. Validasi kamus lulus; kegagalan Parser berkumpul pada bentuk permukaan yang belum tercatat, terutama `membaca`, `menghubungi`, `mendapat`, `menjemputku`, dan `mempermainkan`. Tes Analyzer diagnostik juga mengungkap ketidaksesuaian klasifikasi klitik serta ekspektasi POS lama untuk `kebaikan`.

**Perbaikan yang dilakukan:** Lima bentuk permukaan dicatat pada lemma yang sudah ada, dengan POS dan pola eksplisit. Tidak ada lemma inti baru. POS `kebaikan` pada tes diagnostik diselaraskan dengan kamus sebagai `nomina`. Analyzer diagnostik diperbaiki untuk mengurai label pola berklitik dan mempertahankan rincian imbuhan berlapis. Regression test Chatbot ditambahkan untuk memastikan lima bentuk tersebut dikenali tanpa memanggil Analyzer.

**CI setelah perbaikan:** LULUS pada workflow #1648, commit kode `59909b0da6a9d62295631d1fb31a379aa1e8cd21`. Seluruh 509 unit tests, validasi kamus, dan replay korpus Answer Tool berhasil.

**Status Termux:** Belum diuji pengguna. Tidak ada klaim kelulusan interaktif.


## Uji interaktif 3 Desember 2026 — bentuk turunan pada predikat

- Input pengguna: `Aku membaca buku.`
- Keluaran aktual: `Aku baca buku.`
- Penilaian: gagal sebagian. Parser/semantik mengenali turunan sebagai lemma `baca`, tetapi Answer Tool merealisasikan lemma dan menghilangkan bentuk asli `membaca`.
- Akar masalah: frame predikat Semantic Interpreter hanya menyimpan `lemma`, tidak menyimpan `kata` asli; Answer Tool membaca `lemma` untuk realisasi predikat.
- Perbaikan kode: frame predikat kini menyimpan bentuk asli sejajar dengan lemma; Answer Tool memakai bentuk asli saat menyusun ujaran dan tetap mempertahankan lemma untuk analisis semantik.
- Regresi ditambahkan untuk `membaca`, `menyanyikan`, dan `bermain`.
- Status verifikasi: menunggu CI dan uji ulang interaktif pengguna. Morphological Analyzer tetap tidak dipakai dalam runtime.


### Tindak lanjut CI #1652

- CI pada commit kode `77e6fbaae2f41e59a826d56b69f8b44511ab1d6f` gagal pada 9 pengujian.
- Temuan: realisasi bentuk asli perlu mempertimbangkan suara kalimat. Frame pasif dinormalisasi menjadi susunan aktif, sehingga bentuk pasif tidak boleh dipakai begitu saja pada predikat aktif.
- Perbaikan lanjutan: predikat pasif memakai lemma saat struktur diubah menjadi aktif; perintah menormalkan kapitalisasi awal predikat; uji larangan dan evaluasi gold disesuaikan untuk bentuk turunan asli.
- Status: menunggu CI ulang.


### Verifikasi CI setelah perbaikan realisasi predikat

- CI workflow #1657 pada commit kode `406588a9d7d765a05f681408264c4327ff162da7` berhasil.
- Validasi kamus: lulus.
- Unit tests: lulus.
- Replay Answer Tool evaluation corpus: lulus.
- Perbaikan mempertahankan bentuk asli predikat turunan, menormalkan kapitalisasi perintah, dan tetap menjaga realisasi aktif untuk frame yang dinormalisasi dari kalimat pasif.
- Uji interaktif pengguna untuk `Aku membaca buku.` masih menunggu.


### Uji interaktif 3 Desember 2026 — pertanyaan alasan tanpa konteks

- Input: `mengapa engkau pulang?`
- Keluaran aktual: `Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan alasan terkait pulang; jawabannya tidak dapat dipastikan dari konteks saat ini.`
- Penilaian: lulus. Sistem mengenali target pertanyaan sebagai alasan terkait tindakan `pulang` dan tidak mengarang alasan karena konteks belum memuat informasi pendukung.
- Status: berhasil memahami pertanyaan dan melakukan abstensi yang tepat.


## Uji P-berjalan-sendiri — Pengakuan keterangan sendiri

**Tanggal:** 2026-12-03  
**Fokus:** Kamus inti, pengenalan turunan langsung, dan pola kalimat S-P-K.  
**Status uji interaktif:** Gagal pada percobaan awal; perbaikan kode dan uji otomatis ditambahkan. Uji interaktif ulang menunggu hasil pengguna.  

### Transkrip aktual

```text
Kamu: aku berjalan sendiri
Sistem: Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?
```

### Temuan

- `aku` terdaftar sebagai pronomina.
- `berjalan` terdaftar sebagai turunan verba dari lemma `jalan`.
- `sendiri` belum terdaftar, sehingga token tersebut membuat parser tidak dapat menyelesaikan kalimat.

### Perbaikan

Menambahkan lemma `sendiri` dengan POS `adverbia` dan makna keadaan tanpa ditemani/bantuan orang lain. Turunan yang dicatat: `sendirian` (adverbia, `-an`), `menyendiri` (verba, `me-`), `kesendirian` (nomina, `ke-an`), dan `tersendiri` (adjektiva, `ter-`). Tidak ada lemma lain yang ditambahkan.

Regression test pipeline ditambahkan untuk `Aku berjalan sendiri.` serta bentuk turunan. Hasil uji otomatis dan CI belum diverifikasi pada saat pencatatan ini.


---

## Uji P-002 — Pelengkap verbal pada predikat "suka"

**Tanggal:** 2026-12-03  
**Fokus:** Parser dan Semantic Interpreter — mengenali bentuk turunan `menyendiri` setelah predikat `suka`.  
**Status percakapan:** Gagal pada bentuk positif; dua bentuk dengan `sendirian` lulus.  
**Status perbaikan otomatis:** Tes regresi ditambahkan; menunggu CI.

### Transkrip aktual dari pengujian Termux

```text
Kamu: aku suka menyendiri
Sistem: Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?
Kamu: aku suka sendirian
Sistem: Aku suka sendirian.
Kamu: aku tidak suka sendirian
Sistem: Aku tidak suka sendirian.
```

### Hasil evaluasi

| Kasus | Hasil aktual | Status |
|---|---|---|
| `aku suka menyendiri` | Sistem meminta klarifikasi | Gagal |
| `aku suka sendirian` | Aku suka sendirian. | Lulus |
| `aku tidak suka sendirian` | Aku tidak suka sendirian. | Lulus |

### Diagnosis dan perbaikan

Kamus sudah memetakan `menyendiri` ke lemma `sendiri` dengan POS `verba`. Kegagalan bukan karena bentuk tersebut tidak dikenal. Parser sebelumnya hanya menerima pelengkap verbal pada kelompok verba modal, sedangkan `suka` diperlakukan sebagai verba transitif yang mencari objek nominal. Akibatnya, verba `menyendiri` tidak diterima sebagai objek maupun keterangan.

Parser diperluas secara terbatas: predikat `suka` menerima pelengkap verbal, tetapi tetap mempertahankan pola objek nominal yang sudah ada, seperti `aku suka kopi`. Bentuk `menyendiri` tetap dipetakan ke lemma inti `sendiri`; tidak ada lemma baru yang ditambahkan.

Tes regresi parser dan runtime ditambahkan untuk bentuk positif dan negatif, serta tes penjagaan agar `aku suka kopi` tetap dikenali sebagai S-P-O. Hasil CI dan uji interaktif ulang akan dicatat setelah tersedia.


---

## Uji P-003 — Pelengkap verbal diikuti objek: "ingin menyampaikan sesuatu"

**Tanggal:** 2026-12-03  
**Fokus:** Kelengkapan kamus dan dukungan pola Parser S-P-Pel-O.  
**Status percakapan awal:** `Aku ingin menyampaikan.` lulus; `Aku ingin menyampaikan sesuatu.` gagal karena `sesuatu` belum terdaftar dan pola pelengkap verbal belum dapat diikuti objek.

### Keputusan kamus

Lemma inti baru yang disetujui: `suatu` (POS `numeralia`). Bentuk `sesuatu` dimasukkan sebagai turunan dari `suatu` dengan POS `pronomina` dan pola proyek `se-`. Tidak ada lemma inti `sesuatu` yang terpisah.

### Perbaikan parser

Parser diperluas untuk menerima objek setelah pelengkap verbal transitif pada konstruksi modal, sehingga pola `S-P-Pel-O` dapat dikenali. Verba turunan dengan pola `-kan` terdaftar diperlakukan sebagai verba yang dapat mengambil objek. Tes regresi juga memastikan bentuk pelengkap verbal sebelumnya tetap berjalan.

### Tes regresi

- `Aku ingin menyampaikan sesuatu.` → pola `S-P-Pel-O`, objek dipetakan ke lemma `suatu`.
- Runtime mengharapkan respons mempertahankan bentuk permukaan `menyampaikan` dan `sesuatu`.
- Hasil CI dan uji interaktif pengguna dicatat setelah tersedia.


### Koreksi realisasi urutan unsur

CI awal menemukan satu regresi pada Answer Tool: frame semantik sudah menyimpan pelengkap verbal dan objek secara terpisah, tetapi realisasi mengurutkan objek sebelum pelengkap. Akibatnya terbentuk `Aku ingin sesuatu menyampaikan.` Perbaikan dilakukan pada Answer Tool agar ketika terdapat pelengkap verbal, urutannya menjadi predikat + pelengkap + objek. Ini mempertahankan urutan sintaksis pola `S-P-Pel-O`. Tes runtime tetap memeriksa keluaran `Aku ingin menyampaikan sesuatu.`.


**CI:** Workflow #1679 pada commit kode `6dd05dfa3d0319a649075806d982d3f0cccadcea` berhasil. Validasi kamus, seluruh unit test (516 tes), dan evaluasi Answer Tool lulus.  
**Uji interaktif pengguna (lulus):**

```text
Kamu: aku ingin menyampaikan sesuatu
Sistem: Aku ingin menyampaikan sesuatu.
Kamu: aku ingin menyampaikan
Sistem: Aku ingin menyampaikan.
Kamu: aku mau menyampaikan sesuatu
Sistem: Aku mau menyampaikan sesuatu.
```

Ketiga variasi berhasil pada pengujian langsung di Termux. Bentuk permukaan kata dan urutan unsur kalimat dipertahankan.

---

## Rekap dialog berhasil yang diingat — 4 Desember 2026

Bagian ini mengarsipkan keberhasilan percakapan dari pengujian interaktif yang telah dilaporkan dalam percakapan pengembangan. Transkrip yang tersedia dicatat sebagai bukti perilaku pada pola yang diuji; rekap ini bukan pengganti hasil CI atau regression test. Contoh yang sudah tercatat pada bagian sebelumnya tidak perlu dianggap sebagai pengujian baru.

### Uji P-berikutnya — Batas kemampuan persona dan pertanyaan alasan eliptis

**Tanggal:** 2026-12-04  
**Fokus:** Joni menjawab pertanyaan tentang kemampuan sensorisnya, lalu menjelaskan alasan berdasarkan jawaban sebelumnya.  
**Status uji interaktif:** Lulus menurut transkrip pengguna.  
**Status CI kode terkait:** Sukses pada commit `97e2543168840c9cd624ce3225b332aec581f517`, workflow run [47302623497](https://github.com/bronagerona/NLP-Chat/actions/runs/47302623497).

**Transkrip aktual Termux:**

```text
Kamu: kamu suka nasi?
Joni: Aku tidak bisa mencicipi nasi.
Kamu: kenapa?
Joni: Karena aku perangkat lunak dan tidak memiliki tubuh fisik untuk mencicipi makanan.
Kamu:
```

**Evaluasi:**

- Joni tidak mengaku memiliki selera atau pengalaman mencicipi makanan.
- Pertanyaan eliptis `kenapa?` dihubungkan dengan jawaban Joni tepat sebelumnya.
- Alasan dijelaskan berdasarkan fakta persona, bukan fakta rekaan atau template dialog.
- Keberhasilan ini membuktikan kesinambungan konteks untuk pertanyaan alasan eliptis pada kasus tersebut; tidak otomatis membuktikan semua bentuk pertanyaan alasan.

### Rekap dialog faktual dan kesinambungan percakapan yang telah berhasil

Contoh berikut berasal dari hasil uji interaktif yang pernah dilaporkan selama pengembangan. Dicatat ringkas agar keberhasilan perilaku tidak hilang ketika fokus pengembangan berpindah.

**1. Mengambil objek dari fakta sebelumnya**

```text
Kamu: Aku makan nasi.
Joni: Aku makan nasi.
Kamu: Apa yang aku makan?
Joni: Nasi.
```

**2. Mengambil lokasi dari fakta sebelumnya**

```text
Kamu: Aku tidur di rumah.
Joni: Aku tidur di rumah.
Kamu: Di mana aku tidur?
Joni: Di rumah.
```

**3. Mengambil pelaku dari fakta sebelumnya**

```text
Kamu: Ibu membaca buku.
Joni: Ibu membaca buku.
Kamu: Siapa yang membaca buku?
Joni: Ibu.
```

**4. Mengambil tindakan setelah peristiwa lain**

```text
Kamu: Aku makan nasi kemudian aku mandi.
Joni: Aku makan nasi kemudian aku mandi.
Kamu: Apa yang aku lakukan setelah makan?
Joni: Mandi.
Kamu: Apa yang aku lakukan sebelum mandi?
Joni: Makan nasi.
```

**5. Menjawab pertanyaan tentang pelengkap keinginan**

```text
Kamu: Aku ingin menyampaikan sesuatu.
Joni: Aku ingin menyampaikan sesuatu.
Kamu: Aku ingin menyampaikan.
Joni: Aku ingin menyampaikan.
Kamu: Aku mau menyampaikan sesuatu.
Joni: Aku mau menyampaikan sesuatu.
```

**6. Menanggapi preferensi pengguna setelah pengguna menyatakannya**

```text
Kamu: Aku makan nasi.
Joni: Enak tidak?
Kamu: Ya. Aku suka nasi.
Joni: Berarti kamu suka nasi.
```

**7. Menjawab pertanyaan tentang kebutuhan makan Joni tanpa mengarang pengalaman manusia**

Contoh respons yang pernah dihasilkan dalam pengujian Answer Tool:

```text
Kamu: Aku mau makan nasi. Kamu mau makan apa?
Joni: Aku tidak makan seperti manusia. Tapi aku penasaran, kamu biasanya minum apa saat makan nasi?
```

Contoh respons alternatif yang juga pernah tercatat:

```text
Kamu: Aku mau makan nasi. Kamu mau makan apa?
Joni: Aku tidak makan seperti manusia, tetapi aku bisa menemanimu ngobrol. Kamu suka minum apa?
```

**Catatan evaluasi rekap:**

- Contoh-contoh di atas adalah keberhasilan pada pola percakapan tertentu, bukan klaim bahwa Joni sudah mampu melakukan percakapan bebas tanpa batas.
- Dua respons pada contoh nomor 7 merupakan alternatif yang pernah muncul, bukan satu transkrip sesi yang harus terjadi berurutan.
- Dialog pertanyaan objek, lokasi, pelaku, dan rangkaian sebelum/sesudah juga memiliki catatan uji dan validasi tersendiri pada bagian dokumen sebelumnya.
- Pertahankan perbedaan antara bukti percakapan langsung, hasil tes otomatis, dan status CI. Jangan menyimpulkan uji interaktif baru hanya dari CI yang hijau.

