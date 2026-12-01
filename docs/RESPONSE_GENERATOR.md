# Response Generator — Tahap 12

## Tujuan

Response Generator merealisasikan representasi semantik menjadi ujaran balasan. Label intent disimpan sebagai metadata fungsi ujaran, bukan kunci untuk memilih kalimat. Modul tidak mengakses Knowledge Base atau melakukan retrieval.

## Perilaku implementasi awal komposisional

- Sapaan pembuka tetap menjadi satu-satunya respons pembuka yang diizinkan.
- Pernyataan disusun dari pelaku, predikat, objek, pelengkap, keterangan, dan polaritas yang tersedia. Pengujian pipeline memastikan variasi morfologis yang bermakna setara (misalnya `Aku nyanyi lagu.` / `Aku menyanyikan lagu.`) menghasilkan respons yang sama.
- Pertanyaan dikenali dari target dan topik semantik; sistem tidak mengarang fakta yang tidak tersedia.
- Konteks Dialog Manager mempertahankan topik pada pertanyaan lanjutan dan memasok referen nominal yang telah diselesaikan secara eksplisit untuk subjek pronominal.
- Klarifikasi menyebut unsur semantik yang belum dikenali jika frame menyediakan informasi tersebut.
- Frame yang belum dapat direalisasikan menghasilkan permintaan perumusan ulang, bukan dialog berdasarkan intent.

## Batas dukungan yang masih terbuka

Implementasi ini merupakan tahap awal. Referen pronominal pada posisi pelaku kini digunakan jika Dialog Manager telah menyelesaikannya dari satu subjek nominal eksplisit pada giliran sebelumnya. Objek pronominal tetap tidak ditebak. Realisasi variasi sintaksis dengan pola/fungsi yang berbeda, hubungan antarklausa, resolusi rujukan yang lebih kaya, variasi ujaran alami, dan pengujian percakapan bebas masih perlu dikembangkan. Pengakuan informasi dalam kalimat bukan jawaban faktual; sistem tidak boleh mengklaim mengetahui fakta yang tidak tersedia.
