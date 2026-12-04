# Audit Tahap A — Answer Tool dan Realisasi Respons

**Tanggal:** 4 Desember 2026  
**Cakupan:** pembacaan kode pada branch `main`; audit dokumentasi dan alur, tanpa mengubah perilaku runtime.  
**Status:** audit awal selesai; belum merupakan audit seluruh modul semantik dan parser.

## 1. Ringkasan

Answer Tool sudah memiliki fondasi keputusan berbasis makna dan fakta:
- pertanyaan informasi dicocokkan dengan fakta yang memiliki provenance;
- kandidat respons memiliki tujuan komunikatif dan peran;
- kandidat diprioritaskan berdasarkan tujuan percakapan;
- Response Plan membawa jenis tindak tutur, konten semantik, dan bukti.

Namun implementasi saat ini belum memenuhi sasaran respons alami yang luas. Ada tiga batas utama:
1. sejumlah kandidat respons hanya berlaku untuk pola sempit;
2. realisasi bahasa masih memakai frasa/kalimat tetap pada beberapa cabang;
3. untuk banyak pernyataan, kandidat default masih merealisasikan ulang frame masukan, sehingga sistem terdengar seperti mengulang pengguna.

## 2. Temuan per modul

### A. `src/answer_tool.py`

**Bagian yang sudah menjadi fondasi baik**
- `bentuk_jawaban()` menghasilkan proposisi jawaban dan evidence, bukan kalimat bebas.
- Pencocokan mempertimbangkan predikat, subjek/peserta, relasi, dan batas temporal.
- Fakta tanpa provenance tidak dipakai.
- Konflik fakta menghasilkan status klarifikasi, bukan pemilihan nilai secara acak.
- `_tujuan_percakapan()`, `_beri_tujuan_kandidat()`, dan `_pilih_rencana_respons()` memisahkan tujuan dan peran kandidat dari redaksi.
- `_buat_kandidat_respons()` menyimpan kandidat sebagai aksi + isi semantik + bukti.

**Keterbatasan yang teridentifikasi**
- `_kandidat_tanggapan_konsumsi()` hanya mengenali predikat `makan/minum`, lalu membangun kandidat pertanyaan rasa/preferensi jika lema tertentu ada di kamus. Ini aturan domain sempit, bukan mekanisme dialog umum.
- Pengakuan pernyataan pengguna hanya dibuat untuk pola khusus predikat `suka` ketika lawan bicara Joni.
- Pertanyaan lanjutan tujuan hanya dibangun dari keterangan tujuan dalam pernyataan.
- Berbagi fakta persona memerlukan irisan kata topik yang sederhana. Kesamaan kata tidak selalu berarti relevansi semantik.
- Untuk pernyataan lengkap, kandidat default adalah `realisasikan_frame_semantik`; ini berpotensi mengulang isi pengguna dan tidak dengan sendirinya menentukan kontribusi dialog yang relevan.
- Pemilihan acak hanya memecahkan kandidat yang memiliki prioritas sama. Ini bukan algoritma untuk menghasilkan isi baru dan tidak boleh diperlakukan sebagai kemampuan generasi alami.
- Jalur fallback untuk frame belum lengkap memilih klarifikasi, tetapi redaksi klarifikasinya masih ditentukan oleh fungsi realisasi.

### B. `src/response_generator.py`

File ini masih ada pada branch saat audit dilakukan. Karena itu, pernyataan pada spesifikasi Answer Tool v2 bahwa modul Response Generator terpisah telah dihapus tidak cocok dengan keadaan repository saat ini.

Modul tersebut memang menerima Response Plan dan tidak memilih kandidat, tetapi beberapa cabang menghasilkan frasa/kalimat tetap:
- `_pertanyaan_tujuan()` menggunakan pembuka tetap untuk membentuk pertanyaan tujuan.
- `konsep_penilaian` membentuk pertanyaan dari adjektiva dengan susunan tetap.
- `pengakuan_fakta_pengguna` memakai pembuka tetap sebelum frame.
- `alasan_batas_persona` menghasilkan satu kalimat tetap.
- `_jawaban_fakta()` dan realisasi fragmen memakai susunan linear sederhana.

Temuan ini bukan berarti semua konstruksi gramatikal harus dihilangkan. Bahasa memang memerlukan aturan sintaksis. Perbedaannya: aturan tata bahasa menyusun unsur semantik secara produktif; template dialog memilih atau menyisipkan kalimat respons tertentu. Desain berikutnya harus mempertahankan aturan tata bahasa sambil menghindari kalimat karakter yang ditentukan sebelumnya.

### C. `src/response_plan.py`

Kontrak ini relatif netral. Ia memetakan aksi terpilih ke kategori konten dan tindak tutur, lalu membawa isi dan bukti. Tidak ada kalimat siap pakai di modul ini.

Pekerjaan lanjutan: pastikan kontrak cukup kaya untuk menyimpan tujuan, tindak tutur, sikap/posisi, kontribusi informasi, rujukan peserta, batas pengetahuan, dan bukti. Jangan memasukkan teks akhir ke Response Plan.

### D. `src/chatbot.py`

Chatbot mengorkestrasi parser, Semantic Interpreter, Intent Recognition, Dialog Manager, fakta persona, dan Answer Tool. Persona dan fakta karakter diberikan sebagai konteks, bukan dibuat oleh generator.

Catatan audit:
- Respons kosong saat input kosong saat ini berupa teks tetap di Chatbot. Itu adalah pesan antarmuka/validasi input, bukan dialog karakter, tetapi tetap perlu dipisahkan secara konseptual dari respons percakapan.
- `pertanyaan_tertunda` saat ini hanya menyimpan label tujuan tertentu; ini mekanisme konteks pragmatis yang sempit.
- Fakta bawaan Joni disuplai melalui fungsi persona khusus. Perlu memastikan sumber fakta persona tetap eksplisit dan tidak mengarang preferensi.

### E. Evaluasi yang tersedia

Dokumen evaluasi v2 mengakui:
- 17 dari 22 giliran menghasilkan teks, tetapi sebagian merupakan pengulangan/parafrasa;
- fragmen sosial dikenali tanpa balasan;
- klarifikasi untuk token tak dikenal terlalu umum;
- satu kasus topik klausa majemuk tidak terpelihara;
- belum ada penilaian independen atau skor kealamian bahasa.

Angka tersebut tidak boleh ditafsirkan sebagai tingkat keberhasilan dialog alami.

## 3. Ketidaksesuaian dokumentasi yang perlu diperbaiki

1. `docs/SPEC_ANSWER_TOOL_V2.md` menyatakan Response Generator terpisah sudah dihapus, tetapi `src/response_generator.py` masih ada dan dipanggil Answer Tool.
2. Spesifikasi menggambarkan satu pintu pembentukan respons di Answer Tool, tetapi realisasi aktual masih didelegasikan ke `response_generator.py`.
3. Dokumen arsitektur perlu menyebut dengan tepat bahwa keputusan kandidat ada di Answer Tool, sementara realisasi bahasa saat ini berada di modul Response Generator yang dipanggil olehnya.

Dokumentasi perlu diselaraskan sebelum refaktor agar gambaran arsitektur tidak menyesatkan.

## 4. Kesimpulan arsitektur

Joni sudah mempunyai:
- pemahaman frame semantik dasar;
- pencatatan konteks dan fakta;
- jawaban faktual berbasis evidence;
- pemilihan tujuan/peran respons pada sejumlah kategori.

Joni belum mempunyai mekanisme umum yang cukup untuk:
- menyimpulkan kontribusi dialog yang relevan terhadap pernyataan pengguna;
- memilih antara memberi informasi, mengungkap posisi persona yang memang diketahui, bertanya balik, atau tidak menambahkan isi;
- menjaga hubungan antara tujuan komunikatif dan struktur kalimat;
- menghasilkan variasi bahasa produktif tanpa kalimat karakter yang ditanam sebagai template.

Dengan demikian, langkah berikutnya bukan menambah daftar balasan, melainkan memperkaya representasi keputusan respons dan aturan realisasi komposisional.

## 5. Urutan pengembangan yang direkomendasikan

1. **Selaraskan dokumen arsitektur** dengan pemanggilan modul aktual.
2. **Definisikan kontrak keputusan respons** yang membawa tujuan, tindak tutur, kontribusi informasi, sikap yang didukung persona/fakta, peserta, dan evidence.
3. **Bangun evaluasi kemampuan umum** untuk berbagai fungsi ujaran dan hubungan antargiliran; nilai relevansi/grounding terpisah dari kelancaran bahasa.
4. **Kembangkan realisasi komposisional** berbasis peran semantik, fitur gramatikal, urutan konstituen, negasi, modalitas, dan relasi klausa.
5. **Kurangi aturan khusus per topik** hanya setelah mekanisme umum penggantinya tersedia dan regresi diuji.

Tidak ada dialog template baru yang dibuat dalam audit ini. Tidak ada perubahan pada kamus atau data korpus.

## 6. Batas kerja dan penyimpanan

Audit ini hanya dokumen kecil di repository. Tidak ada salinan korpus atau keluaran pembelajaran baru. Batas keras 100 MB untuk seluruh hasil pembelajaran tetap berlaku.
