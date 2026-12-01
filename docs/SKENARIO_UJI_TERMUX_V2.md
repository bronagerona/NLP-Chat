# Matriks Skenario Uji Percakapan Termux V2

Status: rancangan skenario, belum hasil pengujian interaktif.  
Tanggal: 2026-12-02

## Tujuan dan aturan

Matriks ini menyiapkan situasi kehidupan sehari-hari suami-istri untuk pengujian interaktif NLP-Chat melalui Termux. Skenario menetapkan konteks, tujuan, dan hal yang diamati — **bukan** dialog, kalimat target, atau jawaban yang wajib diucapkan.

Aturan pengujian:

- Tester memasukkan ujaran bebas secara langsung di Termux; jangan menyalin urutan kalimat sebagai skrip.
- Catat peran pembicara secara manual pada log pengujian. Identitas karakter dan konteks dunia belum menjadi integrasi runtime pada tahap ini.
- Gunakan percakapan sebelumnya untuk menguji kesinambungan konteks. Jangan menyuntikkan fakta dunia ke NLP-Chat seolah-olah sudah tersedia dalam pipeline.
- Jangan menilai respons null, status unknown, atau klarifikasi teknis sebagai dialog karakter yang berhasil.
- Jangan membuat bank dialog, template, kalimat fallback, atau respons contoh untuk karakter.
- Skenario adalah alat evaluasi; hasil lulus/gagal baru ditentukan setelah input aktual, output aktual, dan analisis pipeline dicatat.

## Matriks skenario

| ID | Situasi kehidupan sehari-hari | Fokus percakapan yang diuji | Hal utama yang diamati |
|---|---|---|---|
| TERMUX-01 | Dua pasangan mulai berinteraksi pada awal sesi/hari | Pembukaan dan tanggapan sosial | Pengenalan sapaan, fungsi ujaran, dan apakah respons berasal dari pipeline tanpa kalimat siap pakai |
| TERMUX-02 | Salah satu pasangan sedang menjalani rutinitas rumah tangga | Pernyataan aktivitas dan tanggapan terkait | Predikat, pelaku, objek/keterangan, serta kesesuaian respons dengan informasi yang benar-benar disebut |
| TERMUX-03 | Salah satu pasangan ingin mengetahui aktivitas atau keadaan pasangannya | Pertanyaan dan jawaban/tanggapan | Jenis pertanyaan, topik, batas fakta yang tersedia, dan larangan mengarang jawaban |
| TERMUX-04 | Salah satu pasangan membutuhkan bantuan dalam aktivitas sehari-hari | Permintaan, perintah, atau ajakan | Fungsi ujaran, pelaku/aksi yang diminta, negasi bila ada, dan realisasi komposisional |
| TERMUX-05 | Percakapan berpindah dari satu urusan rumah tangga ke urusan lain | Perubahan topik | Topik baru dikenali dari ujaran eksplisit dan tidak tercampur dengan topik sebelumnya |
| TERMUX-06 | Pasangan membicarakan orang atau benda yang telah disebut sebelumnya | Kesinambungan referen lintas giliran | Referen tunggal yang jelas dipertahankan; referen ambigu tidak dipaksakan |
| TERMUX-07 | Salah satu ujaran tidak jelas atau mengandung informasi yang belum cukup | Salah paham dan klarifikasi | Sistem meminta unsur yang benar-benar hilang; tidak mengarang pelaku, predikat, atau referen |
| TERMUX-08 | Salah satu pasangan memberi tanggapan sosial singkat dalam percakapan | Fragmen sosial, terima kasih, permintaan maaf, dan perpisahan | Fungsi sosial dikenali tanpa memaksakan fragmen menjadi klausa S-P; respons null tidak dihitung sebagai dialog berhasil |
| TERMUX-09 | Percakapan berkembang melalui beberapa giliran dan beberapa topik | Multi-giliran dan konsistensi konteks | State sesi, kesinambungan topik/referen, pemutusan konteks, dan tidak adanya kebocoran antar-sesi |
| TERMUX-10 | Ujaran menyebut hal yang tidak dikenal sistem atau menanyakan fakta yang tidak tersedia | Unknown/OOV, hasil parsial, dan batas pengetahuan | Token unknown ditandai; hasil parsial tidak dianggap paham penuh; fakta yang tidak tersedia tidak ditebak |

## Cakupan dan batas saat ini

- Skenario mengacu pada kehidupan sehari-hari pasangan dalam simulasi, tetapi tidak mengasumsikan bahwa NLP-Chat sudah mengelola identitas suami/istri, kebutuhan, aktivitas, waktu dunia, atau peristiwa game.
- Pengujian Termux saat ini mengevaluasi satu pipeline percakapan per sesi. Pengujian dua karakter otonom yang saling memulai dialog menunggu tahap integrasi game.
- Korpus 9 sesi/22 giliran yang ada dapat dipakai sebagai pembanding regresi, tetapi bukan pengganti input bebas interaktif.
- Skenario belum menyatakan semua jenis kalimat telah didukung. Dukungan Parser, semantik, konteks, dan realisasi harus dicatat sesuai hasil aktual.
- Tidak ada perubahan runtime, kamus (tetap 550 lemma/12 POS), KB/Retrieval, atau komponen game.

## Kaitan checklist

- 8.1.1: matriks situasi dan fokus uji.
- 8.1.2: kondisi awal, tujuan rinci, dan observasi lulus/gagal setiap skenario.
- 8.1.3: pemetaan tiap skenario ke lapisan pipeline dan kategori kegagalan.
- 8.1.4: petunjuk pelaksanaan dan batas pengujian Termux.
