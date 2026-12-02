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

## Catatan uji berikutnya

Tambahkan entri baru di bawah bagian ini untuk percakapan baru. Gunakan ID berurutan P-002, P-003, dan seterusnya. Jangan menimpa hasil lama. Jika uji baru menemukan regresi pada kemampuan yang sebelumnya lulus, buat entri regresi tersendiri dan perbarui status checklist dengan alasan serta tautan bukti.
