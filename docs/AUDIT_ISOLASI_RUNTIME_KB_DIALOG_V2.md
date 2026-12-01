# Audit Isolasi Runtime dari KB/Retrieval dan Dialog Tetap

Tanggal audit: 2026-12-02  
Metode: inspeksi import/pemanggilan runtime, file KB legacy, generator respons, antarmuka terminal, dan tes regresi. Tidak ada perubahan runtime.

## 1. Jalur runtime aktif

Jalur Chatbot saat ini adalah:

`Chatbot.kirim` → `parse_teks` (Tokenizer, Normalizer, Lexical Analyzer, Morphological Analyzer, Parser) → Semantic Interpreter → Intent Recognition → Dialog Manager → Response Generator.

Audit import pada modul aktif menunjukkan:
- `src/chatbot.py` menghubungkan pipeline NLP dan konteks.
- `src/response_generator.py` hanya membaca frame semantik, konteks, dan intent; docstring modul juga menyatakan tidak mengakses KB/Retrieval.
- `main.py`, Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Tokenizer, Normalizer, Lexical Analyzer, Morphological Analyzer, dan Chat Interface tidak mengimpor modul KB/Retrieval.
- Tidak ditemukan import dinamis atau pemanggilan retrieval pada jalur aktif yang diaudit.

## 2. KB/Retrieval legacy

File berikut masih ada sebagai komponen terpisah:
- `data/knowledge_base.json`
- `src/knowledge_base.py`
- `src/knowledge_retrieval.py`

Komponen tersebut diuji oleh `tests/test_knowledge_retrieval.py`, tetapi tidak dipanggil oleh Chatbot runtime. Keberadaan file dan tes terpisah bukan bukti integrasi runtime. Tidak ada perubahan atau penghapusan terhadap komponen legacy ini.

## 3. Bukti pengujian isolasi

- `tests/test_chatbot.py::test_pipeline_runtime_terisolasi_dari_knowledge_base_dan_retrieval` memeriksa AST import pada modul runtime utama dan menolak import langsung modul knowledge_base/knowledge_retrieval.
- Tes pertanyaan umum dan pertanyaan tentang proyek memastikan Chatbot tidak mengambil jawaban dari KB/Retrieval.
- Tes Response Generator memastikan sapaan dibentuk dari bukti token, dan perintah dibentuk dari frame tanpa pembuka template.
- Tes fragmen sosial memastikan fungsi ujaran dikenali sebagai metadata dengan `respons=None`, bukan fallback kalimat seperti "Sama-sama!".
- Tes unknown/parsial/pertanyaan tanpa fakta memeriksa klarifikasi dan pernyataan informasi tidak tersedia; tidak ada pemanggilan KB sebagai jalan pintas.

Batas bukti: tes AST yang ada memeriksa daftar modul runtime utama, bukan seluruh pohon dependensi secara otomatis. Audit ini melengkapi pemeriksaan tersebut dengan inspeksi modul aktif lainnya dan modul KB legacy.

## 4. Sumber ujaran tetap dan fallback yang ditemukan

Penting membedakan dialog karakter dari pesan teknis sistem.

| Sumber | Bentuk keluaran | Klasifikasi |
|---|---|---|
| Response Generator — pernyataan | Awalan teknis seperti "Saya menangkap informasi berikut:" diikuti frame | Scaffolding respons sistem, bukan dialog alami karakter |
| Response Generator — negasi/larangan | Awalan teknis "Saya menangkap informasi negatif:" atau "Saya memahami larangan ini:" | Scaffolding respons sistem |
| Response Generator — pertanyaan tanpa fakta | Pesan informasi belum tersedia dan tidak dapat dipastikan | Klarifikasi/penjelasan sistem |
| Response Generator — frame parsial/tidak tersedia | Pertanyaan spesifik tentang pelaku/predikat yang kurang, atau pesan umum jika frame tidak ada | Klarifikasi teknis sistem |
| Response Generator — sapaan | Token sapaan yang benar-benar dikenali, dirangkai dengan kapitalisasi dan tanda baca | Bukti leksikal aktual; bukan bank kalimat |
| Response Generator — fragmen sosial | Metadata fungsi sosial dan `respons=None` | Tidak menghasilkan dialog balasan |
| Chatbot — input kosong | "Pesanmu masih kosong. Silakan ketik sesuatu." | Pesan validasi input sistem |
| Chat Interface/main — keluar/reset/error | Petunjuk terminal, pesan reset, pesan error, dan ucapan penutup terminal | Kontrol antarmuka, bukan dialog karakter |

Tidak ditemukan bank dialog, daftar balasan karakter, atau pemilihan kalimat siap pakai untuk menjawab karakter lain. Namun, Response Generator memang masih menghasilkan awalan teknis tetap dan klarifikasi berbentuk kalimat. Keluaran ini tidak boleh diperlakukan sebagai ujaran karakter di game. Status/metadata dan frame harus menjadi masukan logika simulasi; realisasi percakapan karakter masih pekerjaan terpisah.

## 5. Kesimpulan

- KB/Retrieval tetap terisolasi dari jalur runtime Chatbot yang aktif.
- Tidak ditemukan fallback yang mengambil fakta dari KB/Retrieval.
- Tidak ditemukan bank dialog atau template balasan karakter.
- Masih ada pesan sistem tetap, scaffolding respons teknis, klarifikasi, dan pesan terminal. Itu bukan dialog karakter dan harus tetap dipisahkan pada integrasi game.
- Fragmen sosial dikenali melalui Parser/Semantic/Intent; untuk saat ini Response Generator sengaja mengembalikan respons null, bukan kalimat siap pakai.

Tidak ada perubahan runtime, kamus, KB/Retrieval, atau bank dialog. Kamus tetap 550 lemma/12 POS.
