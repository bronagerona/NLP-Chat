# Response Generator — Tahap 12

## Tujuan

Response Generator merealisasikan representasi semantik menjadi ujaran balasan. Label intent disimpan sebagai metadata fungsi ujaran, bukan kunci untuk memilih kalimat. Modul tidak mengakses Knowledge Base atau melakukan retrieval.

## Perilaku implementasi awal komposisional

- Sapaan pembuka tetap menjadi satu-satunya respons pembuka yang diizinkan.
- Pernyataan disusun dari pelaku, predikat, objek, pelengkap, keterangan, dan polaritas yang tersedia. Pengujian pipeline memastikan variasi morfologis setara (misalnya `Aku nyanyi lagu.` / `Aku menyanyikan lagu.`) variasi posisi keterangan S-P-K/K-S-P (misalnya `Aku tidur di rumah.` / `Di rumah aku tidur.`), serta pasangan aktif-pasif yang didukung (`Aku tulis surat.` / `Surat ditulis oleh aku.`) menghasilkan respons yang sama. Pada konstruksi pasif, peran agen dan pasien dinormalkan oleh Semantic Interpreter; kapitalisasi awal peran dinormalkan saat realisasi agar posisi sintaksis tidak mengubah respons.
- Pertanyaan dikenali dari target dan topik semantik; sistem tidak mengarang fakta yang tidak tersedia. Jika frame pertanyaan eliptis tidak memiliki predikat tetapi Dialog Manager menyediakan topik aktif yang sah, generator dapat memakai topik tersebut untuk menyatakan informasi yang diminta belum tersedia. Jika frame semantik tidak tersedia sama sekali (misalnya kata tanya tunggal yang belum diparse), generator tetap meminta perumusan ulang; konteks saja tidak digunakan untuk menebak target pertanyaan.
- Konteks Dialog Manager mempertahankan topik pada pertanyaan lanjutan dan memasok referen nominal yang telah diselesaikan secara eksplisit untuk subjek pronominal.
- Klarifikasi menyebut unsur semantik yang belum dikenali jika frame menyediakan informasi tersebut.
- Frame yang belum dapat direalisasikan menghasilkan permintaan perumusan ulang, bukan dialog berdasarkan intent.

## Batas dukungan yang masih terbuka

Implementasi ini merupakan tahap awal. Referen pronominal pada posisi pelaku kini digunakan jika Dialog Manager telah menyelesaikannya dari satu subjek nominal eksplisit pada giliran sebelumnya. Objek pronominal tetap tidak ditebak. Realisasi variasi sintaksis dengan pola/fungsi yang berbeda, hubungan antarklausa, resolusi rujukan yang lebih kaya, variasi ujaran alami, dan pengujian percakapan bebas masih perlu dikembangkan. Pengakuan informasi dalam kalimat bukan jawaban faktual; sistem tidak boleh mengklaim mengetahui fakta yang tidak tersedia.


## Realisasi hubungan antarklausa

Untuk frame `hubungan_antarklausa`, generator membentuk setiap klausa dari peran semantik yang tersedia (pelaku, negasi, predikat, objek, pelengkap, dan keterangan), lalu menghubungkannya memakai konjungsi serta relasi yang diberikan Semantic Interpreter. Cakupan ini mengikuti enam penghubung yang didukung Parser: `dan`, `atau`, `tetapi`, `karena`, `jika`, dan `kalau`. Pada klausa syarat, generator menempatkan klausa syarat lebih dahulu dan menambahkan koma sebelum klausa utama. Negasi yang tercatat pada frame klausa tetap direalisasikan.

Generator hanya menerima dua klausa dengan hubungan yang dikenali dan konsisten. Struktur majemuk yang lebih kompleks, elipsis, dan relasi yang tidak tersedia pada frame belum direalisasikan; sistem meminta perumusan ulang alih-alih menebak.


## Kontrak realisasi pertanyaan eliptis

Generator menerima frame pertanyaan parsial dengan target yang sudah dikenali dan topik dari `konteks_terkait`. Dalam kondisi itu, topik konteks melengkapi predikat yang tidak disebutkan dan respons tetap menyatakan bahwa jawaban faktual belum tersedia. Pengujian unit memeriksa realisasi ini, sementara frame tanpa makna/target yang dapat dikenali tetap menghasilkan klarifikasi. Label intent tidak mengubah isi realisasi frame; variasi frame pada intent yang sama harus mengubah isi sesuai peran semantik.
