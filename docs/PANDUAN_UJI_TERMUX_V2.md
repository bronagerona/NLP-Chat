# Panduan Pengujian Interaktif Termux V2

Status: persiapan dan audit statis; belum dijalankan pada perangkat Termux.  
Tanggal: 2026-12-02

## 1. Audit entry point percakapan — 8.2.1

### Jalur yang benar

Jalankan dari root repository:

```sh
python -m src.chat_interface
```

Modul `src/chat_interface.py` memiliki blok `if __name__ == "__main__"` yang memanggil `jalankan()`. Antarmuka ini membuat satu objek `Chatbot` untuk sesi interaktif dan meneruskan input ke `Chatbot.kirim()`.

Perintah antarmuka:

- Masukkan teks bebas untuk menguji pipeline percakapan.
- `reset` mengatur ulang konteks sesi yang sedang berjalan.
- `keluar` mengakhiri sesi.
- EOF atau Ctrl+C ditangani sebagai akhir sesi.

### Jalur yang bukan antarmuka percakapan

```sh
python main.py
```

Perintah ini menjalankan jalur diagnostik Tokenizer → Normalizer → Lexical Analyzer → Morphological Analyzer. Ia menampilkan token, lemma, dan POS; tidak menjalankan Parser, Semantic Interpreter, Dialog Manager, atau Response Generator. Karena itu, jangan gunakan `python main.py` sebagai uji percakapan.

### Bukti kode dan tes

- `src/chat_interface.py`: entry point terminal dan loop interaktif.
- `src/chatbot.py`: `Chatbot.kirim()` menghubungkan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Response Generator.
- `tests/test_chatbot.py`: tes antarmuka menerima beberapa pesan, mengenali `reset`, `keluar`, EOF, dan menangani error yang ditentukan.
- Tes mengonfirmasi fragmen sosial `Terima kasih` dapat menghasilkan metadata fungsi ujaran dengan respons null; ini bukan dialog balasan yang berhasil.
- Audit ini hanya memastikan jalur berdasarkan kode dan tes repository. Perintah belum diverifikasi dengan menjalankan aplikasi pada perangkat Termux.

Tidak ada perubahan runtime, kamus, KB/Retrieval, atau game.

## Audit prasyarat runtime dan dependensi — 8.2.2

### Fakta repository

- Workflow CI `.github/workflows/ci.yml` menggunakan Python **3.12** untuk validasi kamus dan seluruh unit test. Ini adalah versi acuan yang benar-benar diuji CI.
- Runner percakapan memakai modul Python internal di bawah `src/` dan kamus kanonis `data/kamus.json`.
- Import runtime yang diaudit hanya memakai standard library Python (`re`, `json`, `pathlib`, `collections.abc`, `typing`) dan modul internal repository.
- Repository tidak menyediakan `requirements.txt` atau `pyproject.toml` untuk dependensi pihak ketiga. Tidak ada perintah `pip install` yang diperlukan oleh runner percakapan berdasarkan import runtime saat ini.
- Perintah harus dijalankan dari root repository agar import `src.*` dan path kamus relatif ke repository terselesaikan.

### Persiapan Termux

Pada Termux, prasyarat sistem untuk mengambil dan menjalankan repository:

```sh
pkg update
pkg install git python
```

Verifikasi lingkungan sebelum menjalankan:

```sh
python --version
git --version
pwd
test -f data/kamus.json && echo "kamus ditemukan"
```

Catat versi Python yang tampil. Python 3.12 adalah baseline CI; versi Python pada perangkat Termux belum diverifikasi oleh CI dan harus dicatat sebagai lingkungan uji terpisah. Jangan mengklaim versi lain sudah tervalidasi hanya karena paket berhasil dipasang.

Tidak diperlukan virtual environment atau instalasi paket Python eksternal untuk dependency runtime yang saat ini terdeteksi. Jika audit kode di masa depan menambahkan dependency, panduan dan checklist harus diperbarui sebelum pengujian Termux berikutnya.

## Langkah persiapan, mulai, reset, dan berhenti — 8.2.3

### A. Ambil repository

Jika repository belum ada di Termux:

```sh
pkg update
pkg install git python
git clone https://github.com/bronagerona/NLP-Chat.git
cd NLP-Chat
```

Jika repository sudah tersedia, masuk ke direktori repository yang sudah ada. Jangan membuat salinan kedua tanpa kebutuhan.

### B. Pastikan commit yang diuji

```sh
git status --short
git pull --ff-only origin main
git rev-parse HEAD
python --version
```

- Pastikan working tree bersih sebelum mengambil perubahan.
- Cocokkan hasil `git rev-parse HEAD` dengan commit yang terkait CI kode sukses di GitHub.
- Jika commit yang akan diuji belum memiliki CI kode sukses, jangan mulai uji percakapan.
- Jangan melakukan edit atau perbaikan file di Termux.

### C. Mulai sesi percakapan

Dari root repository:

```sh
python -m src.chat_interface
```

Antarmuka akan menampilkan prompt input. Masukkan ujaran bebas sesuai situasi skenario; setiap input diproses oleh satu instance Chatbot selama sesi tersebut.

### D. Kontrol sesi

- `reset`: hapus konteks percakapan sesi saat ini dan mulai hitungan giliran dari awal.
- `keluar`: akhiri sesi secara normal.
- Ctrl+C atau EOF/Ctrl+D: akhiri sesi; antarmuka menampilkan pesan penutup.
- Input kosong tidak menambah giliran dan menghasilkan pemberitahuan input kosong.
- Fragmen sosial yang dikenali tetapi belum memiliki respons karakter dapat ditampilkan sebagai metadata fungsi ujaran. Itu bukan balasan karakter dan tidak boleh dicatat sebagai dialog berhasil.

Pesan seperti pemberitahuan reset, input kosong, dan penutup sesi adalah keluaran kontrol antarmuka terminal, bukan dialog karakter. Pesan tersebut tidak boleh dipakai sebagai fallback percakapan di game.

### E. Mulai sesi baru untuk pengujian isolasi

Keluar dari sesi, lalu jalankan kembali perintah `python -m src.chat_interface`. Untuk menguji reset di tengah sesi, gunakan `reset`. Catat apakah konteks lama benar-benar hilang; jangan hanya mengandalkan tampilan pesan kontrol.

Tidak ada perintah untuk menjalankan percakapan melalui `python main.py`; file itu tetap jalur diagnostik morfologi.

## Gerbang CI, pencatatan sesi, dan batas perangkat — 8.2.4

### Gerbang sebelum uji

- Buka GitHub Actions repository dan pastikan workflow **NLP-Chat checks** untuk commit kode yang akan diuji berstatus completed/success.
- Cocokkan SHA commit pada Termux dengan SHA commit pada workflow. Jangan menjalankan versi kode yang belum lulus CI.
- Workflow dokumentasi saja tidak menggantikan CI kode. Jika yang berubah hanya dokumentasi setelah CI kode terakhir, pastikan commit kode yang dijalankan sama dengan commit kode yang telah lulus.
- Jika CI gagal, jangan mencoba memperbaiki file di Termux. Catat kegagalan dan kembali ke alur perbaikan GitHub.

### Data yang dicatat per sesi

1. Tanggal dan waktu pengujian.
2. SHA commit dan URL/run CI kode yang menjadi gerbang.
3. Versi Android, versi aplikasi Termux, arsitektur perangkat bila tersedia, versi Python, dan versi Git.
4. ID skenario, ID sesi manual, nomor giliran, serta peran pembicara yang dicatat tester.
5. Input aktual, respons aktual atau null, dan status Parser/semantik/intent/fungsi ujaran yang ditampilkan atau dapat diperoleh.
6. Catatan konteks sebelum/sesudah, apakah reset dilakukan, serta hasil akhir lulus/gagal/parsial.
7. Gangguan perangkat yang memengaruhi pengujian: aplikasi ditutup sistem, proses terputus, ruang penyimpanan rendah, baterai/performa, atau koneksi saat mengambil repository.

Jangan mencatat rahasia akun, token, password, atau data pribadi yang tidak diperlukan. Simpan catatan pengujian terpisah dari source code; jangan mengubah file repository di Termux.

### Batas perangkat dan interpretasi hasil

- Tidak ada minimum RAM, ruang kosong, versi Android, atau durasi sesi yang telah diukur dan disahkan untuk proyek ini. Jangan menciptakan angka minimum.
- Koneksi internet diperlukan untuk clone/pull dan membuka GitHub Actions; setelah repository tersedia, pipeline runtime yang diaudit tidak memerlukan koneksi jaringan untuk memproses input.
- Performa dan stabilitas Termux dapat berbeda menurut perangkat, versi Android, versi Python, dan kondisi aplikasi. Catat lingkungan aktual; jangan menganggap hasil satu perangkat mewakili semua perangkat.
- Jika Android menghentikan proses atau terminal terputus, tandai sesi sebagai terganggu dan ulangi dari sesi baru. Jangan menggabungkan konteks dari dua proses.
- Hasil manual pada Termux melengkapi, bukan menggantikan, unit test dan CI. Satu sesi berhasil tidak membuktikan percakapan bebas panjang atau kesiapan game.

## Verifikasi runbook terhadap kode dan tes — 8.2.5

| Langkah/perilaku di runbook | Implementasi aktual | Bukti tes atau batas |
|---|---|---|
| Runner percakapan | `src/chat_interface.py` menjalankan `jalankan()`; modul membuat `Chatbot` bila tidak disuntikkan | `python -m src.chat_interface` sesuai blok `__main__` |
| Pemrosesan ujaran | `jalankan()` memanggil `bot.kirim(teks)` | Tes integrasi Chatbot dan tes antarmuka di `tests/test_chatbot.py` |
| Reset | Perintah `reset` memanggil `bot.reset()` | `test_perintah_reset_dan_eof`, `test_reset_setelah_konteks_terisi_menghapus_semua_konteks`, `test_reset_mengawali_sesi_baru` |
| Keluar normal | Perintah `keluar` mengakhiri loop | `test_antarmuka_menerima_beberapa_pesan_dan_keluar` |
| EOF/interrupt | `EOFError` dan `KeyboardInterrupt` ditangani sebagai akhir sesi | EOF diuji di `test_perintah_reset_dan_eof`; cabang KeyboardInterrupt diverifikasi melalui kode, belum ada bukti uji perangkat |
| Input kosong | Chatbot mengembalikan envelope `input_kosong` dengan pesan yang ditampilkan antarmuka | Tes envelope input kosong di `tests/test_chatbot.py`; input kosong tidak menambah giliran |
| Fragmen sosial tanpa respons | Antarmuka menampilkan metadata fungsi ujaran bila `respons` null | Tes multi-pesan mengonfirmasi `Terima kasih` dikenali tetapi respons null; ini bukan dialog berhasil |
| Diagnostik morfologi | `main.py` berhenti setelah Morphological Analyzer | Audit alur `main.py`; bukan runner percakapan |

### Hasil verifikasi

- Perintah dan perilaku yang ditulis pada runbook sesuai struktur kode saat ini.
- Tes otomatis tersedia untuk beberapa pesan, reset, keluar, EOF, input kosong, error input, dan fragmen sosial.
- Tes otomatis tidak membuktikan aplikasi berjalan pada versi Android/Termux tertentu. Cabang KeyboardInterrupt juga belum diuji secara interaktif pada perangkat.
- CI kode yang menjadi bukti untuk suite pipeline/antarmuka: [46766059450](https://github.com/bronagerona/NLP-Chat/actions/runs/46766059450) — sukses, 449 tes lulus dan validasi kamus 550 lemma/12 POS lulus.
- Kesimpulan 8.2.5 adalah verifikasi statis terhadap implementasi dan tes repository, bukan sertifikasi kompatibilitas semua perangkat Termux.
