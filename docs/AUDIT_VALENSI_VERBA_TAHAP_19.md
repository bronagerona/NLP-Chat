# Audit Valensi Verba yang Belum Terklasifikasi — Tahap 19

## Tujuan dan batas

Audit ini memeriksa verba ber-POS `verba` dalam `data/kamus.json` yang belum tercantum dalam daftar `_VERBA_TRANSITIF_DASAR`, `_VERBA_INTRANSITIF_DASAR`, atau aturan khusus verba berpelengkap `jadi` di `src/parser.py`.

Audit bersifat read-only terhadap kamus dan kode. Label di bawah adalah **kandidat analisis**, bukan perubahan valensi yang sudah diterapkan. Contoh kalimat merupakan usulan diagnostik untuk pengujian berikutnya, bukan bukti bahwa parser saat ini sudah mendukungnya.

## Hasil hitung ulang

- Jumlah lema POS verba dalam kamus: **177**
- Transitif/ambitransitif yang sudah tercantum: **116**
- Intransitif yang sudah tercantum: **24**
- Verba dengan pelengkap nominal yang ditangani khusus: **1** (`jadi`)
- Belum terklasifikasi: **36**

Jumlah diverifikasi dengan membaca kamus dan menghitung selisih terhadap kedua set valensi Parser serta aturan `jadi`. Tidak ada perubahan pada 550 lema atau POS.

## Daftar 36 lema dan status audit

| Lema | Status audit | Catatan dan contoh diagnostik |
|---|---|---|
| `buru` | Kandidat transitif kuat | Mengambil nomina sasaran: `Aku buru pencuri.` |
| `buang` | Kandidat transitif kuat | Mengambil benda yang dibuang: `Aku buang sampah.` |
| `gulung` | Kandidat transitif kuat | Mengambil benda yang digulung: `Aku gulung tikar.` |
| `hapus` | Kandidat transitif kuat | Mengambil benda/teks yang dihapus: `Aku hapus tulisan.` |
| `hirup` | Kandidat transitif kuat | Mengambil zat yang dihirup: `Aku hirup udara.` |
| `hubung` | Kandidat transitif kuat | Makna mengontak pihak: `Aku hubung teman.`; perlu cek bentuk turunan yang dipakai. |
| `ketik` | Kandidat transitif kuat | Mengambil teks yang diketik: `Aku ketik nama.` |
| `kejar` | Kandidat transitif kuat | Mengambil sasaran: `Anak kejar bola.` |
| `lipat` | Kandidat transitif kuat | Mengambil benda yang dilipat: `Aku lipat baju.` |
| `panjat` | Kandidat transitif kuat | Mengambil sasaran yang dipanjat: `Aku panjat pohon.` |
| `periksa` | Kandidat transitif kuat | Mengambil objek pemeriksaan: `Guru periksa buku.` |
| `rancang` | Kandidat transitif kuat | Mengambil hasil rancangan: `Aku rancang rumah.` |
| `susul` | Kandidat transitif kuat | Mengambil pihak yang disusul: `Aku susul teman.` |
| `tukar` | Kandidat transitif kuat | Mengambil benda yang ditukar: `Aku tukar buku.` |
| `ucap` | Kandidat transitif kuat | Mengambil ujaran: `Aku ucap salam.` |
| `unduh` | Kandidat transitif kuat | Mengambil berkas yang diunduh: `Aku unduh berkas.` |
| `unggah` | Kandidat transitif kuat | Mengambil berkas yang diunggah: `Aku unggah foto.` |
| `bilang` | Perlu uji pelengkap isi | Dapat diikuti isi ujaran atau klausa; jangan otomatis menyamakan semua pelengkap dengan objek nomina. |
| `jumpa` | Kandidat intransitif | Lazimnya bertemu dengan pihak lain; uji frasa preposisional seperti `Aku jumpa dengan teman.` |
| `terbang` | Kandidat intransitif kuat | Peristiwa gerak tanpa objek langsung: `Burung terbang.` |
| `ada` | Pola eksistensial khusus | Konstruksi seperti `Ada buku di meja.` tidak sama dengan S-P-O biasa; perlu pola tersendiri. |
| `naik` | Ambiguitas valensi/keterangan | `Aku naik.` dan `Aku naik tangga.`; perlu putuskan apakah nomina merupakan objek atau unsur jalur/ukuran. |
| `turun` | Ambiguitas valensi/keterangan | `Air turun.` dan `Aku turun tangga.`; perlu pisahkan gerak intransitif dari konstruksi yang tampak berobjek. |
| `tinggal` | Polisemis | Makna menetap (`Aku tinggal di rumah.`) berbeda dari meninggalkan sesuatu (`Aku tinggal barang.`). |
| `pikir` | Perlu uji komplemen | Dapat diikuti isi pikiran/frasa atau klausa; uji `Aku pikir masalah itu.` dan bentuk turunan `memikirkan`. |
| `selesai` | Valensi dasar vs turunan | `Pekerjaan selesai.` berperilaku intransitif; `menyelesaikan tugas` berpotensi memakai objek melalui sufiks `-kan`. |
| `dapat` | Polisemis/modal | Makna memperoleh (`Aku dapat buku.`) berbeda dari modal kemampuan (`Aku dapat tidur.`). |
| `mohon` | Verba permohonan/penanda kesantunan | `Aku mohon bantuan.` perlu dibedakan dari penanda perintah `Mohon tunggu!`. |
| `harap` | Perlu uji komplemen | Dapat mengambil nomina atau isi klausa: `Aku harap bantuan.` / `Aku harap kamu datang.`. |
| `ingin` | Verba modal/komplemen | Memerlukan pola pelengkap nominal atau klausa verbal: `Aku ingin tidur.`; bukan objek transitif biasa secara otomatis. |
| `mau` | Verba modal/komplemen | Mirip `ingin`; uji `Aku mau makan.` dan `Aku mau buku.`. |
| `bisa` | Modal kemampuan | Umumnya diikuti predikat/komplemen: `Aku bisa membaca.`; perlu aturan predikat bantu. |
| `harus` | Modal kewajiban | Umumnya diikuti predikat/komplemen: `Aku harus pergi.`; bukan objek langsung. |
| `perlu` | Modal/kebutuhan | Dapat diikuti nomina atau predikat: `Aku perlu buku.` / `Aku perlu tidur.`; memerlukan analisis fungsi komplemen. |
| `boleh` | Modal izin | Umumnya diikuti predikat/komplemen: `Kamu boleh pergi.`. |
| `hendak` | Modal/kehendak | Umumnya diikuti predikat/komplemen: `Aku hendak pergi.`. |

## Prioritas implementasi yang diusulkan

1. **Batch A — verba dengan kandidat objek nomina yang relatif jelas:** `buru`, `buang`, `gulung`, `hapus`, `hirup`, `hubung`, `ketik`, `kejar`, `lipat`, `panjat`, `periksa`, `rancang`, `susul`, `tukar`, `ucap`, `unduh`, `unggah`. Setiap lemma tetap harus lulus uji S-P dan S-P-O/negatif sesuai perilaku yang ditetapkan; daftar tidak boleh ditambah hanya dari dugaan.
2. **Batch B — kandidat intransitif:** `terbang` dan `jumpa`, setelah contoh frasa preposisional dan penolakan objek langsung dibuktikan.
3. **Tunda pola khusus:** `ada`, `naik`, `turun`, `tinggal`, `pikir`, `selesai`, `dapat`, `mohon`, `harap`, `bilang`, serta tujuh verba modal `ingin`, `mau`, `bisa`, `harus`, `perlu`, `boleh`, `hendak`. Kelompok ini memerlukan pemisahan makna, komplemen klausa, konstruksi eksistensial, atau perilaku turunan; jangan dimasukkan ke daftar valensi sederhana secara otomatis.

## Kesimpulan

Dari 36 lema yang belum terklasifikasi, 17 merupakan kandidat awal transitif dengan objek nomina yang relatif jelas, dua kandidat awal intransitif, satu memerlukan pola eksistensial, dan 16 memerlukan audit pola/komplemen lebih lanjut (termasuk `bilang`). Klasifikasi ini masih berupa prioritas kerja. Tidak ada perubahan kamus, parser, grammar, semantik, atau test dalam audit ini.
