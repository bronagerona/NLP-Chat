# Audit Alur Respons — Tahap 16

Tanggal: 1 Desember 2026

## Tujuan audit

Memeriksa apakah hasil modul linguistik yang sudah dibangun benar-benar menjadi dasar pembentukan respons chatbot, sesuai keputusan arsitektur: Knowledge Base hanya boleh dipakai untuk sapaan/pembuka awal; percakapan berikutnya harus diproses oleh sistem NLP dan konteks dialog.

## Berkas yang diperiksa

- `src/chatbot.py`
- `src/response_generator.py`
- `src/parser.py`
- `src/semantic_interpreter.py`
- `src/intent_recognition.py`
- `src/dialog_manager.py`
- `tests/test_chatbot.py`
- `tests/test_response_generator.py`
- Dokumentasi Semantic Interpreter, Dialog Manager, Response Generator, dan antarmuka chatbot.
- `data/knowledge_base.json`

## Temuan

### 1. Knowledge Retrieval masih menjadi jalur utama untuk semua pertanyaan

Di `src/chatbot.py`, setiap input dengan intent `pertanyaan` memanggil `cari_pengetahuan()`. Akibatnya, pertanyaan percakapan biasa maupun pertanyaan lanjutan diarahkan ke pencarian record Knowledge Base. Ini tidak sesuai dengan keputusan arsitektur terbaru.

### 2. Response Generator masih berbasis template intent

Di `src/response_generator.py`, sebagian besar intent dipetakan ke satu teks tetap melalui `_TEMPLATE`. Frame semantik dan konteks dialog terutama dipakai untuk memutuskan klarifikasi; keduanya belum menjadi bahan utama untuk menyusun respons yang berbeda sesuai isi kalimat.

### 3. Semantic Interpreter sudah menghasilkan frame makna, tetapi belum dimanfaatkan untuk menghasilkan balasan

Frame sudah memuat jenis ujaran, pelaku, predikat, objek, pelengkap, keterangan, polaritas, dan target pertanyaan untuk pola yang didukung. Namun Response Generator belum mengolah unsur-unsur tersebut menjadi respons komposisional.

### 4. Dialog Manager sudah menyimpan konteks, tetapi belum menggerakkan isi respons

Dialog Manager menyimpan riwayat, rujukan nominal, topik predikat, dan konteks terkait untuk pertanyaan lanjutan. Saat ini konteks terkait tidak digunakan untuk membentuk respons lanjutan; ia hanya diteruskan sebagai data tambahan dan tidak menghasilkan jawaban.

### 5. Pengujian saat ini mengunci perilaku template dan retrieval

Test Response Generator memeriksa teks template tetap. Test Chatbot juga mengharapkan pertanyaan faktual diarahkan ke Knowledge Base. Pengujian tersebut perlu direvisi ketika kebijakan arsitektur baru diterapkan, sambil mempertahankan test keselamatan agar sistem tidak mengarang fakta.

## Kesimpulan audit

Pipeline modul linguistik sudah terhubung secara teknis, tetapi kemampuan pemrosesan linguistik belum menjadi dasar utama respons. Kekurangan utama berada pada integrasi alur chatbot dan strategi Response Generator, bukan pada kebutuhan untuk mengganti kamus atau mengulang seluruh tahapan parser dan semantik.

## Arah perbaikan

1. Hentikan pemanggilan Knowledge Retrieval untuk pertanyaan umum dan percakapan setelah pembuka awal.
2. Pertahankan Knowledge Base sebagai modul terpisah; jangan hapus datanya atau mengubah kamus.
3. Rancang respons komposisional berdasarkan intent, frame semantik, dan konteks dialog.
4. Gunakan struktur pertanyaan yang dipahami parser untuk menghasilkan tanggapan percakapan yang sesuai. Bedakan pemahaman struktur pertanyaan dari kemampuan menjawab fakta yang belum diketahui.
5. Gunakan konteks dialog untuk pertanyaan lanjutan hanya bila rujukan dan relasinya didukung; jika tidak, minta klarifikasi yang spesifik.
6. Ubah test agar menguji kontribusi nyata parser, semantik, dan konteks, bukan sekadar kecocokan template.
7. Pertahankan prinsip tidak mengarang fakta dan jangan mengubah kamus 550 lema tanpa proses penerimaan lema.

## Batas klaim

Audit ini tidak menyatakan bahwa sistem sudah mampu bercakap-cakap bebas. Audit hanya mengidentifikasi jalur kode yang sekarang menghambat pemanfaatan hasil NLP dan menetapkan arah perbaikannya.
