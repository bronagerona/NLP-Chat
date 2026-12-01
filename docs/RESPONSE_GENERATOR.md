# Response Generator — Tahap 12

## Tujuan

Response Generator mengubah intent dan status analisis menjadi satu balasan percakapan. Implementasi awal menggunakan template deterministik. Modul ini tidak melakukan pencarian fakta, tidak membuat pengetahuan baru, dan tidak menganggap konteks dialog sebagai bukti kebenaran.

## Antarmuka

`buat_respons(hasil_intent, hasil_semantik=None, hasil_dialog=None)` menerima hasil Intent Recognition serta secara opsional hasil Semantic Interpreter dan Dialog Manager. Hasilnya berupa mapping berisi `status`, `intent`, `respons`, dan `alasan`.

## Template awal

| Intent | Respons |
|---|---|
| `sapaan` | Halo! Ada yang bisa saya bantu? |
| `perkenalan` | Salam kenal! Senang berkenalan denganmu. |
| `pertanyaan` | Menyatakan pertanyaan diterima, tetapi informasi belum cukup untuk menjawab. |
| `permintaan` | Baik, saya akan mencoba membantu. |
| `ucapan_terima_kasih` | Sama-sama! Senang bisa membantu. |
| `permintaan_maaf` | Tidak apa-apa. |
| `perpisahan` | Sampai jumpa! Semoga harimu menyenangkan. |
| intent lain / `unknown` | Meminta pengguna menyampaikan maksud dengan cara lain. |

## Aturan prioritas dan keselamatan

1. Jika Semantic Interpreter memberi status `sebagian` atau Dialog Manager memberi status `perlu_klarifikasi`, generator mengutamakan respons klarifikasi.
2. Intent yang dikenal menerima template khusus.
3. Intent yang tidak dikenal menerima fallback.
4. Pertanyaan tidak dijawab dengan fakta yang tidak tersedia. Konteks terkait dari Dialog Manager tidak dianggap sebagai sumber jawaban.
5. Template bersifat deterministik agar mudah diuji; variasi respons belum diperlukan untuk cakupan awal.
6. Generator hanya membuat teks balasan. Pengelolaan sesi tetap menjadi tugas Dialog Manager.

## Batas dukungan

- Belum ada basis pengetahuan atau mesin pencarian untuk menjawab pertanyaan faktual.
- Belum ada variasi gaya, personalisasi, atau generasi bahasa bebas.
- Nama orang dalam ujaran perkenalan belum disisipkan otomatis ke balasan.
- Respons permintaan hanya berupa pengakuan bahwa sistem akan mencoba membantu; tindakan eksternal belum dijalankan.

## Pengujian

`tests/test_response_generator.py` menguji tujuh template, fallback, klarifikasi, larangan mengarang jawaban, penggunaan konteks secara aman, dan validasi input.
