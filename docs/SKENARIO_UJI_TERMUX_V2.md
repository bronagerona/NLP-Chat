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

## Pemetaan skenario ke lapisan pipeline — 8.1.3

Pemetaan ini menunjukkan lapisan yang perlu diamati, bukan dugaan awal bahwa kesalahan pasti berasal dari lapisan tersebut. Penetapan penyebab harus mengikuti bukti aktual dari log/hasil setiap modul.

| ID | Tokenizer / Normalizer | Lexical / Morphology | Parser | Semantic Interpreter | Intent Recognition | Dialog Manager | Response Generator |
|---|---|---|---|---|---|---|---|
| TERMUX-01 | batas token dan tanda baca sapaan | lemma bukti sapaan | pengenalan fragmen/sapaan | fungsi sosial | label sapaan | awal sesi tanpa referen lama | realisasi dari bukti leksikal |
| TERMUX-02 | token aktivitas dan urutan | lemma/POS, imbuhan, OOV | S-P-(O/K) yang didukung | pelaku, predikat, argumen | pernyataan | penyimpanan konteks aktivitas yang benar-benar disebut | kesetiaan isi terhadap frame |
| TERMUX-03 | kata tanya dan token topik | lemma kata tanya/topik | jenis dan target pertanyaan | target, topik, ketersediaan fakta | intent pertanyaan | topik eksplisit vs topik warisan | tidak mengarang fakta; klarifikasi bila perlu |
| TERMUX-04 | token penanda perintah/permintaan | lemma verba dan objek | pola perintah/permintaan | fungsi ujaran, pelaku, aksi, objek, negasi | permintaan/perintah/ajakan | konteks pelaku dan aksi | realisasi fungsi tanpa mengubah frame |
| TERMUX-05 | batas ujaran dan kata topik baru | pengenalan lemma topik | struktur klausa/topik | predikat dan topik baru | perubahan fungsi/intent bila terjadi | reset/peralihan topik | tidak membawa isi topik lama tanpa dukungan |
| TERMUX-06 | pronomina dan penyebutan referen | lemma pronomina/nomina | fungsi subjek/objek | kandidat referen | intent ujaran lanjutan | resolusi tunggal atau ambigu | mempertahankan referen atau meminta klarifikasi |
| TERMUX-07 | token unsur yang tersedia | pengenalan lemma unsur diketahui | status parsial dan unsur hilang | frame parsial | intent yang dapat dikenali | konteks hanya mengisi bagian yang diizinkan | klarifikasi spesifik, bukan kalimat fallback |
| TERMUX-08 | token fragmen dan penanda sosial | lemma pembentuk bukti sosial | fragmen sosial tanpa klausa rekaan | fungsi sosial | fragmen_sosial | aturan pemutusan/pemeliharaan referen | respons null atau realisasi yang benar-benar tersedia; jangan klaim sukses dari metadata |
| TERMUX-09 | tokenisasi tiap giliran | stabilitas analisis per giliran | struktur tiap input | makna tiap giliran | intent tiap giliran | kesinambungan, pergantian topik, isolasi sesi | relevansi dan konsistensi lintas giliran |
| TERMUX-10 | deteksi token unknown | status OOV dan analisis morfologi konservatif | parsial/tidak cocok sesuai bukti | makna tidak tersedia | unknown atau intent terbatas | tidak menyimpan fakta yang tidak diketahui | tidak menebak lemma atau jawaban |

### Kategori klasifikasi kegagalan

1. **Tokenizer/Normalizer:** token hilang/tergabung, urutan token keliru, atau normalisasi mengubah bentuk secara tidak semestinya.
2. **Lexical Analyzer:** lemma/POS salah atau kata yang ada di kamus tidak ditemukan.
3. **Morphological Analyzer:** pemenggalan afiks/klitik salah, lemma dasar salah, atau false positive terhadap token unknown.
4. **Parser:** fungsi sintaksis, rentang, pola, jumlah klausa, atau status cocok/sebagian/tidak cocok tidak sesuai struktur input.
5. **Semantic Interpreter:** frame/argumen/fungsi semantik salah, makna tidak tersedia dianggap ada, atau informasi dari kamus dipakai di luar kontrak.
6. **Intent Recognition:** fungsi/intent ujaran tidak sesuai bukti teks dan frame.
7. **Dialog Manager:** referen/topik diwariskan, dihapus, atau dipilih tanpa dasar konteks yang cukup.
8. **Response Generator:** respons menyimpang dari frame/konteks, mengarang fakta, menggunakan fallback siap pakai, atau respons null keliru dianggap dialog berhasil.
9. **Kontrak/integrasi:** field hilang, tipe/status tidak konsisten, atau hasil antarmodul tidak dapat dikonsumsi lapisan berikutnya.

Satu kegagalan dapat melibatkan lebih dari satu lapisan. Catat lapisan pertama yang menunjukkan penyimpangan dan lapisan hilir yang terdampak; jangan memaksa satu label penyebab bila bukti belum cukup.

## Batas pelaksanaan pengujian interaktif Termux — 8.1.4

1. Jalankan pengujian interaktif hanya setelah GitHub Actions untuk perubahan kode yang akan diuji berstatus sukses.
2. Termux digunakan untuk menjalankan NLP-Chat dan memasukkan ujaran bebas. Jangan mengedit file repository, mengubah kamus, memperbaiki kode, atau melakukan commit dari Termux.
3. Bila ditemukan bug, hentikan perubahan lokal. Catat input dan keluaran aktual, lalu buat butir checklist/kriteria penerimaan dan lakukan perbaikan di GitHub. Setelah CI kode lulus, ulangi skenario terkait di Termux.
4. Pisahkan sesi pengujian. Mulai sesi baru untuk menguji isolasi konteks; jangan menganggap proses baru otomatis mewakili karakter atau sesi game.
5. Peran suami/istri, situasi, dan konteks dunia dicatat oleh tester sebagai metadata pengujian. Jangan menganggap engine sudah menerima identitas karakter, waktu simulasi, kebutuhan, aktivitas, atau peristiwa game.
6. Gunakan input spontan sesuai tujuan skenario. Matriks tidak boleh diubah menjadi skrip percakapan atau daftar ujaran wajib.
7. Catat versi commit yang diuji, status CI terkait, perangkat/versi Python yang digunakan, ID skenario, nomor sesi/giliran, input aktual, respons aktual/null, status Parser/semantik/intent/dialog, serta catatan kegagalan.
8. Jika respons tidak tersedia, klarifikasi teknis muncul, atau status pipeline parsial/unknown, simpan hasil apa adanya. Jangan mengganti output dengan kalimat buatan tester dan jangan menghitungnya sebagai dialog karakter berhasil.

### Hal yang belum dapat dibuktikan melalui Termux saat ini

- Dua karakter belum berjalan secara otonom dan saling memulai percakapan.
- Game belum mengirim world state ke NLP-Chat; situasi rumah tangga hanya menjadi konteks skenario bagi tester.
- Belum ada kontrak identitas karakter/sesi game atau pemisahan konteks runtime untuk suami dan istri.
- Pengujian manual dengan satu input dan satu respons tidak membuktikan naturalness, percakapan bebas yang panjang, atau kesiapan integrasi game.
- Tidak ada mekanisme otomatis untuk menilai kualitas dialog; penilaian harus disertai bukti input/output dan analisis lapisan.
