# Intent Recognition — Tahap 10

## Tujuan

Intent Recognition memetakan ujaran ke tujuan komunikasi berdasarkan pola eksplisit. Implementasi awal memakai aturan deterministik, tokenisasi, normalisasi, serta bukti dari Parser dan Semantic Interpreter bila tersedia.

## Antarmuka

`kenali_intent(teks, hasil_parser=None, hasil_semantik=None)` menerima teks asli dan secara opsional hasil parser serta semantic interpreter. Hasilnya berupa mapping:

- `status`: `dikenali` atau `unknown`.
- `intent`: label intent.
- `bukti`: token atau jenis kalimat yang menjadi dasar keputusan.
- `alasan`: keterangan aturan yang cocok.

## Daftar intent awal (implementasi lama, menunggu refaktor Tahap 16)

Audit arsitektur 1 Desember 2026 memutuskan bahwa `perkenalan`, `ucapan_terima_kasih`, `permintaan_maaf`, dan `perpisahan` tidak perlu menjadi kategori intent tersendiri karena saat ini terutama digunakan untuk memilih template balasan. `sapaan` dibatasi untuk pembuka awal. `pertanyaan` dan `permintaan` dipertahankan sementara sebagai sinyal fungsi ujaran; `unknown` menandai pola yang belum dikenali. Label sosial lama masih muncul pada implementasi saat ini dan akan dihapus saat refaktor Tahap 16; jangan menganggap dokumentasi keputusan ini sebagai bukti bahwa kode sudah berubah.

| Intent | Pola yang didukung |
|---|---|
| `sapaan` | `halo`, `hai`, `selamat pagi/siang/sore/malam` |
| `perkenalan` | `nama saya ...`, `nama aku ...` |
| `pertanyaan` | Jenis pertanyaan yang dikenali parser; tanda tanya juga menjadi fallback intent jika struktur belum dikenali |
| `permintaan` | Awalan `tolong`, `mohon`, `minta`; atau predikat `minta` dari Semantic Interpreter |
| `ucapan_terima_kasih` | Frasa `terima kasih` |
| `permintaan_maaf` | Awalan `maaf` atau frasa `minta maaf` |
| `perpisahan` | Frasa `sampai jumpa`, `selamat tinggal` |
| `unknown` | Tidak ada pola awal yang cocok |

Nama diri setelah pola perkenalan tidak harus ada di kamus agar intent perkenalan dapat dikenali. Ini tidak menambah atau mengubah entri kamus.

## Prioritas aturan

Aturan diperiksa dengan urutan berikut agar frasa yang tumpang tindih tidak salah diklasifikasikan:

1. Permintaan maaf.
2. Ucapan terima kasih.
3. Perpisahan.
4. Sapaan.
5. Perkenalan.
6. Permintaan.
7. Pertanyaan.
8. Fallback `unknown`.

Contohnya, `Minta maaf.` diklasifikasikan sebagai permintaan maaf, bukan permintaan; `Selamat tinggal.` sebagai perpisahan, bukan sapaan; dan `Halo?` sebagai sapaan, bukan pertanyaan.

## Hubungan dengan parser dan semantic interpreter

- Jenis pertanyaan dari Parser menjadi bukti utama untuk intent pertanyaan.
- Tanda tanya dapat menghasilkan intent pertanyaan meskipun struktur kalimat belum didukung; hasil ini tidak menyatakan parser berhasil.
- Penanda perintah permintaan dari Parser dan predikat `minta` dari Semantic Interpreter menjadi bukti intent permintaan.
- Kata `tolong` sebagai predikat dalam kalimat deklaratif, misalnya `Aku tolong dia.`, tidak otomatis dianggap sebagai permintaan.
- Pola ungkapan sosial yang sederhana tetap dapat dikenali meskipun Parser belum memiliki pola sintaksis untuk frasa tersebut.

## Batas dukungan

- Ini adalah cakupan intent awal, bukan pemahaman semua variasi percakapan.
- Variasi ungkapan yang belum tercantum dikembalikan sebagai `unknown`.
- Tidak ada inferensi emosi, tujuan tersirat, atau konteks lintas giliran.
- Tidak ada penambahan lema ke kamus untuk mendukung intent.
- Intent Recognition belum dihubungkan ke Dialog Manager atau Response Generator.

## Pengujian

`tests/test_intent_recognition.py` menguji tujuh intent awal, fallback, prioritas pola yang tumpang tindih, penggunaan hasil parser/semantik, pencegahan salah klasifikasi predikat `tolong`, serta validasi input.
