# Response Generator — Tahap 12 dan penguatan Tahap 16

## Tujuan

Response Generator membentuk balasan dari hasil Intent Recognition, Semantic Interpreter, dan Dialog Manager. Modul ini tidak melakukan pencarian pengetahuan dan tidak mengakses Knowledge Base.

## Antarmuka

`buat_respons(hasil_intent, hasil_semantik=None, hasil_dialog=None)`

## Perilaku saat ini

- Klarifikasi didahulukan jika hasil semantik parsial atau Dialog Manager meminta klarifikasi.
- Tujuh intent awal masih memiliki template dasar sebagai perilaku sementara.
- Intent yang tidak dikenali menggunakan fallback.
- Pertanyaan tidak dijawab dengan mengambil record Knowledge Base.
- Respons faktual tidak boleh dikarang jika frame semantik dan pengetahuan yang diizinkan tidak menyediakan dasar jawaban.

## Arah pengembangan Tahap 16

Template intent bukan target akhir. Generator akan dikembangkan agar menggunakan unsur frame semantik (pelaku, predikat, objek, pelengkap, keterangan, polaritas, jenis ujaran) dan konteks dialog untuk membentuk respons yang sesuai isi percakapan. Perubahan dilakukan bertahap dan disertai integration test.

## Batas dukungan

- Respons komposisional belum diimplementasikan sepenuhnya.
- Konteks dialog yang belum jelas tidak boleh dipaksakan menjadi rujukan.
- Generator tidak mengarang fakta atau menyimpulkan informasi yang tidak didukung sistem.
