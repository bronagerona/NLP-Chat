# Spesifikasi Awal Grammar Rules

## Tujuan dan batas tahap

Grammar Rules menentukan apakah urutan token membentuk pola kalimat yang didukung dan memberi fungsi sintaksis pada unsur kalimat. Modul ini bekerja setelah Tokenizer, Normalizer, Lexical Analyzer, dan Morphological Analyzer.

Grammar tidak menambah kosakata dan tidak mengubah POS di kamus. Kata berimbuhan hanya boleh dipakai jika Morphological Analyzer telah memetakannya ke lemma yang benar-benar tersedia di kamus. Token dengan POS `unknown` tidak boleh diam-diam dianggap sebagai kategori tertentu.

Dokumen ini menetapkan fondasi pola kalimat deklaratif sederhana. Aturan pertanyaan, perintah, negasi, dan hubungan antarklausa akan ditetapkan pada bagian lanjutan sebelum implementasi parser.

## 1. Fungsi sintaksis

| Simbol | Nama | Fungsi |
|---|---|---|
| S | Subjek | Unsur yang menjadi pokok pembicaraan atau yang diterangkan predikat. |
| P | Predikat | Unsur yang menyatakan tindakan, keadaan, atau sifat subjek. |
| O | Objek | Unsur yang melengkapi predikat verbal transitif dan menjadi sasaran tindakan. |
| Pel | Pelengkap | Unsur yang melengkapi predikat tetapi tidak diperlakukan sebagai objek dalam pola yang ditetapkan. |
| K | Keterangan | Unsur tambahan yang menerangkan waktu, tempat, cara, tujuan, sebab, atau keadaan lain. |

Satu kalimat tidak harus memiliki kelima fungsi tersebut. S dan P merupakan inti pola kalimat yang ditargetkan; O, Pel, dan K muncul sesuai kebutuhan pola.

## 2. Kategori POS sebagai petunjuk, bukan keputusan sintaksis tunggal

POS dari kamus memberi petunjuk awal, tetapi tidak otomatis menentukan fungsi sintaksis. Fungsi akhir ditentukan oleh posisi unsur dan pola yang cocok.

- Kandidat S: frasa berinti `nomina` atau `pronomina`.
- Kandidat P: pada cakupan awal, kata/frasa berinti `verba` atau `adjektiva`.
- Kandidat O: frasa berinti `nomina` atau `pronomina` setelah predikat verbal yang dipakai secara transitif dalam pola yang didukung.
- Kandidat Pel: frasa yang melengkapi predikat pada pola tertentu, misalnya nomina setelah verba `jadi` dalam pola S-P-Pel.
- Kandidat K: adverbia atau frasa preposisional; penentuan jenis keterangannya mengikuti unsur yang tersedia dan pola yang telah ditetapkan.

Konjungsi, numeralia, penunjuk, partikel, dan kata tanya tidak otomatis menjadi S/P/O/Pel/K. Fungsinya akan diatur pada cakupan grammar berikutnya. Penunjuk yang mengikuti nomina dapat menjadi bagian dari frasa nominal, misalnya `buku itu`.

## 3. Pola kalimat dasar

Pola awal yang ditargetkan:

| Pola | Susunan | Contoh dari lema kamus |
|---|---|---|
| S-P | Subjek + Predikat | `Aku tidur.` |
| S-P-O | Subjek + Predikat + Objek | `Aku baca buku.` |
| S-P-K | Subjek + Predikat + Keterangan | `Dia pergi sekarang.` |
| S-P-Pel | Subjek + Predikat + Pelengkap | `Dia jadi guru.` |
| S-P-O-K | Subjek + Predikat + Objek + Keterangan | `Aku bawa buku ke rumah.` |
| S-P (predikat adjektiva) | Subjek + Predikat sifat | `Buku itu bagus.` |

Contoh di atas menggunakan kata yang tersedia sebagai lema dalam kamus. Tanda baca akhir kalimat bukan bagian dari fungsi S/P/O/Pel/K.

## 4. Urutan dan batas pengenalan awal

1. Pola deklaratif sederhana dibaca dari kiri ke kanan.
2. S berada sebelum P pada pola dasar yang ditargetkan.
3. O mengikuti P pada pola S-P-O; O tidak ditetapkan hanya karena sebuah nomina muncul setelah verba. Predikat harus digunakan dalam pola transitif yang didukung.
4. Pel hanya diberikan pada pola yang secara eksplisit menetapkannya; jangan menyamakan semua nomina setelah verba sebagai Pel atau O.
5. K dapat muncul setelah unsur inti dan dikenali dari adverbia atau frasa preposisional yang polanya telah ditentukan.
6. Frasa preposisional seperti `ke rumah` terdiri dari preposisi dan frasa nominal; frasa tersebut dianalisis sebagai satu unsur K pada pola yang sesuai.
7. Urutan lain, elipsis, inversi, klausa bertingkat, dan kalimat dengan lebih dari satu analisis yang belum dapat dibedakan berada di luar cakupan awal dan tidak boleh dipaksakan cocok.

## 5. Contoh batas awal

Contoh yang sesuai dengan pola dasar:
- `Aku tidur.` — S-P.
- `Aku baca buku.` — S-P-O.
- `Dia pergi sekarang.` — S-P-K.
- `Dia jadi guru.` — S-P-Pel.
- `Buku itu bagus.` — S-P.

Contoh yang belum menjadi target pola dasar pada tahap ini:
- `Tidur aku.` — urutan terbalik/inversi belum ditetapkan.
- `Aku buku.` — tidak memiliki predikat yang dikenali dalam pola awal.
- `Aku baca.` — dapat menjadi kalimat dengan objek tersirat dalam percakapan, tetapi elipsis/objek implisit belum ditetapkan sebagai aturan.
- `Aku baca mayur.` — `mayur` tidak ada di kamus dan tidak boleh diberi POS atau fungsi sintaksis berdasarkan tebakan.

## 6. Prinsip implementasi berikutnya

- Grammar Rules tidak mengubah hasil POS dari kamus.
- Grammar Rules menggunakan lemma dan POS hasil analisis sebelumnya.
- Pengenalan pola harus menjelaskan bagian yang cocok dan bagian yang gagal.
- Jika ada token `unknown` pada posisi yang diperlukan, hasil tidak boleh dinyatakan sebagai kecocokan penuh.
- Contoh uji harus memakai lema kamus atau bentuk berimbuhan yang sudah terbukti dikenali Morphological Analyzer.
- Korpus kalimat uji disimpan terpisah dari `data/kamus.json`.

## Status

Dokumen ini menetapkan definisi S, P, O, Pel, K, kategori POS sebagai petunjuk, pola kalimat dasar, dan batas urutan awal. Ini adalah spesifikasi desain; belum berarti Grammar Rules atau Parser sudah diimplementasikan.
