# Dokumentasi Pengembangan NLP-Chat

Tanggal pembaruan: 10 Desember 2026  
Repositori: [bronagerona/NLP-Chat](https://github.com/bronagerona/NLP-Chat)  
Baseline: `main` pada commit `a66f8d92bddfa542ba86b1bb7705178489ab0768` (hasil merge PR #47).

Dokumen ini adalah catatan utama pengembangan NLP-Chat. Isinya mencatat tujuan, batas arsitektur, alur runtime, fitur yang benar-benar sudah digabung, eksperimen yang belum menjadi fitur utama, status pengujian, dan rencana kerja berikutnya.

**Dokumen ini khusus NLP-Chat.** Jangan memindahkan atau menggabungkan pekerjaan ini ke repositori `Sistem-pembelajaran-dialog`. Kedua proyek berdiri sendiri.

## 1. Tujuan proyek

NLP-Chat adalah mesin pemahaman bahasa dan percakapan Bahasa Indonesia berbasis NLP deterministik. Sistem dikembangkan untuk memahami masukan, membentuk representasi makna, menyimpan fakta dan konteks percakapan, memilih jawaban berdasarkan bukti, lalu merealisasikan respons dari struktur semantik.

Sistem tidak boleh sekadar mengulang kalimat pengguna. Ia juga tidak boleh mengambil jawaban siap pakai dari kumpulan dialog.

Sasaran pengembangan dilakukan bertahap: memperluas kemampuan mengenali kalimat, mengekstrak peran dan relasi semantik, menyimpan informasi lintas giliran, menjawab pertanyaan berdasarkan informasi yang tersedia, dan abstain atau meminta klarifikasi ketika bukti tidak cukup.

## 2. Batas arsitektur wajib

- Tidak menggunakan LLM, Gemma, GRU, jaringan saraf, model student, atau generator neural.
- Tidak menggunakan kamus dialog, dialog template, bank kalimat jawaban, atau korpus respons sebagai sumber jawaban runtime.
- Tidak menggunakan Dialog Retriever atau mekanisme setara untuk mengambil contoh percakapan sebagai jawaban.
- Tidak mengintegrasikan runtime NLP-Chat dengan repositori `Sistem-pembelajaran-dialog`.
- `data/kamus.json` adalah kamus linguistik dan harus dipertahankan.
- `src/dialog_manager.py` mengelola konteks percakapan: pembicara, lawan bicara, referen, topik, fakta, dan riwayat giliran. Modul ini bukan pemilih template.
- `src/dialog_relation.py` mengklasifikasikan hubungan semantik antargiliran secara deterministik (misalnya menjawab, menyangkal, mengonfirmasi, mengoreksi, atau melanjutkan). Modul ini tidak menyimpan atau menghasilkan teks jawaban.
- `src/dialog_knowledge.py` dan `data/dialog/pengetahuan_relasi_dialog.json` hanya boleh mendeskripsikan kelas relasi antargiliran dan kebijakan abstraknya. Bukan contoh dialog atau koleksi balasan.
- Jawaban substantif disusun dari struktur semantik, fakta, bukti, dan konteks.
- Teks fallback tetap boleh digunakan untuk abstain, klarifikasi, informasi tidak tersedia, dan kesalahan.
- Pemilihan hasil harus deterministik. Tidak boleh memakai pemilihan acak saat terjadi seri.
- Setiap fitur harus memiliki tes regresi dan tidak boleh mengorbankan kemampuan abstain.

## 3. Alur runtime

Alur utama yang didokumentasikan:

`Input → Tokenizer/Normalizer → Parser dan lookup leksikal → Semantic Interpreter → Dialog Manager/Context → Answer Tool → Response Plan → Response Generator`

Komponen utama:

| Komponen | Tanggung jawab |
|---|---|
| `data/kamus.json` | Kamus kata, kelas kata, bentuk turunan, serta metadata linguistik. |
| `src/tokenizer.py` | Memecah masukan menjadi token. |
| `src/normalizer.py` | Normalisasi bentuk masukan sebelum analisis. |
| `src/parser.py` | Mengenali pola dan struktur kalimat; menggunakan lookup kamus. |
| `src/semantic_interpreter.py` | Memetakan hasil parser menjadi frame/representasi semantik. |
| `src/dialog_manager.py` | Menyimpan dan mengelola konteks, fakta, identitas peserta, referen, serta riwayat giliran. |
| `src/dialog_relation.py` | Mengidentifikasi relasi antargiliran tanpa menyimpan teks jawaban. |
| `src/dialog_knowledge.py` | Menyediakan definisi/policy relasi dialog yang abstrak. |
| `src/answer_tool.py` | Memilih jawaban atau tindakan berdasarkan target pertanyaan, fakta, konteks, dan bukti. |
| `src/response_plan.py` | Kontrak rencana respons yang dibentuk dari hasil semantik. |
| `src/response_generator.py` | Merealisasikan rencana respons menjadi bahasa. |
| `src/chatbot.py` | Mengorkestrasi pipeline percakapan. |

## 4. Prinsip kamus dan morfologi

Kamus linguistik `data/kamus.json` merupakan sumber lookup kata. Bentuk turunan yang memang sudah tercatat di kamus harus dikenali melalui lookup langsung. Jangan membangun penganalisis morfologi terpisah yang mengulang pekerjaan kamus, dan jangan membuat aturan pembentukan imbuhan secara produktif untuk menebak bentuk yang tidak tercatat.

Prinsip yang telah disepakati:
- Utamakan lookup bentuk kata yang tersedia pada kamus, termasuk entri turunan.
- Parser mengambil lemma/kelas kata dan metadata yang memang tersedia pada entri.
- Jangan membuat atau menebak bentuk turunan baru di luar data kamus.
- Reduplikasi dikenali bila bentuk lengkapnya terdaftar.
- Fallback terbatas untuk klitik produktif hanya boleh dipertahankan jika sudah diuji dan tidak menggantikan lookup kamus.
- Perubahan kamus harus melewati validasi kamus dan tes parser.

## 5. Pengembangan yang sudah di-merge

Berikut riwayat pekerjaan utama pada rangkaian PR #30–#47. Hanya PR yang benar-benar berstatus merged yang dicatat sebagai fitur/keputusan yang masuk ke `main`.

| PR | Status | Pengembangan | Catatan hasil |
|---|---|---|---|
| #30 | Merged | Melepaskan runtime dari model neural dan retriever dialog | Memutus jalur runtime dari komponen neural dan retrieval contoh dialog. |
| #31 | Merged | Membersihkan sisa eksperimen neural dan memperbarui arsitektur deterministik | Mempertegas runtime tanpa model neural dan tanpa bank jawaban dialog. |
| #32 | Merged | Membuat pemilihan respons Answer Tool deterministik | Tie-breaking tidak menggunakan pemilihan acak. |
| #33 | Merged | Memperluas realisasi komposisional untuk hubungan antarklausa | Response Generator dapat merealisasikan hubungan antarklausa dari struktur, bukan mengambil template dialog. |
| #37 | Merged | Memperbaiki kapitalisasi keterangan dan menyelaraskan tes deterministik | Memperbaiki detail realisasi bahasa dan menambah konsistensi tes. |
| #38 | Merged | Audit rujukan identitas lintas pembicara | Menguji pengikatan identitas/referen lintas pembicara dalam konteks dialog. |
| #39 | Merged | Menambah tes integrasi relasi antarentitas | Memperkuat pengujian hubungan antarentitas pada pipeline. |
| #40 | Merged | Menambahkan preposisi `kepada` ke kamus | Menambah data leksikal yang dibutuhkan untuk peran penerima. |
| #41 | Merged | Menambahkan slot semantik penerima dan pertanyaan “kepada siapa” | Mendukung ekstraksi penerima dan pencarian jawaban berdasarkan slot penerima. |
| #42 | Merged | Menguji integrasi jawaban untuk peran keterangan | Mengintegrasikan keterangan lokasi, waktu, tujuan, dan sumber ke jalur jawaban. |
| #43 | Merged | Mengenali dan menjawab keterangan cara berbentuk adverbia | Menambahkan dukungan keterangan cara seperti `perlahan` dan `perlahan-lahan`. |
| #44 | Merged | Menyimpan dan menjawab hubungan sebab | Menyimpan relasi alasan/sebab dan menjawab pertanyaan “mengapa” dari fakta yang tersedia. |
| #45 | Merged | Menyimpan dan menjawab hubungan akibat | Menyimpan slot akibat dan merealisasikan jawaban akibat tanpa membalik arah relasi. |
| #46 | Merged | Mengenali pertanyaan akibat dalam bahasa alami | Mendukung pola pertanyaan seperti “Apa akibat dari aku sakit?” serta abstain bila akibat tidak tersedia. |
| #47 | Merged | Mendukung pertanyaan eliptis “Apa akibatnya?” | Mengikat pertanyaan ke fakta penyebab dari giliran sebelumnya; membatasi acuan ke konteks langsung, meminta klarifikasi jika ambigu, dan abstain jika tidak ditemukan. |

### Catatan hasil pengujian historis

- PR #37: 589 unit test lolos.
- PR #39: 598 unit test lolos.
- PR #44: validasi kamus, 613 unit test, dan evaluasi Answer Tool lolos.
- PR #45 dan #46: seluruh pemeriksaan PR dinyatakan hijau sebelum merge.
- PR #47: CI hijau pada head PR sebelum merge. PR kemudian digabung ke `main`.

Jumlah tes di atas adalah catatan pada titik riwayat masing-masing, bukan pernyataan bahwa jumlah tes pada HEAD sekarang tetap sama. Status terbaru harus selalu diperiksa terhadap SHA yang sedang diuji.

## 6. PR yang bukan fitur aktif

PR berikut tidak boleh dicatat sebagai fitur runtime yang sudah selesai:

| PR | Status | Keterangan |
|---|---|---|
| #34 | Terbuka pada baseline dokumen | Audit cakupan pengenalan leksikal dan sintaksis. Belum merged; jangan dihitung sebagai fitur utama sampai di-merge. |
| #35 | Ditutup tanpa merge | Perbaikan lookup turunan/valensi yang kemudian diselesaikan atau disupersesi oleh perubahan lain. Tidak dihitung sebagai perubahan main tersendiri. |
| #36 | Ditutup tanpa merge | Audit kalimat kompleks/frame semantik yang tidak masuk main sebagai PR tersendiri. |

PR #30–#33 dan #37–#47 adalah rangkaian perubahan merged yang diringkas di Bagian 5. PR lain yang lebih lama dari #30 tidak dirinci di sini karena dokumen ini berfokus pada fase pemisahan runtime deterministik dan pengembangan Answer Tool yang sedang berlangsung.

## 7. Kondisi kemampuan pada baseline

Pada baseline `a66f8d9`:
- Pipeline sudah dapat mengenali sejumlah struktur kalimat dan memetakannya menjadi frame semantik.
- Sistem dapat menyimpan fakta dan sebagian relasi dalam konteks dialog.
- Answer Tool dapat menjawab sejumlah pertanyaan berdasarkan fakta yang benar-benar tersimpan, termasuk penerima, keterangan, sebab, dan akibat.
- Pertanyaan eliptis “Apa akibatnya?” dapat mengacu pada fakta di giliran tepat sebelumnya dengan aturan resolusi yang ketat.
- Jika acuan eliptis ambigu, sistem meminta klarifikasi; jika fakta tidak tersedia, sistem abstain.
- Kemampuan ini masih terbatas pada pola, struktur, dan relasi yang telah diimplementasikan serta diuji. Jangan mengklaim sistem sudah memahami semua kalimat Bahasa Indonesia atau sudah mampu menjawab semua pertanyaan.

## 8. Pengujian dan alur kontribusi

Jalankan pemeriksaan dari root repositori:

```bash
python scripts/validate_kamus.py
python -m unittest discover -s tests -v
python scripts/evaluate_answer_tool.py
```

Sebelum merge:
1. Pastikan perubahan sesuai batas arsitektur.
2. Tambahkan tes untuk perilaku baru dan tes regresi untuk perilaku lama.
3. Periksa CI pada SHA HEAD PR yang tepat.
4. Jangan merge jika CI gagal atau masih berjalan.
5. Setelah merge, verifikasi status PR dan commit hasil merge.
6. Perbarui dokumen ini setelah fitur benar-benar masuk `main`.

## 9. Prioritas pengembangan berikutnya

Prioritas berikut merupakan rencana, bukan fitur yang sudah selesai:

1. Lanjutkan audit cakupan pengenalan kalimat pada PR #34. Uji kemampuan aktual sebelum menambah pola baru.
2. Perluas pengujian pertanyaan eliptis dan resolusi referen, dengan batas konteks yang eksplisit agar sistem tidak mengambil fakta lama yang tidak relevan.
3. Perluas cakupan frame semantik berdasarkan kebutuhan kalimat nyata: subjek, predikat, objek, penerima, lokasi, waktu, tujuan, sumber, cara, sebab, dan akibat.
4. Pastikan setiap jenis pertanyaan memiliki aturan pencocokan bukti dan kondisi abstain.
5. Perbaiki realisasi respons agar alami tetapi tetap diturunkan dari struktur semantik, bukan template.
6. Pertahankan determinisme dan hindari penambahan modul yang menduplikasi fungsi parser/kamus.
7. Tambahkan evaluasi end-to-end untuk membedakan: kalimat berhasil dikenali, makna berhasil diekstrak, fakta berhasil disimpan, dan pertanyaan benar-benar berhasil dijawab.

## 10. Format catatan setiap pengembangan baru

Setiap PR baru yang di-merge harus ditambahkan ke Bagian 5 dengan format:

- **PR dan judul:**
- **Commit merge:**
- **Masalah yang ditangani:**
- **Modul/berkas yang berubah:**
- **Perilaku yang ditambahkan atau diperbaiki:**
- **Tes baru/regresi:**
- **Jumlah tes dan hasil CI pada SHA PR:**
- **Batasan yang masih ada:**

PR terbuka, eksperimen, dan perubahan yang gagal harus dicatat terpisah dari fitur merged. Jangan mengubah status menjadi “selesai” sebelum GitHub mengonfirmasi merge.

---

**Prinsip utama NLP-Chat:** pahami kalimat, bentuk makna dan fakta, gunakan konteks untuk menjawab, lalu susun respons dari bukti. Tidak ada LLM, model neural, bank jawaban, atau integrasi runtime dengan proyek Joni pembelajaran korpus.
