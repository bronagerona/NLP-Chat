# Antarmuka Chatbot — Tahap 13

## Tujuan

Tahap ini menyediakan antarmuka terminal minimal untuk mengirim beberapa pesan dalam satu sesi dan melihat balasan NLP-Chat. Antarmuka dipisahkan dari pipeline dan aturan NLP.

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

## Pemisahan komponen

- `src/chatbot.py`: menghubungkan Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, dan Response Generator dalam satu kelas sesi.
- `src/chat_interface.py`: menangani input/output terminal saja.
- `run_chatbot.py`: titik masuk untuk menjalankan aplikasi lokal.

## Batas dukungan

- Antarmuka awal berbasis terminal, bukan web atau aplikasi seluler.
- Jawaban faktual belum tersedia karena Knowledge Base dan Retrieval belum dibangun.
- Pertanyaan yang membutuhkan fakta akan menerima respons bahwa informasi belum cukup.
- Sistem mempertahankan konteks dalam memori selama satu proses; belum ada penyimpanan lintas proses.
- Pesan kosong tidak diteruskan ke pipeline dan tidak menambah nomor giliran.

## Pengujian

`tests/test_chatbot.py` menguji alur dari teks sampai respons, beberapa giliran, reset, input kosong, input tidak valid, perintah keluar, dan penanganan EOF.
