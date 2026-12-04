# Matriks Evaluasi Percakapan — Tahap C

**Status:** rancangan evaluasi bertahap; indikator permukaan sudah ditambahkan ke replay.  
**Tujuan:** mengukur kemampuan dialog secara terpisah tanpa menjadikan teks korpus sebagai jawaban runtime.

## 1. Prinsip evaluasi

- Nilai keputusan dan isi respons, bukan kemiripan dengan satu kalimat contoh.
- Pisahkan ketepatan makna, relevansi, grounding, peserta, konteks, dan mutu realisasi.
- Gunakan kriteria semantik dan batas klaim; jangan menyimpan respons baku untuk ditiru.
- Bedakan metrik otomatis yang objektif dari penilaian pragmatis yang membutuhkan anotasi.
- Kegagalan satu dimensi tidak boleh disamarkan oleh skor gabungan.

## 2. Matriks kemampuan

| Kemampuan | Yang diperiksa | Bukti/ukuran | Status saat ini |
|---|---|---|---|
| Pemahaman masukan | Status parser dan interpretasi semantik | Kecocokan status dengan anotasi; kelak exact frame | Status tersedia; exact frame belum menyeluruh |
| Kesinambungan konteks | Topik dan referen lintas giliran | Kecocokan target konteks dan hasil Dialog Manager | Sudah ada pemeriksaan topik/referen terbatas |
| Jawaban faktual | Nilai yang diminta sesuai fakta | Proposisi, fact ID, provenance, certainty | Ada uji terarah; korpus utama belum cukup |
| Klarifikasi | Slot yang ditanyakan memang belum diketahui | Unknown slot dibandingkan dengan sumber ketidakpastian | Belum lengkap |
| Relevansi respons | Respons memberi kontribusi sesuai giliran sebelumnya | Kriteria semantik per kasus yang ditinjau | Belum dihitung otomatis |
| Non-mirroring | Sistem tidak hanya mengulang masukan | Exact echo, overlap token, serta metadata kontribusi kandidat | Diagnostik permukaan dan klasifikasi kontribusi kandidat tersedia; penekanan kandidat pengulangan belum diterapkan |
| Kesetiaan semantik | Tidak menambah/mengubah klaim | Kriteria batas isi dan perbandingan proposisi | Sebagian tersedia |
| Sudut pandang peserta | Aku/kamu dan referen sesuai speaker/addressee | Identitas peserta dan referen hasil resolusi | Ada skenario tambahan |
| Realisasi bahasa | Struktur gramatikal dan bentuk ujaran wajar | Uji realisasi struktural; penilaian manusia terpisah | Uji gramatikal ada; naturalness belum dinilai independen |
| Abstensi | Tidak mengarang ketika bukti tidak ada/bertentangan | Status abstain/klarifikasi dan evidence kosong/konflik | Sudah memiliki uji faktual |

## 3. Indikator pengulangan permukaan

`scripts/evaluate_answer_tool.py` kini menghitung untuk setiap giliran:

- `exact_echo`: token masukan dan respons sama setelah normalisasi kapitalisasi/tanda baca.
- `response_token_overlap_ratio`: proporsi token respons yang juga muncul pada masukan.
- `high_overlap_surface_signal`: respons memiliki minimal tiga token dan rasio overlap sekurangnya 0,8.
- Ringkasan jumlah salinan persis, sinyal overlap tinggi, dan respons kosong.

Indikator tersebut bukan skor kualitas:
- Jawaban faktual yang sangat ringkas dapat memakai kata dari masukan dan tetap benar.
- Pengulangan dapat terjadi karena konstruksi gramatikal yang sah.
- Parafrasa dapat memiliki overlap rendah tetapi tetap tidak relevan.
- Karena itu, overlap hanya menandai kasus untuk inspeksi; tidak otomatis menggagalkan respons.

## 4. Kriteria relevansi yang harus dianotasi

Setiap kasus evaluasi respons sebaiknya memiliki kriteria semantik berikut, tanpa menuliskan kalimat jawaban yang harus ditiru:

- kontribusi yang diharapkan terhadap giliran sebelumnya;
- informasi yang boleh dinyatakan;
- informasi yang dilarang diasumsikan;
- fakta/evidence yang harus dipakai bila respons faktual;
- kondisi ketika klarifikasi atau abstensi diperlukan;
- kondisi ketika tidak ada kontribusi leksikal yang dapat dibenarkan.

Anotasi ini menilai ruang jawaban yang sah, bukan satu redaksi tunggal.

## 5. Urutan implementasi

1. Selesaikan pemeriksaan otomatis indikator pengulangan dan pastikan CI.
2. Tambahkan pemeriksaan struktural grounding: setiap klaim faktual memiliki evidence.
3. Tambahkan validasi slot klarifikasi terhadap sumber ketidakpastian.
4. Perluas skenario pertukaran peserta, koreksi, penolakan, elipsis, dan pertanyaan lanjutan menggunakan anotasi semantik.
5. Pisahkan penilaian relevansi dan naturalness dari metrik permukaan; jangan mengklaim otomatis bila belum ada evaluator yang valid.

## 6. Batas

- Tidak ada kalimat dialog template, bank jawaban, atau respons korpus yang dipindahkan ke runtime.
- Tidak ada penilaian otomatis naturalness berdasarkan overlap token.
- Korpus besar tetap offline; hasil turunan tidak boleh melewati 100 MB.
- Penambahan kasus uji tidak boleh mengubah perilaku runtime kecuali perubahan algoritma terpisah memang dirancang dan diuji.



## Metadata keputusan kontribusi (Tahap D awal)

Kandidat Answer Tool kini membawa:
- `contribution`: fungsi kontribusi yang diklaim kandidat;
- `decision_basis.kind`: kategori dasar keputusan;
- `decision_basis.evidence_ids`: ID fakta pendukung yang dibawa kandidat.

Response Plan meneruskan metadata ini. Dengan demikian evaluator dan audit dapat membedakan respons yang menjawab informasi, menambah fakta berbukti, mengakui isi, melanjutkan topik, menangani kekurangan informasi, menanggapi instruksi, atau hanya merealisasikan ulang frame masukan. Klasifikasi ini belum mengubah pemilihan kandidat dan tidak boleh dibaca sebagai penilaian relevansi otomatis.


### Pemilihan kandidat kontribusi (Tahap D)

Answer Tool kini tidak hanya memberi label kontribusi. Pemilih kandidat menerapkan urutan: prioritas tujuan/peran, peringkat kontribusi, kemudian jumlah bukti yang terhubung. Pengulangan makna masukan kalah dari kontribusi yang lebih berguna pada prioritas tujuan yang sama. Bila tidak ada alternatif, kandidat pengulangan tetap menjadi fallback agar sistem tidak membuang satu-satunya rencana yang tersedia. Pengacakan dibatasi pada kandidat yang benar-benar setara.

Ini adalah perbaikan keputusan kandidat, bukan bukti bahwa seluruh respons sudah alami. Evaluasi berikutnya tetap perlu memeriksa kualitas respons yang benar-benar dihasilkan.


### Komposisi multi-fakta untuk jawaban persona

Answer Tool kini dapat membentuk satu kandidat jawaban dari beberapa fakta persona yang bertopik terkait, termasuk setelah ditemukan jawaban negatif utama. Pemilihan fakta memeriksa identitas persona, irisan topik, kelengkapan frame, deduplikasi, dan konflik polaritas. Setiap proposisi membawa ID bukti sendiri.

Uji otomatis memakai fakta persona buatan yang eksplisit (bukan dialog template) untuk memastikan dua proposisi dapat digabungkan dan sudut pandang Joni menjadi orang pertama. Ini belum membuktikan seluruh jawaban percakapan menjadi alami; evaluasi runtime dan cakupan relevansi masih perlu diperluas.


### Pemeriksaan kecocokan slot semantik

Pencocokan fakta untuk pertanyaan predikat kini ikut memeriksa objek dan pelengkap yang disebut secara eksplisit. Perbedaan nilai yang sama-sama tercatat pada pertanyaan dan fakta akan menolak kecocokan. Fakta yang tidak mencatat objek/pelengkap tetap dapat mendukung klaim umum, tetapi tidak mengisi slot yang hilang.


### Jawaban positif persona multi-fakta

Jalur jawaban positif kini dapat menghasilkan satu Response Plan berisi beberapa proposisi persona ketika pertanyaan ditujukan kepada Joni dan lebih dari satu fakta terkait ditemukan. Tiap proposisi dipertahankan sebagai struktur semantik dan dilengkapi ID bukti. Jika tidak ada fakta tambahan, jawaban positif tetap memakai jalur lama. Pengujian mencakup penggabungan dua fakta positif serta pembatasan agar mekanisme ini tidak dipakai untuk pertanyaan yang ditujukan kepada peserta lain.


### Evaluasi relevansi fakta kontekstual

Pemeriksaan relevansi sekarang membedakan kesamaan kata dari kesamaan peran semantik. Fakta dapat dikaitkan melalui predikat yang sama, unsur konten objek/pelengkap yang berpadanan, atau relasi modal pelengkap-ke-predikat; keterangan harus cocok jenis dan nilainya. Pengujian regresi memastikan fakta yang cocok pada objek/pelengkap tetap dapat digunakan dan kemiripan kata lintas peran tidak otomatis dianggap relevan.


### Rantai kejadian temporal

Skenario temporal kini mencakup pertanyaan dengan acuan eksplisit (“setelah makan”, “sebelum mandi”) dan acuan implisit (“Apa yang aku lakukan kemudian?”). Untuk bentuk implisit, Answer Tool memilih kejadian lanjutan dari rantai yang sama berdasarkan nomor urutan, giliran sumber, dan identitas peserta. Uji regresi memastikan kejadian kedua dapat dijawab tanpa menyebut predikat kejadian pertama. Cakupan ini belum berarti semua bentuk waktu atau urutan lintas giliran sudah didukung.
