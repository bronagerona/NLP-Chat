# Response Generator — Tahap 12 dan integrasi Knowledge Base

## Tujuan

Response Generator mengubah intent dan status konteks menjadi balasan deterministik. Integrasi Tahap 15 menambahkan hasil Knowledge Retrieval sebagai sumber jawaban faktual yang eksplisit.

## Antarmuka

`buat_respons(hasil_intent, hasil_semantik=None, hasil_dialog=None, hasil_pengetahuan=None)`

Jika intent adalah `pertanyaan` dan hasil pengetahuan berstatus `ditemukan`, generator menyampaikan jawaban record dan path sumbernya. Jika hasil berstatus `ambigu`, generator meminta pengguna memperjelas topik. Jika tidak ditemukan, generator tidak membuat fakta dan tetap menggunakan respons aman sebelumnya.

## Prioritas

1. Pertanyaan dengan satu hasil Knowledge Base yang ditemukan dijawab dari record bersumber.
2. Pertanyaan dengan beberapa hasil tertinggi yang imbang meminta klarifikasi.
3. Jika tidak ada pengetahuan yang cocok, aturan klarifikasi parser/dialog dan template pertanyaan tetap berlaku.
4. Intent percakapan lain tetap memakai template Tahap 12.

## Batas dukungan

- Generator tidak melakukan pencarian sendiri; retrieval dilakukan oleh modul terpisah.
- Generator tidak menganggap konteks dialog sebagai fakta.
- Jawaban faktual hanya berasal dari record yang memiliki metadata sumber.
- Pencarian awal berbasis kata kunci, bukan semantic search.
