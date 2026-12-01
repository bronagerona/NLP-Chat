# Protokol Baseline Evaluasi Semantik, Konteks, dan Respons v2

## Status dan batas

Dokumen ini menetapkan cara mengukur kualitas pipeline percakapan sebelum perubahan perilaku dilakukan. Ini adalah protokol evaluasi, bukan klaim bahwa seluruh metrik sudah tersedia atau bahwa sistem telah mencapai percakapan bebas tanpa batas.

- Sumber korpus: tests/data/percakapan_bebas.json
- Pengujian korpus: tests/test_free_conversation.py
- Pengujian komponen: tests/test_semantic_interpreter.py, tests/test_dialog_manager.py, dan tests/test_response_generator.py
- Ukuran korpus yang terverifikasi pada audit: 9 sesi dan 22 giliran.
- Korpus tidak menyimpan jawaban respons yang harus ditiru.
- Dokumen ini tidak mengubah kode, kamus 550 lema, atau Knowledge Base.

## 1. Inventaris baseline yang benar-benar tersedia

### 1.1 Korpus percakapan

Korpus saat ini mencatat teks masukan dan dua label ekspektasi per giliran: status Parser (cocok, sebagian, tidak_cocok) dan status semantik (lengkap, sebagian, tidak_tersedia). Fokus sesi mencakup:

- rujukan pelaku dan posisi keterangan;
- pertanyaan lanjutan dan topik;
- negasi dan hubungan antarklausa;
- permintaan dan token unknown;
- tanggapan singkat;
- rujukan ambigu subjek/objek;
- rantai pronomina;
- pemutusan rujukan oleh pesan perantara;
- pertanyaan lengkap yang membawa topiknya sendiri.

### 1.2 Pemeriksaan yang sudah dilakukan test

| Area | Bukti test saat ini | Batas bukti |
|---|---|---|
| Parser/semantik per giliran | Status hasil dibandingkan dengan label status korpus | Belum membandingkan seluruh struktur parser/frame terhadap anotasi gold |
| Semantic Interpreter | Test memeriksa sejumlah field seperti pelaku, predikat, objek, polaritas, negasi, keterangan, target pertanyaan, dan pelengkap modal | Belum ada evaluasi cakupan peran semantik atau akurasi sense |
| Dialog Manager | Test memeriksa referen subjek tunggal, rantai pronomina, kasus ambigu, pesan perantara, topik pertanyaan, reset, dan batas riwayat | Belum ada evaluasi objek pronominal yang berhasil diselesaikan, jamak, atau multi-entitas yang luas |
| Response Generator | Test memeriksa realisasi frame, ketidakbergantungan pada label intent, variasi isi sesuai frame, klarifikasi, konteks, dan tidak mengarang jawaban faktual | Assertion umumnya berupa kesetaraan string atau substring; belum ada skor kesetiaan makna lintas korpus |
| Integrasi percakapan | Korpus dijalankan berurutan melalui Chatbot dan respons tidak boleh kosong | Respons tidak kosong bukan bukti respons benar atau alami |

**Kesimpulan baseline:** test saat ini memberi bukti perilaku pada kasus-kasus tertentu, tetapi belum menyediakan metrik agregat kualitas frame, konteks, dan respons. Karena belum ada anotasi gold lengkap, tidak boleh menyatakan akurasi semantik atau kualitas respons dalam persentase.

## 2. Dimensi evaluasi yang harus dipisahkan

Setiap perubahan harus melaporkan dimensi berikut secara terpisah.

1. **Ketepatan struktur sintaksis:** batas klausa/frasa, fungsi S/P/O/Pel/K/agen pasif, dan status cocok/parsial/tidak cocok.
2. **Ketepatan frame semantik:** predikat dan sense bila tersedia; argumen yang benar-benar hadir; fungsi sintaksis asal dan peran semantik berbukti; polaritas, negasi, modalitas, aspek/waktu, kuantifikasi, relasi klausa; status lengkap/parsial/ambigu/tidak tersedia.
3. **Ketepatan konteks dan rujukan:** kandidat referen, resolusi benar atau tidak diselesaikan, kesinambungan topik, pemutusan konteks, dan isolasi antar-sesi.
4. **Kesetiaan respons:** isi didukung frame/konteks, tidak ada argumen/referen/fakta tambahan tanpa bukti, negasi/modalitas/relasi tidak berubah, dan klarifikasi tepat.
5. **Kegunaan percakapan:** relevansi terhadap giliran terakhir, ketepatan klarifikasi, tidak mengulang parafrasa yang tidak menjawab kebutuhan, dan konsistensi antar-giliran.

Jangan gabungkan semua dimensi menjadi satu angka kelulusan karena kegagalan Parser tidak sama dengan kegagalan realisasi respons.

## 3. Format anotasi gold yang direkomendasikan

Anotasi gold harus menggambarkan analisis yang diharapkan, bukan teks respons yang harus diulang. Satu record untuk satu giliran. Contoh konseptual:

    {
      "session_id": "contoh_sesi",
      "turn_id": 1,
      "text": "Aku baca buku.",
      "expected": {
        "parser_status": "cocok",
        "semantic_status": "lengkap",
        "clauses": [{
          "predicate_lemma": "baca",
          "arguments": [
            {"surface": "Aku", "syntactic_function": "S",
             "semantic_role": "pelaku", "role_status": "tertentu"},
            {"surface": "buku", "syntactic_function": "O",
             "semantic_role": "tema", "role_status": "tertentu"}
          ],
          "polarity": "positif"
        }],
        "context": {"reference_expectation": "tidak_memerlukan_resolusi"},
        "response_criteria": [
          "mempertahankan_predikat_dan_argumen",
          "tidak_menambahkan_fakta"
        ]
      }
    }

Ini hanya format ilustrasi, bukan anotasi gold yang sudah dibuat dan bukan kontrak runtime. Label peran pada contoh harus ditinjau secara linguistik sebelum dipakai untuk penilaian resmi.

### Aturan anotasi

- Anotasi hanya informasi yang didukung teks dan konteks yang tersedia.
- Bedakan tidak_tersedia, ambigu, belum_ditentukan, dan parsial; jangan samakan semuanya dengan salah.
- Simpan bentuk permukaan dan fungsi sintaksis agar keputusan semantik dapat diaudit.
- Bila ada beberapa analisis yang sama-sama sah, catat alternatif atau tandai ambigu.
- Untuk respons, catat kriteria semantik dan batas fakta, bukan kalimat balasan baku.
- Setiap perubahan anotasi harus memiliki alasan dan riwayat revisi.

## 4. Skema penilaian

Gunakan jumlah kasus yang dinilai sebagai penyebut dan laporkan jumlah benar/salah/tidak dapat dinilai secara eksplisit.

| Metrik | Cara hitung | Catatan |
|---|---|---|
| Parser exact-status | Jumlah status parser sama dengan gold / kasus berlabel | Laporkan partial dan no-match per kategori |
| Fungsi sintaksis | Unsur dengan fungsi tepat / seluruh unsur yang dianotasi | Jangan campur dengan peran semantik |
| Predikat dan argumen | Predikat serta batas argumen tepat / kasus relevan | Laporkan precision/recall jika anotasi unsur memungkinkan |
| Peran semantik | Peran tepat / argumen dengan label gold pasti | Ambigu/tidak ditentukan dilaporkan terpisah |
| Polaritas/negasi | Kasus dengan polaritas dan cakupan negasi tepat / kasus berlabel | Penanda negatif saja belum membuktikan cakupan tepat |
| Resolusi referen | Resolusi benar / kasus dengan satu referen gold | Kasus ambigu dinilai benar bila sistem tidak memaksakan pilihan |
| Kesetiaan respons | Kriteria semantik terpenuhi / kriteria respons yang dapat dinilai | Tambahan tak berdasar adalah kesalahan kritis |
| Klarifikasi | Kasus yang perlu dan mendapat klarifikasi / seluruh kasus yang perlu klarifikasi | False clarification dilaporkan terpisah |

Jangan menghitung respons tidak kosong sebagai skor kualitas respons. Jangan memberi nilai lulus pada jawaban faktual hanya karena bentuk kalimatnya lancar.

## 5. Kategori kesalahan

Setiap kegagalan diberi satu kategori utama dan boleh memiliki kategori sekunder:

- TOKEN_UNKNOWN: lema/bentuk tidak tersedia.
- MORFOLOGI: bentuk turunan gagal atau salah dipetakan.
- PARSER_BOUNDARY: batas frasa/klausa salah.
- SYNTACTIC_FUNCTION: fungsi sintaksis salah.
- SEMANTIC_ROLE: peran semantik salah atau dipaksakan.
- SENSE_AMBIGUITY: sense tidak cukup bukti atau salah dipilih.
- POLARITY_SCOPE: polaritas/negasi/cakupan salah.
- CLAUSE_RELATION: relasi antarklausa salah/hilang.
- REFERENCE: resolusi referen salah atau konteks bocor.
- RESPONSE_FIDELITY: respons menambah/menghilangkan/mengubah makna.
- RESPONSE_RELEVANCE: respons tidak menanggapi kebutuhan ujaran.
- UNSUPPORTED_FACT: respons menyatakan fakta yang tidak didukung data.
- CLARIFICATION: klarifikasi diperlukan tetapi tidak diminta, atau diminta tanpa alasan.

Kategori utama membantu menentukan subsistem yang perlu diperbaiki. Jangan menambah lema kamus untuk menutupi kegagalan yang sebenarnya berasal dari parser, morfologi, semantik, atau konteks.

## 6. Skenario wajib untuk perluasan korpus

Perluasan dilakukan bertahap dan setiap skenario memiliki kasus positif, negatif, ambigu, serta unknown bila relevan:

- aktif/pasif dengan dan tanpa agen eksplisit;
- subjek gramatikal yang bukan pelaku semantik;
- satu verba dengan beberapa sense;
- argumen wajib yang hilang dan argumen opsional;
- keterangan dengan kemungkinan peran berbeda;
- negasi, modalitas, aspek/waktu dan kuantifikasi;
- pronomina subjek/objek, jamak, multi-entitas, dan pergantian topik;
- pertanyaan lengkap, eliptis, koreksi, dan klarifikasi;
- kalimat majemuk dua klausa dan lebih dari dua klausa;
- token unknown yang harus tetap unknown;
- respons yang harus menolak menebak fakta.

## 7. Prosedur sebelum dan sesudah perubahan

1. Pilih subset korpus tetap sebagai baseline dan simpan versi/identitasnya.
2. Pastikan anotasi gold ditinjau sebelum hasil sistem dibandingkan.
3. Jalankan baseline pada commit sebelum perubahan.
4. Catat hasil per dimensi dan contoh kesalahan, bukan hanya total lulus CI.
5. Terapkan satu perubahan subsistem sesuai checklist.
6. Jalankan kembali subset yang sama dan seluruh regresi.
7. Bandingkan metrik per dimensi; perbaikan satu dimensi tidak boleh menyembunyikan regresi dimensi lain.
8. Tambahkan kasus baru setelah kegagalan dipahami; jangan hapus kasus gagal untuk menaikkan skor.
9. Catat commit, workflow, jumlah kasus, hasil, batas, dan status anotasi pada docs/REKAP_PENGUJIAN_V2.md.

## 8. Keputusan dan pekerjaan yang belum selesai

- Korpus 9 sesi/22 giliran adalah baseline skenario, bukan sampel representatif seluruh Bahasa Indonesia.
- Label status parser/semantik yang ada belum setara dengan anotasi gold frame.
- Belum ada skor agregat resmi untuk kualitas frame, rujukan, atau respons.
- Taksonomi peran semantik dan prosedur anotator perlu disepakati sebelum anotasi luas.
- Belum ada perubahan kode, kamus, atau Knowledge Base dalam pekerjaan protokol ini.

**Kriteria penutupan protokol:** format anotasi, dimensi, aturan ambiguitas/unknown, metrik, kategori kesalahan, dan prosedur pembandingan terdokumentasi; angka kualitas hanya dilaporkan setelah gold set tersedia dan dinilai.
