# Evaluasi Percakapan Bebas — Tahap 17

## Tujuan

Korpus ini berisi percakapan multi-giliran baru untuk menguji pemrosesan NLP-Chat dalam batas grammar dan parser yang telah ditetapkan. Korpus dibuat sebagai data uji, bukan sebagai sumber pengetahuan atau jawaban percakapan.

## Data dan validasi

- Korpus: `tests/data/percakapan_bebas.json`
- Validasi struktur: `tests/test_free_conversation.py`
- Setiap sesi memiliki identitas, fokus evaluasi, dan sekurang-kurangnya dua giliran pengguna.
- Setiap giliran mencatat teks masukan serta status parser dan semantik yang diharapkan.
- Korpus sengaja tidak menyimpan teks respons yang harus diulang. Respons harus tetap dibentuk oleh pipeline dari frame semantik dan konteks Dialog Manager.

## Skenario awal

1. Resolusi rujukan pelaku bersama variasi keterangan depan K-S-P.
2. Pernyataan yang diikuti pertanyaan objek.
3. Perubahan polaritas dan hubungan antarklausa.
4. Permintaan yang diikuti masukan dengan token di luar kamus untuk memicu klarifikasi.
5. Pernyataan yang diikuti tanggapan singkat.

Korpus ini belum membuktikan bahwa seluruh percakapan berhasil. Setiap skenario akan dijalankan melalui chatbot dan dievaluasi terpisah pada butir Tahap 17 berikutnya.

## Batas

Korpus hanya memakai pola dan kosakata yang memang tersedia pada cakupan saat ini, kecuali kasus batas yang sengaja menguji token tidak dikenal. Tidak ada record Knowledge Base, jawaban faktual, atau template dialog yang dijadikan sumber percakapan.


## Eksekusi korpus

Setiap sesi dijalankan berurutan melalui `Chatbot` dengan satu konteks sesi. Test memeriksa status parser dan semantik per giliran sesuai korpus serta memastikan respons terbentuk. Ini belum menilai secara penuh ketepatan respons atau kesinambungan konteks; penilaian tersebut dicatat sebagai pekerjaan terpisah di Tahap 17.


## Pengujian isi respons

Test perilaku percakapan memeriksa bahwa respons memuat isi semantik untuk pernyataan dan tanggapan, mempertahankan topik pada pertanyaan lanjutan tanpa mengarang fakta, mempertahankan penanda negasi, merealisasikan permintaan, serta meminta klarifikasi untuk masukan parsial. Penanda negasi sederhana dipertahankan secara eksplisit pada teks hasil generator.


## Kesinambungan konteks

Pengujian konteks memakai dua sesi korpus. Satu menguji penyelesaian rujukan pelaku `dia` dari subjek nominal `Anak` pada giliran sebelumnya bersama keterangan depan K-S-P. Satu lagi menguji topik pertanyaan lanjutan `baca` dan memastikan generator tidak mengarang jawaban faktual. Resolusi objek pronominal tetap di luar cakupan.
