# Audit Kegagalan Parser pada Korpus v2

## Tujuan dan batas

Audit baca-saja atas Parser saat ini terhadap seluruh korpus `tests/data/percakapan_bebas.json` (9 sesi, 22 giliran), lalu pemetaan cakupan pola sintaksis prioritas. Audit ini tidak mengubah Parser, Morphological Analyzer, kamus, atau KB/Retrieval.

Sumber:
- Korpus percakapan: `tests/data/percakapan_bebas.json`.
- Anotasi: `tests/data/anotasi_gold_v2.json` (22 record, tetap draf).
- Implementasi: `src/parser.py`.
- Spesifikasi: `docs/GRAMMAR_RULES.md` dan `docs/PARSER.md`.
- Tes unit Parser: `tests/test_parser.py`.
- Replay aktual: `tests/data/hasil_audit_parser_korpus_v2.json`.

## Metode dan hasil replay

Parser dijalankan langsung dengan `parse_teks` terhadap setiap giliran, bukan mengambil status Chatbot/Semantic Interpreter sebagai pengganti status Parser. Setiap keluaran menyimpan status, pola, jenis kalimat, unsur, alasan, ID sesi/giliran, serta apakah struktur record tersebut sebelumnya telah diverifikasi melalui tes Parser.

- Total: 22/22 giliran pada 9/9 sesi.
- Status Parser aktual cocok dengan label status pada korpus: 22/22.
- Hasil aktual: 20 `cocok`, 1 `sebagian`, 1 `tidak_cocok`.
- Struktur Parser pada anotasi gold hanya diverifikasi rinci untuk 6 record. Enam record itu terdiri dari empat contoh `cocok` pola S-P/S-P-O, satu kontrol OOV `sebagian`, dan satu contoh S-P. Enam ini bukan enam pola sintaksis yang berbeda.
- Enam belas record lain berlabel korpus `cocok`/tidak cocok, tetapi tidak memiliki verifikasi struktur Parser rinci pada anotasi gold. Replay ini memperlihatkan keluaran aktualnya, namun label korpus tidak diperlakukan sebagai gold struktur atau bukti akurasi sintaksis.

## Inventaris 22 giliran

| ID | Input | Status aktual | Pola/jenis | Catatan |
|---|---|---|---|---|
| gold_001 | Anak makan. | cocok | S-P / deklaratif | Struktur gold terverifikasi |
| gold_007 | Di rumah dia tidur. | cocok | K-S-P / deklaratif | Keterangan preposisional di depan |
| gold_002 | Aku baca buku. | cocok | S-P-O / deklaratif | Struktur gold terverifikasi |
| gold_008 | Kamu baca apa? | cocok | S-P-O / pertanyaan_objek | Objek berupa kata tanya |
| gold_009 | Aku makan nasi. | cocok | S-P-O / deklaratif | Objek nominal |
| gold_003 | Aku tidak minum air. | cocok | S-P-O / deklaratif | Negasi berada dalam P; struktur gold terverifikasi |
| gold_010 | Aku tidak makan, tetapi dia tidur. | cocok | MAJEMUK / majemuk_setara | Dua klausa; relasi pertentangan |
| gold_011 | Tolong baca buku! | cocok | P-O / permintaan | Perintah dengan penanda permintaan |
| gold_004 | Aku makan mayur. | sebagian | — | Token `mayur` OOV; bukan bukti kegagalan aturan sintaksis |
| gold_012 | Anak makan nasi. | cocok | S-P-O / deklaratif | Objek nominal |
| gold_013 | Aku setuju. | cocok | S-P / deklaratif | Predikat verba |
| gold_014 | Anak melihat ibu. | cocok | S-P-O / deklaratif | Verba berimbuhan dipetakan ke lihat |
| gold_006 | Dia tidur. | cocok | S-P / deklaratif | Struktur gold terverifikasi |
| gold_019 | Anak makan. | cocok | S-P / deklaratif | Pengulangan lintas sesi |
| gold_005 | Dia tidur. | cocok | S-P / deklaratif | Struktur gold terverifikasi |
| gold_015 | Dia datang. | cocok | S-P / deklaratif | Predikat intransitif |
| gold_020 | Anak makan. | cocok | S-P / deklaratif | Awal sesi dengan konteks baru |
| gold_016 | Terima kasih. | tidak_cocok | — | Fragmen/tanggapan sosial tidak memiliki pola Parser |
| gold_021 | Dia tidur. | cocok | S-P / deklaratif | Pronomina eksplisit; bukan elipsis sintaksis |
| gold_022 | Anak makan. | cocok | S-P / deklaratif | Awal sesi baru |
| gold_017 | Mengapa kamu tidur? | cocok | K-S-P / pertanyaan_alasan | Kata tanya alasan di depan |
| gold_018 | Kenapa kamu datang? | cocok | K-S-P / pertanyaan_alasan | Kata tanya alasan di depan |

Tidak ada contoh yang memperlihatkan Parser gagal pada struktur yang secara eksplisit diklaim cocok oleh aturan dan dites. Temuan paling jelas pada korpus adalah dua kasus di luar pola lengkap: token OOV `mayur` dan fragmen sosial `Terima kasih`.

## Matriks cakupan kategori

Status pada tabel membedakan bukti tes Parser dari bukti yang benar-benar muncul pada korpus percakapan. “Didukung terbatas” tidak berarti seluruh konstruksi bahasa Indonesia dalam kategori tersebut telah didukung.

| Kategori | Status implementasi | Bukti pada korpus percakapan | Batas/gap |
|---|---|---|---|
| Frasa nomina kompleks | Belum didukung secara umum | Objek/subjek nominal sederhana saja | `_frasa_nominal` menerima satu nomina/pronomina dan, terbatas, nomina + penunjuk. Tidak membentuk NP kompleks dengan beberapa pewatas/adjektiva/koordinasi. |
| Pewatas | Didukung terbatas | Tidak ada NP dengan penunjuk pada korpus | Tes `Buku itu bagus.` membuktikan penunjuk setelah nomina menjadi bagian NP. Pewatas lain dan kombinasi multi-pewatas belum terbukti. |
| Numeralia/kuantitas | Didukung terbatas | Tidak ada pertanyaan jumlah pada korpus | Parser mendukung `berapa + nomina` setelah verba transitif sebagai pertanyaan jumlah. Numeralia kardinal/ordinal umum dan NP numeralia belum terbukti didukung. |
| Preposisi/frasa preposisional | Didukung terbatas | `Di rumah dia tidur.` → K-S-P | Satu preposisi diikuti NP sederhana diterima sebagai K. Bentuk lebih kompleks, rangkaian PP, atau beberapa K belum didukung penuh. |
| Inversi/urutan tak kanonis | Didukung sangat terbatas | K-S-P pada `Di rumah dia tidur.` | Ini fronting keterangan, bukan inversi subjek-predikat secara umum. Kode juga punya P-S eksistensial `Ada buku.`, tetapi contoh itu berasal dari tes unit, bukan korpus percakapan. |
| Klausa majemuk setara | Didukung terbatas | `Aku tidak makan, tetapi dia tidur.` → MAJEMUK | Maksimal dua klausa sederhana dengan satu konjungsi yang dikenali. Korpus membuktikan `tetapi`; `dan`/`atau` dibuktikan oleh tes unit. |
| Klausa majemuk bertingkat | Didukung terbatas | Tidak ada contoh di korpus | Tes unit mendukung pola sebab dengan `karena` dan syarat `jika/kalau`; tidak ada bukti korpus. Klausa bersarang/bertingkat lebih dari satu tingkat belum didukung. |
| Pasif | Didukung terbatas | Tidak ada contoh pasif di korpus | Pola terbatas S-P-A: verba di- transitif dan agen eksplisit `oleh + NP`. Pasif tanpa agen menghasilkan sebagian; variasi pasif lain belum diklaim. |
| Pertanyaan | Didukung terbatas, dengan beberapa pola khusus | Pertanyaan objek `Kamu baca apa?` dan alasan `Mengapa/Kenapa ...?` | Tes unit juga mencakup siapa, kapan/bila, bagaimana, di/ke/dari mana, ya-tidak, dan berapa. Kata tanya di akhir selain pola objek/jumlah, inversi pertanyaan, dan elipsis belum didukung. |
| Elipsis | Belum didukung sebagai pola sintaksis | Tidak ada elipsis terverifikasi; `Dia tidur.` memiliki subjek pronomina eksplisit | Resolusi pronomina lintas giliran adalah tugas konteks/Dialog Manager, bukan bukti Parser menangani elipsis. Klausa dengan unsur terhapus belum didukung. |
| Fragmen/tanggapan sosial | Belum didukung secara umum | `Terima kasih.` → tidak_cocok | Parser berorientasi pada pola klausa; fragmen sosial tanpa S-P tidak dianalisis sebagai jenis ujaran tersendiri. |
| Token unknown/OOV | Penolakan konservatif didukung | `Aku makan mayur.` → sebagian | Parser tidak melewati token unknown dan melaporkan token tidak dikenal. Ini keterbatasan leksikal/morfologi, bukan kegagalan aturan sintaksis yang sudah didukung. |

## Klasifikasi temuan dan akar masalah

1. **OOV, bukan kegagalan sintaksis murni:** `mayur` tidak dikenali oleh analisis leksikal/morfologi. Parser dengan benar menghentikan analisis dan menghasilkan status `sebagian` dengan alasan `Token tidak dikenal: mayur.`. Tidak boleh memperbaikinya dengan menebak makna atau mengubah kamus dalam audit ini.
2. **Di luar cakupan grammar saat ini:** `Terima kasih.` tidak cocok dengan pola awal S-P, K-S-P, perintah, atau pola khusus lain. Ini gap penanganan fragmen/tanggapan sosial; bukan bukti Parser gagal pada klausa lengkap yang telah didukung.
3. **Tidak ada bukti kegagalan pada pola yang telah diuji di korpus:** 20 giliran menghasilkan struktur lengkap, termasuk K-S-P, pertanyaan objek/alasan, negasi, perintah, dan klausa majemuk.
4. **Keterbatasan anotasi:** 16 record belum diverifikasi struktur Parser rinci pada gold. Jangan menyebut 22/22 sebagai akurasi Parser; angka itu hanya kecocokan status aktual dengan label status korpus dan pemeriksaan replay.

## Urutan prioritas rekomendasi (belum menjadi pekerjaan implementasi)

1. Lengkapi verifikasi struktur Parser pada record korpus yang belum diverifikasi sebelum memakai korpus sebagai gold struktur.
2. Perluas korpus dengan contoh nyata frasa nominal/pewatas, numeralia, pasif, klausa bertingkat, pertanyaan yang belum ada, inversi, elipsis, dan fragmen; contoh positif harus memakai lema yang tersedia dalam kamus atau menandai OOV sebagai kontrol negatif.
3. Audit dan klasifikasikan temuan token unknown pada tugas morfologi/lexical terpisah; jangan menyamakan OOV dengan kegagalan grammar.
4. Setelah bukti korpus tersedia, perbaikan Parser/Morphology dilakukan sesuai antrean 6.2 dan 6.3, satu kelompok kasus per satu waktu.

## Bukti dan batas

- Replay langsung seluruh korpus: [GitHub Actions 46754878212](https://github.com/bronagerona/NLP-Chat/actions/runs/46754878212) — completed/success, 421 tes lulus, 0 gagal; validasi kamus sukses, 550 lema dan 12 POS.
- Artefak hasil Parser per giliran: `tests/data/hasil_audit_parser_korpus_v2.json`.
- Audit ini tidak mengubah `src/parser.py`, Morphological Analyzer, kamus 550 lema/12 POS, atau KB/Retrieval. Tidak ada pola baru yang diklaim terdukung hanya dari status korpus.

## Adendum setelah perbaikan fragmen sosial — 6.3.2

Temuan bahwa "Terima kasih." berada di luar cakupan Parser adalah benar pada saat audit 6.1 dilakukan. Pada 6.3.2, konstruksi tersebut kemudian dikenali secara eksplisit sebagai fragmen sosial, bukan klausa lengkap. Parser tidak menambahkan unsur S/P/O/K atau klausa rekaan; Semantic Interpreter dan Intent Recognition meneruskan fungsi ungkapan terima kasih. Pipeline tidak menghasilkan balasan karakter. Cakupan kemudian diperluas secara eksplisit ke pasangan terima/verba + kasih/nomina, interjeksi tunggal maaf dan permisi, serta frasa perpisahan sampai/preposisi + jumpa/verba dan selamat/interjeksi + tinggal/verba. Fungsi sosialnya dibedakan dan seluruhnya tetap berupa fragmen tanpa klausa. Perubahan ini tidak mengubah kamus atau KB/Retrieval.

Verifikasi akhir 6.3.2: [GitHub Actions 46763205083](https://github.com/bronagerona/NLP-Chat/actions/runs/46763205083) — completed/success, 431 tes lulus; validasi kamus 550 lemma/12 POS lulus.


Perluasan interjeksi tunggal pada 6.3.3 diverifikasi melalui [GitHub Actions 46763696318](https://github.com/bronagerona/NLP-Chat/actions/runs/46763696318) — completed/success, 431 tes lulus; validasi kamus tetap 550 lemma/12 POS.


Dua konstruksi perpisahan pada 6.3.4 diverifikasi melalui [GitHub Actions 46764138510](https://github.com/bronagerona/NLP-Chat/actions/runs/46764138510) — completed/success, 431 tes lulus; validasi kamus tetap 550 lemma/12 POS.

## Adendum cakupan frasa objek — 6.3.5

Audit 6.1 mencatat frasa nominal kompleks dan pewatas sebagai cakupan terbatas. Pada 6.3.5, Parser ditambah dukungan yang sengaja sempit untuk satu adjektiva setelah nomina hanya pada posisi objek setelah verba transitif. Kontrol "Buku bagus." memastikan predikat adjektiva tetap menjadi P; kontrol "Aku tidur baru." memastikan verba intransitif tidak memperoleh O; token unknown tetap menghentikan parse. Ini belum berarti frasa nominal kompleks secara umum telah didukung.

Verifikasi: [GitHub Actions 46764421382](https://github.com/bronagerona/NLP-Chat/actions/runs/46764421382) — completed/success, 438 tes lulus; validasi kamus tetap 550 lemma/12 POS.
