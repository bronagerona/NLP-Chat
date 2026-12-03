# Rancangan Korpus Percakapan untuk Eksperimen GRU

## Status

Dokumen rancangan. Belum berisi data latih dan belum mengubah runtime NLP-Chat.

## Tujuan

Menyiapkan data percakapan alami untuk eksperimen generator respons berbasis GRU non-LLM. Model belajar dari urutan percakapan dan konteks antargiliran, lalu menghasilkan teks baru.

Korpus adalah bahan pelatihan saja. Korpus tidak boleh dipakai sebagai bank dialog, kamus jawaban, atau sumber pencarian respons saat runtime.

## Batas keras

- Tidak membuat atau memakai bank dialog, daftar balasan siap pakai, maupun template respons.
- Tidak membuat aturan pemetaan kalimat tertentu ke jawaban tertentu.
- Tidak mengambil jawaban dari korpus ketika chatbot berjalan.
- Tidak memakai keluaran NLP-Chat saat ini sebagai target jawaban alami.
- Tidak mengarang data dan mengakuinya sebagai percakapan manusia.
- Tidak memasukkan data pribadi atau percakapan tanpa izin.
- Eksperimen tetap terpisah dari pipeline utama sampai hasilnya dievaluasi dan ada persetujuan untuk integrasi.

## Bentuk data

Satu rekaman mewakili satu sesi percakapan utuh. Sesi terdiri dari beberapa giliran berurutan; setiap giliran memiliki peran pembicara dan teks asli.

Struktur yang direncanakan:

```json
{
  "conversation_id": "id_unik",
  "language": "id",
  "source": "asal_data_yang_disetujui",
  "consent": true,
  "turns": [
    {
      "turn_id": 1,
      "speaker": "user",
      "text": "teks percakapan asli"
    },
    {
      "turn_id": 2,
      "speaker": "partner",
      "text": "balasan alami asli"
    }
  ]
}
```

Nilai teks di atas hanya penanda struktur, bukan contoh dialog atau target pelatihan.

## Cara membentuk sampel pelatihan

- Input model: beberapa giliran sebelumnya sesuai urutan, termasuk penanda peran.
- Target model: giliran berikutnya yang memang berasal dari percakapan sumber.
- Sampel dibuat dari sesi, bukan dari tabel pasangan kalimat terisolasi.
- Pemisahan data latih, validasi, dan uji dilakukan berdasarkan sesi atau sumber percakapan, bukan mengacak giliran secara terpisah. Ini mencegah bagian dari percakapan yang sama bocor ke beberapa bagian data.

## Syarat penerimaan data

1. Berasal dari percakapan nyata yang penggunaannya diizinkan, atau sumber terbuka dengan lisensi yang sesuai.
2. Balasan ditulis oleh manusia dalam konteks percakapan, bukan dibuat untuk mengisi pola tertentu.
3. Memiliki konteks yang cukup untuk memahami giliran balasan.
4. Tidak berisi data pribadi yang tidak diperlukan; identitas sensitif harus dihapus atau disamarkan.
5. Tidak diduplikasi untuk memperbesar jumlah data.
6. Ragam percakapan dijaga: pernyataan, pertanyaan, koreksi, ketidaksetujuan, klarifikasi, dan percakapan multi-giliran.

## Evaluasi eksperimen

Eksperimen tidak dinilai hanya dari kemiripan dengan teks target. Pemeriksaan minimum:

- relevansi balasan terhadap konteks;
- kesinambungan antargiliran;
- kelancaran dan keterbacaan bahasa;
- kemampuan merespons koreksi dan perubahan konteks;
- tidak mengulang atau menyalin panjang teks latih secara tidak semestinya;
- tidak menambahkan fakta yang tidak didukung konteks.

Pilot 50–100 sesi/contoh hanya dapat menguji alur pengolahan data dan pelatihan awal. Jumlah sekecil itu belum cukup untuk menyimpulkan bahwa model mampu bercakap alami.

## Langkah berikutnya

Kumpulkan atau pilih sumber percakapan yang diizinkan. Jangan membuat data latih sampai sumbernya jelas dan disetujui. Setelah itu, lakukan kurasi dan validasi format sebelum menulis kode pelatihan GRU.
