# Evaluasi Kualitas Answer Tool v2

**Tanggal:** 2 Desember 2026  
**Status:** evaluasi replay awal selesai; kualitas percakapan alami belum dinyatakan lulus.  
**Korpus:** 9 sesi / 22 giliran dari `tests/data/percakapan_bebas.json`.  
**Anotasi:** `tests/data/anotasi_gold_v2.json`, status `ditinjau_2_3_belum_gold_final`.

## 1. Hasil replay aktual

Replay dijalankan melalui `Chatbot.kirim()` pada pipeline aktual, bukan dengan memanggil fungsi Answer Tool secara terisolasi.

| Dimensi / pemeriksaan | Hasil | Interpretasi |
|---|---:|---|
| Kecocokan status Parser | 22/22 | Semua status per giliran sama dengan label korpus; ini bukan skor exact struktur Parser. |
| Kecocokan status Semantic Interpreter | 22/22 | Semua status per giliran sama dengan label korpus; ini bukan skor akurasi frame atau sense. |
| Kesinambungan topik | 14/15 | Satu gap pada klausa majemuk `gold_010`; Dialog Manager tidak menyimpan dua predikat sebagai topik aktif. |
| Respons dihasilkan | 17/22 | Termasuk parafrasa/pernyataan yang mengulang isi masukan; bukan berarti 17 balasan percakapan berhasil. |
| Fragmen sosial dikenali tanpa respons | 1/22 | “Terima kasih.” dikenali, tetapi tidak ada balasan karakter. |
| Informasi tidak tersedia | 3/22 | Sistem abstain dan tidak mengarang fakta untuk pertanyaan tanpa evidence. |
| Klarifikasi | 1/22 | “Aku makan mayur.” mendapat klarifikasi yang terlalu umum dan tidak menunjuk token unknown secara tepat. |

Tidak ada satu skor gabungan yang dihitung.

## 2. Ketepatan isi dan kesetiaan makna

Contoh yang mempertahankan makna:
- `gold_005`: “Dia tidur.” setelah “Anak makan.” menghasilkan “Anak tidur.” karena satu referen jelas tersedia.
- `gold_010`: “Aku tidak makan, tetapi dia tidur.” menghasilkan “Aku tidak makan tetapi dia tidur.” Negasi dan relasi pertentangan dipertahankan, tetapi konteks topik majemuk tidak disimpan.
- `gold_021`: setelah pesan perantara “Terima kasih.”, “Dia tidur.” tetap memakai “Dia”; sistem tidak memaksakan referen lama.

Keterbatasan:
- `gold_004`: “Aku makan mayur.” menghasilkan “Saya belum mengenali pelaku dan tindakan atau keadaan. Bisa jelaskan bagian itu?” Klarifikasi tidak menyebut token unknown `mayur` dan tidak mengarahkan pengguna ke unsur yang benar-benar belum dipahami.
- Beberapa pernyataan direalisasikan dengan mengulang atau memparafrasakan masukan, misalnya “Anak makan nasi.” → “Anak makan nasi.” Ini menjaga isi, tetapi bukan balasan dialog yang relevan.

## 3. Grounding dan provenance

- Korpus utama tidak memiliki kasus pertanyaan yang menghasilkan jawaban faktual lengkap: 0 jawaban lengkap dari 22 giliran. Karena itu, akurasi jawaban faktual tidak dapat dihitung dari korpus ini.
- Tiga pertanyaan yang tidak memiliki fakta pendukung menghasilkan status `informasi_tidak_tersedia`, tanpa proposisi atau evidence rekaan.
- Skenario tambahan pergantian peserta menghasilkan “Di rumah.” dengan evidence `turn-1`.
- Skenario tambahan fakta dunia eksternal menghasilkan “Di rumah.” dengan evidence `world-anak-1`.
- Fakta eksternal yang bertentangan diuji terpisah: Answer Tool meminta klarifikasi dan mempertahankan kedua fact ID sebagai evidence.

## 4. Relevansi dan kealamian bahasa

- Jawaban langsung “Di rumah.” wajar dan relevan untuk pertanyaan lokasi yang memiliki evidence.
- Pemberitahuan “Informasi untuk menjawabnya belum tersedia...” jelas sebagai status teknis, tetapi bukan dialog karakter alami.
- Respons terhadap pernyataan seperti “Anak makan nasi.” masih berupa pengulangan. Respons terhadap permintaan “Tolong baca buku!” juga mengulang “tolong baca buku.”, bukan menunjukkan tindakan atau tanggapan karakter.
- “Terima kasih.” dikenali tanpa balasan. Ini menghindari balasan template, tetapi kesinambungan percakapan masih terasa terputus.
- Kealamian bahasa dinilai secara kualitatif pada contoh aktual; belum ada anotasi independen atau inter-annotator agreement. Tidak ada persentase naturalness yang diklaim.

## 5. Batas dan pekerjaan lanjutan

1. Answer Tool sudah dapat membentuk jawaban faktual langsung yang di-grounding, tetapi korpus utama belum menguji jawaban faktual lengkap.
2. Realisasi pernyataan/perintah masih cenderung mengulang masukan, sehingga belum membuktikan kemampuan balasan karakter yang alami dan relevan.
3. Klarifikasi untuk token unknown perlu menunjuk unsur yang belum dipahami, bukan menyebut pelaku/predikat yang sebenarnya tersedia.
4. Dialog Manager belum mempertahankan daftar topik dari klausa majemuk (`gold_010`).
5. Gold set masih draf, hanya 9 sesi/22 giliran, dan belum mewakili bahasa Indonesia secara luas.
6. Uji interaktif multi-sesi tetap diperlukan pada butir 8.3.

## 6. Bukti eksekusi

- Skrip replay: `scripts/evaluate_answer_tool.py`.
- CI menjalankan skrip tersebut setelah validasi kamus dan unit test.
- Commit skrip/evaluasi: `4e290474e0f04c64c6b5b8e989d2680163458b56`.
- GitHub Actions **NLP-Chat checks**, run [46806638759](https://github.com/bronagerona/NLP-Chat/actions/runs/46806638759): **SUCCESS**.
- Korpus: 22 giliran; status Parser 22/22 dan status semantik 22/22 cocok dengan label korpus.
- Kamus tetap 550 lema / 12 POS dan tidak diubah.
- Tidak ada KB/Retrieval runtime, dialog template, atau bank dialog. Realia­si bahasa aktual berada di `src/response_generator.py` sebagai tahap subordinat setelah keputusan Answer Tool.

**Kesimpulan:** evaluasi awal selesai dan keterbatasan terukur telah dicatat. Ini bukan pernyataan bahwa Answer Tool sudah menghasilkan dialog karakter alami untuk semua jenis ujaran.


## Diagnostik pengulangan permukaan (Tahap C)

Replay kini juga melaporkan `surface_repetition`: jumlah respons yang merupakan salinan token persis, jumlah sinyal overlap token tinggi, dan jumlah respons kosong. Setiap giliran menyertakan rincian `surface_repetition_diagnostics`. Ukuran ini hanya diagnostik permukaan, bukan skor relevansi atau naturalness. Definisi dan batas interpretasinya ada di `docs/MATRIKS_EVALUASI_DIALOG_TAHAP_C.md`.
