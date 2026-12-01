# Audit Keluaran Parser dan Semantic Interpreter — Kontrak Frame v2

**Status:** audit baca-saja selesai untuk butir checklist 1.1.  
**Sumber kode:** `src/parser.py`, `src/semantic_interpreter.py`.  
**Sumber verifikasi perilaku:** `tests/test_parser.py`, `tests/test_semantic_interpreter.py`.  
**Cakupan:** inventaris struktur keluaran aktual, transformasi antar-modul, dan informasi yang hilang/bercampur.  
**Batas:** tidak mengubah runtime, kamus, korpus, atau Knowledge Base.

## 1. Keluaran aktual Parser

### 1.1 Bentuk dasar

Untuk satu klausa, helper `_hasil()` membentuk field:

| Field | Sumber / arti aktual | Kehadiran |
|---|---|---|
| `status` | `cocok`, `sebagian`, atau `tidak_cocok` | Selalu |
| `pola` | Label pola seperti `S-P`, `S-P-O`, `K-S-P`, `P-S`, `S-P-Pel`; null bila belum terbentuk | Selalu |
| `jenis_kalimat` | Default `deklaratif`; dapat berisi jenis pertanyaan/perintah/eksistensial/majemuk | Selalu |
| `unsur` | Daftar unsur sintaksis yang berhasil dikenali | Selalu, dapat kosong/sebagian |
| `alasan` | Penjelasan kegagalan/parsial; null jika cocok | Selalu |
| `suara` | Diisi `pasif` hanya pada cabang pasif beragen eksplisit yang cocok | Opsional |
| `klausa` | Daftar dua klausa untuk konstruksi majemuk yang didukung | Opsional |

Setiap entri `unsur` memiliki:

| Field | Arti |
|---|---|
| `fungsi` | Fungsi sintaksis: antara lain S, P, O, Pel, K, A |
| `kata` | Bentuk permukaan dari token |
| `lemma` | Lemma dari keluaran morfologi |
| `pos` | POS dari keluaran morfologi |

Parser tidak memberikan ID token/span, batas frasa bertingkat, peran semantik, sense lema, identitas entitas, atau confidence.

### 1.2 Konstruksi khusus yang mengubah bentuk keluaran

- **Kalimat majemuk:** top-level `pola="MAJEMUK"`, `unsur=[]`; `klausa` berisi dua entri dengan `konjungsi`, `hubungan`, `pola`, dan `unsur`. Relasi yang didukung saat ini terbatas pada `dan`, `atau`, `tetapi`, `karena`, `jika`, dan `kalau` sesuai posisi/koma yang diperiksa.
- **Pasif beragen eksplisit:** unsur tetap `S`, `P`, `A`; top-level `suara="pasif"`. Pasif tanpa agen eksplisit menghasilkan status `sebagian` dan tidak menetapkan `suara`.
- **Eksistensial:** `jenis_kalimat="eksistensial"`, dengan pola `P-S` atau `P-S-K`.
- **Pertanyaan/perintah:** `jenis_kalimat` menyimpan subtype seperti `pertanyaan_objek`, `pertanyaan_jumlah`, `pertanyaan_ya_tidak`, `larangan`, `permintaan`, dan lainnya; unsur tetap memakai fungsi sintaksis.
- **Unknown/parsial:** parser dapat mengembalikan `status="sebagian"`, `pola=null`, `unsur=[]`, dan alasan yang menyebut token unknown. Token unknown tidak dipertahankan sebagai entri unsur atau daftar token unresolved pada hasil parser.

### 1.3 Contoh aktual yang telah diuji

| Input | Bentuk Parser yang diuji | Catatan |
|---|---|---|
| `Aku baca buku.` | `cocok`, `S-P-O`; fungsi S/P/O | Contoh dasar |
| `Buku itu bagus.` | `cocok`, `S-P`; S memuat nomina + penunjuk | P dapat adjektiva |
| `Aku tidak makan.` | P memuat `tidak` + `makan` | Negator berada di unsur P |
| `Surat ditulis oleh aku.` | `cocok`, `S-P-A`, `suara="pasif"` | A adalah frasa setelah `oleh` |
| `Surat ditulis.` | `sebagian`, pola null | Pasif tanpa agen belum didukung penuh |
| `Aku ingin tidur.` | `cocok`, `S-P-Pel` | P=`ingin`, Pel=`tidur` |
| `Ada buku di meja.` | `cocok`, `P-S-K`, jenis eksistensial | P mendahului S |
| `Aku makan, tetapi dia tidur.` | `MAJEMUK`, dua klausa | Dua klausa disimpan terpisah |
| `Aku makan mayur.` | `sebagian`, pola null, unsur kosong | Token `mayur` unknown menghentikan parse sebelum struktur klausa dibuat |

## 2. Keluaran aktual Semantic Interpreter

### 2.1 Status luar

Semantic Interpreter mengembalikan:

- `status`: `lengkap`, `sebagian`, atau `tidak_tersedia`;
- `jenis_kalimat`: disalin dari Parser;
- `makna`: frame atau null;
- `alasan`: disalin dari Parser.

Jika Parser `tidak_cocok`, hasilnya `status="tidak_tersedia"` dan `makna=null`.

Jika Parser `sebagian`, Semantic Interpreter tetap membangun frame dari unsur yang tersedia (bila ada), dan menandai status `sebagian`. Ia tidak otomatis mengubahnya menjadi lengkap.

### 2.2 Frame satu klausa saat ini

| Field `makna` | Transformasi aktual |
|---|---|
| `suara` | Mengambil Parser `suara`, default `aktif` |
| `jenis` | Dipetakan ke `pertanyaan`, `perintah`, atau `pernyataan` |
| `pelaku` | Dibentuk dari unsur S; untuk pasif beragen, unsur A menggantikan S sebelum pembentukan frame |
| `predikat` | Dibentuk dari unsur P oleh `_analisis_predikat` |
| `objek` | Dibentuk dari unsur O; pada pasif beragen, unsur S dipetakan ke sini |
| `pelengkap` | Dibentuk dari unsur Pel |
| `keterangan` | Dibentuk dari unsur K sebagai list berisi nol atau satu item |
| `target_pertanyaan` | Ditambahkan untuk subtype pertanyaan yang dikenali |
| `kuantitas` | Ditambahkan untuk `pertanyaan_jumlah` bila unsur O tersedia |
| `jenis_perintah` | Ditambahkan untuk subtype perintah/larangan |

Objek yang dihasilkan oleh helper `_peran` berisi `lemma`, `kata`, dan `jenis`. `jenis` saat ini ditentukan hanya dari POS: pronomina menjadi `rujukan_pronominal`, verba menjadi `pelengkap_verbal`, selainnya menjadi `entitas_nominal`. Untuk pronomina, `status_rujukan="belum_ditentukan"`; untuk verba `bukan_rujukan`; selainnya `disebutkan_dalam_teks`.

Predikat berisi `lemma`, `kategori`, `polaritas`, dan `negasi`. Kategori ditentukan dari POS inti: verba menjadi `tindakan`, adjektiva menjadi `keadaan`, nomina dengan `bukan` menjadi `identitas`, selain itu `belum_diklasifikasikan`. Negator dikeluarkan dari daftar lemma inti dan dicatat terpisah. `jangan` menghasilkan polaritas `larangan`; negator lain menghasilkan `negatif`.

Keterangan menghasilkan item dengan `lemma`, `jenis`, dan `kata`. Jenis dipilih melalui aturan leksikal sederhana: daftar kata waktu, kata alasan/cara, atau preposisi pertama (`di`, `ke`, `dari`, `pada`); selainnya `keterangan_lain`.

### 2.3 Kalimat majemuk

Semantic Interpreter mengiterasi `klausa` Parser dan menghasilkan:

- `makna.jenis="hubungan_antarklausa"`;
- `makna.hubungan`: list entri `konjungsi`, `hubungan`, dan `makna` klausa.

Setiap klausa diinterpretasikan ulang dengan `jenis_kalimat="deklaratif"`. Akibatnya, subtype pertanyaan/perintah atau metadata lain pada klausa anak tidak dipertahankan melalui cabang majemuk. Relasi disimpan sebagai list urut, belum memakai ID klausa/edge eksplisit.

### 2.4 Contoh aktual yang telah diuji

| Input | Hasil semantik yang diuji | Batas yang tampak |
|---|---|---|
| `Aku baca buku.` | pelaku=`aku`, predikat=`baca` kategori tindakan, objek=`buku` | S otomatis dinamai pelaku |
| `Buku itu bagus.` | S menjadi `pelaku`, predikat kategori keadaan | Label pelaku tidak tepat sebagai peran universal |
| `Aku tidak makan.` | predikat lemma inti `makan`, polaritas negatif, negasi `tidak` | Belum ada cakupan negasi terstruktur |
| `Dia tidur.` | pelaku berjenis rujukan pronominal, status rujukan belum ditentukan | Tidak ada referen entitas |
| `Kamu baca apa?` | target pertanyaan objek; `apa` disimpan sebagai objek | Belum ada slot unknown target/value yang lebih kaya |
| `Kamu punya berapa buku?` | target jumlah; `kuantitas` berisi penanda dan nomina | Objek juga berisi `berapa buku`, ada representasi ganda |
| `Surat ditulis oleh aku.` | pelaku=`aku`, objek=`surat`, suara pasif | Fungsi asal S/A tidak dipertahankan pada frame semantik |
| `Aku ingin tidur.` | predikat=`ingin`, pelengkap jenis pelengkap_verbal=`tidur` | Modalitas belum dipisah dari predikat |
| `Aku makan, tetapi dia tidur.` | dua makna klausa dan relasi pertentangan | Tidak ada ID klausa stabil |
| `Aku makan mayur.` | status sebagian, alasan Parser, frame dengan field unsur kosong | Token unknown tidak tersedia di frame |

## 3. Pemetaan Parser → Semantic Interpreter

| Data Parser | Penggunaan Semantic Interpreter | Hasil/risiko |
|---|---|---|
| `status` | Dipetakan ke status luar | Cocok→lengkap; sebagian→sebagian; tidak_cocok→tidak_tersedia |
| `jenis_kalimat` | Dipakai untuk klasifikasi ujaran, target pertanyaan, dan subtype perintah | Pada klausa majemuk, subtype anak dipaksa menjadi deklaratif |
| `pola` | Tidak disalin ke frame | Jejak pola sintaksis hilang dari makna |
| `unsur[].fungsi` | Dipakai untuk mencari S/P/O/Pel/K/A | Label fungsi asal tidak dipertahankan eksplisit di objek frame |
| `unsur[].kata` | Disalin ke `kata` atau `keterangan[].kata` | Dipertahankan pada unsur yang dikenali |
| `unsur[].lemma` | Disalin/difilter menjadi lemma | Negator dikeluarkan dari lemma inti predikat |
| `unsur[].pos` | Dipakai untuk klasifikasi jenis argumen dan predikat | POS tidak dipertahankan konsisten dalam frame akhir |
| `suara` | Dipakai untuk menukar pemetaan S dan A pada pasif | Fungsi sintaksis S/A hilang setelah normalisasi |
| `klausa[].konjungsi/hubungan` | Disalin ke item relasi semantik | Dipertahankan |
| `klausa[].pola/unsur` | Diinterpretasi rekursif | Pola tidak disalin; fungsi unsur dilebur ke label semantik |
| `alasan` | Disalin ke luar | Dipertahankan |

## 4. Inventaris kehilangan, pencampuran, dan batas representasi

1. **Fungsi sintaksis hilang pada frame satu klausa.** Frame tidak menyimpan apakah mention berasal dari S, O, Pel, K, atau A.
2. **S diperlakukan sebagai pelaku.** Ini gagal untuk konstruksi eksistensial (`Ada buku`: unsur S adalah `buku`) dan predikat keadaan (`Buku itu bagus`), dan tidak berlaku universal untuk verba pengalaman/keadaan.
3. **O diperlakukan sebagai objek semantik generik.** Tidak dibedakan tema/pasien, stimulus, isi, penerima, atau peran lain.
4. **Pasif menukar S dan A ke slot pelaku/objek.** Hasil intuitif untuk contoh uji, tetapi fungsi sintaksis sumber tidak dapat dipulihkan dari frame.
5. **Jenis entitas ditentukan dari POS saja.** `_peran` tidak menyatakan peran semantik; nama helper `_peran` berpotensi menyesatkan karena hasilnya kategori mention/rujukan, bukan role semantik.
6. **Rujukan dan kategori mention tercampur dalam objek yang sama.** Status rujukan hanya sederhana dan belum memuat kandidat, entity ID, atau ambiguitas.
7. **Sense leksikal tidak ada.** Tidak ada `sense_id`, gloss, kelas semantik, atau kerangka argumen terverifikasi.
8. **Modalitas tidak direpresentasikan terpisah.** Pada `Aku tidak bisa membaca`, `tidak bisa` berada di P; negasi dipisah, tetapi `bisa` tetap lemma predikat tanpa field modalitas. Pelengkap `baca` dipisahkan sebagai Pel.
9. **Aspek/waktu tidak terstruktur.** Kata waktu tertentu dapat diklasifikasikan sebagai jenis keterangan, tetapi tidak ada dimensi aspek/waktu predikat yang terpisah.
10. **Kuantitas berpotensi ganda.** Pertanyaan jumlah menyimpan `berapa buku` di objek dan mengulang bagian nomina dalam field `kuantitas`.
11. **Keterangan hanya satu unsur K.** Interpreter mengambil unsur K pertama; klasifikasi memakai daftar kata/preposisi sederhana, bukan semantik frasa lengkap atau konteks.
12. **Negasi tidak memiliki cakupan/target eksplisit.** Hanya daftar negator dan polaritas keseluruhan predikat yang tersedia.
13. **Unknown token tidak dipertahankan sebagai mention unresolved.** Parser hanya memberikan alasan teks ketika unknown menghentikan parse; frame parsial tidak dapat menautkan token itu ke posisi atau span.
14. **Status parsial tidak merinci bagian yang berhasil/gagal.** Status global dan alasan tidak cukup untuk mengetahui komponen mana yang belum dianalisis tanpa memeriksa unsur yang tersedia.
15. **Kalimat majemuk terbatas dua klausa dan relasi tertentu.** Interpreter mengubah setiap klausa menjadi frame, tetapi tidak memiliki ID klausa atau graf relasi eksplisit; subtype klausa anak dapat hilang.
16. **Tidak ada source span/token ID atau confidence.** Kata/lemma/POS dipertahankan per unsur, tetapi tidak ada indeks token untuk audit alignment, dan tidak ada confidence.
17. **Beberapa konstruksi belum memiliki tipe makna khusus.** Contoh eksistensial disalin sebagai `jenis_kalimat` luar, tetapi `makna.jenis` tetap `pernyataan`; struktur eksistensial P-S tidak dijelaskan sebagai relasi khusus di frame.

## 5. Kesimpulan untuk desain selanjutnya

- Kontrak baru wajib mempertahankan fungsi sintaksis asli di setiap mention/argumen/adjunct, termasuk pada pasif.
- Peran semantik harus menjadi field terpisah dan boleh belum ditentukan; jangan mengubah S menjadi pelaku atau O menjadi pasien secara default.
- Kategori mention, status rujukan, dan identitas entitas harus dipisahkan dari peran semantik.
- Predikat memerlukan dimensi terpisah untuk sense, polaritas/negasi dan cakupannya, modalitas, aspek, serta waktu; nilai yang belum dianalisis harus eksplisit unknown/belum ditentukan.
- Setiap token/unsur yang belum dianalisis perlu dapat ditelusuri sebagai unresolved mention dengan alasan/status, bukan hanya teks alasan global.
- Struktur majemuk perlu mempertahankan ID klausa dan relasi yang menunjuk klausa; jangan meratakan atau memaksa semua klausa menjadi deklaratif.
- Adapter v1→v2 harus menjaga kompatibilitas dan tidak mengarang data yang tidak tersedia pada frame v1.

**Status butir 1.1:** audit keluaran aktual dan inventaris kehilangan selesai. Butir berikutnya dalam antrean tetap **1.2 — putuskan taksonomi peran semantik dan aturan pemetaan**. Tidak ada pekerjaan di bawah 1.2 yang dimulai dalam audit ini.
