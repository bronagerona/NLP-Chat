# Audit Realisasi Frame oleh Response Generator V2

## Tujuan dan batas

Audit ini memeriksa apakah teks respons yang benar-benar dihasilkan mengikuti isi frame semantik untuk pernyataan, pertanyaan, perintah/permintaan, negasi, modalitas, dan relasi klausa. Fokusnya adalah kesetiaan respons terhadap frame, bukan sekadar apakah fungsi tidak melempar exception.

Audit bersifat baca-saja. Tidak ada perubahan runtime, Parser, kamus, atau KB/Retrieval. Kontrak runtime yang diperiksa adalah jalur aktual `Chatbot.kirim()`: Parser → Semantic Interpreter v1 → Dialog Manager → Response Generator. Adapter `semantic_frame_v2.py` belum menjadi sumber frame yang dikonsumsi Response Generator pada jalur ini.

## Ringkasan hasil

| Fenomena | Bukti realisasi aktual | Hasil audit |
|---|---|---|
| Pernyataan | Tes membandingkan frame `Budi makan nasi` dengan respons “Budi makan nasi”; frame berbeda menghasilkan isi berbeda. | Didukung untuk pola sederhana yang diuji. |
| Pertanyaan | Tes pipeline memeriksa target waktu/alasan/cara/lokasi/tujuan/asal/jumlah dan memastikan respons menyatakan informasi jawaban belum tersedia. | Target pertanyaan dipertahankan sebagai jenis informasi yang diminta; generator tidak menjawab fakta yang tidak tersedia. Pertanyaan ya/tidak dan subjek belum dibuktikan setara cakupannya. |
| Perintah/permintaan | Semantic Interpreter membedakan jenis ujaran dan menyimpan `jenis_perintah`, tetapi Response Generator hanya memakai `jenis == perintah` untuk pembuka generik. | Fungsi ujaran umum dikenali, tetapi perintah langsung, larangan, permintaan, permohonan, dan ajakan belum direalisasikan secara berbeda. |
| Negasi | Tes membandingkan frame berisi operator `tidak` dan polaritas negatif dengan respons yang memuat “Aku tidak makan”. Tes pipeline juga mencakup negasi dalam klausa majemuk. | Operator negasi yang dikenali dipertahankan pada contoh teruji. Scope negasi tidak direpresentasikan; generator menyusun operator sebelum predikat dan tidak membuktikan cakupan semantik kompleks. |
| Modalitas | Frame v2 adapter dapat mencatat operator dan jenis modalitas, tetapi jalur Chatbot saat ini memakai Semantic Interpreter v1. Semantic Interpreter v1 tidak mengeluarkan fitur modalitas terpisah; generator tidak membaca field modality. | Belum didukung sebagai fitur eksplisit end-to-end. Kata modal mungkin tetap muncul sebagai bagian string predikat pada pola Parser tertentu, tetapi itu bukan bukti bahwa jenis modalitas/scope dipahami dan dipertahankan. |
| Relasi klausa | Tes membandingkan frame dua klausa dengan respons untuk dan/atau/tetapi/karena/jika/kalau. Generator memvalidasi pasangan relasi dan konjungsi yang didukung. | Didukung terbatas untuk dua klausa dan enam konjungsi tersebut. Relasi lain, jumlah klausa lebih banyak, serta relasi tidak dikenal tidak direalisasikan; generator akan meminta klarifikasi bila bentuk tidak cocok. |

## Bukti kode dan tes

- `src/chatbot.py`: jalur runtime mengirim hasil `interpretasi_semantik()` v1 ke `buat_respons()`; tidak memanggil adapter frame v2.
- `src/semantic_interpreter.py`: membentuk makna v1, jenis pertanyaan/perintah, operator negasi, dan struktur dua klausa; belum menghasilkan field modalitas eksplisit.
- `src/response_generator.py`: selain sapaan, teks isi disusun dari frame; label intent tidak memilih jawaban berdasarkan kategori. Pertanyaan menghasilkan penjelasan target yang belum memiliki jawaban. Perintah memakai pembuka generik. Relasi klausa dibatasi whitelist.
- `tests/test_response_generator.py`: tes membandingkan isi respons dengan frame untuk pernyataan, pertanyaan eliptis, referen hasil resolusi, negasi, dan relasi antarklausa; juga memastikan label intent berbeda tidak mengubah realisasi frame yang sama.
- `tests/test_chatbot.py`: tes integrasi membandingkan keluaran aktual untuk pertanyaan, negasi, relasi antarklausa, serta beberapa pola kalimat aktif/pasif.

## Batas dan tindak lanjut

1. Jangan menyimpulkan modalitas sudah dipahami hanya karena kata seperti `bisa`, `harus`, atau `ingin` kebetulan muncul dalam teks predikat. Diperlukan representasi fitur yang benar-benar terhubung ke jalur runtime dan tes kesetiaan frame.
2. Jenis perintah/permintaan perlu dipertahankan tanpa mengubah intent menjadi pemilih template. Realisasi harus bersumber dari isi dan fungsi ujaran pada frame.
3. Scope negasi/modalitas tetap unknown bila Parser tidak menyediakan bukti; generator tidak boleh menambahkan cakupan hasil tebakan.
4. Relasi klausa hanya boleh direalisasikan jika relasi, konjungsi, urutan, dan klausa sumber tersedia serta cocok.
5. Pertanyaan yang membutuhkan fakta eksternal tetap menyatakan informasi belum tersedia. KB/Retrieval tidak boleh dijadikan fallback runtime.

## Kesimpulan

Audit 5.1 selesai sebagai pemetaan kemampuan dan gap yang dibuktikan kode/tes. Response Generator sudah bersifat komposisional pada subset frame yang didukung, tetapi belum setia secara penuh pada seluruh fitur yang disebut di ruang lingkup: modalitas belum eksplisit end-to-end, jenis perintah belum dibedakan, dan relasi klausa terbatas. Karena itu, hasil audit ini bukan klaim bahwa seluruh kategori sudah didukung; gap tersebut menjadi input pengembangan 5.2 dan evaluasi 5.5.

Tidak ada perubahan runtime, kamus (tetap 550 lemma/12 POS), KB/Retrieval, atau arsitektur konteks.
