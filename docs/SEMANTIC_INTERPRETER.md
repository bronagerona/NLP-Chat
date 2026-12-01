# Semantic Interpreter — Tahap 9

## Tujuan

Semantic Interpreter mengubah struktur sintaksis dari Parser menjadi representasi makna terstruktur. Modul ini tidak mengulang parsing, tidak mengubah kamus/POS, dan tidak menebak informasi yang tidak tersedia.

## Antarmuka

`interpretasi_semantik(hasil_parser)` menerima mapping hasil `parse()` dari `src/parser.py` dan mengembalikan mapping dengan:

- `status`: `lengkap`, `sebagian`, atau `tidak_tersedia`.
- `jenis_kalimat`: jenis kalimat yang diberikan parser.
- `makna`: frame makna, atau `null` jika parser tidak menemukan struktur.
- `alasan`: alasan dari parser jika hasilnya belum lengkap.

Setiap unsur parser kini menyertakan `fungsi`, `kata`, `lemma`, dan `pos`. Informasi POS dipertahankan agar semantic interpreter dapat membedakan predikat tindakan, keadaan, dan identitas nominal tanpa menebak dari ejaan.

## Representasi makna

Untuk kalimat sederhana, frame `makna` memuat:

- `jenis`: pernyataan, pertanyaan, atau perintah.
- `pelaku`: unsur S.
- `predikat`: lemma inti, kategori, polaritas, dan daftar negasi.
- `objek`: unsur O jika ada.
- `pelengkap`: unsur Pel jika ada.
- `keterangan`: daftar K yang dikenali.
- `target_pertanyaan`: pelaku, objek, waktu, alasan, cara, lokasi, tujuan, asal, jumlah, atau konfirmasi untuk jenis pertanyaan yang didukung. Pertanyaan jumlah juga memuat `kuantitas` berisi penanda `berapa` dan lemma nomina yang ditanyakan.
- `jenis_perintah`: jenis perintah jika parser mengenalinya.

Kategori predikat yang saat ini dibedakan adalah `tindakan` (verba), `keadaan` (adjektiva), `identitas` (konstruksi `bukan + nomina`), dan `belum_diklasifikasikan`.

Negasi `tidak`, `tak`, `belum`, `bukan`, dan `jangan` dicatat terpisah dari lemma inti. `jangan` menghasilkan polaritas `larangan`.

Pertanyaan jumlah dari pola objek `berapa + nomina` menghasilkan target `jumlah`; penanda dan nomina disimpan terpisah dalam `kuantitas`, tanpa mengisi nilai angka. Keterangan waktu dikenali untuk daftar penanda waktu eksplisit serta pertanyaan `kapan`. Satu keterangan sederhana juga dapat mendahului subjek pada pola deklaratif K-S-P; Semantic Interpreter tetap menempatkannya pada daftar `keterangan`, sehingga frame untuk `Aku tidur di rumah.` dan `Di rumah aku tidur.` setara. Frasa preposisional dengan `di`, `ke`, dan `dari` dipetakan sebagai tempat, tujuan, dan asal. Keterangan yang belum dapat dipastikan diberi kategori umum, bukan dipaksakan menjadi waktu atau tempat.

Pronomina seperti `dia` dan `mereka` disimpan sebagai `rujukan_pronominal` dengan status `belum_ditentukan`. Modul ini belum memiliki konteks dialog untuk menyelesaikan siapa referennya.

## Pelengkap verbal pada verba modal

Untuk pola modal S-P-Pel seperti `Aku ingin tidur.`, unsur P memuat modal (`ingin`) dan Pel memuat verba pelengkap (`tidur`). Pelengkap verbal direpresentasikan dengan `jenis: "pelengkap_verbal"` dan `status_rujukan: "bukan_rujukan"`; ia tidak disalahartikan sebagai entitas nominal atau objek. Pelengkap nominal yang didukung untuk `ingin`, `mau`, dan `perlu` tetap direpresentasikan sebagai entitas nominal pada peran Pel.

## Konstruksi pasif

Untuk hasil parser dengan `suara: pasif`, unsur S diperlakukan sebagai pasien dan unsur A (frasa `oleh`) diperlakukan sebagai pelaku. Frame semantik menormalkan peran tersebut menjadi `pelaku` dan `objek`, serta mempertahankan penanda `suara: pasif`. Karena itu, pasangan aktif `Aku tulis surat.` dan pasif `Surat ditulis oleh aku.` menghasilkan peran semantik yang setara. Pasif tanpa agen eksplisit tetap parsial dan tidak diberi pelaku rekaan.

## Kalimat majemuk

Hasil `MAJEMUK` diolah per klausa. Semantic Interpreter mempertahankan konjungsi dan hubungan yang sudah ditetapkan parser, seperti penambahan, pilihan, pertentangan, sebab, dan syarat. Makna tiap klausa disimpan terpisah.

## Batas dukungan

- Modul hanya mengolah struktur yang diberikan parser.
- Status parser `sebagian` tidak boleh dinaikkan menjadi `lengkap`.
- Status parser `tidak_cocok` menghasilkan `makna: null`.
- Rujukan pronomina belum diselesaikan lintas giliran.
- Penentuan peran semantik yang lebih kaya, pelacakan entitas, waktu/aspek yang kompleks, dan inferensi konteks belum termasuk cakupan awal.
- Modul tidak menambah atau mengubah lema dan POS kamus.

## Pengujian

Unit test di `tests/test_semantic_interpreter.py` menguji pelaku, tindakan, keadaan, objek, negasi, keterangan waktu/tempat, rujukan pronomina yang belum terselesaikan, pertanyaan, perintah, kalimat majemuk, hasil parser parsial/tidak cocok, dan validasi input.
