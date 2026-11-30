# Audit Kualitas Kamus NLP-Chat

Dokumen ini mencatat pemeriksaan dan keputusan normalisasi leksikon. Prinsip proyek tetap: **satu token memiliki tepat satu POS kanonis**.

## Pemeriksaan yang sudah dilakukan

- Jumlah entri setelah koreksi: 500.
- Semua key berupa satu token tanpa whitespace.
- Semua key menggunakan huruf kecil.
- Semua entri memiliki satu nilai POS berupa string.
- Semua nilai POS termasuk dalam 12 kategori yang disepakati.
- Tidak ada key JSON duplikat (juga diperiksa oleh validator).

## Koreksi yang diterapkan

| Entri sebelumnya | Tindakan | Alasan |
|---|---|---|
| `dimana` | Dihapus | Bentuk baku ditulis terpisah: `di mana`; token `mana` sudah ada sebagai kata tanya. |
| `kemana` | Dihapus | Bentuk baku ditulis terpisah: `ke mana`; token `mana` sudah ada. |
| `darimana` | Dihapus | Bentuk baku ditulis terpisah: `dari mana`; token `mana` sudah ada. |
| `terima` (interjeksi) | Diubah menjadi `verba` | Kata ini berfungsi sebagai verba secara mandiri; ungkapan `terima kasih` akan dikenali sebagai rangkaian token pada tahap intent/frasa. |
| `kasih` (interjeksi) | Diubah menjadi `nomina` | Dipilih sebagai POS kanonis untuk pemakaian mandiri bermakna rasa sayang/kasih. |
| `siang` (verba) | Diubah menjadi `nomina` | Menamai bagian waktu dalam penggunaan umum. |
| `malam` (verba) | Diubah menjadi `nomina` | Menamai bagian waktu dalam penggunaan umum. |

## Entri inti yang ditambahkan

- `kamar` — nomina
- `pintu` — nomina
- `meja` — nomina

Tiga entri ini menggantikan tiga bentuk gabungan tidak baku yang dihapus, sehingga jumlah kamus tetap 500.

## Catatan linguistik dan batas audit

- POS dalam proyek ini adalah label operasional yang sengaja dibuat tunggal, bukan klaim bahwa kata tersebut tidak pernah memiliki fungsi lain dalam bahasa alami.
- Beberapa kata Bahasa Indonesia memang dapat berfungsi sebagai lebih dari satu kelas kata bergantung konteks. Untuk menyederhanakan mesin aturan, proyek memilih satu POS kanonis per entri.
- Audit ini merupakan putaran koreksi awal. Pemeriksaan seluruh ejaan, kelaziman kosakata, dan ketepatan semua klasifikasi POS masih perlu dilakukan bertahap dengan contoh kalimat.
- Bentuk frasa seperti `terima kasih`, `di mana`, `ke mana`, dan `dari mana` tidak dimasukkan sebagai key satu token. Pengenalan frasa dilakukan oleh modul intent atau phrase matcher di tahap berikutnya.

## Audit batch 1 — kata hubung dan kata depan

Batch ini memeriksa dua kata yang sebelumnya ditempatkan pada kategori konjungsi, tetapi dipilih sebagai preposisi kanonis agar fungsi yang paling relevan untuk pola frasa nominal lebih konsisten.

| Entri | POS sebelumnya | POS kanonis | Contoh penggunaan | Alasan |
|---|---|---|---|---|
| `seperti` | konjungsi | preposisi | `Wajahnya seperti ibunya.` | Menghubungkan unsur pembanding dengan frasa nominal; dipilih sebagai preposisi untuk skema satu-POS. |
| `daripada` | konjungsi | preposisi | `Rumah ini lebih besar daripada rumah itu.` | Menandai pembanding dalam konstruksi perbandingan; dipilih sebagai preposisi kanonis. |

**Status batch 1:** dua keputusan POS diperbarui dan diberi unit test. Ini belum berarti seluruh kategori konjungsi/preposisi atau seluruh 500 entri selesai diaudit.

## Audit batch 2 — numeralia dan kuantitas

Batch ini meninjau kata bilangan tentu, bilangan bertingkat, komponen bilangan, dan penanda kuantitas. Tidak ada perubahan kamus pada batch ini karena klasifikasi yang ada sudah sesuai dengan keputusan POS kanonis proyek.

| Entri | POS kanonis | Contoh penggunaan | Catatan |
|---|---|---|---|
| `satu`, `dua` | numeralia | `Saya punya dua buku.` | Bilangan tentu. |
| `sebelas`, `belas` | numeralia | `Ada dua belas orang.` | `belas` dipertahankan sebagai komponen bilangan yang muncul sebagai token terpisah. |
| `puluh` | numeralia | `Ada tiga puluh kursi.` | Komponen pembentuk bilangan puluhan. |
| `pertama`, `kedua` | numeralia | `Ini kesempatan pertama.` | Bilangan tingkat/urutan. |
| `banyak`, `sedikit` | numeralia | `Banyak orang datang.` | Kuantitas tak tentu. |
| `semua`, `beberapa`, `setiap`, `seluruh` | numeralia | `Semua siswa hadir.` | Penanda jumlah/cakupan; dipilih sebagai numeralia dalam skema POS proyek. |

**Status batch 2:** 13 entri diperiksa dan dipertahankan; unit test ditambahkan untuk memastikan semuanya tetap berlabel `numeralia`. Tidak ada perubahan jumlah atau isi entri kamus.


## Audit batch 3 — pronomina dan kata penunjuk

Batch ini meninjau 15 pronomina dan 8 kata penunjuk. Seluruh entri dipertahankan karena label POS-nya konsisten dengan skema kanonis proyek; tidak ada perubahan pada kamus.

| Kelompok | Entri yang ditinjau | POS kanonis | Contoh penggunaan |
|---|---|---|---|
| Pronomina persona | `saya`, `aku`, `kamu`, `engkau`, `anda`, `dia`, `ia`, `beliau`, `kami`, `kita`, `mereka`, `kalian` | pronomina | `Saya melihat mereka.` |
| Pronomina terikat | `ku`, `kau`, `mu` | pronomina | `Bukuku` mengandung bentuk `-ku`; `kaubawa` dan `rumahmu` menunjukkan bentuk terikat yang perlu ditangani pada tahap morfologi. |
| Penunjuk | `ini`, `itu`, `tersebut` | penunjuk | `Buku itu milik saya.` |
| Penunjuk tempat/deiksis | `sini`, `situ`, `sana` | penunjuk | `Letakkan tas di sini.` |
| Penunjuk cara/keadaan | `begini`, `begitu` | penunjuk | `Jangan lakukan begitu.` |

**Catatan implementasi:** `ku`, `kau`, dan `mu` dapat melekat pada kata lain sebagai klitik/unsur terikat. Tokenizer saat ini belum memisahkan klitik dari bentuk yang dilekatinya. Pemisahan dan analisis bentuk terikat ditunda ke tahap morphological analyzer; hal ini tidak mengubah keputusan satu POS kanonis per entri.

**Status batch 3:** 23 entri diperiksa dan dipertahankan; unit test ditambahkan untuk mengunci label POS pronomina dan penunjuk. Jumlah kamus tetap 500.

## Langkah audit berikutnya

- [ ] Tinjau seluruh 500 entri dengan contoh kalimat.
- [ ] Tinjau kembali kata yang POS kanonisnya masih meragukan.
- [ ] Tambahkan contoh uji untuk setiap kategori POS.
- [ ] Jalankan validator dan unit test setelah setiap perubahan kamus.
