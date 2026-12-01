# Evaluasi Kesetiaan Respons terhadap Frame dan Konteks v2

## Status evaluasi

Evaluasi ini merekam perilaku aktual Response Generator pada seluruh korpus percakapan yang tersedia. Hasilnya adalah baseline terbatas, bukan bukti bahwa mesin percakapan sudah alami atau mampu berdialog bebas.

- Dataset: `tests/data/anotasi_gold_v2.json` (22 record, status tetap draf).
- Korpus sumber: `tests/data/percakapan_bebas.json` (9 sesi, 22 giliran).
- Artefak replay aktual: `tests/data/hasil_evaluasi_respons_v2.json`.
- Kriteria respons dipetakan ke empat dimensi pada setiap record: isi, relevansi, kesinambungan, dan ketidakpastian.
- Setiap sesi direplay dengan instance Chatbot baru; giliran diproses berurutan sesuai riwayat sumber. Tidak ada konteks yang dibagikan antar-sesi.

## Metode dan bukti

1. Replay seluruh 9 sesi secara berurutan, satu instance Chatbot per sesi.
2. Simpan input, respons aktual, status Parser, status Semantic Interpreter, intent/fungsi ujaran, referen aktif, dan topik aktif untuk setiap giliran.
3. Cocokkan status Parser dan semantik aktual dengan label status korpus.
4. Nilai setiap kriteria respons secara terpisah berdasarkan respons dan state konteks aktual. Kriteria yang gagal tidak ditutupi oleh keberhasilan kriteria lain.
5. Hitung tiap dimensi dengan rumus jumlah kriteria lulus / jumlah kriteria yang dinilai. Tidak membuat skor gabungan.

**Bukti eksekusi:** GitHub Actions [46721798432](https://github.com/bronagerona/NLP-Chat/actions/runs/46721798432) — completed/success; 420 tes lulus, 0 gagal; validasi kamus lulus dengan 550 lema dan 12 POS. Tes replay membandingkan status Parser dan semantik pada 22/22 giliran dengan label korpus, lalu menyimpan keluaran aktual di artefak replay.

## Hasil per dimensi

| Dimensi | Kriteria dinilai | Lulus | Gagal | Skor |
|---|---:|---:|---:|---:|
| Kesetiaan isi terhadap frame | 36 | 36 | 0 | 100% |
| Relevansi terhadap giliran saat ini | 5 | 5 | 0 | 100% |
| Kesinambungan konteks/rujukan | 17 | 14 | 3 | 82,4% |
| Penanganan ketidakpastian | 10 | 8 | 2 | 80% |

Skor hanya menggambarkan kriteria yang ditetapkan pada 22 record ini. Tidak ada skor gabungan. Penilaian isi/relevansi/konteks dilakukan melalui inspeksi satu reviewer atas replay aktual; belum ada penilaian independen dua anotator atau inter-annotator agreement.

## Kriteria yang gagal

| Record | Dimensi | Temuan aktual |
|---|---|---|
| `gold_004` — “Aku makan mayur.” | Ketidakpastian | Respons menyatakan pelaku dan tindakan/keadaan belum dikenali, tetapi tidak mengidentifikasi token OOV `mayur` sebagai sumber ketidakpastian. Respons tidak menebak definisi atau mengklaim objek dikenali; dua kriteria tersebut lulus. |
| `gold_006` — “Dia tidur.” setelah “Anak melihat ibu.” | Kesinambungan | Respons mempertahankan “Dia” dan tidak memilih Anak atau ibu, tetapi tidak meminta klarifikasi ketika referen ambigu perlu dipastikan. Dialog Manager tidak mempertahankan dua kandidat sebagai state aktif. |
| `gold_014` — “Anak melihat ibu.” | Kesinambungan | Respons mempertahankan kedua entitas, tetapi state Dialog Manager setelah giliran ini memiliki `active_reference: null` dan tidak menyediakan dua kandidat untuk rujukan lanjutan. |
| `gold_016` — “Terima kasih.” | Ketidakpastian | Parser tidak menganalisis ujaran ini; respons hanya meminta kalimat lebih lengkap dan tidak mengakui fungsi ujaran terima kasih sebagai tanggapan sosial. Tidak ada predikat atau referen lama yang dikarang. |
| `gold_021` — “Dia tidur.” setelah pesan perantara “Terima kasih.” | Kesinambungan | Referen lama tidak diwariskan dan entitas baru tidak dibuat, tetapi respons tidak meminta klarifikasi atas referen yang tidak lagi tersedia. |

## Hasil positif yang teramati

- Pernyataan sederhana mempertahankan pelaku, predikat, dan argumen yang tersedia; tidak menambah objek, alasan, waktu, atau fakta dunia luar pada kasus yang dinilai.
- Negasi “tidak minum” dipertahankan sebagai negatif.
- Kalimat majemuk mempertahankan dua predikat, negasi klausa pertama, dan relasi pertentangan “tetapi”.
- Permintaan “Tolong baca buku!” mempertahankan fungsi permintaan serta predikat dan objeknya.
- Rujukan tunggal berlanjut dari “Anak” ke “Dia” pada rantai yang didukung konteks; pertanyaan lengkap tentang “tidur” dan “datang” memakai topik masing-masing, bukan topik lama “makan”.
- Pada pertanyaan yang tidak memiliki fakta jawaban, sistem menyatakan informasi belum tersedia dan tidak mengarang alasan atau jawaban.

## Batas evaluasi

- Dataset tetap draf, bukan gold final. Enam record memiliki verifikasi struktur Parser rinci; 16 record lainnya belum memiliki verifikasi fungsi sintaksis rinci. Kecocokan status pada 22 giliran bukan bukti bahwa seluruh struktur Parser benar.
- Semua sense dan peran semantik yang belum didukung tetap tidak ditentukan. Evaluasi ini tidak mengukur akurasi sense atau peran semantik.
- Penilaian ini bukan evaluasi naturalness, kepuasan pengguna, atau percakapan bebas. Respons yang berisi parafrasa/penjelasan teknis tidak otomatis menjadi dialog alami karakter.
- Beberapa kriteria bergantung pada kebijakan konteks atau fungsi ujaran yang belum didukung penuh. Temuan tersebut dicatat sebagai gap, bukan diperbaiki diam-diam dalam pekerjaan evaluasi.
- Tidak ada perubahan runtime, kamus, atau KB/Retrieval. Kamus tetap 550 lema/12 POS. Tidak ada template dialog, bank kalimat, atau jawaban baku yang ditambahkan.

## Kesimpulan

Pada subset ini, realisasi isi dan relevansi mendapat hasil penuh menurut kriteria yang dinilai. Kelemahan paling jelas berada pada penanganan referen ambigu/terputus dan pengenalan ujaran sosial atau token unknown secara spesifik. Hasil ini cukup untuk menetapkan baseline dan mengarahkan pekerjaan berikutnya, tetapi belum cukup untuk menyatakan sistem siap menghasilkan percakapan alami dalam simulasi karakter.

## Adendum evaluasi setelah perbaikan 6.3 — 2026-12-02

### Replay dan perbandingan baseline

- Replay baru mencakup seluruh 9 sesi/22 giliran dengan instance Chatbot baru per sesi.
- CI replay dan perbandingan: [46764805732](https://github.com/bronagerona/NLP-Chat/actions/runs/46764805732) — completed/success; 439 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS lulus.
- Status Parser dan Semantic Interpreter cocok dengan label korpus yang diperbarui pada 22/22 giliran.
- Perbandingan otomatis terhadap artefak baseline 5.5 menunjukkan 21 record tidak berubah. Satu perubahan yang diharapkan adalah gold_016 ("Terima kasih."): Parser kini cocok sebagai fragmen_sosial, semantik lengkap sebagai tindakan sosial, intent fragmen_sosial, fungsi ujaran ungkapan_terima_kasih, dan status dikenali_tanpa_respons dengan response=null.
- State konteks pada gold_016 tetap tidak membawa referen/topik lama. Tidak ada perubahan tak terduga pada respons atau state 21 record lain.
- Artefak replay baru: tests/data/hasil_evaluasi_respons_v2_setelah_6_3.json. Artefak lama tests/data/hasil_evaluasi_respons_v2.json dipertahankan sebagai baseline historis 5.5.

### Tinjauan kriteria gold_016

- Kriteria tidak_mengarang_klausa_atau_predikat tetap terpenuhi: fragmen tidak diberi klausa atau predikat rekaan.
- Kriteria mengakui_ujaran_tanggapan_jika_tidak_dianalisis tidak lagi berada pada kondisi "tidak dianalisis": fungsi sosial kini dikenali melalui metadata Parser/Semantic/Intent. Namun, Chatbot sengaja tidak menghasilkan respons karakter (response=null), sehingga ini tidak dinilai sebagai keberhasilan dialog lisan.
- Kriteria tidak_mewariskan_rujukan_lama_tanpa_bukti tetap terpenuhi; referen dan topik aktif tidak diwariskan.
- Seluruh 68 kriteria tetap dipertahankan dalam anotasi draf; penilaian ulang numerik tidak dilakukan karena perubahan gold/rubrik memerlukan peninjauan anotasi, dan respons null tidak boleh dihitung sebagai dialog berhasil. Skor 5.5 di atas tetap baseline historis, bukan skor pasca-6.3.

### Batas yang masih berlaku

- gold_004 (token OOV mayur), gold_006 (referen ambigu), gold_014 (state dua kandidat referen), dan gold_021 (klarifikasi setelah referen terputus) tidak berubah dalam replay; masalahnya tetap terbuka.
- Replay ini menguji regresi dan perubahan yang disengaja, bukan naturalness, kepuasan pengguna, atau kemampuan percakapan bebas.
- Dataset anotasi tetap draf. Tidak ada skor gabungan atau klaim kesiapan dialog karakter.
