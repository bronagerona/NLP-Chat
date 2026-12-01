# Antarmuka Chatbot — Tahap 13

## Tujuan

Antarmuka terminal menyediakan sesi percakapan yang diproses oleh pipeline NLP-Chat.

## Menjalankan secara lokal

Dari direktori utama repositori:

```bash
python run_chatbot.py
```

Perintah sesi:
- Ketik pesan untuk bercakap-cakap.
- Ketik `reset` untuk menghapus konteks dan memulai sesi baru.
- Ketik `keluar` untuk berhenti.
- EOF atau Ctrl+C juga mengakhiri sesi dengan pesan penutup.

## Pipeline

- `src/chatbot.py`: menghubungkan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Response Generator.
- `src/chat_interface.py`: menangani input/output terminal.
- `run_chatbot.py`: titik masuk aplikasi lokal.

## Kebijakan Knowledge Base

Sesuai keputusan arsitektur Tahap 16, Knowledge Base tidak dipanggil untuk menjawab pertanyaan atau percakapan umum. Data dan modul Knowledge Retrieval tetap disimpan terpisah untuk penggunaan terbatas yang ditetapkan proyek; keduanya bukan jalur utama mesin percakapan.

## Batas dukungan

- Antarmuka berbasis terminal.
- Respons percakapan masih dalam tahap penguatan; Response Generator berikutnya akan dikembangkan agar menggunakan frame semantik dan konteks dialog secara komposisional.
- Sistem tidak boleh mengarang fakta yang tidak tersedia dalam pemrosesan atau sumber pengetahuan yang diizinkan.
