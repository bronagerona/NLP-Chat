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
