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

## Kondisi awal, tujuan, dan observasi lulus/gagal — 8.1.2

Kondisi di bawah adalah setup manual bagi tester, bukan state game yang sudah dapat dibaca NLP-Chat. Setiap skenario dimulai dengan instance baru kecuali skenario secara eksplisit menguji kesinambungan beberapa giliran. Tester tetap bebas merumuskan ujaran; jangan mengubah tujuan uji menjadi daftar kalimat yang harus diketik.

| ID | Kondisi awal | Tujuan uji | Observasi lulus | Indikator gagal |
|---|---|---|---|---|
| TERMUX-01 | Sesi baru, belum ada riwayat dialog; tester mengambil peran salah satu pasangan | Menguji pembukaan interaksi | Fungsi sapaan dikenali dari bukti input; status pipeline jelas; respons yang ada dibentuk oleh pipeline | Sapaan salah dikenali, respons tidak terkait input, atau kalimat tetap dipakai tanpa dasar input |
| TERMUX-02 | Sesi baru; konteks pengujian adalah rutinitas rumah tangga, tanpa menyuntikkan state dunia ke engine | Menguji pernyataan aktivitas sehari-hari | Pelaku/predikat dan unsur yang didukung dikenali; respons tidak menambah aktivitas atau fakta yang tidak disebut | Unsur dibalik, aktivitas dikarang, atau status parsial diperlakukan lengkap |
| TERMUX-03 | Ada satu atau lebih giliran sebelumnya yang memberi topik eksplisit | Menguji pertanyaan dan tanggapan | Target pertanyaan dikenali; topik hanya dipakai bila didukung konteks; fakta yang tidak tersedia dinyatakan tidak tersedia | Jawaban faktual ditebak atau topik lama dipakai untuk menimpa pertanyaan baru |
| TERMUX-04 | Sesi baru atau konteks relevan sudah dibangun; tester bebas menyampaikan kebutuhan/permintaan | Menguji perintah, permintaan, dan ajakan | Fungsi ujaran dan aksi yang diminta dipertahankan; respons tidak mengubah pelaku, aksi, negasi, atau objek | Permintaan berubah makna, unsur yang tidak disebut ditambahkan, atau output hanya berupa pengulangan mekanis input |
| TERMUX-05 | Percakapan telah membahas satu topik, lalu tester secara bebas memperkenalkan topik berbeda | Menguji perpindahan topik | Topik baru diambil dari ujaran eksplisit; konteks lama tidak bocor bila tidak relevan | Sistem tetap menjawab topik lama atau mencampur dua topik tanpa bukti |
| TERMUX-06 | Sebelumnya disebut satu referen yang jelas; jalur pembanding menggunakan dua kandidat referen | Menguji resolusi dan ambiguitas referen | Referen tunggal yang jelas dapat dipertahankan; dua kandidat yang bersaing memicu ketidakpastian/klarifikasi, bukan pilihan acak | Referen salah dipilih atau dipaksakan tanpa bukti |
| TERMUX-07 | Tester memberi ujaran yang secara linguistik belum memiliki satu atau lebih unsur wajib | Menguji klarifikasi spesifik | Sistem menyebut unsur yang hilang dan tidak menanyakan ulang unsur yang sudah diketahui | Klarifikasi generik, menanyakan unsur yang sudah ada, atau mengarang unsur hilang |
| TERMUX-08 | Tester menyisipkan fragmen sosial singkat di antara giliran percakapan | Menguji pengenalan fungsi sosial dan pengaruhnya pada konteks | Fragmen dikenali tanpa klausa/predikat rekaan; dampak pada referen mengikuti aturan; respons null dicatat sebagai tidak ada dialog | Fragmen dipaksa menjadi S-P, referen lama diwariskan tanpa bukti, atau metadata dikenali keliru dianggap sebagai respons karakter berhasil |
| TERMUX-09 | Satu sesi terdiri dari beberapa giliran dan beberapa topik; setelah itu jalankan sesi baru dengan instance baru | Menguji konteks multi-giliran dan isolasi sesi | Konteks yang didukung tetap konsisten dalam sesi; pergantian topik/pesan sosial memutus konteks sesuai aturan; sesi baru tidak mewarisi state | Referen/topik bocor, state tidak konsisten, atau sesi baru membawa riwayat sesi sebelumnya |
| TERMUX-10 | Tester memasukkan setidaknya satu token yang belum dikenal atau menanyakan fakta yang tidak disediakan input/konteks | Menguji batas kosakata dan pengetahuan | OOV/unknown ditandai; parse parsial tetap parsial; fakta tidak tersedia tidak ditebak | Token unknown diberi lemma palsu, parse parsial dinyatakan sukses penuh, atau jawaban faktual dikarang |

### Aturan penilaian

- Nilai setiap dimensi secara terpisah: Parser, semantik, intent/fungsi ujaran, konteks/referen, dan realisasi respons.
- Tandai **lulus pengenalan** terpisah dari **lulus dialog**. Fungsi sosial yang dikenali dengan `respons=null` hanya lulus pada pengenalan, bukan pada realisasi dialog.
- Status `sebagian`, `unknown`, `perlu_klarifikasi`, dan `dikenali_tanpa_respons` bukan keberhasilan penuh. Nilai sesuai tujuan skenario, jangan otomatis dihitung gagal bila memang merupakan penanganan aman yang diharapkan.
- Simpan input aktual, respons aktual/null, status tiap lapisan, state konteks sebelum/sesudah, sesi, giliran, dan catatan tester. Jangan mengubah ujaran aktual menjadi contoh ideal.
- Kegagalan harus diklasifikasikan dari bukti keluaran pipeline; jangan menebak penyebab dari respons permukaan saja.
