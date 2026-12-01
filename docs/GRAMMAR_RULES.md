# Spesifikasi Grammar Rules

## Tujuan dan batas tahap

Grammar Rules menetapkan pola sintaksis yang didukung dan fungsi unsur kalimat. Modul ini bekerja setelah Tokenizer, Normalizer, Lexical Analyzer, dan Morphological Analyzer.

Grammar tidak menambah kosakata dan tidak mengubah POS kamus. Setiap contoh di dokumen ini hanya memakai lema yang tersedia dalam `data/kamus.json`. Token yang berstatus `unknown` tidak boleh diberi fungsi sintaksis berdasarkan tebakan.

Dokumen ini adalah spesifikasi aturan. Implementasi Parser tersedia secara bertahap; cakupan yang telah diterapkan dicatat di `docs/PARSER.md`.

## 1. Fungsi sintaksis

| Simbol | Nama | Fungsi |
|---|---|---|
| S | Subjek | Unsur yang menjadi pokok pembicaraan atau yang diterangkan predikat. |
| P | Predikat | Unsur yang menyatakan tindakan, keadaan, atau sifat subjek. |
| O | Objek | Unsur yang melengkapi predikat verbal transitif dan menjadi sasaran tindakan. |
| Pel | Pelengkap | Unsur yang melengkapi predikat pada pola tertentu dan tidak diperlakukan sebagai objek. |
| K | Keterangan | Unsur yang menerangkan waktu, tempat, cara, tujuan, sebab, atau keadaan lain. |

S dan P merupakan inti pola dasar. O, Pel, dan K muncul sesuai kebutuhan pola.

## 2. POS sebagai petunjuk

POS dari kamus merupakan petunjuk awal, bukan penentu tunggal fungsi sintaksis.

- Kandidat S: frasa berinti `nomina` atau `pronomina`.
- Kandidat P: pada cakupan awal, kata/frasa berinti `verba` atau `adjektiva`.
- Kandidat O: frasa berinti `nomina` atau `pronomina` setelah predikat verbal yang digunakan secara transitif dalam pola yang didukung.
- Kandidat Pel: unsur pelengkap pada pola yang secara eksplisit menetapkannya, misalnya nomina setelah verba `jadi`.
- Kandidat K: adverbia atau frasa preposisional yang polanya telah ditentukan.
- Konjungsi, numeralia, penunjuk, partikel, interjeksi, dan kata tanya tidak otomatis menjadi S/P/O/Pel/K.

Penunjuk yang mengikuti nomina dapat menjadi bagian frasa nominal, misalnya `buku itu`.

## 3. Pola kalimat dasar

| Pola | Susunan | Contoh |
|---|---|---|
| S-P | Subjek + Predikat | `Aku tidur.` |
| S-P-O | Subjek + Predikat + Objek | `Aku baca buku.` |
| S-P-K | Subjek + Predikat + Keterangan | `Dia pergi sekarang.` |
| S-P-Pel | Subjek + Predikat + Pelengkap | `Dia jadi guru.` |
| S-P-O-K | Subjek + Predikat + Objek + Keterangan | `Aku bawa buku ke rumah.` |
| S-P (predikat adjektiva) | Subjek + Predikat sifat | `Buku itu bagus.` |

Frasa preposisional seperti `ke rumah` diperlakukan sebagai satu unsur K pada pola yang sesuai. Tanda baca akhir bukan bagian dari S/P/O/Pel/K.

## 4. Urutan dan batas pengenalan

1. Pola deklaratif dasar dibaca dari kiri ke kanan.
2. S mendahului P pada pola dasar yang ditargetkan.
3. O mengikuti P pada pola transitif yang didukung; nomina setelah verba tidak otomatis menjadi O.
4. Pel hanya diberikan pada pola yang secara eksplisit menetapkannya.
5. K dikenali dari adverbia atau frasa preposisional yang polanya telah ditentukan.
6. Inversi, elipsis, objek tersirat, klausa bertingkat kompleks, dan susunan ambigu belum dipaksakan cocok.
7. Contoh yang tidak didukung dalam dokumen ini berarti di luar cakupan sistem saat ini, bukan selalu tidak gramatikal dalam bahasa Indonesia.

## 4A. Valensi verba dan pengenalan objek

Objek hanya dikenali setelah verba yang secara eksplisit ditetapkan transitif oleh parser. POS `verba` saja tidak cukup untuk menyimpulkan bahwa nomina sesudahnya adalah objek.

Daftar transitif awal mencakup lema kamus seperti `baca`, `bawa`, `lihat`, `dengar`, `tulis`, `beli`, `jual`, `bayar`, `beri`, `ambil`, `taruh`, `buka`, `tutup`, `cari`, `buat`, `masak`, `makan`, `minum`, `terima`, `jawab`, `tunggu`, `kenal`, `ingat`, `lupa`, `coba`, `ganti`, `minta`, `tolak`, `punya`, `suka`, `cinta`, `benci`, `ajak`, `undang`, `panggil`, `tanya`, `ikut`, `sebut`, `catat`, `simpan`, `gosok`, `cicip`, `kunyah`, `telan`, `korek`, dan `bangun`. Beberapa verba bersifat ambitransitif: dapat muncul tanpa objek dan juga menerima objek, misalnya `makan`, `minum`, dan `bangun` (`Aku bangun.` / `Aku bangun rumah.`). Daftar operasional lengkap berada di `src/parser.py` dan hanya berisi lema yang tersedia dalam kamus.

Contoh pola yang didukung:
- `Aku baca buku.` — S-P-O.
- `Aku lihat buku.` — S-P-O.
- `Aku tulis nama.` — S-P-O.
- `Aku beli buku.` — S-P-O.
- `Aku ambil buku.` — S-P-O.
- `Aku buat kopi.` — S-P-O.

Verba intransitif yang secara eksplisit dikenali pada tahap ini antara lain `pergi`, `datang`, `pulang`, `tidur`, `duduk`, `lari`, `masuk`, `keluar`, `istirahat`, `tumbuh`, `menang`, `kalah`, `gagal`, `jalan`, `mandi`, `hidup`, `mati`, `belok`, `pindah`, `setuju`, `kembali`, `kumpul`, `bicara`, dan `tari`. Contohnya `Aku tidur.` (S-P) dan `Dia pergi sekarang.` (S-P-K). Nomina setelah verba tersebut tidak otomatis menjadi O.

Verba yang belum diklasifikasikan valensinya tidak diberi objek berdasarkan tebakan. Jika ada nomina tersisa setelah verba semacam itu, parser melaporkan kecocokan sebagian. Lema `nyanyi` belum diklasifikasikan karena contoh objek alaminya memerlukan `lagu`, yang tidak ada di kamus. Lema `main` juga belum diklasifikasikan: contoh umum `main bola` tidak dapat diuji karena `bola` tidak tersedia; bentuk turunan `mempermainkan orang` saja belum cukup untuk menetapkan valensi lema dasar. Pelengkap juga terpisah dari objek: pola `jadi + nomina` tetap dianalisis sebagai S-P-Pel, bukan S-P-O. Verba `pikir`, `mohon`, `harap`, dan `bilang` juga telah diuji menerima frasa nomina isi/objek pada contoh yang tersedia; klausa isi setelah `bahwa` tetap di luar cakupan dan tidak dipaksakan sebagai O.

Verba `percaya` dapat digunakan tanpa objek (`Aku percaya.`) maupun dengan objek nominal (`Aku percaya dia.`); pada cakupan parser ini, lemma tersebut ditandai transitif/ambitransitif.

Daftar valensi merupakan aturan sintaksis, bukan penambahan entri kamus atau daftar bentuk turunan. Penambahan verba ke daftar harus disertai contoh dan pengujian; kamus tetap menjadi sumber lema dan POS. Verba yang belum diklasifikasikan tetap tidak boleh menerima O otomatis. Pengujian otomatis memeriksa seluruh anggota daftar, memastikan semua lemma ada dalam kamus dengan POS verba, dan memastikan daftar transitif/intransitif tidak tumpang tindih.

## 4B. Konstruksi pasif beragen eksplisit

Cakupan awal mendukung pola pasif **S-P-A**: pasien/subjek + verba berprefiks di- + frasa agen yang diperkenalkan oleh preposisi `oleh`. Contoh: `Surat ditulis oleh aku.`. Verba pasif hanya dikenali jika Morphological Analyzer memetakan bentuk di- tersebut ke lemma verba transitif yang ada di kamus.

Pada interpretasi semantik, S pada konstruksi ini dipetakan sebagai pasien/objek, sedangkan frasa setelah `oleh` dipetakan sebagai pelaku/agen. Dengan demikian, `Aku tulis surat.` dan `Surat ditulis oleh aku.` dapat menghasilkan frame peran yang setara. Pasif tanpa agen eksplisit, misalnya `Surat ditulis.`, belum didukung penuh dan harus dilaporkan sebagai kecocokan sebagian; parser tidak boleh menganggap pasien sebagai pelaku.

Cakupan ini tidak mengubah kamus atau POS dan tidak mencakup semua variasi pasif bahasa Indonesia.

## 5. Aturan negasi

Negasi diperlakukan sebagai unsur yang memodifikasi predikat atau bagian predikat. Negator tidak menggantikan S, P, O, Pel, atau K.

| Bentuk | Aturan awal | Contoh |
|---|---|---|
| `tidak` | Diletakkan sebelum predikat verbal atau adjektival. | `Aku tidak makan.` / `Buku itu tidak bagus.` |
| `tak` | Bentuk negasi yang berfungsi seperti `tidak` pada predikat verbal atau adjektival. | `Aku tak makan.` / `Buku itu tak bagus.` |
| `bukan` | Untuk menyangkal identitas/kategori nominal dalam pola nominal sederhana; tidak dipertukarkan dengan `tidak`. | `Dia bukan guru.` |
| `belum` | Diletakkan sebelum predikat untuk menyatakan tindakan/keadaan belum terjadi atau tercapai. | `Aku belum makan.` |
| `jangan` | Penanda larangan pada konstruksi perintah. | `Jangan makan!` |

Batas awal:
- Satu negator diproses sesuai fungsi dan posisinya; negasi ganda belum didukung.
- `tidak` dan `tak` mendahului predikat verbal/adjektival; `belum` juga harus mendahului predikat.
- `bukan` hanya diterima pada pola predikat nominal sederhana `bukan + nomina`.
- `jangan` hanya diterima sebagai penanda larangan sebelum predikat verbal pada konstruksi perintah bertanda seru.
- `bukan` tidak dipertukarkan secara otomatis dengan `tidak`.
- Negator tidak boleh dianggap sebagai subjek atau predikat mandiri.
- Bentuk dengan negator di posisi yang tidak ditetapkan belum dinyatakan cocok.

## 6. Aturan pertanyaan

Tanda tanya menandai bentuk pertanyaan, tetapi tanda tanya saja tidak menentukan jenis atau kelengkapan struktur.

| Bentuk | Aturan awal | Contoh |
|---|---|---|
| Pertanyaan subjek | Kata tanya `siapa` mengisi posisi S. | `Siapa datang?` |
| Pertanyaan objek | Kata tanya `apa` mengisi posisi O setelah predikat transitif. | `Kamu baca apa?` |
| Pertanyaan waktu | Kata tanya `kapan` mengisi atau mendahului unsur K waktu. | `Kapan dia pergi?` |
| Pertanyaan ya/tidak sederhana | Pola deklaratif dapat ditandai sebagai pertanyaan oleh tanda tanya. | `Kamu makan?` |

Batas awal:
- Kata tanya harus mempunyai posisi/fungsi yang dapat dijelaskan oleh pola; jangan menganggap semua kata tanya sebagai S.
- Kata tanya yang belum tersedia dalam kamus tidak boleh dipakai sebagai contoh uji.
- Bentuk pertanyaan kompleks, pertanyaan bertingkat, dan konstruksi dengan kata tanya yang berpindah posisi belum ditargetkan.
- Kata `apakah` tidak digunakan dalam contoh atau aturan karena bukan entri kamus saat ini.

### Pertanyaan tambahan yang didukung pada Tahap 18.2

Pertanyaan dengan kata/frasa tanya di awal dapat diikuti satu klausa sederhana S-P yang telah dikenali:
- `Bila kamu datang?` — pertanyaan waktu; `bila` diperlakukan setara dengan `kapan`.
- `Mengapa kamu tidur?` dan `Kenapa kamu tidur?` — pertanyaan alasan.
- `Bagaimana kamu pergi?` — pertanyaan cara.
- `Di mana kamu tidur?`, `Ke mana kamu pergi?`, dan `Dari mana kamu datang?` — pertanyaan lokasi, tujuan, dan asal.

Kata tanya/frasa tanya awal direpresentasikan sebagai K, sedangkan unsur klausa inti tetap S dan P. Semantic Interpreter harus mempertahankan target pertanyaan yang spesifik. Klausa inti tanpa S atau P tidak boleh dinyatakan cocok penuh. Pertanyaan `berapa`, kata tanya di akhir, inversi, elipsis, dan bentuk bertingkat tetap di luar cakupan ini.

### Pertanyaan jumlah dengan "berapa"

Cakupan awal menerima kata tanya `berapa` sebagai penanda kuantitas pada frasa objek `berapa + nomina`, setelah predikat verba transitif, misalnya `Kamu punya berapa buku?`. Unsur kuantitatif mengisi posisi O pada pola S-P-O dan jenis kalimat ditandai `pertanyaan_jumlah`.

Batas: nomina setelah `berapa` wajib dikenali; pola tanpa nomina (`Kamu punya berapa?`), frasa tanya tanpa klausa (`Berapa buku?`), kata tanya di awal, inversi, frasa satuan/nominal kompleks, serta verba yang tidak mendukung objek belum termasuk cakupan.

## 7. Aturan perintah

Perintah sederhana tidak wajib memiliki S yang dinyatakan. Subjek orang kedua dapat tersirat dalam cakupan ini.

| Bentuk | Aturan awal | Contoh |
|---|---|---|
| Perintah langsung | Predikat verbal berada di awal, dapat diikuti O. | `Baca buku!` |
| Larangan | `jangan` mendahului predikat verbal. | `Jangan makan!` |
| Permintaan bantuan | `tolong` mendahului predikat perintah. | `Tolong baca buku!` |
| Permohonan | `mohon` mendahului predikat perintah. | `Mohon tunggu!` |
| Ajakan | `ayo` dapat mendahului predikat perintah/ajakan. | `Ayo pergi!` |

Batas awal:
- Tanda seru merupakan tanda baca, bukan unsur sintaksis.
- Bentuk perintah tanpa predikat yang dikenali belum didukung.
- Bentuk perintah kompleks, perintah dengan beberapa klausa, dan variasi kesantunan di luar penanda yang tercantum belum ditargetkan.
- `tolong` dan `mohon` tetap memiliki POS kamus masing-masing; fungsi sebagai pembuka permintaan ditentukan oleh konstruksi, bukan perubahan POS.

## Variasi posisi keterangan pada deklaratif

Selain pola S-P-K, cakupan awal menerima satu keterangan sederhana di depan dengan pola K-S-P, misalnya `Di rumah aku tidur.`. Keterangan depan dapat berupa frasa preposisional yang dikenali atau adverbia yang didukung. Peran semantik tetap dinormalisasi sebagai pelaku, predikat, dan keterangan; urutan kata tidak mengubah peran tersebut.

Batas: hanya satu K sederhana di awal, diikuti S dan P yang dikenali, tanpa unsur tambahan setelah P. Koma setelah K, beberapa keterangan depan, inversi S-P, serta konstruksi lain belum termasuk cakupan ini. Token yang tidak dikenal tidak boleh dilewati.

## 8. Aturan penghubung antarklausa

Konjungsi menghubungkan unsur atau klausa. Konjungsi bukan S atau P. Untuk tahap awal, hubungan klausa dikenali jika klausa yang dihubungkan masing-masing mempunyai pola sederhana yang dapat dianalisis.

| Konjungsi | Hubungan awal | Contoh |
|---|---|---|
| `dan` | Menghubungkan unsur/klausa setara. | `Aku makan dan dia minum.` |
| `atau` | Menyatakan pilihan antara unsur/klausa setara. | `Kamu makan atau minum?` |
| `tetapi` | Menghubungkan klausa setara yang berlawanan. | `Aku ingin pergi, tetapi dia tidur.` |
| `karena` | Memperkenalkan klausa sebab. | `Aku tidur karena aku sakit.` |
| `jika`, `kalau` | Memperkenalkan klausa syarat. | `Jika kamu datang, aku pergi.` |

Batas awal:
- Analisis klausa majemuk dilakukan setelah batas klausa dan konjungsi dikenali.
- Pada cakupan awal, koma opsional pada kalimat majemuk setara atau klausa sebab hanya boleh tepat sebelum konjungsi; pada pola syarat, koma wajib setelah klausa syarat dan sebelum klausa utama. Koma di posisi lain tidak boleh dihapus begitu saja untuk memaksakan kecocokan.
- Tanda baca tidak menggantikan analisis konjungsi.
- Hubungan rujukan antarklausa, elipsis, dan struktur bertingkat lebih dari satu tingkat belum ditargetkan.
- Jangan menganggap setiap token setelah konjungsi sebagai klausa baru; harus ada pola klausa yang dapat dikenali.

## 9. Contoh benar dan contoh di luar cakupan

"Benar" berarti sesuai dengan aturan yang secara eksplisit didukung pada tahap ini. "Di luar cakupan" berarti sistem belum boleh menyatakan kecocokan penuh; label ini tidak selalu berarti kalimat tersebut salah secara tata bahasa.

| Jenis | Contoh | Penjelasan |
|---|---|---|
| Sesuai S-P | `Aku tidur.` | S = Aku; P = tidur. |
| Di luar cakupan | `Aku buku.` | Tidak ada P yang dikenali. |
| Sesuai S-P-O | `Aku baca buku.` | S = Aku; P = baca; O = buku. |
| Di luar cakupan | `Aku baca bagus.` | `bagus` adalah adjektiva, bukan O nominal pada pola ini. |
| Sesuai S-P-K | `Dia pergi sekarang.` | K = sekarang. |
| Di luar cakupan | `Dia sekarang.` | Tidak ada P yang dikenali. |
| Sesuai S-P-Pel | `Dia jadi guru.` | Pel = guru pada pola yang ditetapkan. |
| Sesuai S-P-O-K | `Aku bawa buku ke rumah.` | O = buku; K = ke rumah. |
| Sesuai negasi | `Aku tidak makan.` | Negator mendahului P. |
| Di luar cakupan | `Aku makan tidak.` | Posisi negator tidak sesuai aturan awal. |
| Sesuai pertanyaan | `Kapan dia pergi?` | Kapan mengisi pertanyaan waktu. |
| Sesuai pertanyaan | `Kamu baca apa?` | Apa mengisi posisi O. |
| Sesuai perintah | `Baca buku!` | P perintah diikuti O. |
| Di luar cakupan | `Buku baca!` | Tidak cocok dengan urutan perintah awal. |
| Sesuai penghubung | `Aku makan dan dia minum.` | Dua klausa S-P dihubungkan oleh dan. |
| Sesuai sebab | `Aku tidur karena aku sakit.` | Klausa sebab diperkenalkan karena. |

Contoh yang belum ditargetkan:
- `Tidur aku.` — inversi belum ditetapkan.
- `Aku baca.` — objek tersirat/elipsis belum ditetapkan.
- `Aku baca mayur.` — `mayur` tidak ada di kamus dan tidak boleh diberi POS berdasarkan tebakan.
- Kalimat dengan token `unknown` pada posisi wajib — tidak boleh dinyatakan cocok penuh.

## 9A. Verba modal dan pelengkap

Tujuh verba modal `ingin`, `mau`, `bisa`, `harus`, `perlu`, `boleh`, dan `hendak` tidak diperlakukan sebagai verba transitif biasa hanya karena ber-POS `verba`.

- Pola pelengkap verbal: S-P-Pel, misalnya `Aku ingin tidur.`, `Aku bisa membaca.`, `Aku harus pergi.`, dan `Kamu boleh pergi.`.
- Pola pelengkap nominal dibatasi pada `ingin`, `mau`, dan `perlu`: `Aku ingin buku.`, `Aku mau buku.`, dan `Aku perlu buku.`.
- Pelengkap verbal tetap merupakan predikat verbal yang melengkapi modal; bukan O.
- Modal tanpa pelengkap yang dikenali, pelengkap unknown, dan urutan yang tidak didukung tidak boleh dinyatakan cocok penuh.
- Negasi yang mendahului modal menjadi bagian P, seperti `Aku tidak bisa membaca.`.

Cakupan ini eksplisit dan terbatas; tidak menyatakan bahwa seluruh konstruksi modal Bahasa Indonesia telah didukung.

Lema `hirup` dapat menerima objek nomina `angin` pada pola S-P-O (`Aku hirup angin.` dan `Aku menghirup angin.`). Bentuk `menghirup` harus dipetakan ke lemma `hirup` oleh Morphological Analyzer. Objek unknown tidak membentuk O; kalimat tanpa objek tetap dapat cocok sebagai S-P dan tidak dipakai sebagai bukti valensi.

## 10. Prinsip implementasi

- Grammar Rules menggunakan lemma dan POS hasil analisis sebelumnya.
- Grammar tidak menambah kata, lema, atau POS ke kamus.
- Bentuk berimbuhan hanya boleh dipakai jika Morphological Analyzer telah memetakannya ke lemma kamus.
- Pencocokan pola harus menjelaskan unsur yang cocok dan bagian yang gagal.
- Token `unknown` pada posisi wajib menggagalkan status kecocokan penuh.
- Korpus kalimat uji disimpan terpisah dari `data/kamus.json`.
- Implementasi harus mengikuti aturan yang terdokumentasi; jangan memperluas cakupan diam-diam.

## Status

Spesifikasi Grammar Rules telah ditetapkan. Fondasi parser awal kini mendukung pola deklaratif S-P, S-P-O, S-P-K, S-P-Pel, dan S-P-O-K dengan cakupan terbatas; lihat `docs/PARSER.md`. Pertanyaan, perintah, klausa majemuk, dan variasi negasi yang tercantum telah diterapkan secara bertahap.
