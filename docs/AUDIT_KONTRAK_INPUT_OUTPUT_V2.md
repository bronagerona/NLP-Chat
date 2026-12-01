# Audit Kontrak Input/Output Antar-Modul v2

Tanggal audit: 2026-12-02  
Cakupan: alur runtime dari Tokenizer sampai Response Generator, termasuk Chatbot dan antarmuka terminal.  
Metode: inspeksi kode aktual dan kontrak yang dipakai konsumen; tidak mengubah runtime.

## 1. Alur aktual

`Chatbot.kirim(teks)` menjalankan:

1. `parse_teks`: Tokenizer → Normalizer → Lexical Analyzer → Morphological Analyzer → Parser.
2. Semantic Interpreter menerima hasil Parser dan record kamus kanonis.
3. Intent Recognition menerima teks asli, hasil Parser, hasil semantik, dan nomor giliran. Modul ini melakukan tokenisasi/normalisasi ulang secara mandiri.
4. Dialog Manager menerima konteks sesi, teks, hasil semantik, dan label intent.
5. Response Generator menerima hasil intent, semantik, dialog, dan indeks variasi realisasi.
6. Chatbot mengembalikan ringkasan hasil; antarmuka terminal menampilkan respons atau metadata fragmen sosial.

`main.analisis` adalah jalur diagnostik terpisah yang berhenti setelah Morphological Analyzer; jalur ini bukan pengganti pipeline Chatbot sampai Response Generator.

## 2. Kontrak modul

| Modul | Input utama | Output utama | Validasi/error yang terlihat |
|---|---|---|---|
| Tokenizer | `str` | `list[str]` token asli | TypeError bila input bukan string |
| Normalizer | Sequence token asli | `list[str]` token normal | Menolak string/bytes sebagai sequence; setiap token harus string |
| Lexical Analyzer | token asli, token normal, Mapping lemma→POS | list record token: `kata`, `token_normal`, `lemma`, `pos`, `status` | TypeError untuk token/map salah; ValueError bila panjang pasangan token berbeda |
| Morphological Analyzer | list hasil leksikal, Mapping lemma→POS | record token diperkaya: `lemma`, `pos`, `status_morfologi`, `jenis_morfologi`, `imbuhan` | TypeError untuk sequence/map/item bukan Mapping; token tak dikenal menjadi lemma null/POS unknown |
| Parser | sequence record morfologi | Mapping `status`, `pola`, `jenis_kalimat`, `unsur`, `alasan`; kadang `klausa`, `suara`, `bukti_leksikal` | Status: cocok/sebagian/tidak_cocok; validasi luar memastikan sequence dan item Mapping |
| Semantic Interpreter | Mapping hasil Parser + record kamus | Mapping `status`, `jenis_kalimat`, `makna`, `alasan` | Status: lengkap/sebagian/tidak_tersedia; validasi status dan bentuk luar Parser |
| Intent Recognition | teks, hasil Parser opsional, hasil semantik opsional, giliran | Mapping `status`, `intent`, `bukti`, `alasan` | TypeError untuk teks/map salah; ValueError untuk nomor giliran tidak valid |
| Dialog Manager | konteks, teks, hasil semantik opsional, intent opsional | konteks baru, giliran, status, makna, referen terselesaikan, topik, konteks terkait | Status: konteks_diperbarui/konteks_diperbarui_tanpa_makna/perlu_klarifikasi |
| Response Generator | hasil intent, semantik opsional, dialog opsional, variasi 0/1 | `status`, `intent`, `fungsi_ujaran`, `respons`, `alasan` | Validasi Mapping dan status luar; variasi wajib integer 0 atau 1 |
| Chatbot | teks string, variasi realisasi | respons, status, intent, fungsi ujaran, status Parser/semantik, giliran | TypeError untuk teks non-string; variasi divalidasi Response Generator |
| Chat Interface | Chatbot + fungsi I/O | keluaran terminal | Menangkap TypeError, ValueError, dan KeyError; tidak menangkap semua jenis exception |

## 3. Peta status — jangan disatukan menjadi satu label

- Lexical Analyzer: `ditemukan`, `tidak_ditemukan`, `bukan_kata`.
- Morphological Analyzer: `status_morfologi` dengan nilai `ditemukan`, `tidak_ditemukan`, `bukan_kata`; `jenis_morfologi` menjelaskan kata dasar/berimbuhan/berklitik/unknown/tanda baca.
- Parser: `cocok`, `sebagian`, `tidak_cocok`.
- Semantic Interpreter: `lengkap`, `sebagian`, `tidak_tersedia`.
- Intent Recognition: `status` dikenali/unknown, terpisah dari label `intent` seperti pertanyaan, permintaan, sapaan, fragmen_sosial.
- Dialog Manager: `konteks_diperbarui`, `konteks_diperbarui_tanpa_makna`, `perlu_klarifikasi`.
- Response Generator: `dihasilkan`, `perlu_klarifikasi`, `dikenali_tanpa_respons`.
- Chatbot untuk input kosong mengembalikan `input_kosong`.

Nama status yang berbeda antarlapisan tidak otomatis merupakan bug: tiap status menjawab pertanyaan berbeda. Kontrak harus menyebutkan lapisan asalnya; jangan menyamakan `tidak_ditemukan` leksikal dengan `tidak_tersedia` semantik.

## 4. Dependensi field yang teramati

- Parser membaca `kata`, `lemma`, `pos`, `status_morfologi`, dan `imbuhan` dari Morphological Analyzer. Field `status` dari Lexical Analyzer tetap ikut terbawa tetapi bukan status utama yang dipakai Parser.
- Semantic Interpreter membaca status/jenis Parser, unsur berlabel fungsi, lemma/POS/kata, dan struktur klausa. Untuk makna kata, ia memerlukan record kamus dengan pasangan lemma/POS yang cocok dan field `makna` string.
- Intent Recognition membaca `jenis_kalimat`, `makna.jenis`, `makna.fungsi_sosial`, `makna.bukti_lemma`, dan predikat semantik; ia juga membaca teks mentah serta nomor giliran.
- Dialog Manager membaca `status` dan `makna` semantik, khususnya peran pelaku/objek/predikat beserta jenis, lemma, kata, status rujukan, dan makna.
- Response Generator membaca label intent dan status semantik/dialog, lalu makna dengan peran, predikat, negasi, keterangan, hubungan antarklausa, fungsi sosial, serta konteks terkait.
- Record kamus kanonis memiliki tepat lemma/POS/makna. Pipeline Parser memakai proyeksi lemma→POS; Semantic Interpreter memakai record lemma→record. Makna tidak digunakan sebagai inventaris token.

## 5. Temuan audit

### P1 — Envelope hasil Chatbot tidak konsisten untuk input kosong

Pada teks kosong/whitespace, `Chatbot.kirim` mengembalikan hanya `respons` dan `status=input_kosong`. Jalur normal mengembalikan tujuh field: respons, status, intent, fungsi_ujaran, parser, semantik, giliran. Konsumen game harus membuat cabang khusus atau berisiko mengakses field yang tidak ada.

### P1 — Frame terstruktur tidak diekspos oleh hasil Chatbot

Chatbot menghitung hasil Parser, Semantic Interpreter, Intent Recognition, dan Dialog Manager, tetapi hasil publik `kirim` hanya mengembalikan status ringkas. Frame semantik, unsur Parser, alasan, state konteks terkait, dan referen yang terselesaikan tidak dikembalikan. Game yang perlu menerapkan makna ke world state belum memiliki envelope publik yang stabil untuk mengonsumsi frame tersebut; mengakses `bot.konteks` saja tidak menggantikan frame semantik.

### P1 — Dua proyeksi kamus dimuat secara terpisah

`Chatbot.__init__` memuat record kamus untuk semantik dan memuat proyeksi lemma→POS melalui pemanggilan loader kedua. Keduanya berasal dari file yang sama, tetapi dibaca terpisah. Jika file berubah di antara pembacaan, atau caller menyuntikkan `kamus` custom, Parser dan Semantic Interpreter dapat memakai snapshot berbeda. Injeksi kamus custom tidak sekaligus mengubah `record_kamus`.

### P2 — Validasi nested schema belum seragam

Sebagian besar modul memvalidasi tipe Mapping/Sequence pada batas luar, tetapi tidak seluruh kontrak nested. Contoh: Parser memeriksa setiap token adalah Mapping tetapi tidak memvalidasi seluruh field dan keselarasan panjang lemma/POS/kata; Semantic Interpreter memeriksa status/unsur/klausa luar tetapi helper mengasumsikan bentuk unsur; Dialog Manager memeriksa giliran/riwayat tetapi tidak seluruh struktur referen dan peran; Response Generator memeriksa status luar tetapi tidak seluruh field frame.

### P2 — Panjang lemma dan POS dapat terpotong diam-diam

`_makna_untuk_lemmas` memakai `zip(lemmas, poses)`. Bila panjang kedua list berbeda akibat record malformed, pasangan di luar panjang terpendek diabaikan tanpa error eksplisit. Parser saat ini membangun list sejajar, tetapi kontrak batas modul belum menegakkan invariant tersebut.

### P2 — Salinan frame Dialog Manager bersifat dangkal

`_salin_makna` menyalin dictionary satu tingkat dan list berisi dictionary satu tingkat. Struktur bertingkat lebih dalam, misalnya hubungan antarklausa yang memuat makna klausa, masih dapat berbagi objek dengan input asal. Belum ada kontrak immutable/deep-copy yang dinyatakan.

### P2 — Tokenisasi dilakukan dua kali

Parser menjalankan Tokenizer/Normalizer melalui `parse_teks`; Intent Recognition kemudian melakukan tokenisasi/normalisasi ulang dari teks asli. Keduanya memakai modul yang sama sehingga konsisten saat ini, tetapi menambah pekerjaan dan membuat kontrak aliran token tidak eksplisit.

### P3 — Batas exception antarmuka terminal terbatas

Chat Interface menangkap TypeError, ValueError, dan KeyError. Exception lain dapat keluar dari loop. Loader kamus membungkus OSError/JSONDecodeError sebagai KesalahanKamusKanonis (turunan ValueError), tetapi tidak semua exception internal otomatis termasuk tiga jenis yang ditangkap.

## 6. Prioritas tindak lanjut

1. Definisikan satu envelope hasil Chatbot yang konsisten untuk input kosong, normal, parsial, dan fragmen sosial; pisahkan status pemrosesan dari respons karakter.
2. Rancang akses hasil terstruktur untuk integrasi game: frame semantik, fungsi ujaran, status ketidakpastian, dan perubahan konteks yang aman diekspos tanpa membocorkan objek internal mutable.
3. Pastikan satu snapshot record kamus menjadi sumber proyeksi lemma/POS dan makna, termasuk perilaku ketika kamus custom diinjeksi.
4. Tegakkan validasi nested dan invariant panjang lemma/POS/kata pada batas modul.
5. Tentukan kebijakan salin/immutability untuk frame yang disimpan Dialog Manager.
6. Evaluasi kebutuhan berbagi token hasil Tokenizer/Normalizer dengan Intent Recognition; jangan mengoptimasi sebelum manfaat dan kontraknya jelas.
7. Dokumentasikan exception yang boleh keluar dari Chatbot dan yang harus ditangani antarmuka.

## 7. Batas audit

Audit ini tidak mengubah kode runtime, kamus, KB/Retrieval, atau format percakapan. Tidak ada klaim bahwa semua temuan harus langsung diperbaiki; tindak lanjut harus masuk antrean checklist dengan tes penerimaan sebelum implementasi. Kamus tetap 550 lemma/12 POS.
