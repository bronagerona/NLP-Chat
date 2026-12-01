# Antarmuka Chatbot — Tahap 13 dan Knowledge Retrieval

## Tujuan

Antarmuka terminal menyediakan sesi percakapan. Pipeline chatbot kini juga melakukan pencarian Knowledge Base untuk intent pertanyaan.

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

- `src/chatbot.py`: menghubungkan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Knowledge Retrieval, dan Response Generator.
- `src/chat_interface.py`: menangani input/output terminal.
- `run_chatbot.py`: titik masuk aplikasi lokal.

Untuk pertanyaan, chatbot mencari record pada `data/knowledge_base.json`. Jawaban yang ditemukan menyertakan path sumber. Jika tidak ada kecocokan yang memadai, chatbot tidak mengarang jawaban.

## Batas dukungan

- Antarmuka berbasis terminal.
- Basis pengetahuan awal hanya memuat informasi proyek NLP-Chat.
- Retrieval menggunakan kecocokan kata kunci eksplisit; sinonim dan parafrasa belum didukung.
- Pengetahuan tidak disimpan lintas proses di luar berkas JSON.
