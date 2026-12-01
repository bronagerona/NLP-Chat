# Rekap Pengujian NLP-Chat

Dokumen ini bersama `docs/CHECKLIST.md` menjadi dua catatan kerja yang diperbarui selama pengembangan: checklist untuk status pekerjaan, dan dokumen ini untuk jumlah serta hasil pengujian. **README tidak perlu diperbarui untuk pencatatan rutin tersebut.**

Dokumen ini mencatat jumlah **test method** yang ditemukan dari definisi `def test_*` pada seluruh file `tests/test_*.py`, dikelompokkan menurut tahap pemilik pengujiannya. Satu test method dapat menjalankan beberapa subtest; subtest tidak dihitung sebagai method terpisah. Test lintas tahap hanya dialokasikan sekali agar total tidak ganda.

## Snapshot hasil CI terkini

| Informasi | Hasil |
|---|---|
| Tanggal verifikasi | 1 Desember 2026 |
| Commit yang diuji | `768c80f9f1a093ed0bf31567d74a9d83b1bcbd9a` |
| Workflow run | [46621270862](https://github.com/bronagerona/NLP-Chat/actions/runs/46621270862) |
| Job | `validate` |
| Validasi kamus | Lulus |
| Unit test | **323 lulus** |
| Gagal | **0** |
| Status CI | **completed / success** |

Snapshot ini menggantikan snapshot 278 test di bagian tabel utama sebelumnya. Catatan pada bagian bawah yang merujuk run lebih lama tetap dipertahankan sebagai **riwayat pengujian**, bukan sebagai angka kondisi terkini. Snapshot terbaru ini adalah hasil CI kode Tahap 19 Batch C3; commit dokumentasi koreksi rekap akan menjalankan CI dokumentasi/regresi lagi dan hasilnya dicatat setelah selesai.

## Rekap jumlah pengujian per tahap

| Tahap pemilik | Modul / tanggung jawab | File atau alokasi test method | Jumlah |
|---|---|---|---:|
| 1 — Persiapan proyek | Belum ada unit test khusus | — | **0** |
| 2 — Kamus / lexicon | Validasi isi, jumlah, POS, lema, dan konsistensi data kamus | `test_validate_kamus.py` (9), `test_lexicon_data.py` (18) | **27** |
| 3 — Tokenizer | Pemecahan teks, tanda baca, angka, singkatan, dan input tidak valid | `test_tokenizer.py` | **9** |
| 4 — Normalizer | Huruf kecil, variasi informal, tanda baca, dan bentuk asli | `test_normalizer.py` | **10** |
| 5 — Lexical Analyzer | Pencarian lemma/POS, kata tidak dikenal, dan tanda baca | `test_lexical_analyzer.py` | **9** |
| 6 — Morphological Analyzer | Imbuhan, morfofonemik, klitik, reduplikasi, dan perlindungan lema | `test_morphological_analyzer.py` | **39** |
| 7 — Grammar Rules | Belum memiliki test method mandiri; aturan diuji melalui Parser | Dicakup pada Tahap 8; tidak dihitung dua kali | **0** |
| 8 — Parser (cakupan dasar) | Pola sintaksis, fungsi S/P/O/Pel/K, negasi, pertanyaan, perintah, majemuk, valensi dasar, dan variasi K-S-P | `test_parser.py` (61 awal), `test_pipeline_corpus.py` (3), `test_pipeline_integration.py` (6) | **70** |
| Persiapan Lexicon Admission | Pemeriksaan kandidat lema dan integrasi linguistik batch | `test_lexicon_admission.py` (10), `test_candidate_linguistic_integration.py` (5) | **15** |
| 9 — Semantic Interpreter | Representasi pelaku, predikat, objek, keterangan, negasi, pertanyaan, perintah, rujukan, dan antarklausa | `test_semantic_interpreter.py` (18 awal) | **18** |
| 10 — Intent Recognition | Sinyal fungsi ujaran, sapaan pembuka, pertanyaan, permintaan, fallback, prioritas, dan validasi | `test_intent_recognition.py` | **15** |
| 11 — Dialog Manager | Konteks sesi, giliran, riwayat, resolusi rujukan, topik lanjutan, klarifikasi, dan reset | `test_dialog_manager.py` (12 awal) | **12** |
| 12 — Response Generator | Realia­si komposisional dasar, independensi intent, kapitalisasi, klarifikasi, dan perlindungan fakta | `test_response_generator.py` (13), `test_chatbot.py` (5 integrasi) | **18** |
| 13 — Antarmuka chatbot | Pipeline percakapan, terminal, sesi multi-pesan, reset, dan input | `test_chatbot.py` (7) | **7** |
| 14 — Pengujian dan evaluasi | Korpus pipeline, variasi informal, typo, unknown, dan batas cakupan | `test_evaluation.py` | **6** |
| 15 — Knowledge Base & Retrieval | Validasi basis pengetahuan, kategori, pencarian, sumber, ambiguitas, dan ambang skor | `test_knowledge_retrieval.py` | **14** |
| 16 — Penguatan mesin percakapan NLP | Realisasi hubungan antarklausa, negasi klausa, dan isolasi Knowledge Base | `test_response_generator.py` (1), `test_chatbot.py` (3) | **4** |
| 17 — Pengujian Percakapan Bebas | Validasi korpus, eksekusi giliran, respons, konteks, dan rujukan | `test_free_conversation.py` (4), `test_response_generator.py` (1 regresi negasi) | **5** |
| 18 — Pengembangan lanjutan percakapan | Tambahan uji pola pertanyaan, semantik, konteks, korpus, generator komposisional, dan integrasi Chatbot | Tambahan lintas file: Parser (8), Semantic Interpreter (5), Dialog Manager (5), Response Generator (2), Chatbot (8), korpus percakapan bebas (2) | **30** |
| 19 — Pendalaman valensi verba | Uji valensi dan konstruksi khusus Batch A, B, C1, C2, C3, dan C4 pada Parser serta Semantic Interpreter | Tambahan `test_parser.py` (17) dan `test_semantic_interpreter.py` (1) setelah baseline Tahap 18 | **18** |
| | **TOTAL** | **19 file pengujian** | **326** |

### Ringkasan per tahap

- Tahap 1: 0
- Tahap 2: 27
- Tahap 3: 9
- Tahap 4: 10
- Tahap 5: 9
- Tahap 6: 39
- Tahap 7: 0 test method khusus
- Tahap 8 — Parser dan pipeline dasar: 70
- Persiapan Lexicon Admission: 15
- Tahap 9: 18
- Tahap 10: 15
- Tahap 11: 12
- Tahap 12: 18
- Tahap 13: 7
- Tahap 14: 6
- Tahap 15: 14
- Tahap 16: 4
- Tahap 17: 5
- Tahap 18 — Pengembangan lanjutan percakapan: 30
- Tahap 19 — Pendalaman valensi verba: 18

**Jumlah: 27 + 9 + 10 + 9 + 39 + 70 + 15 + 18 + 15 + 12 + 18 + 7 + 6 + 14 + 4 + 5 + 30 + 18 = 326 test method.**

## Daftar file dan jumlah test method aktual

Jumlah berikut dihitung ulang langsung dari definisi `def test_*` pada setiap file saat koreksi rekap. Angka pada tabel ini adalah jumlah penuh per file; alokasi per tahap di atas memisahkan test lintas tahap tanpa menghitung satu method dua kali.

| File | Tahap pemilik / cakupan | Jumlah |
|---|---|---:|
| `tests/test_validate_kamus.py` | 2 | **9** |
| `tests/test_lexicon_data.py` | 2 | **18** |
| `tests/test_tokenizer.py` | 3 | **9** |
| `tests/test_normalizer.py` | 4 | **10** |
| `tests/test_lexical_analyzer.py` | 5 | **9** |
| `tests/test_morphological_analyzer.py` | 6 | **39** |
| `tests/test_parser.py` | 8, 18, 19 | **86** |
| `tests/test_pipeline_corpus.py` | 8 | **3** |
| `tests/test_pipeline_integration.py` | 8 | **6** |
| `tests/test_lexicon_admission.py` | Persiapan | **10** |
| `tests/test_candidate_linguistic_integration.py` | Persiapan | **5** |
| `tests/test_semantic_interpreter.py` | 9, 18, 19 | **24** |
| `tests/test_intent_recognition.py` | 10 | **15** |
| `tests/test_dialog_manager.py` | 11, 18 | **17** |
| `tests/test_response_generator.py` | 12, 16, 17, 18 | **17** |
| `tests/test_chatbot.py` | 12, 13, 16, 18 | **23** |
| `tests/test_evaluation.py` | 14 | **6** |
| `tests/test_knowledge_retrieval.py` | 15 | **14** |
| `tests/test_free_conversation.py` | 17, 18 | **6** |
| **Total** | **19 file** | **326** |

## Hubungan Tahap 7 dan Tahap 8

Tahap 7 menghasilkan spesifikasi aturan tata bahasa di `docs/GRAMMAR_RULES.md`, bukan modul kode yang berdiri sendiri. Karena itu belum ada file `tests/test_grammar_rules.py`. Aturan seperti pola S-P, S-P-O, negasi, pertanyaan, perintah, dan konjungsi diperiksa melalui pengujian implementasi parser di Tahap 8. Pengujian tersebut dicatat sebagai milik Tahap 8 agar tidak terjadi penghitungan ganda.

Jika kelak grammar rules dibuat menjadi modul mandiri, test khususnya dapat ditambahkan dan dicatat sebagai Tahap 7. Test yang sudah ada tidak boleh dipindahkan atau dihitung ulang tanpa perubahan nyata pada kepemilikan pengujiannya.

## Daftar file dan jumlah test method

| File | Tahap pemilik | Jumlah |
|---|---:|---:|
| `tests/test_validate_kamus.py` | 2 | 9 |
| `tests/test_lexicon_data.py` | 2 | 18 |
| `tests/test_tokenizer.py` | 3 | 9 |
| `tests/test_normalizer.py` | 4 | 10 |
| `tests/test_lexical_analyzer.py` | 5 | 9 |
| `tests/test_morphological_analyzer.py` | 6 | 39 |
| `tests/test_parser.py` | 8 | 61 |
| `tests/test_pipeline_corpus.py` | 8 | 3 |
| `tests/test_pipeline_integration.py` | 8 | 6 |
| `tests/test_lexicon_admission.py` | Persiapan | 10 |
| `tests/test_candidate_linguistic_integration.py` | Persiapan | 5 |
| `tests/test_semantic_interpreter.py` | 9 | 18 |
| `tests/test_intent_recognition.py` | 10 | 15 |
| `tests/test_dialog_manager.py` | 11 | 12 |
| `tests/test_response_generator.py` | 12, 16, dan 17 | 15 |
| `tests/test_chatbot.py` | 12, 13, dan 16 | 15 |
| `tests/test_evaluation.py` | 14 | 6 |
| `tests/test_knowledge_retrieval.py` | 15 | 14 |
| | `tests/test_free_conversation.py` | 17 | 4 |
| **Total** | | **278** |

## Perubahan Tahap 10 (1 Desember 2026)\n\nIntent Recognition kini hanya mengeluarkan `sapaan` pada giliran pembuka, `pertanyaan`, `permintaan`, atau `unknown`. Kategori `perkenalan`, `ucapan_terima_kasih`, `permintaan_maaf`, dan `perpisahan` tidak lagi menjadi label intent. Uji regresi mencakup pembatasan sapaan dan ungkapan sosial nonkategori. Seluruh **265 test method** lulus pada CI commit `a221496967471d98b4d4e354c09031c723831b62` (workflow run `46598187144`).\n\n## Cara memperbarui rekap

Setiap kali test ditambah, dihapus, atau dipindahkan, perbarui hanya dokumen ini dan `docs/CHECKLIST.md` jika status pekerjaan ikut berubah. README tidak termasuk catatan rutin pengujian.

Langkah pembaruan:

1. Jalankan seluruh test suite dengan `python -m unittest discover -s tests`.
2. Hitung kembali test method `test_*` di setiap file.
3. Tetapkan tahap pemilik berdasarkan modul/tanggung jawab yang diuji.
4. Perbarui tabel per file, tabel per tahap, dan total di dokumen ini.
5. Catat commit dan hasil CI terbaru setelah workflow selesai.
6. Jangan mencatat test sebagai lulus sebelum hasil CI untuk commit terkait menunjukkan `completed / success`.

Perintah untuk menghitung test method per file secara lokal:

```bash
grep -Rho '^[[:space:]]*def test_' tests --include='test_*.py' | wc -l
```

Catatan: perintah di atas menghitung definisi test method, bukan jumlah seluruh subtest yang dieksekusi. Hasil CI tetap menjadi acuan kelulusan.

## Pekerjaan Tahap 8 yang masih tertunda

Snapshot CI 253 test lulus. Audit valensi `nyanyi`, `main`, dan `parkir` telah selesai sebagai verba ambitransitif. Pengujian `nyanyi` mencakup `menyanyi`/`menyanyikan` dengan objek `lagu`; pengujian `main` mencakup `bermain bola` dan `mempermainkan orang`. Sebanyak 22 verba lain tetap belum diklasifikasikan karena belum memiliki bukti valensi yang memadai; parser sengaja tidak menebak objek untuk verba tersebut.

Pemeriksaan admission disederhanakan menjadi format, jumlah, POS, dan duplikasi. Kelayakan lema ditinjau manusia secara batch tanpa pencarian web rutin atau vonis heuristik. Kamus utama telah diperluas dari 500 menjadi 550 entri setelah persetujuan batch.

Pengujian integrasi batch kandidat terpisah juga membuktikan 50/50 lema dikenali oleh Lexical Analyzer dan Morphological Analyzer; 48 pola Parser lulus, sedangkan dua konjungsi dikenali tetapi pola sintaksisnya belum didukung. Pengujian awal menggunakan salinan kamus di memori. Setelah persetujuan, 50 lema telah ditambahkan ke kamus utama sehingga totalnya 550 entri. Semua 50 lema kandidat kini tersedia di kamus utama dengan satu POS per lema. Penambahan berikutnya tetap harus melalui prosedur Lexicon Admission dan persetujuan terlebih dahulu.

**Status Tahap 8: selesai.** Seluruh pola yang disepakati, audit valensi, korpus uji pipeline, dan regresi telah diimplementasikan serta lulus CI. Sebanyak 22 verba yang belum memiliki bukti valensi tetap ditandai belum diklasifikasikan dan tidak diberi objek secara otomatis.

**Status Tahap 9: selesai untuk cakupan awal.** Semantic Interpreter mengubah struktur parser menjadi frame makna, mencatat negasi dan jenis kalimat, mempertahankan hubungan antarklausa, serta menandai rujukan pronominal yang belum dapat diselesaikan tanpa konteks dialog. Sebanyak 16 test khusus Tahap 9 termasuk dalam total pengujian.

**Status Tahap 10: selesai untuk tujuh intent awal.** Intent Recognition mengenali sapaan, perkenalan, pertanyaan, permintaan, ucapan terima kasih, permintaan maaf, dan perpisahan, serta menyediakan fallback `unknown`. Sebanyak 18 test khusus Tahap 10 termasuk dalam total 253 test yang lulus.


**Status Tahap 11: selesai untuk pengelolaan konteks sesi awal.** Dialog Manager menghitung giliran, menyimpan maksimal 10 pesan, mempertahankan subjek nominal sebagai kandidat rujukan, menyelesaikan subjek pronominal hanya jika acuannya jelas, melampirkan topik dan pelaku pada pertanyaan lanjutan, menandai hasil parsial untuk klarifikasi, dan menyediakan reset konteks. Sebanyak 12 test khusus Tahap 11 termasuk dalam total 253 test yang lulus pada CI.


**Status Tahap 12: selesai untuk tujuh intent awal.** Response Generator menyediakan template deterministik untuk sapaan, perkenalan, pertanyaan, permintaan, ucapan terima kasih, permintaan maaf, dan perpisahan; fallback untuk intent yang tidak dikenali; serta respons klarifikasi untuk hasil semantik parsial. Generator tidak mengarang jawaban faktual tanpa sumber pengetahuan. Sebanyak 17 test khusus Tahap 12 termasuk dalam total 253 test yang lulus pada CI.


**Status Tahap 13: selesai.** Antarmuka terminal menjalankan pipeline percakapan lengkap, mendukung beberapa pesan per sesi, reset konteks, perintah keluar, dan penanganan EOF/input bermasalah. Delapan test khusus Tahap 13 termasuk dalam total 253 test yang lulus pada CI.


**Status Tahap 14: selesai untuk cakupan evaluasi awal.** Korpus terkurasi diuji ulang melalui pipeline, variasi negasi informal dibandingkan, dan salah ketik/kata di luar kamus dipastikan tidak ditebak otomatis. Batas dukungan seperti ambiguitas pragmatis dan typo correction dicatat, bukan dianggap sudah teratasi. Enam test khusus Tahap 14 termasuk dalam total 253 test yang lulus pada CI.


## Rencana Tahap 15 — Knowledge Base dan Knowledge Retrieval

Tahap 15 telah ditambahkan ke checklist sebagai pekerjaan berikutnya, tetapi implementasi dan pengujiannya **belum dimulai**. Knowledge Base akan menjadi penyimpanan pengetahuan faktual yang terpisah dari `data/kamus.json`. Kamus tetap berfungsi sebagai lexicon yang menyimpan lema dan satu POS per entri; Knowledge Base menyimpan fakta/definisi beserta identitas dan sumbernya. Mekanisme retrieval harus mengembalikan hasil yang relevan dan dapat ditelusuri, atau menyatakan tidak ditemukan jika kecocokan tidak memadai. Integrasi ke Response Generator dan chatbot akan diuji sebelum tahap ini dinyatakan selesai.

Tahap Optimasi dan Rilis yang sebelumnya bernomor 15 digeser menjadi **Tahap 16**. Tidak ada perubahan pada implementasi atau jumlah test Tahap 1–14 dalam revisi penomoran ini.


**Status Tahap 15: selesai untuk implementasi retrieval awal yang berdiri terpisah.** Knowledge Base terpisah dari kamus menyimpan record bersumber tentang proyek. Retrieval menggunakan tokenisasi, normalisasi, overlap kata kunci, ambang skor, dan penanganan hasil ambigu. Sebanyak 14 test khusus Knowledge Base/Retrieval tercatat; jalur ini tidak digunakan untuk membentuk jawaban percakapan lanjutan setelah keputusan pemisahan pada Tahap 16. Pencarian sinonim, parafrasa, dan pengetahuan umum masih di luar cakupan awal.

## Pembaruan Tahap 16 — Pemisahan Knowledge Base dari mesin percakapan

Keputusan arsitektur terbaru menetapkan Knowledge Base hanya boleh digunakan untuk sapaan/pembuka awal; percakapan setelahnya harus diproses oleh sistem NLP. Implementasi chatbot kini tidak memuat Knowledge Base dan tidak memanggil Knowledge Retrieval untuk intent pertanyaan. Response Generator juga tidak lagi menerima hasil retrieval sebagai argumen. Modul dan data Knowledge Base/Retrieval tetap dipertahankan secara terpisah, tidak dihapus.

Test integrasi chatbot telah diubah: pertanyaan tentang informasi proyek tidak lagi dijawab dengan mengambil record Knowledge Base, dan pertanyaan umum tidak memanggil jalur retrieval. Perilaku lama yang mengharapkan jawaban bersumber dari Knowledge Base tidak lagi menjadi bagian dari pipeline percakapan.

**Verifikasi:** 268 test lulus pada CI commit `94b0245f7d7fc1434a48a9fdc8415533b9269c8d`, workflow run `46594184412` (`completed / success`). Kamus tidak diubah. Pada saat catatan historis ini dibuat, Response Generator masih menggunakan template dasar. Status tersebut telah diperbarui melalui Pembaruan Tahap 12 di bagian akhir dokumen: template intent telah dihapus dan generator komposisional awal telah diterapkan; pengembangan lanjutannya masih berlangsung di Tahap 12.


## Pembaruan Tahap 12 — Generator komposisional awal (1 Desember 2026)

Template respons untuk tujuh intent, pemetaan intent-ke-kalimat, dan fallback dialog berbasis intent telah dihapus dari `src/response_generator.py`. Sapaan pembuka tetap dipertahankan sebagai pengecualian yang diizinkan. Generator kini membentuk realisasi awal dari frame semantik: pelaku, predikat, objek, pelengkap, keterangan, jenis ujaran, dan polaritas. Label intent tetap dicatat sebagai metadata dan tidak menentukan isi respons. Pertanyaan yang tidak memiliki sumber jawaban tidak diberi fakta rekaan; klarifikasi awal menyebut peran yang belum dikenali bila tersedia.

Test baru mencakup realisasi pernyataan dari frame, ketidakbergantungan pada label intent, pertanyaan tanpa fakta rekaan, klarifikasi spesifik, serta penggunaan topik konteks. GitHub Actions **completed / success** pada commit `def6e85`, workflow run `46598593439`; sebanyak **259 test lulus** dan validasi kamus berhasil.

**Status Tahap 12: masih berlangsung.** Variasi realisasi yang lebih luas, integrasi konteks lintas giliran yang lebih lengkap, dukungan hubungan antarklausa, serta pengujian percakapan multi-topik belum selesai. Kelulusan CI ini membuktikan regresi saat ini lulus, bukan bahwa seluruh kriteria Tahap 12 telah terpenuhi. Kamus tidak diubah.


## Pembaruan Tahap 12 — Integrasi konteks dan resolusi rujukan (1 Desember 2026)

Response Generator kini menggunakan frame makna hasil Dialog Manager jika tersedia, bukan hanya frame awal dari Semantic Interpreter. Untuk subjek pronominal yang telah diselesaikan secara eksplisit dari satu subjek nominal pada giliran sebelumnya, generator merealisasikan referen tersebut dalam respons (contoh uji: `Anak makan.` diikuti `Dia tidur.`, respons lanjutan menggunakan `Anak`). Konteks topik pada pertanyaan lanjutan tetap digunakan. Objek pronominal belum diselesaikan dan tidak ditebak.

Pengujian mencakup unit test generator atas frame yang telah diperkaya Dialog Manager serta integration test dua giliran melalui `Chatbot`. GitHub Actions **completed / success** pada commit `cab11a6c92b337228911d5d73e60b856e00bf8f6`, workflow run `46599348115`; validasi kamus berhasil dan **261 test lulus**.

**Status Tahap 12:** integrasi konteks Dialog Manager untuk topik lanjutan dan resolusi rujukan pelaku yang eksplisit telah diimplementasikan dan diuji. Satu kriteria Tahap 12 masih terbuka: pengujian lebih luas atas variasi masukan bermakna setara, struktur berbeda, dan konteks multi-giliran. Tahap 12 belum selesai. Kamus tidak diubah.


## Pembaruan Tahap 12 — Kesetaraan realisasi bentuk morfologis (1 Desember 2026)

Ditambahkan integration test pipeline untuk dua pasangan masukan bermakna setara dengan bentuk predikat berbeda: `Aku nyanyi lagu.` / `Aku menyanyikan lagu.` dan `Aku main bola.` / `Aku bermain bola.`. Kedua bentuk pada setiap pasangan harus lolos Parser dan Semantic Interpreter, lalu menghasilkan respons yang sama. GitHub Actions **completed / success** pada commit `c5879c27c3be513ff4490345cda44b49f43ad9fa`, workflow run `46599541421`; validasi kamus berhasil dan **262 test lulus**.

Pengujian ini membuktikan kesetaraan pada variasi morfologis yang diuji, bukan variasi pola sintaksis yang berbeda. Karena pola sintaksis alternatif untuk makna setara belum tersedia/teruji pada parser, butir terakhir checklist Tahap 12 tetap terbuka. Tahap 12 belum selesai.


## Pembaruan Tahap 12 — Kesetaraan struktur aktif-pasif (1 Desember 2026)

Parser kini mendukung konstruksi pasif beragen eksplisit dengan pola `S-P-A`, misalnya `Surat ditulis oleh aku.`. Morphological Analyzer harus memetakan verba berprefiks `di-` ke lemma verba transitif di kamus. Semantic Interpreter memetakan frasa agen `oleh` menjadi pelaku dan subjek pasif menjadi pasien/objek, sehingga pasangan `Aku tulis surat.` dan `Surat ditulis oleh aku.` menghasilkan frame peran serta respons yang setara. Kapitalisasi awal pelaku dan objek dinormalkan pada tahap realisasi agar perbedaan posisi sintaksis tidak mengubah teks respons.

Batas yang diuji secara eksplisit: pasif tanpa agen, misalnya `Surat ditulis.`, tetap berstatus `sebagian`; sistem tidak menebak pelaku. Kamus 550 lema dan POS tidak diubah. Percobaan CI pertama menemukan perbedaan kapitalisasi pada respons aktif/pasif; perbaikan generator dicatat sebagai butir checklist tersendiri, lalu diuji ulang.

GitHub Actions **completed / success** pada commit dokumentasi `880d2ec1e5ca4d8ab78a3de9acfe2fc207e980e0`, workflow run `46600469017`; validasi kamus berhasil dan **266 test lulus**. Pengujian baru meliputi parser pasif beragen, penolakan kecocokan penuh untuk pasif tanpa agen, normalisasi peran semantik, dan kesetaraan respons aktif-pasif.

**Status pekerjaan aktif-pasif Tahap 12:** implementasi dan pengujian cakupan awal selesai. Pengujian variasi sintaksis lain dan penggabungan variasi sintaksis dengan konteks multi-giliran masih terbuka; Tahap 12 belum dinyatakan selesai.


## Pembaruan Tahap 12 — Variasi posisi keterangan dan konteks multi-giliran (1 Desember 2026)

Parser kini mendukung pola deklaratif K-S-P dengan satu keterangan sederhana di depan, misalnya `Di rumah aku tidur.`, sebagai variasi dari S-P-K (`Aku tidur di rumah.`). Semantic Interpreter mempertahankan peran yang sama; Response Generator menormalkan kapitalisasi awal keterangan agar bentuk yang setara menghasilkan respons identik. Pada giliran lanjutan, `Anak makan.` diikuti `Di rumah dia tidur.` menguji gabungan pola K-S-P dengan resolusi rujukan pelaku oleh Dialog Manager. Token tambahan setelah pola K-S-P tetap menghasilkan status parsial dan tidak diberi peran objek.

Empat test baru ditambahkan pada parser, Semantic Interpreter, dan integrasi chatbot, serta satu regresi unit generator untuk kapitalisasi keterangan. Seluruh **271 test method** lulus; validasi kamus lulus. GitHub Actions **completed / success** pada commit `548163eae2e9cdcc8717fd585b66141c3683f6cd`, workflow run [46601243608](https://github.com/bronagerona/NLP-Chat/actions/runs/46601243608). Kamus 550 lema tidak diubah.

**Status Tahap 12: selesai untuk cakupan komposisional yang ditetapkan dan variasi sintaksis yang diuji.** Pasif tanpa agen, inversi lain, variasi sintaksis yang belum didukung, serta percakapan bebas tanpa batas tetap berada di luar klaim dukungan.


## Pembaruan Tahap 16 — Realisasi hubungan antarklausa (1 Desember 2026)

Response Generator kini membentuk isi setiap klausa dari frame semantik dan menggabungkannya memakai konjungsi serta relasi yang diberikan Semantic Interpreter. Cakupan yang diuji meliputi `dan`, `atau`, `tetapi`, `karena`, `jika`, dan `kalau`; klausa syarat direalisasikan dengan urutan dan koma yang sesuai. Negasi yang tercatat pada frame klausa juga dipertahankan. Generator menolak struktur majemuk yang tidak sesuai bentuk dua klausa yang didukung, bukan menebak susunannya.

Satu unit test generator dan satu integration test chatbot ditambahkan; integration test mencakup keenam konjungsi serta klausa negatif. Seluruh **273 test method** lulus dan validasi kamus lulus pada GitHub Actions **completed / success**, commit `619074296dac74b88dc2439f7c506882eba44371`, workflow run [46601807593](https://github.com/bronagerona/NLP-Chat/actions/runs/46601807593). Kamus tetap 550 lema.

**Status Tahap 16: selesai untuk cakupan rule-based yang diuji.** Struktur majemuk yang lebih kompleks, elipsis, dan relasi di luar enam konjungsi tersebut belum diklaim didukung; pengujian percakapan multi-giliran yang lebih luas menjadi fokus Tahap 17.


## Pembaruan Tahap 17 — Korpus percakapan multi-giliran (1 Desember 2026)

Korpus awal percakapan bebas disusun pada `tests/data/percakapan_bebas.json` dengan empat sesi: resolusi rujukan bersama keterangan depan, pertanyaan lanjutan, negasi dan hubungan antarklausa, serta permintaan yang diikuti token di luar kamus. Setiap sesi berisi sedikitnya dua giliran pengguna dan ekspektasi status parser/semantik. Korpus tidak menyimpan teks respons yang harus diulang, tidak memuat record Knowledge Base, dan tidak menjadi sumber jawaban chatbot.

Satu test validasi struktur korpus ditambahkan. Seluruh **274 test method** lulus dan validasi kamus lulus pada GitHub Actions **completed / success**, commit `145ca2c58a43b6bf4e326b4b635ef17bb9771e34`, workflow run [46602161845](https://github.com/bronagerona/NLP-Chat/actions/runs/46602161845). Ini membuktikan format dan struktur korpus valid; pengujian perilaku chatbot terhadap seluruh sesi masih menjadi butir Tahap 17 berikutnya.


## Pembaruan Tahap 17 — Eksekusi korpus melalui chatbot (1 Desember 2026)

Seluruh giliran pada empat sesi korpus kini dijalankan berurutan melalui satu instance `Chatbot` per sesi. Pengujian membandingkan status Parser dan Semantic Interpreter dengan ekspektasi tiap giliran serta memastikan setiap giliran menghasilkan respons nonkosong. Cakupan yang berjalan meliputi K-S-P dan rujukan, pertanyaan objek, negasi dan kalimat majemuk, permintaan, serta token di luar kamus yang harus tetap parsial.

Satu test method eksekusi korpus ditambahkan; total validasi korpus Tahap 17 menjadi dua test method. Seluruh **275 test method** lulus dan validasi kamus lulus pada GitHub Actions **completed / success**, commit `87539cdadf1d06c30197df645b818ef911c68255`, workflow run [46602329791](https://github.com/bronagerona/NLP-Chat/actions/runs/46602329791). Pengujian kualitas respons, kesinambungan konteks, dan isolasi retrieval pada korpus masih menunggu butir Tahap 17 berikutnya.


## Pembaruan Tahap 17 — Uji respons percakapan dan realisasi negasi (1 Desember 2026)

Pengujian percakapan kini memeriksa respons pernyataan, tanggapan, pertanyaan lanjutan, permintaan, dan klarifikasi. Ditemukan serta diperbaiki kekurangan realisasi polaritas: penanda negasi seperti `tidak` kini dipertahankan dalam teks klausa sederhana, bukan hanya ditandai melalui pengantar respons. Uji unit generator dan pipeline chatbot memastikan `Aku tidak makan.` tetap direalisasikan dengan negasi.

Dua test method ditambahkan (satu uji unit negasi dan satu uji perilaku percakapan). Seluruh **277 test method** lulus dan validasi kamus lulus pada GitHub Actions **completed / success**, commit `d66582669269e1326bbf36519b01c19723c92970`, workflow run [46602649818](https://github.com/bronagerona/NLP-Chat/actions/runs/46602649818). Korpus percakapan tetap tidak menyimpan teks respons baku dan tidak memakai Knowledge Base.


## Pembaruan Tahap 17 — Rujukan pronominal dan topik lintas giliran (1 Desember 2026)

Uji korpus kini memverifikasi kesinambungan konteks, bukan hanya status parser/semantik. Pada sesi rujukan, `Anak makan.` diikuti `Di rumah dia tidur.` menghasilkan respons yang memakai referen `Anak` dan keterangan tempat; pronomina `dia` tidak diulang seolah-olah belum diketahui. Pada sesi pertanyaan, `Aku baca buku.` diikuti `Kamu baca apa?` mempertahankan topik `baca` dan tetap menyatakan bahwa fakta jawaban belum tersedia.

Satu test method konteks ditambahkan. Seluruh **278 test method** lulus dan validasi kamus lulus pada GitHub Actions **completed / success**, commit `72a50c56c86202e03636e23fbc375d9318729384`, workflow run [46602835381](https://github.com/bronagerona/NLP-Chat/actions/runs/46602835381). Pengujian ini tetap berada dalam batas resolusi pelaku yang jelas; objek pronominal tidak ditebak.


## Penutupan Tahap 17 — Ringkasan evaluasi percakapan bebas (1 Desember 2026)

Hasil evaluasi dicatat terpisah untuk parser/semantik, variasi sintaksis, kesinambungan konteks, kualitas respons, isolasi Knowledge Base, dan regresi. Lima sesi korpus berisi 11 giliran. Seluruh status parser/semantik sesuai ekspektasi; pengujian respons mencakup pernyataan, tanggapan, pertanyaan lanjutan, negasi, permintaan, dan klarifikasi. Rujukan pelaku yang jelas diselesaikan, topik pertanyaan dipertahankan, dan pertanyaan tanpa sumber tidak diberi fakta rekaan.

Kegagalan realisasi yang ditemukan selama pengembangan telah ditambahkan sebagai regresi: kapitalisasi keterangan depan, hilangnya penanda negasi pada klausa sederhana, dan pembentukan hubungan antarklausa. Isolasi Knowledge Base diverifikasi oleh test chatbot terpisah. Batas yang belum didukung—objek pronominal, pasif tanpa agen, token unknown, dan struktur majemuk lebih kompleks—dicatat pada `docs/FREE_CONVERSATION_EVALUATION.md`.

**Status Tahap 17: selesai untuk lima sesi dan jenis interaksi yang diuji.** Tahap ini tidak membuktikan percakapan bebas tanpa batas; seluruh klaim tetap dibatasi grammar, parser, semantik, dan konteks yang telah diuji. Snapshot CI: **278 test lulus**, validasi kamus lulus, workflow run [46602835381](https://github.com/bronagerona/NLP-Chat/actions/runs/46602835381).


## Tahap 18.1 — Audit cakupan pipeline terhadap kamus 550 lema (1 Desember 2026)

Audit read-only dicatat pada `docs/AUDIT_CAKUPAN_PIPELINE.md`. Kamus berisi tepat **550 lema unik** dengan 12 kategori POS; distribusi terbesar adalah verba 177, nomina 104, dan adjektiva 83. Kamus tidak diubah.

Temuan utama:
- Morphological Analyzer memiliki 39 test method; salah satu test memeriksa seluruh lema kamus agar tetap dikenali sebagai bentuk dasar.
- Parser memiliki 61 test method. Dari 177 lema verba, 116 berada pada daftar transitif/ambitransitif, 24 pada daftar intransitif, satu (`jadi`) memiliki pola pelengkap, dan **36 belum masuk klasifikasi tersebut**. Verba yang belum diklasifikasikan tidak otomatis diberi objek.
- Semantic Interpreter memiliki 18 test method; cakupannya mengikuti struktur yang berhasil dikenali Parser.
- Korpus percakapan bebas yang ada berisi lima sesi dan sebelas giliran; hasilnya tidak membuktikan percakapan tanpa batas.
- Ditemukan dokumentasi kedaluwarsa: `docs/MORFOLOGI.md` masih menyebut 500 lema, sedangkan `docs/PARSER.md` dan catatan historis rekap menyebut 22 verba belum diklasifikasikan. Koreksi dokumentasi dicatat sebagai pekerjaan checklist terpisah dan belum dilakukan.

Audit ini tidak menambah atau mengubah test method dan tidak mengubah kode maupun kamus. GitHub Actions pada commit `ee96a334cc96c8c5d371288e23b7801f891c3ba3`, workflow run [46605222084](https://github.com/bronagerona/NLP-Chat/actions/runs/46605222084), berstatus **completed / success**: validasi kamus lulus dan **278 test lulus, 0 gagal**. Ini memverifikasi regresi yang sudah ada; audit dokumentasi tidak menambah cakupan test.


## Sinkronisasi dokumentasi cakupan (1 Desember 2026)

Koreksi dokumentasi berdasarkan audit Tahap 18.1:
- `docs/MORFOLOGI.md` kini menyatakan kamus berisi 550 lema, sesuai jumlah aktual pada `data/kamus.json`.
- `docs/PARSER.md` kini menyatakan 36 verba belum terklasifikasi, sesuai selisih 177 verba dikurangi 116 transitif/ambitransitif, 24 intransitif, dan satu verba berpelengkap.
- Catatan rekap lama yang menyebut 22 verba dipertahankan sebagai snapshot historis pada saat catatan tersebut dibuat; angka itu bukan gambaran cakupan saat ini. Hasil audit terbaru menetapkan jumlah terkini sebanyak 36.

Perubahan ini hanya menyelaraskan dokumentasi. Kamus, kode NLP, aturan parser, dan test tidak diubah. GitHub Actions **completed / success** untuk ketiga commit dokumentasi: `bda6412772e11ac4bfb7f7e315c7ff2b104d3c8d` (workflow run [46608746050](https://github.com/bronagerona/NLP-Chat/actions/runs/46608746050)), `8807ec9f833dcba036a7a8af032bd82e797d5b36` (workflow run [46608752216](https://github.com/bronagerona/NLP-Chat/actions/runs/46608752216)), dan `ed140cdc03063f6bc37d2bccb0b1eb39f686f9db` (workflow run [46608758345](https://github.com/bronagerona/NLP-Chat/actions/runs/46608758345)). Seluruh workflow menjalankan validasi kamus dan regresi; hasil ketiganya sukses.


## Tahap 18.2 — Audit prioritas pola bahasa (1 Desember 2026)

Pemeriksaan read-only menemukan bahwa kamus sudah memiliki kata tanya `bila`, `mana`, `mengapa`, `kenapa`, `bagaimana`, dan `berapa`, tetapi parser/semantik belum mendukung seluruh fungsi tanyanya. Prioritas pertama ditetapkan untuk pertanyaan waktu dengan `bila`, alasan dengan `mengapa/kenapa`, cara dengan `bagaimana`, serta lokasi/tujuan/asal dengan `di/ke/dari mana`. Pertanyaan jumlah dengan `berapa` ditunda karena memerlukan aturan frasa nominal kuantitatif tersendiri.

Ruang lingkup, contoh positif-negatif, dan kriteria implementasi dicatat pada `docs/AUDIT_POLA_BAHASA_TAHAP_18_2.md`. Audit ini tidak mengubah kode, test, aturan NLP, atau kamus. Item audit pada checklist Tahap 18.2 dicentang; item induk implementasi tetap belum selesai.


## Tahap 18.2 — Implementasi batch pertama pola pertanyaan (1 Desember 2026)

Parser dan Semantic Interpreter kini menangani pertanyaan waktu `bila`, alasan `mengapa/kenapa`, cara `bagaimana`, serta lokasi/tujuan/asal melalui `di/ke/dari mana`, selama diikuti klausa sederhana S-P yang lengkap. Kasus klausa tidak lengkap dan kata tanya di akhir diuji agar tidak memperoleh kecocokan penuh. Response Generator diuji melalui Chatbot: target pertanyaan disampaikan, informasi yang tidak tersedia dinyatakan belum tersedia, dan tidak ada retrieval Knowledge Base atau fakta rekaan.

GitHub Actions commit `3cf3f58b82ff5eee9fa4b9540ea9352b590f4c1a`, workflow run [46609538768](https://github.com/bronagerona/NLP-Chat/actions/runs/46609538768), **completed / success**: validasi kamus lulus, **289 test lulus, 0 gagal**. Kamus tetap 550 lema. Pertanyaan jumlah `berapa` belum diimplementasikan dan dicatat sebagai subpekerjaan checklist tersendiri; karena itu item induk Tahap 18.2 tetap terbuka.


## Tahap 18.2 — Implementasi pertanyaan jumlah dengan "berapa" (1 Desember 2026)

Parser kini menerima pertanyaan jumlah pada pola S-P-O dengan verba transitif diikuti frasa objek `berapa + nomina`, misalnya `Kamu punya berapa buku?`. Semantic Interpreter menandai target `jumlah` dan memisahkan penanda `berapa` dari lemma nomina dalam struktur kuantitas. Response Generator menyampaikan target pertanyaan, tetapi tidak membuat nilai angka dan tidak menggunakan Knowledge Base. Bentuk tanpa nomina, tanpa klausa, nomina bukan POS nomina, serta penggunaan setelah verba intransitif diuji agar tidak dinyatakan cocok penuh.

Pengujian positif, negatif, semantik, dan end-to-end Chatbot ditambahkan. GitHub Actions commit `62e706163aa267104798715446345fb14040f1b3`, workflow run [46610133481](https://github.com/bronagerona/NLP-Chat/actions/runs/46610133481), **completed / success**: validasi kamus lulus dan **293 test lulus, 0 gagal**. Kamus tetap 550 lema. Item subpekerjaan pertanyaan jumlah pada checklist Tahap 18.2 dicentang; item induk Tahap 18.2 tetap terbuka karena subpekerjaan lainnya belum selesai.


## Tahap 18.3 — Pencegahan resolusi pronomina ambigu (1 Desember 2026)

Dialog Manager sebelumnya menyimpan subjek nominal terakhir sebagai rujukan aktif tanpa memeriksa apakah klausa yang sama juga menyebut objek nominal eksplisit. Hal ini dapat membuat pronomina pada giliran berikutnya dipaksakan ke salah satu dari dua entitas. Aturan diperketat: jika subjek dan objek sama-sama eksplisit, rujukan aktif dikosongkan; pronomina berikutnya tetap berstatus belum ditentukan. Jika hanya ada satu subjek nominal eksplisit, resolusi yang sudah didukung tetap berjalan.

Test Dialog Manager dan Chatbot mencakup pasangan multi-giliran: satu entitas yang jelas tetap dapat dirujuk dengan "dia", sedangkan setelah "Anak melihat ibu", "Dia tidur" tidak diubah menjadi "Anak tidur" maupun "Ibu tidur". Dokumentasi aturan diperbarui pada `docs/DIALOG_MANAGER.md`.

GitHub Actions untuk commit kode `9ed2f1bd9309030805056e7a791eaefcc77f220f`, workflow run [46610903072](https://github.com/bronagerona/NLP-Chat/actions/runs/46610903072), **completed / success**: validasi kamus lulus dan **295 test lulus, 0 gagal**. Kamus tetap 550 lema. Subpekerjaan resolusi pronomina ambigu dicentang; item induk peningkatan pemahaman semantik dan konteks antargiliran tetap terbuka.


## Tahap 18.3 — Kesinambungan dan kebaruan rujukan pronominal (1 Desember 2026)

Dialog Manager kini membatasi referen pronominal pada subjek yang masih berkesinambungan. Referen dari kalimat eksplisit hanya berlaku untuk giliran berikutnya; jika pesan perantara tidak memiliki makna/subjek dan bukan pertanyaan eliptis, rujukan aktif diputus. Sebaliknya, rantai pronomina yang telah diselesaikan secara jelas memperbarui referen pada giliran berjalan sehingga rangkaian seperti "Budi makan" → "Dia tidur" → "Dia datang" tetap terhubung. Pertanyaan eliptis seperti "Kenapa?" tetap dapat menerima konteks tepat sebelumnya.

Pengujian Dialog Manager dan Chatbot mencakup referen yang tidak boleh melompati "Terima kasih", kesinambungan rantai pronomina, dan pemeliharaan konteks pertanyaan eliptis. Aturan dicatat pada `docs/DIALOG_MANAGER.md`.

GitHub Actions untuk commit kode `1dcdd50f41342eb6dda1deab09046f3f33a47e05`, workflow run [46611434384](https://github.com/bronagerona/NLP-Chat/actions/runs/46611434384), **completed / success**: validasi kamus lulus dan **299 test lulus, 0 gagal**. Kamus tetap 550 lema. Subpekerjaan kesinambungan rujukan dicentang; item induk Tahap 18.3 tetap terbuka untuk audit dan perbaikan konteks lainnya.


## Tahap 18.3 — Batas pewarisan topik pada pertanyaan lanjutan (1 Desember 2026)

Dialog Manager kini hanya memasok konteks topik/referen untuk pertanyaan eliptis yang tidak memiliki predikat, misalnya "Kenapa?". Pertanyaan lengkap seperti "Mengapa kamu tidur?" memakai predikatnya sendiri dan tidak ditimpa topik dari giliran sebelumnya. Topik dan referen tidak lagi bertahan melewati pesan perantara yang memutus kesinambungan; konteks eliptis tetap tersedia dari giliran langsung sebelumnya.

Pengujian Dialog Manager dan Chatbot mencakup: topik tidak melompati pesan "Terima kasih"; pertanyaan eliptis setelah pesan perantara tidak menerima topik lama; pertanyaan lengkap memakai topik "tidur" dan bukan topik sebelumnya "makan". Dokumentasi aturan diperbarui pada `docs/DIALOG_MANAGER.md`.

GitHub Actions untuk commit pengujian Chatbot `ffd0ad7d4efdea775a53d37deaa91bedaeec2af5`, workflow run [46611680048](https://github.com/bronagerona/NLP-Chat/actions/runs/46611680048), **completed / success**: validasi kamus lulus dan **303 test lulus, 0 gagal**. Kamus tetap 550 lema. Subpekerjaan batas pewarisan topik dicentang; item induk peningkatan pemahaman semantik dan konteks antargiliran tetap terbuka untuk audit lanjutan.


## Tahap 18.4 — Perluasan korpus percakapan bebas (1 Desember 2026)

Korpus `tests/data/percakapan_bebas.json` diperluas dari lima sesi/11 giliran menjadi **sembilan sesi/22 giliran**. Empat skenario baru menguji rujukan pronominal yang ambigu antara subjek dan objek, rantai pronomina dengan satu referen yang jelas, pemutusan referen setelah pesan perantara `Terima kasih.`, serta pertanyaan lengkap yang harus menggunakan predikatnya sendiri. Korpus tidak menyimpan respons baku; semua giliran tetap dijalankan melalui Chatbot.

Validasi korpus kini menerima status `tidak_cocok` dan `tidak_tersedia` untuk merepresentasikan pesan yang memang tidak dapat dianalisis, dan keunikan teks diperiksa per sesi agar ujaran yang sama dapat muncul wajar di sesi berbeda. Assertion perilaku memeriksa hasil rujukan, kesinambungan rantai pronomina, pemutusan referen, dan topik pertanyaan. Dokumentasi evaluasi diperbarui.

GitHub Actions untuk commit `401908d500ea0ad16ad8049b09c9197fd0eb4a5d`, workflow run [46611965220](https://github.com/bronagerona/NLP-Chat/actions/runs/46611965220), **completed / success**: validasi kamus lulus dan **305 test lulus, 0 gagal**. Kamus tetap 550 lema. Kriteria perluasan korpus Tahap 18.4 terpenuhi; tahap ini bukan rilis.


## Tahap 18.5 — Kontrak komposisional Response Generator (1 Desember 2026)

Pengujian Response Generator diperluas untuk membuktikan dua arah kontrak: frame berbeda pada label intent yang sama menghasilkan isi yang berbeda sesuai pelaku/predikat/objek; frame yang sama pada label intent berbeda tetap menghasilkan isi yang sama. Pertanyaan eliptis yang memiliki target semantik parsial dan topik sah dari Dialog Manager kini dapat direalisasikan memakai topik konteks, sambil tetap menyatakan jawaban faktual belum tersedia. Frame tanpa makna/target yang dapat dikenali tetap meminta perumusan ulang; generator tidak menebak target hanya dari konteks.

Perubahan pada `src/response_generator.py` memindahkan realisasi pertanyaan sebelum validasi predikat umum dan mengizinkan frame pertanyaan parsial hanya jika konteks menyediakan topik. Tidak ada pemetaan intent-ke-kalimat dan tidak ada akses ke Knowledge Base. Pengujian Chatbot tetap memverifikasi pertanyaan tanpa fakta tidak dijawab dengan fakta rekaan.

GitHub Actions untuk commit `3c5e427afd12d438bfbcd07eef6fa224ebe4effb`, workflow run [46612274833](https://github.com/bronagerona/NLP-Chat/actions/runs/46612274833), **completed / success**: validasi kamus lulus dan **308 test lulus, 0 gagal**. Kamus tetap 550 lema. Subpekerjaan kontrak generator dicentang; verifikasi komposisional Tahap 18.5 masih terbuka untuk pengujian lanjutan pada variasi frame dan integrasi.


## Penutupan ruang lingkup Tahap 18 (1 Desember 2026)

Seluruh pekerjaan utama Tahap 18 pada checklist telah dituntaskan untuk ruang lingkup yang dipilih berdasarkan audit: audit pipeline 550 lema, pola pertanyaan tambahan termasuk `berapa`, penguatan resolusi pronomina dan kesinambungan topik, perluasan korpus menjadi sembilan sesi/22 giliran, verifikasi kontrak komposisional generator, serta sinkronisasi dokumentasi. Tahap 18 tidak membuat rilis atau tag versi.

CI kode terakhir untuk generator: workflow run [46612274833](https://github.com/bronagerona/NLP-Chat/actions/runs/46612274833), **completed / success**, **308 test lulus, 0 gagal**. CI dokumentasi checklist dan rekap terakhir: [46612371497](https://github.com/bronagerona/NLP-Chat/actions/runs/46612371497) dan [46612380921](https://github.com/bronagerona/NLP-Chat/actions/runs/46612380921), keduanya **completed / success**. Validasi kamus tetap lulus dan jumlah kamus tetap 550 lema.

Penutupan ini hanya menyatakan bahwa butir pengembangan terpilih pada Tahap 18 telah diimplementasikan dan diuji. Ini **bukan** klaim percakapan bebas tanpa batas atau kesiapan rilis. Batas yang masih berlaku antara lain cakupan morfologi/parser eksplisit, verba yang belum terklasifikasi, resolusi objek pronominal, pertanyaan eliptis tanpa frame semantik, dan pengetahuan faktual yang tidak tersedia dari pipeline.


## Tahap 19 — Audit verba yang belum terklasifikasi valensinya (1 Desember 2026)

Audit ulang terhadap `data/kamus.json` dan daftar valensi di `src/parser.py` mengonfirmasi **36 lema verba** yang belum masuk klasifikasi transitif/ambitransitif, intransitif, atau aturan khusus `jadi`. Daftar lengkap dan status kandidat dicatat dalam `docs/AUDIT_VALENSI_VERBA_TAHAP_19.md`.

Hasil audit membagi kandidat menjadi 17 verba dengan kemungkinan objek nomina yang relatif jelas untuk batch awal, dua kandidat intransitif, satu pola eksistensial khusus (`ada`), serta 16 lema yang memerlukan analisis makna ganda, modalitas, atau komplemen lebih lanjut. Status tersebut masih berupa kandidat; tidak ada lemma yang otomatis ditambahkan ke daftar Parser. Tidak ada perubahan pada kamus 550 lema, parser, atau aturan NLP dalam audit ini.

Checklist audit Tahap 19 dicentang. Pekerjaan berikutnya adalah menguji kandidat Batch A dengan contoh positif/negatif dan hanya mengklasifikasikan lema yang terbukti oleh test pipeline.


## Tahap 19 — Verifikasi valensi Batch A1

- Menambahkan `buru`, `buang`, `gulung`, `hapus`, dan `hubung` ke daftar verba yang menerima objek di Parser setelah uji pipeline bentuk berimbuhan.
- Uji positif S-P-O, S-P tanpa objek, dan kontrol objek unknown untuk kelima lema; S-P tidak dianggap bukti ambitransitif karena pola itu tersedia secara umum.
- `hirup` ditunda karena nomina objek yang sesuai belum tersedia dalam kamus.
- Kamus tetap 550 lema dan tidak diubah.
- GitHub Actions run [46614765296](https://github.com/bronagerona/NLP-Chat/actions/runs/46614765296) sukses: 309 test, 0 gagal.
- Status Tahap 19: Batch A1 selesai; Batch A2, A3, dan penutupan verifikasi Batch A masih terbuka. Tidak ada rilis/tag.


## Tahap 19 — Verifikasi valensi Batch A selesai

- Batch A2: `ketik`, `kejar`, `lipat`, `panjat`, `periksa`, dan `rancang` lulus uji penerimaan objek S-P-O; empat bentuk berimbuhan turut dipetakan dengan benar.
- Batch A3: `susul`, `tukar`, `ucap`, `unduh`, dan `unggah` lulus uji pipeline melalui bentuk berimbuhan.
- Bersama Batch A1, 16 dari 17 kandidat ditambahkan ke daftar verba yang dapat menerima O. `hirup` ditunda karena belum ada nomina objek yang sesuai dalam kamus.
- Seluruh kandidat diuji dengan objek unknown sebagai kontrol negatif; tidak ada O yang dibentuk dari token unknown. Pola S-P yang diterima parser tidak dianggap bukti ambitransitif.
- Setelah Batch A: 132 verba transitif/ambitransitif yang dapat menerima O, 24 intransitif, satu pola khusus `jadi`, dan 20 belum terklasifikasi. Kamus tetap 550 lema tanpa perubahan.
- GitHub Actions run [46615034517](https://github.com/bronagerona/NLP-Chat/actions/runs/46615034517) sukses: 311 test, 0 gagal.
- Tahap 19 belum selesai; kandidat intransitif dan kelompok valensi/komplemen ambigu masih menunggu audit lanjutan. Tidak ada rilis/tag.


## Tahap 19 — Audit Batch B dan batas valensi turunan

- `terbang`: bentuk dasar `Dia terbang.` lulus S-P; `menerbangkan` dipetakan ke lemma `terbang` dengan `-kan`, tetapi objek belum didukung. Ditunda dari daftar intransitif sederhana.
- `jumpa`: `berjumpa dengan teman` lulus S-P-K; `jumpa teman` belum didukung sebagai S-P-O. Ditunda karena variasi valensi belum dipisahkan.
- Tidak ada perubahan pada daftar valensi Parser atau kamus dalam Batch B.
- Test diagnostik lulus: CI run [46615365929](https://github.com/bronagerona/NLP-Chat/actions/runs/46615365929), 312 test. Run awal [46615292706](https://github.com/bronagerona/NLP-Chat/actions/runs/46615292706) gagal karena ekspektasi test terlalu ketat terhadap label imbuhan gabungan; diperbaiki tanpa mengubah analyzer.
- Pekerjaan berikutnya dicatat terpisah: audit perubahan valensi akibat derivasi imbuhan.


## Tahap 19 — Implementasi valensi berbasis bentuk turunan

- `terbang` dasar ditambahkan ke daftar intransitif; bentuk `-kan` seperti `menerbangkan` menerima O dan bentuk pasif `diterbangkan oleh ...` dikenali S-P-A.
- `jumpa` dasar ditambahkan ke daftar yang menerima O; bentuk `berjumpa` dibatasi pada konstruksi tanpa O langsung dan dapat memakai K preposisional.
- Uji positif/negatif mencakup bentuk dasar, bentuk turunan aktif, pasif, serta penolakan O langsung pada `berjumpa`.
- CI run [46615718845](https://github.com/bronagerona/NLP-Chat/actions/runs/46615718845) sukses: 312 test, 0 gagal. Run parser sebelumnya [46615711476](https://github.com/bronagerona/NLP-Chat/actions/runs/46615711476) gagal sementara karena pengujian lama masih mengharapkan perilaku sebelum implementasi; commit test berikutnya memperbarui ekspektasi dan lulus.
- Status valensi: 133 transitif/ambitransitif yang menerima O, 25 intransitif, satu pola khusus `jadi`, 18 belum terklasifikasi. Kamus 550 lema tidak berubah.


## Tahap 19 — Batch C1 selesai

- `ada`: konstruksi eksistensial `ada + FN (+ K)` menghasilkan P-S/P-S-K; tidak disamakan dengan S-P-O.
- `naik` dan `turun`: bentuk dasar S-P dan S-P-K lulus. `naik/turun tangga` tetap sebagian; frasa jalur belum diperlakukan sebagai objek langsung.
- `tinggal` dan `selesai`: bentuk dasar intransitif; bentuk turunan `-kan` `meninggalkan`/`menyelesaikan` menerima O; pasif `ditinggalkan`/`diselesaikan` dengan agen eksplisit lulus.
- `dapat`: bentuk makna memperoleh menerima objek (`dapat uang`, `mendapat uang`); konstruksi modal `dapat + verba` belum didukung dan tidak salah dibaca sebagai O.
- Koreksi kontrol negatif: S-P memang diterima parser secara umum; pengujian negatif menggunakan objek unknown dan memastikan O tidak terbentuk.
- CI run [46617550385](https://github.com/bronagerona/NLP-Chat/actions/runs/46617550385) sukses: 316 test, 0 gagal.
- Hitungan setelah C1: 134 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), dan 12 belum terklasifikasi. Kamus tetap 550 lema.
- Tahap 19 belum selesai; Batch C2, C3, dan C4 masih menunggu.


## Tahap 19 — Batch C2 selesai

- `pikir`: `Aku pikir masalah.` dan `Aku memikirkan masalah.` lulus S-P-O.
- `harap`: `Aku harap uang.` dan `Aku mengharapkan uang.` lulus S-P-O.
- `mohon`: `Aku mohon uang.` lulus S-P-O; `Mohon tunggu!` tetap dikenali sebagai perintah jenis permohonan.
- `bilang`: `Aku bilang nama.` lulus S-P-O.
- Klausa isi setelah `bahwa` pada `pikir`, `harap`, dan `bilang` tetap sebagian, tidak dipaksakan menjadi objek nominal. Kontrol unknown `xyz` juga tidak membentuk O.
- Contoh awal dengan `bantuan` tidak valid untuk uji kamus karena lema itu tidak tersedia; diganti `uang` tanpa mengubah kamus.
- CI run [46617997843](https://github.com/bronagerona/NLP-Chat/actions/runs/46617997843) sukses: 318 test, 0 gagal.
- Hitungan setelah C2: 138 verba dapat menerima O, 29 intransitif, dua konstruksi khusus (`jadi`, `ada`), dan 8 belum terklasifikasi. Kamus tetap 550 lema.


## Koreksi tabel rekap setelah Tahap 19 Batch C2 (1 Desember 2026)

Tabel utama sebelumnya tertinggal pada snapshot 278 test dan hanya merinci tahap sampai Tahap 17, meskipun catatan naratif Tahap 18 dan Tahap 19 telah ditambahkan. Koreksi ini memperbarui snapshot, pembagian per tahap, daftar seluruh 19 file pengujian, dan penjumlahan total. Hitungan ulang definisi `def test_*` menghasilkan 318 test method. Tambahan Tahap 18 (30 method) dan Tahap 19 (10 method) dipisahkan dari alokasi historis agar tidak ada penghitungan ganda.

Verifikasi GitHub Actions pada commit koreksi rekap `f2ec5bfe2221febfaf4f9154f84167860cef486b`, workflow run [46619464944](https://github.com/bronagerona/NLP-Chat/actions/runs/46619464944), berstatus **completed / success**: validasi kamus lulus, **318 test lulus, 0 gagal**. Perubahan koreksi hanya menyentuh dokumentasi; kamus, kode NLP, dan file test tidak diubah.


## Pembaruan rekap setelah Tahap 19 Batch C4

- CI kode commit `949461da1e1443bb21c961980d5af3be5408840b`, workflow run [46622075571](https://github.com/bronagerona/NLP-Chat/actions/runs/46622075571): validasi kamus lulus, **326 test lulus, 0 gagal**.
- Penambahan tiga test method pada `tests/test_parser.py` untuk `hirup`: dua pola positif, satu kontrol unknown, dan satu kontrol S-P tanpa objek dikemas dalam tiga method.
- Jumlah file pengujian tetap 19; total method naik dari 318 menjadi 323.
- Alokasi Tahap 19 naik dari 15 menjadi 18 test method. Tidak ada perubahan pada kamus.


## Pembaruan rekap setelah Tahap 19 Batch C4

- CI kode commit `949461da1e1443bb21c961980d5af3be5408840b`, workflow run [46622075571](https://github.com/bronagerona/NLP-Chat/actions/runs/46622075571): validasi kamus lulus, **326 test lulus, 0 gagal**.
- Tiga test method ditambahkan pada `tests/test_parser.py`; jumlah file pengujian tetap 19.
- Snapshot total naik dari 323 menjadi 326 test method; alokasi Tahap 19 menjadi 18.
- `hirup` terbukti menerima objek `angin`, termasuk bentuk turunan `menghirup`; kontrol unknown tidak membentuk O.
- Kamus tetap 550 lema; tidak ada perubahan POS.
