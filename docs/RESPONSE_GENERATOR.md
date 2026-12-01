# Response Generator — Tahap 12

## Tujuan

Response Generator merealisasikan representasi semantik menjadi ujaran balasan. Label intent disimpan sebagai metadata fungsi ujaran, bukan kunci untuk memilih kalimat. Modul tidak mengakses Knowledge Base atau melakukan retrieval.

## Perilaku implementasi awal komposisional

- Sapaan pembuka tetap menjadi satu-satunya respons pembuka yang diizinkan.
- Pernyataan disusun dari pelaku, predikat, objek, pelengkap, keterangan, dan polaritas yang tersedia.
- Pertanyaan dikenali dari target dan topik semantik; sistem tidak mengarang fakta yang tidak tersedia.
- Konteks Dialog Manager dapat membantu mempertahankan topik pada pertanyaan lanjutan.
- Klarifikasi menyebut unsur semantik yang belum dikenali jika frame menyediakan informasi tersebut.
- Frame yang belum dapat direalisasikan menghasilkan permintaan perumusan ulang, bukan dialog berdasarkan intent.

## Batas dukungan yang masih terbuka

Implementasi ini merupakan tahap awal. Realisasi variasi sintaksis yang lebih luas, hubungan antarklausa, resolusi rujukan yang lebih kaya, variasi ujaran alami, dan pengujian percakapan bebas masih perlu dikembangkan. Pengakuan informasi dalam kalimat bukan jawaban faktual; sistem tidak boleh mengklaim mengetahui fakta yang tidak tersedia.
