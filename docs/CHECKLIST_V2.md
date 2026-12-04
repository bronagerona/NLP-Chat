# Checklist Pengembangan NLP-Chat v2
## Antrean kerja tunggal dan riwayat penyelesaian

Dokumen ini adalah sumber kebenaran untuk menentukan pekerjaan berikutnya pada proyek NLP-Chat. V2 tidak membuat Tahap 20 atau nomor tahap pengganti.

## PERINGATAN KERAS — LARANGAN WAJIB UNTUK SELURUH PROYEK

**DILARANG MENGGUNAKAN KNOWLEDGE BASE (KB) DAN RETRIEVAL DALAM RUNTIME PERCAKAPAN.**

**DILARANG MEMBUAT ATAU MENGGUNAKAN SISTEM DIALOG TEMPLATE**, termasuk bank dialog, skrip percakapan, daftar balasan siap pakai, pemetaan intent/kategori masukan langsung ke kalimat karakter, maupun fallback ujaran siap pakai untuk karakter.

Larangan ini berlaku untuk **seluruh tahapan, modul, pengujian, integrasi, dan game**—bukan hanya butir 8.6. Jawaban dan dialog karakter harus dibentuk secara dinamis dari hasil pemahaman NLP, konteks, serta fakta yang benar-benar tersedia. Knowledge Base/Retrieval boleh tetap tersimpan sebagai komponen legacy, tetapi tidak boleh diaktifkan atau dijadikan jalur jawaban percakapan. Klarifikasi teknis dan pemberitahuan keterbatasan sistem diperbolehkan, selama tidak dijadikan dialog karakter template.

Pelanggaran terhadap batas ini tidak boleh dianggap sebagai implementasi alternatif atau jalan pintas. Jika suatu pekerjaan tampak membutuhkan KB/Retrieval atau dialog template, hentikan dan revisi rancangan pekerjaannya.

## Aturan utama checklist

1. **Hanya bagian “Antrean kerja aktif” yang menentukan urutan pekerjaan.**
2. Kerjakan dari atas ke bawah. **Butir kosong pertama adalah satu-satunya pekerjaan berikutnya.**
3. Dilarang memilih butir di bawahnya selama masih ada butir kosong di atasnya.
4. Jangan mencentang pekerjaan yang hanya selesai sebagian, baru didraf, atau belum memenuhi kriteria penerimaan.
5. Setiap pekerjaan/perbaikan baru harus dimasukkan ke antrean pada posisi ketergantungan yang benar sebelum implementasi. Jangan langsung menambah pekerjaan di bagian bawah atau mengerjakan secara lompat.
6. Setelah satu butir selesai, periksa bukti implementasi, pengujian, dan GitHub Actions; perbarui rekap; baru centang butir tersebut.
7. Jika butir perlu dipecah, pecah menjadi subbutir berurutan tepat di bawah butir induknya. Jangan mencentang induk sebelum seluruh subbutir selesai.
8. Bagian riwayat di bawah antrean hanya catatan pekerjaan yang sudah selesai. Riwayat tidak menentukan pekerjaan berikutnya.
9. Jangan mengandalkan catatan posisi percakapan. Saat membuka chat baru, baca dokumen ini dan lanjutkan dari **checkbox kosong pertama**.

## Antrean kerja aktif — WAJIB DIIKUTI DARI ATAS KE BAWAH

### 1. Finalisasi desain kontrak semantik
- [x] 1.1 Audit ulang keluaran Parser dan Semantic Interpreter aktual, lalu cocokkan setiap field frame dengan sumber informasinya.
  - Kriteria terpenuhi: inventaris field, transformasi, dan informasi yang hilang tercatat dengan contoh aktual di [AUDIT_KONTRAK_FRAME_V2.md](AUDIT_KONTRAK_FRAME_V2.md). Audit baca-saja; tidak mengubah runtime atau kamus.
- [x] 1.2 Putuskan taksonomi peran semantik dan aturan pemetaan dari fungsi sintaksis.
  - Keputusan disahkan sebagai taksonomi awal pada [TAKSONOMI_PERAN_SEMANTIK_V2.md](TAKSONOMI_PERAN_SEMANTIK_V2.md): `theme` dan `patient` terpisah; `existent` dipertahankan; `attribute`, `identity`, dan `result` menjadi relasi predikatif khusus; status `assigned / undetermined / ambiguous` digunakan.
  - Kriteria terpenuhi: S/P/O/Pel/K/A tetap fungsi sintaksis; pemetaan memerlukan bukti sense/konstruksi/frasa/konteks; fungsi sintaksis, POS, atau preposisi tunggal tidak menentukan peran secara otomatis; kasus tanpa bukti atau dengan beberapa analisis tetap belum ditentukan/ambigu.
- [x] 1.3 (KEPUTUSAN LAMA — DIGANTIKAN) Draf awal tentang granularitas sense, identitas lema, ambiguitas, status verifikasi, dan sumber gloss.
  - Catatan sejarah: rancangan awal mengizinkan banyak sense per lemma, ID sense, status verifikasi, serta rujukan sumber. Keputusan tersebut tidak lagi berlaku dan tidak boleh menjadi acuan implementasi.
  - Kontrak aktif ditetapkan ulang pada 3.5.6 dan disederhanakan lagi pada 3.5.6.1: satu lemma = satu POS = satu makna utama langsung di `data/kamus.json`; tanpa multi-sense, ID sense, pemilihan sense, atau verifikasi eksternal.
- [x] 1.4 Putuskan field final frame v2, struktur klausa/relasi, polaritas, modalitas, aspek/waktu, kuantifikasi, rujukan, dan status unknown/parsial/ambigu.
  - Keputusan dicatat di [KEPUTUSAN_KONTRAK_FRAME_V2.md](KEPUTUSAN_KONTRAK_FRAME_V2.md): frame berbasis daftar klausa; predicate/arguments/adjuncts/features terpisah; relasi klausa terarah; status parse dan semantik independen; unknown, negasi/scope, modalitas, aspek/waktu, kuantifikasi, rujukan, dan ketidakpastian dipertahankan.
  - Kriteria terpenuhi: fungsi sintaksis, peran semantik, dan rujukan wacana terpisah; nilai null/empty/unknown/ambiguous dibedakan; field yang belum didukung Parser tidak ditebak. Implementasi dan migrasi belum dimulai.
- [x] 1.5 Putuskan strategi kompatibilitas dan migrasi frame v1 ke v2.
  - Keputusan dicatat di [STRATEGI_MIGRASI_FRAME_V1_V2.md](STRATEGI_MIGRASI_FRAME_V1_V2.md): kontrak v1 dibekukan sebagai legacy; versi v2 eksplisit; adapter v1→v2 konservatif dan loss-aware; konsumen dimigrasikan bertahap; konversi lossy tidak dipaksakan; fixture, regresi, dan rollback dipertahankan.
  - Kriteria terpenuhi: konsumen v1 (Dialog Manager, Response Generator, pipeline, dan tes) diidentifikasi; batas pemetaan yang dapat/tidak dapat dipulihkan dinyatakan; urutan migrasi, aturan unknown/ambiguous, pengujian, dan rollback ditetapkan. Ini keputusan desain saja—belum ada perubahan runtime atau kamus.
- [x] 1.6 Revisi dan sahkan dokumen rancangan frame serta skema leksikal-semantik sebagai spesifikasi implementasi.
  - Spesifikasi normatif disahkan dalam [SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md](SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md). Dokumen lama [RANCANGAN_FRAME_SEMANTIK_V2.md](RANCANGAN_FRAME_SEMANTIK_V2.md) dipertahankan sebagai arsip draf, bukan acuan implementasi aktif.
  - Kriteria terpenuhi: keputusan 1.1–1.5 disatukan; kontrak frame dan dataset leksikal memiliki field, tipe, enum, tanggung jawab modul, serta aturan validasi; contoh positif, kontrol negatif, ambigu, parsial, dan unknown tersedia; batas yang belum diputuskan/non-goals dinyatakan. Tidak ada perubahan runtime, kamus, data sense, KB, atau tes kode. Persetujuan spesifikasi tidak mengaktifkan frame v2.

### 2. Finalisasi dasar evaluasi dan anotasi gold
- [x] 2.1 Tinjau ulang enam record anotasi gold draf memakai kontrak semantik yang telah disepakati pada bagian 1.
  - Kriteria terpenuhi: keenam record memiliki `target_frame_v2` dengan field sesuai spesifikasi normatif; bukti Parser v1 dipisahkan pada `parser_observation`; target konteks disimpan terpisah pada `context_target_v2`; sense/peran tanpa bukti tetap undetermined; unknown, partial, unavailable, resolved, dan ambiguous dibedakan.
  - Artefak: `tests/data/anotasi_gold_v2.json` dan `docs/TINJAUAN_ANOTASI_GOLD_V2.md`.
  - Verifikasi: 2 tes integritas tambahan; GitHub Actions [46641824894](https://github.com/bronagerona/NLP-Chat/actions/runs/46641824894) completed/success, 335 tes lulus. Tes ini tidak mengukur akurasi sense/peran, resolusi konteks end-to-end, atau kesetiaan respons.
  - Batas: dataset tetap draf, bukan gold final; tidak ada perubahan runtime, kamus, data sense, KB/Retrieval, atau korpus sumber.
- [x] 2.2 Perluas subset gold secara terkurasi dari korpus percakapan menjadi contoh multi-giliran yang mewakili struktur, semantik, konteks, dan respons.
  - [x] 2.2.1 Inventarisasi seluruh 9 sesi/22 giliran dan petakan cakupan anotasi yang sudah ada.
    - Kriteria terpenuhi: seluruh pasangan session/turn tercatat tepat satu kali dengan teks dan riwayat sumber; enam record 2.1 diselaraskan ke lokasi korpus sebenarnya.
  - [x] 2.2.2 Tetapkan subset perluasan yang mencakup rantai multi-giliran dan fenomena prioritas.
    - Kriteria terpenuhi: 9 skenario mencakup pernyataan, negasi, klausa majemuk, parsial/unknown, pertanyaan objek/alasan, permintaan, tanggapan, rujukan tunggal/rantai/ambigu, pesan pemutus konteks, dan perubahan topik. Korpus tidak memiliki koreksi eksplisit; gap dicatat tanpa membuat data sumber palsu.
  - [x] 2.2.3 Anotasikan target frame, konteks, dan kriteria respons tanpa jawaban baku.
    - Kriteria terpenuhi: 22 record satu per giliran; target frame v2, konteks, dan kriteria respons dipisahkan; semua sense/peran yang belum berbukti tetap undetermined; respons berupa kriteria makna, bukan string template.
  - [x] 2.2.4 Validasi integritas subset perluasan dan keterlacakan sumber.
    - Kriteria terpenuhi: tes memeriksa ID unik, teks/riwayat dan urutan sesi, cakupan 22 giliran, struktur dasar frame, relasi klausa, dan status bukti Parser. Hanya enam record lama yang mengklaim verifikasi struktur Parser rinci; 16 record tambahan tidak mengklaim fungsi/pola Parser yang belum diuji.
  - Bukti: dataset `tests/data/anotasi_gold_v2.json`; tinjauan `docs/TINJAUAN_ANOTASI_GOLD_V2.md`; CI kode [46644439444](https://github.com/bronagerona/NLP-Chat/actions/runs/46644439444) — 338 tes lulus, 0 gagal; CI dokumentasi [46644610717](https://github.com/bronagerona/NLP-Chat/actions/runs/46644610717) — completed/success.
  - Batas: dataset tetap draf, bukan gold final. Koreksi eksplisit tidak ada di korpus; belum ada skor akurasi semantik, konteks, atau respons. Tidak ada perubahan runtime, kamus, data sense runtime, atau KB.
- [x] 2.3 Tetapkan pedoman anotasi dan lakukan pemeriksaan konsistensi antar-record.
  - [x] 2.3.1 Tetapkan pedoman anotasi yang operasional berdasarkan spesifikasi normatif.
    - Kriteria terpenuhi: pedoman mengatur sumber/session/turn/history, pemisahan target frame dan bukti Parser, sintaksis vs semantic role, sense, reference, unknown/null/empty, status parsial, dan kriteria respons non-template.
  - [x] 2.3.2 Audit konsistensi seluruh record dan koreksi inkonsistensi yang dapat diputuskan dari aturan.
    - Kriteria terpenuhi: 22 record diperiksa. Tiga nilai reference_expectation yang keliru memakai explicit dinormalisasi menjadi not_required; mention explicit dan entitas wacananya tetap dipertahankan. Aturan resolved/ambiguous/unresolved dan entity ID dikunci.
  - [x] 2.3.3 Tambahkan pemeriksaan otomatis untuk konsistensi lintas-record.
    - Kriteria terpenuhi: tes memeriksa ekspektasi resolusi terhadap status anafora, entity ID terhadap entitas konteks, kandidat ambigu, konsistensi role/sense undetermined, dan kebijakan anotasi versi 2.3.
  - Bukti: docs/PEDOMAN_ANOTASI_GOLD_V2.md; docs/AUDIT_KONSISTENSI_ANOTASI_GOLD_V2.md; tests/data/anotasi_gold_v2.json; tests/test_gold_annotations.py.
  - CI kode: [46649087994](https://github.com/bronagerona/NLP-Chat/actions/runs/46649087994) — 340 tes lulus, 0 gagal, 0 skip; validasi leksikon lulus.
  - Batas: belum ada anotasi independen dua anotator/inter-annotator agreement; dataset tetap draf, belum gold final; 16 record perluasan belum diverifikasi struktur Parser secara rinci; tidak ada skor kualitas.
- [x] 2.4 Tetapkan baseline penilaian terpisah untuk Parser, frame semantik, konteks/rujukan, dan kesetiaan respons.
  - [x] 2.4.1 Tetapkan unit evaluasi, penyebut, status dapat dinilai/tidak dapat dinilai, dan identitas snapshot baseline.
    - Kriteria: setiap metrik memiliki unit, denominator, aturan pencocokan, perlakuan unknown/parsial/ambigu, dan bukti sumber yang dapat diulang.
  - [x] 2.4.2 Tetapkan baseline Parser dari record yang benar-benar diverifikasi.
    - Kriteria: struktur dan status dibandingkan hanya pada record dengan bukti Parser; record yang belum diverifikasi dikecualikan secara eksplisit, bukan dianggap lulus/gagal.
  - [x] 2.4.3 Tetapkan baseline frame semantik dengan batas kompatibilitas v1/v2.
    - Kriteria: akurasi hanya dihitung bila keluaran aktual dan target memakai kontrak sebanding; gap field v1 terhadap v2 dilaporkan sebagai coverage/gap, bukan akurasi semantik.
  - [x] 2.4.4 Tetapkan baseline konteks dan rujukan.
    - Kriteria: kasus resolved, ambiguous, unresolved, dan not_required memiliki aturan skor terpisah; hanya replay/hasil runtime yang benar-benar tersedia boleh dihitung.
  - [x] 2.4.5 Tetapkan baseline kesetiaan respons.
    - Kriteria: kriteria isi didukung frame/konteks, tidak menambah fakta/referen, mempertahankan negasi/modalitas/relasi; respons yang belum dievaluasi ditandai belum terukur.
  - [x] 2.4.6 Susun laporan baseline empat dimensi dan batas evaluasi.
    - Kriteria: Parser, frame semantik, konteks/rujukan, dan respons dilaporkan terpisah; tidak ada skor gabungan; setiap angka punya kasus dinilai/penyebut dan sumber bukti.
  - Kriteria induk: metrik dan aturan penilaian dapat diulang; tidak menggabungkan semuanya menjadi satu skor yang menutupi kegagalan.
- [x] 2.5 Hubungkan dataset gold ke pengujian/evaluasi yang sesuai dan laporkan hasil awal.
  - [x] 2.5.1 Tetapkan batas pengukuran otomatis berdasarkan bukti yang tersedia.
    - Kriteria: metrik Parser hanya memakai record terverifikasi; pipeline status dibedakan dari evaluasi kualitas; frame v1/v2, konteks, dan respons yang belum dapat dibandingkan diberi status belum terukur.
  - [x] 2.5.2 Hubungkan enam record Parser terverifikasi langsung ke tes regresi gold.
    - Kriteria: tes membaca parser_observation dan provenance target frame; tidak bergantung pada proyeksi legacy expected sebagai sumber kebenaran; status dan fungsi sintaksis aktual dibandingkan.
  - [x] 2.5.3 Jalankan replay pipeline berbasis seluruh 22 record gold.
    - Kriteria: setiap record direplay dari history sesi yang tepat; status parser/semantik aktual dicatat terpisah dari penilaian makna; sesi tidak tercampur.
  - [x] 2.5.4 Buat inventaris hasil awal empat dimensi dari dataset dan replay.
    - Kriteria: hasil Parser, frame, konteks, dan respons tetap terpisah; hanya hasil dengan oracle yang sebanding diberi skor; kriteria respons yang masih berupa teks tidak dinilai otomatis.
  - [x] 2.5.5 Dokumentasikan hasil awal, bukti tes/CI, dan keterbatasan.
    - Kriteria: jumlah kasus/penyebut, status tidak terukur, batas gold draf, dan link CI tercatat; tidak ada skor gabungan atau klaim kualitas yang tidak diuji.
  - Kriteria induk: tes integritas data dibedakan dari skor kualitas; laporan menyebut cakupan, hasil, dan keterbatasan secara jujur.

### 3. Pengembangan Semantic Interpreter
- [x] 3.1 Audit dan dokumentasikan pemetaan Parser ke frame untuk pola yang telah didukung.
  - [x] 3.1.1 Inventarisasi seluruh bentuk keluaran Parser yang didukung dan cabang pola aktual.
    - Kriteria terpenuhi: pola satu klausa, konstruksi khusus, pertanyaan, perintah, pasif, eksistensial, keterangan, dan majemuk dipetakan dari kode serta tes yang benar-benar ada; batas pola yang tidak didukung dicatat.
  - [x] 3.1.2 Petakan setiap field/unsur Parser ke transformasi Semantic Interpreter.
    - Kriteria terpenuhi: sumber, transformasi, kondisi, dan tujuan setiap field dicatat; field yang dibuang, dinormalisasi, atau hanya dipakai untuk kontrol ditandai.
  - [x] 3.1.3 Audit kehilangan informasi, ketidakpastian, dan status parsial/unknown.
    - Kriteria terpenuhi: kasus lengkap, parsial, tidak cocok, unknown, dan konstruksi majemuk ditelusuri; tidak ada informasi yang diasumsikan tersedia jika tidak ada pada output Parser.
  - [x] 3.1.4 Cocokkan hasil audit dengan spesifikasi frame v2 dan dokumentasikan gap tanpa mengubah runtime.
    - Kriteria terpenuhi: matriks cakupan dan contoh uji aktual tersedia; pemisahan syntax function/semantic role/reference, sense, features, clause identity/relations, serta provenance dinilai; audit ini tidak mengaktifkan frame v2 atau mengubah kamus.
  - Bukti: [AUDIT_PEMETAAN_PARSER_KE_FRAME_V2.md](AUDIT_PEMETAAN_PARSER_KE_FRAME_V2.md); rekap hasil pada `docs/REKAP_PENGUJIAN_V2.md`.
  - CI: [46658953677](https://github.com/bronagerona/NLP-Chat/actions/runs/46658953677) completed/success; validasi leksikon 550 lema/12 POS; 343 tes lulus, 0 gagal, 0 skip.
  - Kriteria induk terpenuhi: laporan audit dapat ditelusuri ke kode dan tes; pola yang didukung serta batasnya tercakup; tidak ada perubahan runtime/kamus pada butir audit.
- [x] 3.2 Implementasikan pemisahan fungsi sintaksis, peran semantik, dan rujukan wacana sesuai spesifikasi yang disahkan.
  - [x] 3.2.1 Tetapkan batas adapter frame v2 yang konservatif berdasarkan keluaran Parser aktual.
    - Kriteria terpenuhi: field sumber dipetakan tanpa menebak sense/role/reference; field yang belum tersedia dicatat null/empty/unknown sesuai kontrak; frame legacy v1 tetap kompatibel.
  - [x] 3.2.2 Implementasikan pembentukan frame v2 aditif dari hasil Parser.
    - Kriteria terpenuhi: syntax_function, semantic_role/status/candidates, dan reference/status/entity_id disimpan terpisah; S/O tidak otomatis diberi role; eksistensial hanya diberi existent bila konstruksi Parser teridentifikasi; parse dan semantic status independen.
  - [x] 3.2.3 Tambahkan tes positif, kontrol negatif, parsial, unknown, pasif, eksistensial, dan regresi kontrak.
    - Kriteria terpenuhi: tes memeriksa struktur frame v2, ketidakpastian, sumber/provenance, dan kompatibilitas fungsi legacy; tidak mengklaim resolusi lintas giliran sebelum Dialog Manager dimigrasikan.
  - Bukti: `src/semantic_frame_v2.py`, `tests/test_semantic_frame_v2.py`, rekap `docs/REKAP_PENGUJIAN_V2.md`.
  - CI kode final: [46664072686](https://github.com/bronagerona/NLP-Chat/actions/runs/46664072686) — 352 tes lulus, 0 gagal, 0 skip; validasi leksikon sukses.
  - CI rekap: [46663908086](https://github.com/bronagerona/NLP-Chat/actions/runs/46663908086) — completed/success.
  - Kriteria induk terpenuhi: frame v2 dapat dibentuk tanpa mengubah kontrak v1; tidak ada role atau entity ID yang ditebak; kamus dan KB/Retrieval tidak berubah.
- [x] 3.3 Perluas representasi negasi, modalitas, aspek/waktu, dan kuantifikasi berdasarkan pola yang didukung.
  - [x] 3.3.1 Audit bukti fitur pada keluaran Parser dan tetapkan batas ekstraksi konservatif.
    - Kriteria terpenuhi: operator negasi/modal, target pertanyaan waktu/jumlah, dan batas aspek/temporal dipetakan ke keluaran Parser aktual; tidak ada scope/aspek/tense yang diasumsikan tanpa bukti.
  - [x] 3.3.2 Implementasikan representasi fitur pada adapter frame v2 tanpa mengubah kontrak Parser v1.
    - Kriteria terpenuhi: negator dan modal operator teramati disimpan bersama sumber; scope tetap unknown; kuantifikasi `berapa` melekat pada mention objek; aspek/temporal tetap kosong ketika Parser tidak menyediakan bukti.
  - [x] 3.3.3 Tambahkan tes positif, kontrol negatif, parsial, dan kasus ambigu untuk fitur.
    - Kriteria terpenuhi: tujuh tes baru mencakup negasi, larangan, modalitas, kontrol negatif, pertanyaan waktu/jumlah, kuantifikasi mention, dan scope unknown; tes legacy tetap lulus.
  - Bukti: `src/semantic_frame_v2.py`, `tests/test_semantic_frame_v2.py`, `docs/REKAP_PENGUJIAN_V2.md`.
  - CI kode: [46665683735](https://github.com/bronagerona/NLP-Chat/actions/runs/46665683735) — 359 tes lulus, 0 gagal, 0 skip; validasi leksikon sukses.
  - Kriteria induk terpenuhi: hanya fitur dengan bukti Parser yang direpresentasikan; scope negasi/modal tidak ditebak; aspek/tense/ekspresi waktu aktual tidak diklaim tersedia; kamus dan runtime utama tidak berubah.
- [x] 3.4 Pertahankan struktur klausa dan relasi antarklausa dalam frame.
  - [x] 3.4.1 Audit struktur klausa majemuk pada kontrak Parser dan adapter frame v2.
    - Kriteria terpenuhi: dua klausa yang didukung Parser, urutan, pola, unsur, hubungan/konjungsi, serta hilangnya metadata jenis/suara lokal pada serialisasi lama dipetakan dari kode dan tes.
  - [x] 3.4.2 Pertahankan metadata lokal klausa dan edge relasi secara loss-aware.
    - Kriteria terpenuhi: ID c1/c2, pola, fungsi unsur, jenis klausa, suara, indeks sumber, dan edge terarah dipertahankan; relasi atau metadata yang tidak tersedia tetap unknown/null dan dicatat sebagai uncertainty.
  - [x] 3.4.3 Tambahkan tes struktur, arah relasi, metadata lokal, dan kontrol negatif.
    - Kriteria terpenuhi: tes mencakup klausa pasif-aktif, relasi syarat c1→c2, metadata hilang, dan relasi unknown; CI regresi lengkap lulus.
  - Bukti: `src/parser.py`, `src/semantic_frame_v2.py`, `tests/test_semantic_frame_v2.py`, `docs/REKAP_PENGUJIAN_V2.md`.
  - CI kode: [46666665163](https://github.com/bronagerona/NLP-Chat/actions/runs/46666665163) — 362 tes lulus, 0 gagal, 0 skip; validasi leksikon 550 lema/12 POS sukses.
  - Kriteria induk terpenuhi: klausa tidak diratakan; relasi tetap terarah dan dapat ditelusuri; metadata yang hilang tidak direka; kontrak Parser top-level tetap kompatibel.
- [x] 3.5 Koreksi data semantik leksikal menjadi satu POS dan satu makna utama untuk setiap lemma.
  - Kriteria terpenuhi: kontrak satu lemma = satu POS = satu makna utama diterapkan di kamus tunggal; migrasi, integrasi runtime, pensiun mekanisme semantik terpisah, pengujian pemisahan field, dan pengisian 550 makna selesai.
  - [x] 3.5.1 Audit implementasi multi-sense yang bertentangan dengan keputusan pengguna.
    - Kriteria terpenuhi: audit menemukan bahwa schema/data/validator/resolver/tes mengizinkan banyak sense per lexeme dan menguji status ambiguous; audit memastikan kamus sudah menetapkan tepat satu POS per lemma.
    - Bukti: commit implementasi 3.5 sebelumnya dan tes multi-sense yang sekarang akan diganti.
  - [x] 3.5.2 Revisi kebijakan dan kontrak data menjadi tepat satu sense utama per lemma.
    - Kriteria: dokumen kebijakan menyatakan satu record per lemma, satu POS dari kamus, tepat satu sense utama; pemilihan makna mengutamakan pemakaian umum dalam percakapan; tidak ada multi-sense/homonim per lemma; tidak mensyaratkan verifikasi KBBI; gloss merupakan rumusan internal yang jujur terhadap keterbatasannya.
    - Bukti: `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md` diperbarui; CI kode [46673529709](https://github.com/bronagerona/NLP-Chat/actions/runs/46673529709) — validator kamus, validator dataset lama, dan seluruh tes lulus. Ini memverifikasi regresi kode lama, belum mengesahkan schema baru.
  - [x] 3.5.3 Ubah schema, dataset, dan validator untuk menegakkan satu sense per lemma.
    - Kriteria: setiap record lexeme memiliki satu objek sense tunggal (bukan array kandidat); validator menolak lemma duplikat, POS yang berbeda dari kamus, dan struktur dengan sense lebih dari satu; dataset tetap terpisah dari data/kamus.json.
    - Catatan sejarah: rancangan schema/dataset sense terpisah tersebut telah dipensiunkan pada 3.5.7.5; bukan kontrak aktif.
    - CI kode: [46673853697](https://github.com/bronagerona/NLP-Chat/actions/runs/46673853697) — sukses; validasi kamus 550 lemma/12 POS, validasi dataset, dan suite unit test lulus.
  - [x] 3.5.4 Sederhanakan pemilihan sense dan Semantic Interpreter agar tidak menghasilkan ambiguitas antar-sense.
    - Kriteria: resolver mengambil satu sense utama berdasarkan lemma/POS kanonis; tidak ada status ambiguous atau sense_candidates; unknown/undetermined hanya dipakai bila lemma tidak ada atau input tidak dapat dipetakan, bukan karena beberapa sense bersaing; tidak ada integrasi KB/Retrieval.
    - Catatan sejarah: resolver dataset sense dan parameter dataset semantik telah dipensiunkan pada 3.5.7.5; Frame kini membaca field `makna` langsung dari record kamus.
    - Tes: lookup tunggal, duplikasi lemma ditolak, frame memilih makna utama, dan kontrol tanpa data tetap undetermined.
    - CI kode: [46674158646](https://github.com/bronagerona/NLP-Chat/actions/runs/46674158646) — sukses; validasi kamus 550 lemma/12 POS, validator semantik, dan suite unit test lulus.
  - [x] 3.5.5 Ganti tes multi-sense dengan tes satu-sense, POS tunggal, dan regresi.
    - Kriteria: tes positif/negatif memastikan satu sense per lemma, satu POS kanonis, pemilihan langsung, penolakan duplikasi, dan kamus 550 lemma/12 POS tidak berubah; seluruh CI lulus.
    - Catatan sejarah: tes dataset sense terpisah telah dihapus pada 3.5.7.5; tes makna langsung kini berada di `tests/test_main_dictionary_loader.py`, `tests/test_semantic_interpreter.py`, dan `tests/test_semantic_frame_v2.py`.
    - CI kode: [46674396007](https://github.com/bronagerona/NLP-Chat/actions/runs/46674396007) — 378 tes lulus, 0 gagal, 0 skip; kamus 550 lemma/12 POS dan validator makna utama sukses.
    - Rekap: `docs/REKAP_PENGUJIAN_V2.md` diperbarui dengan batas bahwa dataset masih 0/550.
  - [x] 3.5.6 Tetapkan ulang kontrak agar lemma, POS, dan makna berada langsung dalam satu-satunya `data/kamus.json`.
    - Kriteria: checklist, kebijakan leksikal, spesifikasi normatif, kontrak frame, dan rekap secara konsisten menetapkan kamus sebagai satu-satunya sumber data leksikal; setiap entri berbentuk satu lemma + satu POS + satu string makna utama; tidak ada dataset metadata kamus/semantik terpisah; makna internal tidak mensyaratkan verifikasi KBBI/sumber eksternal; KB/Retrieval tetap di luar pipeline; batas 550 lemma/12 POS dipertahankan.
    - Bukti: `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md`, `docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md`, `docs/KEPUTUSAN_KONTRAK_FRAME_V2.md`, `docs/REKAP_PENGUJIAN_V2.md`, dan checklist diperbarui. Tidak ada perubahan kode/runtime/data pada subbutir ini.
    - CI: [46677242178](https://github.com/bronagerona/NLP-Chat/actions/runs/46677242178) — completed/success untuk commit `776ec16c4d7621835d606b6796ae99958b748dd7`; verifikasi dokumentasi, bukan uji migrasi runtime.
  - [x] 3.5.7 Migrasikan makna langsung ke kamus tunggal dan wajibkan makna saat Lexical Admission.
    - Kriteria terpenuhi: seluruh subbutir 3.5.7.1–3.5.7.6 selesai; loader dan konsumen memakai kontrak tiga field; 30 makna lama dimigrasikan; Semantic Interpreter dan Lexical Admission memakai kamus tunggal; mekanisme semantik terpisah dipensiunkan; regresi lulus.
    - [x] 3.5.7.1 Tetapkan dan implementasikan loader kamus kanonis sebelum mengubah data.
      - Kriteria terpenuhi: `src/dictionary_loader_v2.py` membaca struktur `entries` dan memvalidasi tepat tiga field `lemma`, `pos`, dan `makna`; lemma unik; POS termasuk 12 kategori kanonis; makna berupa string nonkosong atau null selama migrasi sebelum pengisian 3.5.8. Loader menyediakan akses record kanonis dan proyeksi `lemma -> POS` untuk pipeline lama.
      - Pemisahan field: proyeksi kosakata dibangun eksplisit hanya dari `lemma` dan `pos`; `makna` tidak pernah dibaca sebagai token/kosakata. Field metadata tambahan ditolak.
      - Tes: `tests/test_dictionary_loader_v2.py` — 10 tes baru mencakup validasi struktur/field, keunikan lemma, 12 POS, null/gloss, proyeksi, dan invariansi proyeksi ketika makna berubah.
      - CI kode: [46683310884](https://github.com/bronagerona/NLP-Chat/actions/runs/46683310884) — **389 tes lulus, 0 gagal, 0 skip**; validasi leksikon dan dataset semantik transisi sukses.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Loader kamus kanonis — butir 3.5.7.1”.
      - Batas: `data/kamus.json` belum diubah dan loader belum dihubungkan ke loader utama/konsumen. Mekanisme semantik terpisah belum dipensiunkan; pekerjaan tersebut tetap pada subbutir berikutnya.
    - [x] 3.5.7.2 Migrasikan seluruh konsumen dan alat kamus ke loader/kontrak baru.
      - Kriteria terpenuhi: `main.muat_record_kamus()` dan `main.muat_kamus()` memakai loader bersama; tokenizer/lexical analyzer, morphological analyzer, parser, validator kamus, skrip integrasi kandidat, Lexicon Admission, validator semantik transisi, tes, dan alat terkait tidak membaca JSON mentah sebagai mapping POS. Konsumen menerima proyeksi lemma/POS atau record kanonis secara eksplisit. Tidak ada flattening nilai objek.
      - Format lama dan format kanonis dibaca melalui fungsi kompatibilitas terpusat; format lama dinormalisasi ke record tiga field dengan makna null sementara. Format data belum dimigrasikan pada butir ini.
      - Tes: `tests/test_main_dictionary_loader.py`, pembaruan tes parser/morfologi/pipeline/validator/admission dan loader.
      - CI final: [46687877549](https://github.com/bronagerona/NLP-Chat/actions/runs/46687877549) — completed/success; 395 tes lulus, 0 gagal; kamus 550 lemma/12 POS; validator transisi sukses.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Migrasi konsumen kamus ke loader bersama — 3.5.7.2”.
    - [x] 3.5.7.3 Pindahkan data ke format kanonis dan migrasikan 30 makna yang sudah ada.
      - Kriteria terpenuhi: `data/kamus.json` menjadi satu-satunya sumber aktif lemma/POS/makna dengan satu record per lemma dan tepat tiga field; seluruh 550 lemma dan 12 POS terjaga; 30 gloss dipindahkan persis tanpa kehilangan/perubahan; 520 makna yang belum diisi bernilai null sementara sampai 3.5.8.
      - Batas transisi: `data/semantik_leksikal_v2.json` belum dihapus pada butir ini karena masih menjadi pembanding migrasi dan dependensi legacy. File tersebut bukan sumber kebenaran aktif dan wajib dipensiunkan bersama schema, validator, resolver, dan dependensinya pada 3.5.7.5. Tidak boleh ada penambahan/perubahan makna di dataset transisi.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan 550 record tepat tiga field, 30 makna non-null, 520 null, dan kesamaan POS/gloss terhadap seluruh 30 data asal; proyeksi pipeline hanya lemma/POS.
      - CI: [46688658579](https://github.com/bronagerona/NLP-Chat/actions/runs/46688658579) — completed/success; 396 tes lulus, 0 gagal; validasi kamus 550 lemma/12 POS; validasi data transisi sukses.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Migrasi data kamus kanonis dan 30 makna — 3.5.7.3”.
    - [x] 3.5.7.4 Hubungkan Semantic Interpreter dan Lexical Admission ke kamus tunggal.
      - Kriteria terpenuhi: Semantic Interpreter runtime menerima record kamus dan mengambil makna langsung untuk lemma/POS yang cocok; Semantic Frame v2 juga membaca field `makna` langsung dari record, tanpa sense ID/status/gloss terpisah; nilai makna yang belum tersedia tetap null dan tidak ditebak.
      - Lexical Admission mewajibkan makna utama nonkosong untuk lemma baru; kandidat yang sudah ada dengan POS sama tetap dilaporkan sudah terintegrasi tanpa memerlukan pengisian ulang; kandidat dengan makna yang bertentangan ditolak; makna tidak ditulis ke dataset terpisah.
      - Tes: Semantic Interpreter menguji makna pada peran/predikat; Semantic Frame menguji lookup record langsung dan tidak lagi menghasilkan field sense; Lexical Admission menguji makna wajib, kecocokan/konflik makna, duplikasi, serta batch lama 50 kandidat.
      - CI kode: [46690068799](https://github.com/bronagerona/NLP-Chat/actions/runs/46690068799) — completed/success; 398 tes lulus, 0 gagal; kamus 550 lemma/12 POS.
      - CI Lexical Admission: [46689794612](https://github.com/bronagerona/NLP-Chat/actions/runs/46689794612) — completed/success; batch kandidat lama 50/50 terintegrasi dan tes admission/integrasi lulus.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Integrasi Semantic Interpreter dan Lexical Admission ke kamus tunggal — 3.5.7.4”.
    - [x] 3.5.7.5 Pensiunkan mekanisme semantik terpisah setelah audit dependensi dan migrasi.
      - Kriteria terpenuhi: Semantic Interpreter, Semantic Frame, dan Lexical Admission sudah memakai record kamus langsung; tidak ada dependency runtime pada dataset semantik terpisah.
      - Audit workflow: validator dataset semantik dihapus dari `.github/workflows/ci.yml`; CI tetap memvalidasi kamus kanonis dan seluruh tes.
      - Artefak yang dipensiunkan/dihapus: `data/semantik_leksikal_v2.json`, `schemas/semantik_leksikal_v2.schema.json`, `scripts/validate_lexical_semantics.py`, `src/lexical_semantics_v2.py`, dan `tests/test_lexical_semantics_v2.py`.
      - Dokumen kebijakan/spec/keputusan yang memuat rancangan sense lama diberi penanda arsip/nonaktif; checklist dan rekap mempertahankan istilah lama hanya sebagai jejak sejarah audit, bukan kontrak aktif.
      - Tes migrasi tidak lagi membaca dataset transisi; sampel makna dan jumlah 30/520 diverifikasi langsung dari kamus.
      - CI final: [46690819204](https://github.com/bronagerona/NLP-Chat/actions/runs/46690819204) — completed/success; 383 tes lulus, 0 gagal; kamus 550 lemma/12 POS.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pensiun mekanisme semantik leksikal terpisah — 3.5.7.5”.
    - [x] 3.5.7.6 Tambahkan tes pemisahan field, kompatibilitas, dan regresi penuh.
      - Kriteria terpenuhi: (a) lookup lemma/POS diuji; (b) kata `tunggal` yang hanya muncul di gloss `aku` tidak dikenali sebagai lemma; (c) perubahan gloss tidak mengubah tokenisasi, proyeksi POS, atau jumlah lemma; (d) Lexical Admission tidak memasukkan teks makna ke inventaris kosakata; (e) suite regresi seluruh konsumen/pipeline lulus; (f) 550 lemma/12 POS dan 30 gloss/520 null tervalidasi.      - Tes: `tests/test_main_dictionary_loader.py`, `tests/test_dictionary_loader_v2.py`, dan `tests/test_lexicon_admission.py`, bersama seluruh suite.
      - CI kode: [46691322618](https://github.com/bronagerona/NLP-Chat/actions/runs/46691322618) — completed/success; 385 tes lulus, 0 gagal; kamus 550 lemma/12 POS.
      - CI isolasi gloss: [46691315211](https://github.com/bronagerona/NLP-Chat/actions/runs/46691315211) — completed/success.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Uji isolasi field, invariansi makna, dan regresi penuh — 3.5.7.6”.
    - Batas pemisahan field: hanya field `lemma` yang menjadi inventaris kata dan boleh dipakai tokenizer, pencocokan kosakata, morphological analyzer, serta parser; `pos` hanya label gramatikal untuk lemma yang sama; `makna` adalah teks metadata untuk Semantic Interpreter saja. Kata di dalam `makna` tidak boleh didaftarkan, diindeks, ditokenisasi sebagai entri kamus, dipakai sebagai kandidat lemma/POS, atau menambah hitungan kosakata. Semua loader dan konsumen wajib membaca field secara eksplisit.
    - Batas integrasi: Knowledge Base/Retrieval tetap tidak terlibat; runtime tidak boleh mengarang makna untuk entri yang maknanya null; 3.5.8 tidak boleh dimulai sebelum seluruh subbutir 3.5.7 selesai.
  - [x] 3.5.8 Lengkapi satu makna utama untuk seluruh 550 lemma langsung di `data/kamus.json`.
    - Kriteria induk: setiap lemma kanonis memiliki tepat satu gloss Bahasa Indonesia yang ringkas dan lazim; tidak ada lemma/POS baru atau makna kedua; cakupan divalidasi langsung terhadap 550 entri kamus.
    - Hasil akhir: 550/550 lemma memiliki tepat satu makna utama nonkosong; 0 null. Pengisian diselesaikan berurutan dalam 11 batch maksimal 50 lemma tanpa mengubah lemma/POS atau urutan entri.
    - Setiap batch harus lulus CI, memperbarui jumlah makna non-null/null, dan dicatat dalam rekap sebelum checkbox batch dicentang.
    - [x] 3.5.8.1 Isi makna untuk entri 31–80 (50 lemma pertama yang masih null).
      - Kriteria terpenuhi: hanya field `makna` pada indeks 31–80 yang diisi; setiap entri memiliki satu makna utama nonkosong; lemma/POS/order dan tiga-field contract tetap; total 80 makna terisi dan 470 null.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan 80 makna/470 null dan semua 50 lemma batch ini terisi; CI memvalidasi 550 lemma/12 POS.
      - Diff audit: commit `23d7f28fbeaaae10e5d9345bcd70747d2323cda1` hanya mengubah 50 nilai `makna` pada indeks 31–80; tidak ada perubahan lemma/POS.
      - CI kode: [46692034182](https://github.com/bronagerona/NLP-Chat/actions/runs/46692034182) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 1 — 3.5.8.1”.
    - [x] 3.5.8.2 Isi makna untuk entri 81–130.
      - Kriteria terpenuhi: 50 makna baru; total 130 terisi dan 420 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 2 terisi serta jumlah total 130/420; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46692486159](https://github.com/bronagerona/NLP-Chat/actions/runs/46692486159) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 2 — 3.5.8.2”.
    - [x] 3.5.8.3 Isi makna untuk entri 131–180.
      - Kriteria terpenuhi: 50 makna baru; total 180 terisi dan 370 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 3 terisi serta jumlah total 180/370; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46692834090](https://github.com/bronagerona/NLP-Chat/actions/runs/46692834090) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 3 — 3.5.8.3”.
    - [x] 3.5.8.4 Isi makna untuk entri 181–230.
      - Kriteria terpenuhi: 50 makna baru; total 230 terisi dan 320 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 4 terisi serta jumlah total 230/320; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46693170513](https://github.com/bronagerona/NLP-Chat/actions/runs/46693170513) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 4 — 3.5.8.4”.
    - [x] 3.5.8.5 Isi makna untuk entri 231–280.
      - Kriteria terpenuhi: 50 makna baru; total 280 terisi dan 270 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 5 terisi serta jumlah total 280/270; Semantic Interpreter/Frame kini membaca makna untuk `baca` dan `makan` yang telah diisi.
      - CI kode: [46693731074](https://github.com/bronagerona/NLP-Chat/actions/runs/46693731074) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 5 — 3.5.8.5”.
    - [x] 3.5.8.6 Isi makna untuk entri 281–330.
      - Kriteria terpenuhi: 50 makna baru; total 330 terisi dan 220 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 6 terisi serta jumlah total 330/220; Semantic Frame menyesuaikan status eksistensial setelah makna `ada` tersedia.
      - CI kode: [46694346876](https://github.com/bronagerona/NLP-Chat/actions/runs/46694346876) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 6 — 3.5.8.6”.
    - [x] 3.5.8.7 Isi makna untuk entri 331–380.
      - Kriteria terpenuhi: 50 makna baru; total 380 terisi dan 170 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 7 terisi serta jumlah total 380/170; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46694707977](https://github.com/bronagerona/NLP-Chat/actions/runs/46694707977) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 7 — 3.5.8.7”.
    - [x] 3.5.8.8 Isi makna untuk entri 381–430.
      - Kriteria terpenuhi: 50 makna baru; total 430 terisi dan 120 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 8 terisi serta jumlah total 430/120; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46695036879](https://github.com/bronagerona/NLP-Chat/actions/runs/46695036879) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 8 — 3.5.8.8”.
    - [x] 3.5.8.9 Isi makna untuk entri 431–480.
      - Kriteria terpenuhi: 50 makna baru; total 480 terisi dan 70 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 9 terisi serta jumlah total 480/70; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46695361872](https://github.com/bronagerona/NLP-Chat/actions/runs/46695361872) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 9 — 3.5.8.9”.
    - [x] 3.5.8.10 Isi makna untuk entri 481–530.
      - Kriteria terpenuhi: 50 makna baru; total 530 terisi dan 20 null; tidak ada perubahan lemma/POS/order.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan seluruh 50 lemma batch 10 terisi serta jumlah total 530/20; CI memvalidasi 550 lemma/12 POS.
      - CI kode: [46695678929](https://github.com/bronagerona/NLP-Chat/actions/runs/46695678929) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Pengisian makna batch 10 — 3.5.8.10”.
    - [x] 3.5.8.11 Isi makna untuk entri 531–550.
      - Kriteria terpenuhi: 20 makna terakhir terisi; total 550/550 makna nonkosong dan 0 null; seluruh lemma unik dan 12 POS terjaga.
      - Tes: `tests/test_main_dictionary_loader.py` memastikan semua 550 record memiliki tiga field, satu makna nonkosong, serta proyeksi 550 lemma/12 POS.
      - CI final: [46696113362](https://github.com/bronagerona/NLP-Chat/actions/runs/46696113362) — completed/success; 386 tes lulus, 0 gagal.
      - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Cakupan makna lengkap 550/550 — 3.5.8”.
  - Bukti dan hasil CI dicatat di docs/REKAP_PENGUJIAN_V2.md sebelum induk 3.5 dicentang.
  - [x] 3.5.6.1 Sederhanakan istilah dan kontrak leksikal: gunakan makna langsung, bukan mekanisme sense.
    - Kriteria: kebijakan, spesifikasi frame, keputusan kontrak, dan checklist secara konsisten menetapkan satu lemma = satu POS = satu makna utama; istilah sense hanya boleh disebut sebagai riwayat desain yang sudah tidak berlaku.
    - Tidak ada sense_id, sense_candidates, pemilihan/ranking sense, status ambiguous untuk makna leksikal, atau pemisahan data makna dari kamus.
    - Semantic Interpreter mengambil satu field `makna` langsung dari entri kamus berdasarkan lemma yang sudah dikenali. Ketidakpastian hanya dipertahankan untuk struktur kalimat/rujukan yang memang belum dapat ditentukan, bukan karena kompetisi makna.
    - Kriteria tambahan: POS tetap label gramatikal tunggal yang melekat pada lemma; perubahan atau perumusan makna tidak membuat POS baru dan tidak menggandakan lemma.
    - Verifikasi: dokumen kebijakan, spesifikasi frame, keputusan kontrak, checklist, dan rekap telah diselaraskan; tidak mengubah kode, data kamus, atau perilaku runtime. CI dokumentasi: [46686002041](https://github.com/bronagerona/NLP-Chat/actions/runs/46686002041) — completed/success untuk commit `647f47af423d0822a6950a8a9f3daaf565e5a8bd`.

- [x] 3.6 Tambahkan uji positif, negatif, parsial, unknown, ambigu, dan regresi untuk Semantic Interpreter.
  - Kriteria terpenuhi: matriks gold mencakup pernyataan positif, negasi, parser parsial karena lemma unknown, struktur tidak dapat dipetakan, dan rujukan pronominal yang belum dapat dipastikan; seluruh regresi terkait lulus.
  - Batas ambiguitas dipenuhi: ketidakpastian diuji pada rujukan pronominal; tidak ada ambiguitas/pemilihan antar-makna leksikal.
  - Batas unknown dipenuhi: makna null tidak ditebak dan lemma unknown tetap ditandai melalui alasan Parser.
  - Tes: `tests/test_semantic_interpreter.py` menambahkan matriks gold dan uji null; suite lengkap juga mencakup Semantic Frame, Parser, Morphology, dan Chatbot.
  - CI kode: [46696672916](https://github.com/bronagerona/NLP-Chat/actions/runs/46696672916) — completed/success; 388 tes lulus, 0 gagal; kamus 550 lemma/12 POS.
  - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Matriks gold Semantic Interpreter — 3.6”.

### 4. Pengembangan Dialog Manager
- [x] 4.1 Audit kebijakan konteks, riwayat 10 pesan, topik aktif, dan resolusi rujukan saat ini.
  - Kriteria terpenuhi: perilaku aktual, batas resolusi subjek/objek, kebijakan elipsis, pergantian topik, riwayat, reset, dan isolasi sesi terdokumentasi beserta skenario uji.
  - Dokumen audit: `docs/AUDIT_DIALOG_MANAGER_V2.md`.
  - Tes: `tests/test_dialog_manager.py` memverifikasi batas 10 pesan, bentuk item riwayat, konteks eliptis, topik, dan batas rujukan; `tests/test_chatbot.py` memverifikasi isolasi antar-sesi.
  - CI kode: [46697078088](https://github.com/bronagerona/NLP-Chat/actions/runs/46697078088) — completed/success; 389 tes lulus, 0 gagal; kamus 550 lemma/12 POS.
  - CI dokumentasi: [46697162514](https://github.com/bronagerona/NLP-Chat/actions/runs/46697162514) — completed/success.
- [x] 4.2 Rancang serta implementasikan resolusi pronomina objek dan rujukan selain subjek.
  - Kriteria terpenuhi: satu `rujukan_aktif` dapat berasal dari subjek atau objek nominal eksplisit pada giliran sebelumnya jika hanya ada satu mention entitas.
  - Pronomina subjek atau objek pada giliran berikutnya diselesaikan jika tepat satu pronomina membutuhkan referen dan kandidat sebelumnya tunggal; objek pronominal kini dapat diselesaikan dengan aturan yang sama.
  - Jika giliran sebelumnya memiliki dua entitas eksplisit, giliran saat ini memiliki lebih dari satu pronomina, atau konteks tidak mendukung, rujukan tetap `belum_ditentukan`; tidak ada ranking/tebakan.
  - Tidak ada daftar kandidat, skor, atau mekanisme sense baru; satu kandidat aktif dipakai untuk menjaga kesederhanaan.
  - Tes: `tests/test_dialog_manager.py` menguji objek eksplisit sebagai kandidat, resolusi objek pronominal, dua pronomina yang tidak dipasangkan ke satu referen, dan kondisi dua entitas eksplisit.
  - CI kode: [46697757244](https://github.com/bronagerona/NLP-Chat/actions/runs/46697757244) — completed/success; 392 tes lulus, 0 gagal; kamus 550 lemma/12 POS.
  - Rekap: `docs/REKAP_PENGUJIAN_V2.md`, bagian “Resolusi rujukan subjek dan objek dengan kandidat tunggal — 4.2”.
- [x] 4.3 Evaluasi rujukan jamak, banyak entitas, pergantian topik, koreksi, dan elipsis.
  - [x] 4.3.1 Audit cakupan tes dan perilaku aktual untuk rujukan tunggal/jamak, pergantian topik, koreksi, elipsis, dan klausa majemuk.
    - Kriteria terpenuhi: perilaku dipisahkan antara yang sudah diuji, yang hanya diuji pada unit Dialog Manager, dan yang belum didukung Parser/pipeline; tidak menganggap tes unit sebagai bukti intent atau pemahaman end-to-end. Laporan: `docs/EVALUASI_RUJUKAN_JAMAK_V2.md`.
  - [x] 4.3.2 Tambahkan regresi untuk batas banyak entitas dan struktur majemuk.
    - Kriteria terpenuhi: kalimat dengan beberapa entitas yang tidak dapat dipetakan ke satu kandidat tidak menghasilkan rujukan aktif hasil tebakan; klausa majemuk tidak diratakan menjadi satu entitas/topik; struktur yang tidak didukung tetap parsial. Tes integrasi: `tests/test_pipeline_integration.py`; GitHub Actions [46706570343](https://github.com/bronagerona/NLP-Chat/actions/runs/46706570343) — 398 tes lulus, 0 gagal.
  - [x] 4.3.3 Dokumentasikan hasil evaluasi, batas runtime, dan bukti CI.
    - Kriteria terpenuhi: laporan membedakan hasil unit Dialog Manager, Parser/Semantic Interpreter, dan pipeline; seluruh skenario 4.3 memiliki hasil aktual atau dinyatakan belum didukung; kamus tetap 550 lemma/12 POS. Laporan: `docs/EVALUASI_RUJUKAN_JAMAK_V2.md`; rekap: `docs/REKAP_PENGUJIAN_V2.md`. CI dokumentasi: [46706706708](https://github.com/bronagerona/NLP-Chat/actions/runs/46706706708) dan [46706744315](https://github.com/bronagerona/NLP-Chat/actions/runs/46706744315) — completed/success.
  - Kriteria induk: konteks lama tidak menimpa pertanyaan/kalimat lengkap atau topik baru; koreksi dengan entitas eksplisit memperbarui kandidat; pertanyaan eliptis hanya mewarisi konteks yang jelas dari giliran sebelumnya. Jika ada lebih dari satu entitas eksplisit atau beberapa kemungkinan referen, jangan memilih satu secara otomatis; status tetap belum ditentukan. Struktur banyak entitas di luar dukungan Parser dicatat sebagai batas, bukan diatasi dengan tebakan.
- [x] 4.4 Uji kesinambungan dan isolasi konteks antar-giliran/antar-sesi.
  - [x] 4.4.1 Audit perilaku aktual dan petakan celah uji untuk reset, sesi baru, pesan unknown/parsial, dan referen ambigu.
    - Kriteria: setiap kondisi ditelusuri pada alur Dialog Manager dan Chatbot; pisahkan perilaku yang sudah terbukti dari yang belum diuji; jangan mengubah aturan konteks atau menambah mekanisme kandidat.
  - [x] 4.4.2 Tambahkan regresi integrasi untuk kesinambungan dan isolasi konteks.
    - Kriteria: konteks yang valid berlanjut hanya pada giliran yang didukung; reset dan objek sesi baru tidak mewarisi riwayat/topik/referen; pesan unknown/parsial dan referen ambigu tidak mempertahankan referen/topik lama secara keliru; tidak ada referen yang ditebak.
  - [x] 4.4.3 Jalankan regresi penuh, audit perubahan, dan dokumentasikan hasil serta batasnya.
    - Kriteria: tes terkait dan seluruh suite lulus di GitHub Actions; kamus tetap 550 lemma/12 POS; laporan menyertakan skenario, hasil aktual, commit, dan link CI.
  - Kriteria induk: reset, sesi baru, pesan unknown/parsial, dan referen ambigu tidak menyebabkan kebocoran konteks.

### 5. Pengembangan Response Generator
- [x] 5.1 Audit realisasi frame untuk pernyataan, pertanyaan, perintah/permintaan, negasi, modalitas, dan relasi klausa.
  - Kriteria terpenuhi: respons aktual dibandingkan dengan isi frame melalui tes yang tersedia dan audit jalur runtime; kemampuan yang didukung serta gap per kategori dipisahkan secara eksplisit.
  - Bukti: [AUDIT_REALISASI_FRAME_RESPONSE_GENERATOR_V2.md](AUDIT_REALISASI_FRAME_RESPONSE_GENERATOR_V2.md).
  - Kesimpulan terbatas: pernyataan sederhana, subset pertanyaan, negasi teramati, dan enam relasi dua-klausa memiliki bukti realisasi; modalitas belum eksplisit end-to-end, jenis perintah belum dibedakan, dan relasi klausa terbatas. Gap menjadi input 5.2/5.5, bukan klaim dukungan penuh.
  - Tidak ada perubahan runtime, kamus 550 lemma/12 POS, atau KB/Retrieval.
- [x] 5.2 Kembangkan tanggapan dialog dan realisasi komposisional dari frame serta konteks.
  - Kriteria terpenuhi pada subset frame yang didukung: intent tidak memilih kalimat; fungsi ujaran perintah dibaca dari frame semantik dan diteruskan sebagai metadata; isi disusun dari unsur frame serta konteks yang telah dipastikan; pertanyaan tanpa fakta tidak dijawab dengan tebakan; sapaan disusun dari bukti leksikal, bukan pembuka tetap.
  - Tidak menambahkan bank dialog, skrip percakapan, atau fallback ujaran siap pakai sebagai ucapan karakter. Keluaran klarifikasi teknis tetap dibedakan dari realisasi frame dan belum boleh dipakai sebagai dialog karakter pada integrasi game.
  - Tes membuktikan perubahan frame/bukti sapaan mengubah isi, sedangkan perubahan label intent saja tidak mengubah realisasi frame yang sama.
  - Bukti: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian "Pengembangan tanggapan dialog komposisional — 5.2".
  - CI kode: [46717613772](https://github.com/bronagerona/NLP-Chat/actions/runs/46717613772) — sukses, 409 tes lulus.
  - Batas: larangan `Jangan merokok!` belum didukung end-to-end karena Parser hanya memberi status sebagian; realisasi larangan diuji pada tingkat frame. Modalitas eksplisit dan cakupan relasi klausa tetap menjadi gap 5.1; variasi gaya bahasa masuk 5.3.
- [x] 5.3 Kembangkan variasi realisasi yang mempertahankan makna.
  - Kriteria: variasi tidak mengubah pelaku, predikat, argumen, polaritas, modalitas, atau relasi.
  - Variasi hanya memakai susunan alternatif yang sah dan didukung struktur frame; tidak menambah/mengganti lema, sinonim, fakta, atau unsur ujaran yang tidak ada pada frame.
  - Setiap strategi variasi harus eksplisit dan dapat diuji; variasi tidak dipilih dari bank kalimat, skrip dialog, atau template ujaran.
  - Tes membandingkan sedikitnya dua realisasi dari frame yang sama dan memastikan pelaku/referen, predikat, argumen, negasi, polaritas, modalitas, keterangan, serta relasi klausa tetap terjaga.
  - Data uji leksikal memakai lemma yang benar-benar tersedia pada `data/kamus.json`; contoh `merokok` pada tes unit larangan diganti dengan konstruksi berbasis lemma tersedia (misalnya `jangan makan`). Bentuk berimbuhan hanya digunakan jika Morphology Analyzer terbukti mengenalinya.
  - Kriteria terpenuhi pada cakupan yang diuji: variasi eksplisit 0/1 memindahkan keterangan ke depan klausa tanpa mengubah unsur frame; Chatbot meneruskan pilihan variasi; tes unit dan integrasi membuktikan dua realisasi dari frame yang sama.
  - Koreksi leksikal tes: `merokok` diganti `makan`; `memimpin` pada tes Response Generator juga diganti dengan lemma `makan`. Lemma uji yang digunakan diverifikasi tersedia dalam kamus.
  - CI kode final: [46719049263](https://github.com/bronagerona/NLP-Chat/actions/runs/46719049263) — sukses, 412 tes lulus, 0 gagal; validasi leksikon sukses.
  - CI rekap: [46719218797](https://github.com/bronagerona/NLP-Chat/actions/runs/46719218797) — completed/success.
  - Batas: variasi masih terbatas pada pemindahan keterangan; tidak diklaim berlaku untuk semua pola atau semua frame. Kamus tetap 550 lemma/12 POS; KB/Retrieval tidak berubah.
- [x] 5.4 Kembangkan klarifikasi spesifik dan penanganan informasi yang tidak tersedia.
  - Kriteria: tidak mengarang fakta/referen; pertanyaan yang tidak dapat dijawab menyatakan batas informasi atau meminta klarifikasi yang relevan.
  - Frame parsial harus menghasilkan klarifikasi yang menyebut unsur yang benar-benar hilang (misalnya pelaku atau predikat) dan mengaitkannya hanya dengan unsur frame yang tersedia; jangan meminta ulang informasi yang sudah ada.
  - Pertanyaan lengkap yang menanyakan fakta di luar informasi runtime harus menyebut target pertanyaan dan topik/predikat yang teridentifikasi, menyatakan bahwa jawabannya belum tersedia, dan tidak menyimpulkan jawaban dari konteks percakapan.
  - Pertanyaan eliptis hanya boleh memakai topik/rujukan dari konteks yang telah divalidasi Dialog Manager; tanpa konteks yang relevan, jangan mengarang topik atau referen.
  - Uji positif, negatif, parsial, unknown, dan regresi memakai token/lemma yang diverifikasi tersedia di `data/kamus.json`; setiap bentuk berimbuhan harus dibuktikan dikenali Morphology Analyzer.
  - Klarifikasi teknis bukan dialog karakter dan tidak boleh dipakai sebagai kalimat fallback saat integrasi game; jika data tidak cukup, sistem harus menandai kebutuhan klarifikasi secara eksplisit.
  - Implementasi membedakan frame parsial, pertanyaan tanpa topik, dan pertanyaan lengkap tanpa fakta jawaban; klarifikasi menyebut unsur hilang atau target/topik yang tersedia tanpa menebak jawaban.
  - Tes kode final: [46720406613](https://github.com/bronagerona/NLP-Chat/actions/runs/46720406613) — completed/success; 417 tes lulus, 0 gagal; validasi leksikon sukses.
  - CI rekap: [46720562378](https://github.com/bronagerona/NLP-Chat/actions/runs/46720562378) — completed/success.
  - CI checklist: [46720598126](https://github.com/bronagerona/NLP-Chat/actions/runs/46720598126) — completed/success.
  - Contoh integrasi memakai lemma yang diverifikasi tersedia pada `data/kamus.json`; `mayur` hanya digunakan sebagai kontrol negatif OOV yang disengaja.
  - Batas: Parser belum mendukung semua elipsis seperti `Kenapa?` secara end-to-end; perilaku elipsis dengan konteks diuji di tingkat unit dengan konteks eksplisit. Klarifikasi teknis belum boleh dianggap sebagai dialog alami karakter game.
  - Kamus tetap 550 lemma/12 POS; KB/Retrieval tidak diubah. Rincian dan bukti ada di `docs/REKAP_PENGUJIAN_V2.md`.
- [x] 5.5 Uji kesetiaan respons terhadap frame dan konteks pada dataset evaluasi.
  - [x] 5.5.1 Tetapkan protokol penilaian respons dan pemetaan kriteria gold.
    - Kriteria terpenuhi: seluruh 68 kriteria pada 22 record dipetakan satu kali ke empat dimensi; tes integritas memastikan tidak ada kriteria hilang/duplikat. Status tidak dapat dinilai dipisahkan dari lulus/gagal; tidak ada skor gabungan.
  - [x] 5.5.2 Replay seluruh 9 sesi dan 22 giliran secara berurutan.
    - Kriteria terpenuhi: setiap sesi memakai instance Chatbot baru; setiap giliran diproses berurutan; input, respons aktual, status Parser/semantik, intent/fungsi ujaran, referen aktif, dan topik aktif direkam. Status Parser dan semantik cocok dengan label korpus pada 22/22 giliran.
  - [x] 5.5.3 Nilai kesetiaan isi respons terhadap frame.
    - Hasil: 36/36 kriteria lulus (100%). Pemeriksaan mencakup unsur yang tersedia dan didukung; tidak menyatakan akurasi sense/peran yang belum ditentukan.
  - [x] 5.5.4 Nilai relevansi respons terhadap giliran saat ini.
    - Hasil: 5/5 kriteria lulus (100%); pertanyaan lengkap menggunakan topik sendiri dan tidak mewarisi topik lama.
  - [x] 5.5.5 Nilai kesinambungan konteks dan rujukan.
    - Hasil: 14/17 kriteria lulus (82,4%). Gap: klarifikasi untuk referen ambigu/terputus dan penyimpanan dua kandidat referen; detail ada di laporan.
  - [x] 5.5.6 Nilai penanganan ketidakpastian dan informasi yang tidak tersedia.
    - Hasil: 8/10 kriteria lulus (80%). Gap: pengenalan spesifik token OOV `mayur` dan pengakuan fungsi ujaran “Terima kasih” yang belum dianalisis.
  - [x] 5.5.7 Dokumentasikan hasil per record, skor per dimensi, bukti, dan keterbatasan.
    - Laporan: [EVALUASI_KESETIAAN_RESPONS_V2.md](EVALUASI_KESETIAAN_RESPONS_V2.md); replay aktual: `tests/data/hasil_evaluasi_respons_v2.json`; rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md).
    - CI kode/replay: [46721798432](https://github.com/bronagerona/NLP-Chat/actions/runs/46721798432) — sukses, 420 tes lulus, 0 gagal; validasi kamus 550 lema/12 POS sukses.
    - CI dokumentasi dan regresi setelah laporan: [46722446931](https://github.com/bronagerona/NLP-Chat/actions/runs/46722446931) — completed/success, 420 tes lulus; validasi kamus 550 lema/12 POS sukses.
    - Batas: penilaian isi/relevansi/konteks dilakukan oleh satu reviewer; belum ada inter-annotator agreement. Dataset tetap draf; 16 record belum diverifikasi struktur Parser secara rinci. Hasil tidak mengukur naturalness atau kesiapan percakapan bebas.
  - Kriteria induk terpenuhi: isi respons, relevansi, kesinambungan, dan ketidakpastian dinilai terpisah; tidak ada klaim kemampuan di luar bukti. Tidak ada perubahan runtime, kamus, atau KB/Retrieval.

### 6. Perluasan Parser dan Morphological Analyzer berbasis bukti korpus
- [x] 6.1 Audit kegagalan Parser pada korpus dan petakan pola yang belum didukung.
  - [x] 6.1.1 Inventarisasi hasil Parser untuk seluruh 22 giliran pada 9 sesi korpus.
    - Kriteria terpenuhi: `parse_teks` dijalankan langsung pada 22 giliran; setiap hasil menyimpan status, pola, jenis kalimat, unsur, alasan, teks, sesi, giliran, dan provenance verifikasi gold.
  - [x] 6.1.2 Kelompokkan pola yang sudah didukung, parsial, dan tidak cocok.
    - Hasil: 20 `cocok`, 1 `sebagian`, 1 `tidak_cocok`; status aktual cocok dengan label status korpus pada 22/22. Enam record memiliki verifikasi struktur Parser rinci; 16 record tidak diperlakukan sebagai gold struktur.
  - [x] 6.1.3 Audit cakupan kategori sintaksis prioritas.
    - Kriteria terpenuhi: matriks mencakup frasa nomina kompleks/pewatas, numeralia, preposisi, inversi, klausa setara/bertingkat, pasif, pertanyaan, elipsis, dan fragmen. Status implementasi dipisahkan dari bukti korpus dan tes unit.
  - [x] 6.1.4 Pisahkan penyebab kegagalan Parser dari masalah kosakata/morfologi dan batas korpus.
    - Temuan: `Aku makan mayur.` parsial karena OOV (lexical/morfologi), bukan grammar; `Terima kasih.` tidak cocok karena fragmen sosial belum didukung. Tidak ada kegagalan yang terbukti pada pola yang dinyatakan cocok dalam cakupan uji.
  - [x] 6.1.5 Dokumentasikan audit dan rekomendasi prioritas tanpa mengubah runtime.
    - Laporan: [AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md](AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md); replay aktual: `tests/data/hasil_audit_parser_korpus_v2.json`; tes diagnostik: `tests/test_parser_corpus_audit.py`; rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md).
    - CI kode/replay: [46754878212](https://github.com/bronagerona/NLP-Chat/actions/runs/46754878212) — sukses, 421 tes lulus, 0 gagal; validasi kamus 550 lema/12 POS lulus.
    - CI dokumentasi: [46755136710](https://github.com/bronagerona/NLP-Chat/actions/runs/46755136710) — completed/success.
    - Batas: hanya 6 record gold terverifikasi struktur Parser rinci; 16 record lain tidak dihitung sebagai bukti akurasi struktur. Audit tidak mengubah Parser, Morphological Analyzer, kamus, atau KB/Retrieval.
  - Kriteria induk terpenuhi: seluruh kategori wajib dipetakan; implementasi, bukti korpus, tes unit, OOV, dan gap anotasi dibedakan.
- [x] 6.2 Audit kegagalan morfologi dan pisahkan masalah afiksasi/alomorf/peluluhan/klitik/reduplikasi dari lema yang benar-benar tidak ada.
  - Kriteria: setiap kasus memiliki bentuk permukaan, kandidat lema/POS, keluaran aktual, aturan yang dipilih, dan alasan kegagalan; bedakan salah lemma, salah label aturan, serta lema yang tidak tersedia di kamus.
  - [x] 6.2.1 Koreksi label analisis pada `memakan` (bukan bug lemma `memakan → akan`).
    - Koreksi diagnosis: `akan` tidak ada di kamus; keluaran lemma `memakan` sebelumnya sudah `makan`, tetapi labelnya keliru sebagai reduplikasi sebagian.
    - Tes regresi awal membuktikan kegagalan label; perbaikan mendahulukan prefiks dan memulihkan dasar m- untuk alomorf mem-. Kasus `memakan → makan` dan `memasak → masak` kini berlabel prefiks `mem-`.
    - Kontrol reduplikasi sebagian `dedaun → daun` dan `pepohonan → pohon`, serta tes morfologi lain, lulus. Kamus tidak berubah.
  - [x] 6.2.2 Cegah pemotongan salah pada `meninggal`.
    - Tes regresi awal membuktikan `meninggal → tinggal`; guard konservatif kini mencegah pemotongan tersebut. Karena `meninggal` belum ada di kamus, hasilnya `unknown`, bukan lemma baru.
    - Kontrol prefiks/peluluhan seperti `menulis → tulis` dan `menari → tari`, serta seluruh suite, lulus.
  - [x] 6.2.3 Catat `menarik` dan `mengurus` sebagai kasus lema tidak tersedia.
    - `tarik` dan `urus` diverifikasi tidak ada di kamus; tidak ada perubahan kamus atau aturan analyzer untuk menutupi kekurangan ini. Ekspansi tetap menunggu antrean evaluasi kamus dan persetujuan eksplisit.
  - [x] 6.2.4 Inventaris cakupan afiksasi, alomorf, peluluhan, klitik, dan reduplikasi.    - Kriteria terpenuhi: aturan aktual, bukti tes unit, bukti korpus, unknown/false positive, dan gap belum terverifikasi dipetakan terpisah; tidak ada klaim dukungan umum dari contoh terbatas.
    - Laporan: [AUDIT_CAKUPAN_MORFOLOGI_V2.md](AUDIT_CAKUPAN_MORFOLOGI_V2.md); rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.2.4.
    - Batas: audit baca-saja; tidak mengubah runtime, kamus 550 lema/12 POS, atau KB/Retrieval. Korpus 9 sesi/22 giliran tidak dianggap bukti afiksasi sistematis.
  - Bukti CI kode 6.2.1–6.2.3: [46758978259](https://github.com/bronagerona/NLP-Chat/actions/runs/46758978259) — completed/success; 423 tes lulus, 0 gagal; validasi kamus 550 lema/12 POS lulus.
  - [x] Kriteria induk 6.2 terpenuhi: kasus label salah, false positive, kekurangan lema, dan cakupan aturan telah dipisahkan; bukti implementasi dan tes 6.2.1–6.2.3 serta inventaris 6.2.4 terdokumentasi.
  - CI laporan audit: [46761553462](https://github.com/bronagerona/NLP-Chat/actions/runs/46761553462) — sukses.
  - CI rekap audit: [46761579215](https://github.com/bronagerona/NLP-Chat/actions/runs/46761579215) — sukses.
  - CI checklist audit: [46761625414](https://github.com/bronagerona/NLP-Chat/actions/runs/46761625414) — sukses.
- [x] 6.3 Prioritaskan dan implementasikan perbaikan Parser/Morfologi satu kelompok kasus pada satu waktu.
  - [x] 6.3.1 Lengkapi verifikasi struktur Parser pada 16 record korpus yang belum diverifikasi sebagai gold struktur.
    - Tes `tests/test_parser_frame_alignment.py` membandingkan 16 frame sintaksis perluasan dengan keluaran Parser aktual: jumlah klausa, fungsi, rentang permukaan, dan lemma predikat.
    - Penanda negasi/permintaan dalam rentang P ditangani sesuai kontrak Parser; pada baseline audit 6.1, fragmen `Terima kasih.` belum dikenali dan tidak diberi klausa rekaan. Penanganan fragmen tersebut kemudian dikerjakan terpisah pada 6.3.2.
    - Batas: ini verifikasi keselarasan target frame, bukan gold final atau pengukuran akurasi independen. Dataset tetap berstatus draf.
    - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.3.1. CI: [46762202424](https://github.com/bronagerona/NLP-Chat/actions/runs/46762202424) — sukses.
    - Tidak ada perubahan grammar/runtime, kamus, atau KB/Retrieval.
  - Kriteria induk: setiap kelompok perbaikan berikutnya memiliki contoh positif, kontrol negatif/false positive, unknown, dan regresi; hasil parsial dipertahankan bila bukti tidak cukup.
  - Cakupan 6.3 selesai dalam subbutir berurutan: verifikasi 16 frame korpus (6.3.1); fragmen terima kasih (6.3.2); interjeksi Maaf/Permisi (6.3.3); ungkapan perpisahan (6.3.4); dan satu pewatas adjektiva pada objek nominal (6.3.5). Setiap kelompok memiliki kontrol negatif/unknown dan regresi; tidak ada perubahan kamus atau KB/Retrieval.
  - Bukti per subbutir dan batas dukungan tercatat pada rekap 6.3.1–6.3.5 serta adendum audit Parser. CI kode terakhir: [46764421382](https://github.com/bronagerona/NLP-Chat/actions/runs/46764421382) — sukses, 438 tes lulus; CI checklist: [46764533894](https://github.com/bronagerona/NLP-Chat/actions/runs/46764533894) — sukses.
  - Tahap berikutnya adalah 6.4: evaluasi ulang seluruh korpus setelah rangkaian perubahan ini.
- [x] 6.3.2 Kenali fragmen sosial `Terima kasih.` tanpa memaksanya menjadi klausa S-P atau menghasilkan dialog tetap.
  - Kriteria penerimaan:
    1. Parser mengenali konstruksi `Terima kasih.` sebagai fragmen sosial tersendiri, bukan kalimat lengkap; tidak membuat unsur S/P/O/K atau klausa rekaan.
    2. Pengenalan hanya berlaku bila kedua lema dan POS aktual sesuai kamus (`terima`/verba, `kasih`/nomina); kamus tetap 550 lema/12 POS dan tidak ditambah metadata.
    3. Semantic Interpreter dan Intent Recognition meneruskan fungsi sosial `ungkapan_terima_kasih` sebagai tindakan ujaran, tanpa menebak pelaku, objek, atau konteks yang tidak tersedia.
    4. Pipeline Chatbot menandai fragmen sosial dikenali tanpa mengubahnya menjadi klarifikasi generik dan tanpa menghasilkan kalimat balasan tetap; hasil ini adalah metadata pemahaman, bukan dialog karakter.
    5. Kontrol negatif memastikan token unknown atau susunan yang tidak cocok tidak diklasifikasikan sebagai ungkapan terima kasih.
    6. Regresi memastikan pola klausa biasa, pertanyaan, perintah, dan permintaan yang telah didukung tetap tidak berubah.
    7. Tidak ada bank dialog, template ujaran, fallback kalimat siap pakai, perubahan KB/Retrieval, atau perubahan kamus.
  - Setelah implementasi: tes unit Parser/Semantic/Intent dan integrasi pipeline lulus; rekap mencatat cakupan serta batas pengenalan konstruksi.
  - Bukti: Parser memakai pola FRAGMEN-SOSIAL tanpa unsur klausa; Semantic Interpreter/Intent Recognition mengklasifikasikan ungkapan terima kasih; Chatbot mengembalikan metadata fungsi tanpa respons karakter (respons=None). Kontrol negatif dan regresi pola lain lulus.
  - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.3.2; adendum [AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md](AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md). CI: [46763205083](https://github.com/bronagerona/NLP-Chat/actions/runs/46763205083) — sukses, 431 tes lulus, validasi kamus 550 lemma/12 POS.
  - Batas: hanya konstruksi `Terima kasih` yang dikenali; tidak ada balasan karakter, bank dialog, template, perubahan kamus, atau KB/Retrieval. Induk 6.3 tetap terbuka.
- [x] 6.3.3 Kenali fragmen sosial interjeksi tunggal Maaf dan Permisi.
  - Kriteria penerimaan:
    1. Parser mengenali hanya token tunggal maaf/interjeksi dan permisi/interjeksi sebagai fragmen sosial; tidak membuat klausa atau unsur S/P/O/K.
    2. Semantic Interpreter membedakan fungsi ungkapan_permintaan_maaf dan ungkapan_permisi tanpa menambahkan pelaku, objek, atau maksud yang tidak tersedia.
    3. Intent Recognition meneruskan kelas tindakan sosial; pipeline tidak menghasilkan balasan karakter siap pakai dan tidak meminta klarifikasi generik.
    4. Kontrol negatif memastikan token tambahan, lemma lain, atau POS yang tidak sesuai tidak dipaksa menjadi fragmen sosial.
    5. Regresi Terima kasih dan pola klausa, pertanyaan, perintah, serta permintaan yang telah didukung tetap lulus.
    6. Tidak ada penambahan lemma/POS/makna, bank dialog, template ujaran, perubahan KB/Retrieval, atau fallback kalimat.
  - Setelah implementasi: tes unit Parser/Semantic/Intent dan integrasi pipeline lulus; rekap mencatat bahwa pengenalan dibatasi pada dua interjeksi tersebut.
  - Bukti: Parser mengenali maaf/interjeksi dan permisi/interjeksi sebagai fragmen tanpa klausa; Semantic Interpreter membedakan ungkapan_permintaan_maaf dan ungkapan_permisi. Label intent generik fragmen_sosial dipakai bersama konstruksi Terima kasih; Chatbot tetap tidak membuat respons karakter.
  - Kontrol negatif dan regresi pola lama lulus. Tidak ada perubahan kamus (550 lemma/12 POS), KB/Retrieval, bank dialog, atau template.
  - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.3.3; adendum [AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md](AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md). CI: [46763696318](https://github.com/bronagerona/NLP-Chat/actions/runs/46763696318) — sukses, 431 tes lulus, validasi kamus 550 lemma/12 POS.
  - Batas: hanya Maaf, Permisi, dan Terima kasih yang dikenali; tidak ada respons karakter atau generalisasi semua fragmen sosial. Induk 6.3 tetap terbuka.
- [x] 6.3.4 Kenali fragmen sosial perpisahan Sampai jumpa dan Selamat tinggal.
  - Kriteria penerimaan:
    1. Parser mengenali hanya urutan lemma/POS tepat sampai/preposisi + jumpa/verba dan selamat/interjeksi + tinggal/verba sebagai fragmen sosial; tidak membuat klausa atau unsur S/P/O/K.
    2. Semantic Interpreter memetakan kedua konstruksi ke fungsi ungkapan_perpisahan dan menyimpan bukti leksikal tanpa menambahkan pelaku atau tujuan yang tidak dinyatakan.
    3. Intent Recognition menggunakan kelas fragmen_sosial; pipeline tidak menghasilkan balasan karakter atau klarifikasi generik.
    4. Kontrol negatif memastikan perubahan urutan, token tambahan, tanda tanya, atau token unknown tidak diterima sebagai ungkapan perpisahan.
    5. Regresi memastikan Terima kasih, Maaf, Permisi, klausa, pertanyaan, perintah, dan permintaan yang telah didukung tetap lulus.
    6. Tidak ada penambahan lemma/POS/makna, bank dialog, template ujaran, perubahan KB/Retrieval, atau fallback kalimat.
  - Setelah implementasi: tes unit Parser/Semantic/Intent dan integrasi pipeline lulus; rekap mencatat batas dua konstruksi perpisahan.
  - Bukti: Parser mengenali urutan sampai/preposisi + jumpa/verba dan selamat/interjeksi + tinggal/verba sebagai fragmen tanpa klausa; Semantic Interpreter memberi fungsi ungkapan_perpisahan; Intent tetap fragmen_sosial dan Chatbot tidak menghasilkan balasan karakter.
  - Kontrol negatif dan regresi tiga fragmen sosial sebelumnya serta pola klausa/pertanyaan/perintah/permintaan lulus. Tidak ada perubahan kamus (550 lemma/12 POS), KB/Retrieval, bank dialog, atau template.
  - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.3.4; adendum [AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md](AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md). CI: [46764138510](https://github.com/bronagerona/NLP-Chat/actions/runs/46764138510) — sukses, 431 tes lulus, validasi kamus 550 lemma/12 POS.
  - Batas: hanya dua konstruksi perpisahan yang dikenali; tidak ada respons karakter atau generalisasi semua fragmen sosial. Induk 6.3 tetap terbuka.
- [x] 6.3.5 Dukung satu pewatas adjektiva pada frasa objek nominal setelah verba transitif.
  - Kriteria penerimaan:
    1. Parser menerima satu pola terbatas nomina + adjektiva sebagai objek setelah verba yang memang terdaftar transitif; pewatas tidak digeneralisasi ke semua frasa nominal.
    2. Pola perintah transitif dapat memakai frasa objek yang sama; unsur S/P/O tetap tepat dan tidak dibuat untuk verba intransitif.
    3. Semantic Interpreter mempertahankan kedua lemma dalam satu peran objek tanpa membuat peran sintaksis atau sense tambahan; Response Generator merealisasikan keduanya sebagai frasa objek.
    4. Kontrol negatif memastikan predikat adjektiva pada kalimat seperti Buku bagus. tetap dibaca sebagai P, Aku tidur baru. tidak memperoleh O, dan token unknown tidak dilewati.
    5. Regresi pola S-P, S-P-O, perintah, pertanyaan, serta fragmen sosial yang telah didukung tetap lulus.
    6. Tidak ada perubahan kamus, POS, makna, KB/Retrieval, bank dialog, atau template ujaran.
  - Setelah implementasi: tes unit Parser/Semantic dan integrasi Chatbot lulus; rekap mencatat batas pewatas tunggal pada posisi objek.
  - Bukti: Parser memakai helper objek khusus untuk satu adjektiva setelah nomina pada posisi O setelah verba transitif; perintah transitif juga memakai aturan yang sama. Semantic Interpreter dan Response Generator mempertahankan frasa objek secara utuh.
  - Kontrol "Buku bagus." tetap S-P; "Aku tidur baru." tidak mendapat O; token unknown tidak dilewati. Tes: tests/test_nominal_object_modifier.py.
  - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.3.5; adendum [AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md](AUDIT_KEGAGALAN_PARSER_KORPUS_V2.md). CI: [46764421382](https://github.com/bronagerona/NLP-Chat/actions/runs/46764421382) — sukses, 438 tes lulus, validasi kamus 550 lemma/12 POS.
  - Batas: satu adjektiva pada posisi objek/perintah transitif saja; frasa nominal kompleks umum belum didukung. Tidak ada perubahan kamus, KB/Retrieval, bank dialog, atau template. Induk 6.3 tetap terbuka.
- [x] 6.4 Jalankan evaluasi ulang seluruh korpus setelah rangkaian perbaikan 6.3.
  - [x] 6.4.1 Replay ulang seluruh 9 sesi/22 giliran dengan instance baru per sesi.
    - Kriteria: status Parser dan Semantic Interpreter cocok dengan label korpus yang diperbarui; semua giliran diproses dan hasil aktual direkam.
  - [x] 6.4.2 Bandingkan replay baru dengan artefak baseline 5.5.
    - Kriteria: seluruh perubahan per record diinventarisasi; hanya perubahan yang diharapkan dari 6.3 yang diterima; 21 record lain tidak berubah tanpa alasan terverifikasi.
  - [x] 6.4.3 Perbarui artefak replay aktual beserta provenance.
    - Kriteria: 22 record/9 sesi lengkap; input, respons/null, status, intent, fungsi ujaran, referen, dan topik aktif disimpan; run CI dan commit sumber dicatat.
  - [x] 6.4.4 Tinjau ulang dampak pada 68 kriteria respons dan laporan evaluasi.
    - Kriteria: bedakan pengenalan metadata dari respons karakter yang benar-benar dihasilkan; jangan menilai respons null sebagai dialog berhasil; pertahankan skor yang belum memiliki bukti untuk diubah; tidak membuat skor gabungan.
    - Hasil: 22/22 giliran cocok dengan status korpus; 21 record identik dengan baseline 5.5 dan hanya gold_016 berubah sesuai pengenalan fragmen sosial. Artefak baru: tests/data/hasil_evaluasi_respons_v2_setelah_6_3.json; artefak lama dipertahankan sebagai baseline.
    - Tinjauan gold_016 membedakan pengenalan metadata dari dialog lisan. Respons null tidak dihitung sebagai dialog berhasil; skor 5.5 dipertahankan sebagai baseline historis, tanpa skor gabungan.
    - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 6.4.1–6.4.4; laporan: [EVALUASI_KESETIAAN_RESPONS_V2.md](EVALUASI_KESETIAAN_RESPONS_V2.md). CI: [46764805732](https://github.com/bronagerona/NLP-Chat/actions/runs/46764805732) — sukses, 439 tes lulus, validasi kamus 550 lemma/12 POS.

### 7. Integrasi pipeline dan ketahanan sistem
- [x] 7.1 Audit kontrak input/output antar-modul dari Tokenizer sampai Response Generator.
  - [x] 7.1.1 Inventarisasi antarmuka aktual seluruh modul runtime.
    - Kriteria: input, output, tipe data, field wajib/opsional, dan pemilik transformasi dicatat berdasarkan kode aktual.
  - [x] 7.1.2 Petakan aliran field dan dependensi antar-modul.
    - Kriteria: setiap field penting dapat ditelusuri dari sumber ke konsumen; tidak ada ketergantungan tersembunyi atau asumsi struktur yang tidak terdokumentasi.
  - [x] 7.1.3 Audit status sukses, parsial, unknown, tidak tersedia, klarifikasi, dan fragmen sosial.
    - Kriteria: arti status antar-modul konsisten atau perbedaannya dinyatakan; alur null/empty/missing dibedakan.
  - [x] 7.1.4 Audit validasi input dan penanganan error antar-modul.
    - Kriteria: input invalid, field hilang, tipe salah, dan exception memiliki batas penanganan yang jelas; tidak ada kegagalan yang diam-diam diubah menjadi klaim pemahaman.
  - [x] 7.1.5 Susun laporan audit dan urutan perbaikan kontrak.
    - Kriteria: temuan diklasifikasikan menurut dampak dan bukti; audit tidak mengubah runtime, kamus, atau KB/Retrieval.
    - Laporan: [AUDIT_KONTRAK_INPUT_OUTPUT_V2.md](AUDIT_KONTRAK_INPUT_OUTPUT_V2.md); ringkasan: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 7.1. Temuan prioritas: envelope input kosong tidak konsisten; frame semantik tidak diekspos untuk game; dua pembacaan kamus dapat berbeda; validasi nested/zip lemma-POS/copy frame perlu diperkuat; tokenisasi Intent diulang; penanganan exception antarmuka terbatas.
    - Audit bersifat baca-saja: tidak ada perubahan runtime, kamus, atau KB/Retrieval; kamus tetap 550 lemma/12 POS.
- [x] 7.2 Pastikan alur percakapan lanjutan menggunakan pipeline NLP dan konteks, bukan KB/Retrieval atau template dialog.
  - [x] 7.2.1 Telusuri import dan pemanggilan runtime dari Chatbot sampai Response Generator.
    - Kriteria: semua jalur runtime aktif terpetakan; tidak ada import, query, atau fallback ke KB/Retrieval.
  - [x] 7.2.2 Audit seluruh sumber ujaran tetap dan fallback.
    - Kriteria: sapaan, klarifikasi, pesan error, dan diagnostik dibedakan dari dialog karakter; tidak ada bank dialog atau template siap pakai yang dipilih untuk percakapan karakter.
  - [x] 7.2.3 Verifikasi jalur sosial, unknown, parsial, dan pertanyaan tanpa fakta.
    - Kriteria: tidak ada KB/Retrieval tersembunyi atau kalimat karakter fallback ketika makna tidak tersedia; status metadata dan respons null dipertahankan sesuai kontrak.
  - [x] 7.2.4 Dokumentasikan hasil audit dan batas yang masih ada.
    - Kriteria: bukti berupa kode dan tes; audit tidak mengubah KB/Retrieval, runtime, kamus, atau menambah dialog tetap.
    - Laporan: [AUDIT_ISOLASI_RUNTIME_KB_DIALOG_V2.md](AUDIT_ISOLASI_RUNTIME_KB_DIALOG_V2.md); rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 7.2.
    - Kesimpulan: KB/Retrieval tidak masuk jalur runtime; tidak ditemukan bank dialog/template balasan karakter. Awalan teknis, klarifikasi, dan pesan terminal tetap ada tetapi diklasifikasikan sebagai keluaran sistem, bukan ujaran karakter. Fragmen sosial tetap menghasilkan metadata dengan respons null.
    - Tidak ada perubahan runtime, kamus, KB/Retrieval, atau dialog tetap.
- [x] 7.3 Perkuat penanganan fallback, exception, input kosong, unknown, dan hasil parsial.
  - [x] 7.3.1 Samakan envelope hasil Chatbot untuk input kosong dan input yang diproses.
    - Kriteria: semua jalur mengembalikan key wajib yang sama; nilai yang tidak tersedia dinyatakan null, bukan dihilangkan; giliran/konteks tidak berubah pada input kosong.
  - [x] 7.3.2 Validasi parameter sebelum pipeline mengubah konteks.
    - Kriteria: variasi realisasi invalid ditolak sebelum Dialog Manager dipanggil; input invalid tidak menambah giliran atau mengubah referen/topik.
  - [x] 7.3.3 Tetapkan batas exception yang konsisten pada Chatbot dan Chat Interface.
    - Kriteria: kesalahan input/kontrak yang diharapkan memiliki status/penanganan jelas; exception tidak ditelan sebagai respons sukses atau klaim pemahaman.
  - [x] 7.3.4 Regresikan unknown, hasil parsial, pertanyaan tanpa fakta, dan fragmen sosial.
    - Kriteria: unknown/parsial tetap meminta klarifikasi teknis atau menyatakan keterbatasan; tidak membuat frame, fakta, KB/Retrieval, atau dialog karakter fallback.
  - [x] 7.3.5 Catat perubahan kontrak dan bukti pengujian.
    - Kriteria: rekap dan checklist menyebut field/status final; semua tes runtime dan validasi kamus lulus.
    - Bukti: envelope Chatbot konsisten pada tujuh field; input kosong tidak mengubah konteks; variasi invalid ditolak sebelum pipeline; KeyError internal tidak ditelan oleh Chat Interface.
    - Regresi unknown/OOV, parsial, pertanyaan tanpa fakta, dan fragmen sosial tetap mempertahankan status aman tanpa KB/Retrieval atau dialog karakter fallback.
    - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 7.3. CI: [46765830457](https://github.com/bronagerona/NLP-Chat/actions/runs/46765830457) — sukses, 442 tes lulus, validasi kamus 550 lemma/12 POS.

- [x] 7.4 Tambahkan uji end-to-end lintas morfologi, sintaksis, semantik, konteks, dan respons.
  - [x] 7.4.1 Tetapkan matriks skenario lintas lapisan dengan lemma yang diverifikasi di kamus.
    - Kriteria: setiap skenario menyebut bentuk input, hasil morfologi/sintaksis yang diharapkan, status semantik, fungsi ujaran, dan respons/status.
  - [x] 7.4.2 Uji jalur end-to-end satu giliran.
    - Kriteria: bentuk berimbuhan, negasi, frasa objek, perintah/permintaan, pertanyaan tanpa fakta, dan fragmen sosial melewati Chatbot tanpa kontrak yang hilang.
  - [x] 7.4.3 Uji konteks multi-giliran dan pemutusan konteks.
    - Kriteria: rujukan tunggal yang didukung terselesaikan; pesan sosial memutus referen sesuai aturan; sesi baru tidak mewarisi konteks sesi lain.
  - [x] 7.4.4 Uji kontrol negatif dan isolasi.
    - Kriteria: OOV/hasil parsial tidak dianggap sukses; tidak ada KB/Retrieval, dialog tetap, atau fakta yang dikarang.
  - [x] 7.4.5 Catat hasil dan bukti CI.
    - Kriteria: semua skenario dan batasnya tercatat; tes end-to-end serta validasi kamus lulus.
    - Bukti: tests/test_pipeline_end_to_end_v2.py mencakup bentuk berimbuhan/negasi, objek berpewatas, permintaan, pertanyaan tanpa fakta, fragmen sosial, OOV, kesinambungan dan pemutusan referen, serta isolasi sesi.
    - Rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 7.4. CI: [46766059450](https://github.com/bronagerona/NLP-Chat/actions/runs/46766059450) — sukses, 449 tes lulus, validasi kamus 550 lemma/12 POS.

### 8. Pengujian interaktif percakapan melalui Termux
- [x] 8.1 Tetapkan skenario uji percakapan sehari-hari untuk karakter simulasi suami-istri.
  - [x] 8.1.1 Susun matriks skenario kehidupan sehari-hari.
    - Kriteria: ada skenario pembukaan, rutinitas/aktivitas, pertanyaan dan tanggapan, permintaan, perubahan topik, kesinambungan referen, salah paham/klarifikasi, fragmen sosial, dan multi-giliran.
    - Bukti: 10 situasi dan fokus evaluasi disusun tanpa kalimat target atau dialog skrip. Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md); ringkasan: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 8.1.1. Ini rancangan skenario, bukan hasil uji interaktif.
  - [x] 8.1.2 Definisikan kondisi awal, tujuan uji, dan observasi lulus/gagal setiap skenario.
    - Kriteria: skenario menyebut konteks karakter/dunia dan perilaku bahasa yang dievaluasi; tidak menetapkan kalimat atau balasan yang harus diucapkan.
    - Bukti: seluruh 10 skenario memiliki kondisi awal, tujuan, indikator lulus/gagal; penilaian Parser, semantik, intent, konteks, dan realisasi dipisah. Respons null tidak dinilai sebagai dialog berhasil. Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md); rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 8.1.2. Masih berupa protokol, belum hasil Termux.
  - [x] 8.1.3 Petakan skenario ke lapisan pipeline dan jenis kegagalan.
    - Kriteria: tiap skenario dapat membedakan masalah tokenisasi/morfologi, Parser, semantik, konteks, dan realisasi; OOV/unknown diberi label eksplisit.
    - Bukti: 10 skenario dipetakan ke seluruh lapisan pipeline dan 9 kategori kegagalan (termasuk kontrak/integrasi); penyebab hanya ditetapkan dari bukti aktual. Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md); rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 8.1.3.
  - [x] 8.1.4 Dokumentasikan matriks dan batas pengujian Termux.
  - Kriteria induk terpenuhi: matriks 10 skenario, kondisi/tujuan/indikator lulus-gagal, pemetaan lapisan, dan batas pelaksanaan terdokumentasi. Bukti: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md); rekap bagian 8.1.1–8.1.4. CI dokumentasi: [46766799573](https://github.com/bronagerona/NLP-Chat/actions/runs/46766799573) — sukses.
    - Kriteria: skenario dapat dijalankan interaktif dengan input bebas; tidak ada dialog bank, skrip percakapan, template, atau fallback kalimat siap pakai.
    - Bukti: dokumen mencakup aturan input bebas, prasyarat CI sukses, larangan mengedit di Termux, pencatatan hasil aktual, alur bug kembali ke GitHub, dan batas belum adanya integrasi karakter/world state. Dokumen: [SKENARIO_UJI_TERMUX_V2.md](SKENARIO_UJI_TERMUX_V2.md); rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 8.1.4. Ini protokol, bukan hasil uji interaktif.
- [x] 8.2 Audit dan siapkan cara menjalankan NLP-Chat secara interaktif di Termux setelah CI kode terkait lulus.
  - [x] 8.2.1 Audit entry point terminal dan pilih jalur yang benar untuk percakapan.
    - Kriteria: bedakan jalur analisis morfologi dari jalur Chatbot percakapan; perintah menjalankan dipastikan dari struktur modul aktual.
    - Bukti: runner percakapan adalah `python -m src.chat_interface`; `python main.py` hanya jalur diagnostik tokenisasi/leksikal/morfologi. Tes antarmuka mencakup beberapa pesan, reset, keluar, EOF, dan error. Laporan: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md); rekap: [REKAP_PENGUJIAN_V2.md](REKAP_PENGUJIAN_V2.md), bagian 8.2.1. Belum diuji pada perangkat Termux.
  - [x] 8.2.2 Audit prasyarat runtime dan dependensi.
    - Kriteria: versi Python, dependensi eksternal, struktur repository, dan file kamus yang dibutuhkan dicatat berdasarkan CI/kode; jangan mengarang kebutuhan paket.
    - Bukti: CI menggunakan Python 3.12; import runtime hanya standard library dan modul internal; `data/kamus.json` wajib; tidak ada requirements.txt/pyproject.toml. Panduan: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.2; rekap bagian 8.2.2. Versi Python perangkat Termux belum diverifikasi.
  - [x] 8.2.3 Dokumentasikan langkah persiapan, mulai, reset, dan berhenti.
    - Kriteria: perintah Termux dapat diikuti tanpa mengedit kode; perilaku reset/keluar dan penanganan EOF/interrupt dijelaskan.
    - Bukti: runbook memuat clone/update fast-forward, verifikasi commit, runner `python -m src.chat_interface`, reset/keluar/Ctrl+C/EOF, input kosong, serta pembedaan pesan kontrol dan dialog karakter. Panduan: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.3; rekap bagian 8.2.3. Belum dieksekusi pada perangkat Termux.
  - [x] 8.2.4 Dokumentasikan gerbang CI, pencatatan sesi, dan batas perangkat.
    - Kriteria: hanya commit dengan CI kode sukses yang diuji; versi commit/perangkat/Python dan hasil aktual dicatat; Termux tidak digunakan untuk perbaikan.
    - Bukti: runbook mewajibkan workflow NLP-Chat checks sukses dan pencocokan SHA; mencatat metadata perangkat/sesi/input/output/status; batas perangkat tidak diberi angka tanpa pengukuran. Panduan: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.4; rekap bagian 8.2.4. Belum ada pengujian perangkat nyata.
  - [x] 8.2.5 Verifikasi runbook terhadap antarmuka dan tes yang tersedia.
  - Kriteria induk terpenuhi: runner percakapan dibedakan dari diagnostik morfologi; prasyarat runtime, langkah sesi, gerbang CI, log, dan batas perangkat didokumentasikan serta diverifikasi terhadap kode/tes. Runbook: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md); rekap bagian 8.2.1–8.2.5. CI dokumentasi: [46767280509](https://github.com/bronagerona/NLP-Chat/actions/runs/46767280509) — sukses. Belum ada pengujian pada perangkat Termux nyata.
    - Kriteria: perintah sesuai entry point aktual; kontrol reset/keluar dan input kosong/fragmen konsisten dengan implementasi; keterbatasan uji perangkat nyata dinyatakan.
    - Bukti: runbook diverifikasi terhadap `src/chat_interface.py`, `src/chatbot.py`, dan tes antarmuka untuk multi-pesan/reset/keluar/EOF/input kosong/fragmen sosial. KeyboardInterrupt diverifikasi dari handler kode, belum diuji di perangkat. CI kode: [46766059450](https://github.com/bronagerona/NLP-Chat/actions/runs/46766059450) — sukses, 449 tes. Panduan: [PANDUAN_UJI_TERMUX_V2.md](PANDUAN_UJI_TERMUX_V2.md), bagian 8.2.5; rekap bagian 8.2.5. Belum ada sertifikasi perangkat Termux.

- [ ] 8.6 Rancang, bangun, dan integrasikan Natural Answer Generation tanpa template.
  - Tujuan: menambahkan kemampuan menyusun jawaban karakter secara dinamis berdasarkan hasil pemahaman NLP, konteks percakapan, dan fakta karakter yang benar-benar tersedia. Pekerjaan ini tidak boleh mengganti atau merusak pipeline NLP yang sudah ada.
  - Keputusan arsitektur: Answer Tool dibangun sebagai komponen baru yang terpisah. Response Generator yang sudah ada dipertahankan sebagai pengelola hasil respons dan akan diintegrasikan dengan Answer Tool setelah kontraknya disepakati.
  - Batas wajib:
    - Tidak boleh memakai template kalimat, bank dialog, skrip percakapan, daftar balasan siap pakai, atau pemetaan intent langsung ke satu ujaran karakter.
    - Tidak boleh mengarang fakta, identitas, pengalaman, keadaan, niat, atau informasi dunia yang tidak tersedia.
    - Klarifikasi teknis dan abstention tetap diperbolehkan, tetapi bukan pengganti kemampuan menjawab dan bukan dialog karakter siap pakai.
    - Knowledge Base/Retrieval tetap di luar runtime percakapan.
    - Kamus tetap 550 lemma/12 POS dengan satu POS dan satu makna utama per lemma; tidak menambah relasi atau sense.
    - Jangan mengasumsikan penggunaan LLM, layanan eksternal, atau teknologi tertentu. Pilihan pendekatan harus diputuskan dari hasil audit dan batas proyek.
  - [x] 8.6.1 Audit kemampuan Response Generator dan seluruh jalur jawaban yang sudah ada.
    - Kriteria: setiap cabang, input, output, status, dan sumber teks respons ditelusuri ke kode serta tes; dibedakan antara jawaban karakter, konfirmasi analisis, klarifikasi teknis, abstention, dan respons null; contoh uji Termux dipetakan ke jalur aktual; audit tidak mengubah runtime.
  - [x] 8.6.2 Tetapkan kebutuhan dan cakupan kemampuan pembentukan jawaban alami.
    - Kriteria:
      1. Kebutuhan dirumuskan sebagai kemampuan umum memahami kandungan ujaran, menghubungkannya dengan konteks, menemukan informasi yang relevan, membentuk isi jawaban, dan merealisasikannya dalam bahasa; bukan daftar kategori masukan yang dipasangkan dengan jenis respons.
      2. Sistem menggunakan frame semantik dan konteks untuk menentukan informasi apa yang diminta atau dibutuhkan; label intent/fungsi ujaran hanya menjadi bukti interpretasi, bukan pemilih jalur atau kalimat jawaban.
      3. Isi jawaban dibentuk sebagai representasi makna/proposisi berdasarkan informasi yang benar-benar tersedia, lalu diwujudkan secara linguistik secara dinamis.
      4. Kemampuan harus berlaku lintas bentuk ujaran dan susunan kalimat yang dapat dipahami pipeline, tanpa menetapkan kalimat target, pola kalimat jawaban per intent, variasi respons baku, atau bank dialog.
      5. Batas kemampuan, prasyarat informasi, dan kondisi ketika sistem perlu membatasi jawaban, meminta klarifikasi, atau menyatakan informasi tidak tersedia dijelaskan berdasarkan bukti semantik dan konteks, bukan berdasarkan daftar template.
      6. Tidak mengasumsikan Knowledge Base/Retrieval, LLM, layanan eksternal, atau teknologi tertentu; tidak mengubah kamus 550 lemma/12 POS.
  - [x] 8.6.3 Tetapkan kontrak input Answer Tool. Kontrak berversi, snapshot mandiri, pemetaan field terhadap modul saat ini, dan gap integrasi dicatat di `docs/REKAP_PENGUJIAN_V2.md` pada bagian “Kontrak input Answer Tool — 8.6.3”.
    - Kriteria: kontrak menyebut frame/hasil semantik, fungsi ujaran dan intent sebagai metadata interpretasi (bukan pemilih respons), konteks dialog yang relevan, identitas pembicara dan lawan bicara, fakta karakter/dunia yang secara eksplisit diberikan pemanggil, status ketidakpastian, serta provenance; field yang tidak tersedia tetap unknown/null dan tidak ditebak; kontrak tidak bergantung pada akses objek internal mutable.
  - [x] 8.6.4 Tetapkan sumber fakta dan kebijakan grounding jawaban. Sumber yang diizinkan, syarat fakta, konflik/pembaruan, waktu/kedaluwarsa, ketidakpastian, dan penanganan fakta yang tidak cukup ditetapkan di `docs/REKAP_PENGUJIAN_V2.md` pada bagian “Kebijakan sumber fakta dan grounding — 8.6.4”.
    - Kriteria: setiap fakta yang boleh dipakai memiliki sumber eksplisit (pesan saat ini, riwayat percakapan yang sah, atau data karakter/dunia yang diberikan pemanggil); aturan konflik, kedaluwarsa, ketidakpastian, dan ketiadaan fakta ditentukan; KB/Retrieval tidak diaktifkan; tidak ada fakta rekaan.
  - [x] 8.6.5 Rancang arsitektur pembentukan jawaban yang komposisional. Rancangan alur interpretasi kebutuhan informasi, pembentukan fakta ter-grounding, pencocokan relasional, proposisi jawaban, realisasi bahasa, keluaran provenance, dan gap pipeline dicatat di `docs/REKAP_PENGUJIAN_V2.md` pada bagian “Arsitektur pembentukan jawaban komposisional — 8.6.5”.
    - Kriteria terpenuhi pada tingkat desain: intent bukan pemilih jenis respons/string; isi dan struktur bahasa diturunkan dari proposisi serta relasi yang didukung fakta; tidak ada template, bank dialog, skrip, atau pemetaan intent→kalimat.
    - Batas: dokumentasi desain saja; belum ada implementasi Answer Tool, perubahan runtime, atau bukti kualitas jawaban alami.
  - [x] 8.6.6 Tetapkan perilaku untuk informasi lengkap, parsial, ambigu, unknown, dan tidak tersedia. Kebijakan status interpretasi, kecukupan bukti, jawaban parsial, klarifikasi material, fakta tidak tersedia, konflik/waktu, dan kegagalan realisasi dicatat di `docs/REKAP_PENGUJIAN_V2.md` pada bagian “Kebijakan perilaku jawaban berdasarkan kecukupan informasi — 8.6.6”.
    - Kriteria terpenuhi pada tingkat desain: jawaban didukung fakta; cakupan parsial dibatasi; klarifikasi hanya untuk ambiguitas material atau interpretasi esensial yang belum cukup; ketiadaan fakta tidak memicu permintaan mengulang pertanyaan; tidak ada tebakan.
    - Batas: kebijakan dan kontrak keluaran saja; belum ada implementasi Answer Tool atau bukti uji runtime.
  - [x] 8.6.7 Buat prototipe Answer Tool terpisah dengan kontrak dan batas yang disetujui.
    - Implementasi: `src/answer_tool.py` membentuk proposisi jawaban dari frame pertanyaan dan fakta terstruktur yang memiliki `fact_id`, provenance, serta certainty. Keluaran memuat status, proposisi, evidence/provenance, unknown slots, alasan, dan status realisasi.
    - Pengujian: `tests/test_answer_tool.py` berisi 9 tes unit untuk fakta cocok, variasi redaksi dengan frame setara, urutan adjunct, predikat tidak cocok, fakta kosong, konflik nilai, frame tidak cukup, provenance hilang, dan validasi input.
    - Bukti commit: implementasi `3a198b8f06aedaa82b900c0d05d78a7e0104bd17`; tes `8c1b68329558d752bebb47e36e4407f36c71b7f5`. Pengguna mengonfirmasi GitHub Actions/CI berstatus hijau untuk perubahan ini.
    - Batas: prototipe belum diintegrasikan ke Chatbot/Response Generator; belum membuktikan jawaban alami end-to-end atau penggunaan fakta lintas giliran. Kamus, KB/Retrieval, dan pipeline lama tidak diubah. Audit seluruh 52 file Python juga belum lengkap.
  - [x] 8.6.8 Integrasikan Answer Tool ke Chatbot sebagai pemilik tunggal pembentukan seluruh respons.
    - [x] 8.6.8.1 Sediakan fakta percakapan terstruktur dengan provenance di Dialog Manager.
      - Implementasi: `src/dialog_manager.py` menyimpan klaim pernyataan lengkap berpola positif sebagai fakta dengan predikat, argumen, adjunct, `fact_id`, giliran, teks sumber, provenance, dan certainty. Fakta tersedia pada hasil pengelolaan dialog, dibatasi jendela 10 giliran, dan dihapus saat reset.
      - Pengaman: pertanyaan, perintah, frame parsial, negasi, dan pronomina yang belum terselesaikan tidak dipromosikan menjadi fakta.
      - Tes: `tests/test_dialog_manager.py` mencakup penyimpanan fakta, provenance, penolakan input yang tidak layak, batas riwayat, dan reset; `tests/test_chatbot.py` memeriksa reset menghapus fakta.
      - Bukti CI: commit `619c4763d519ab6539729be3e4f588b7a9c85bd2`, GitHub Actions run `46785619184` berstatus `completed/success`. Run sebelumnya gagal karena ekspektasi reset belum memuat field `fakta`; ekspektasi tersebut telah diperbaiki.
    - [x] 8.6.8.2 Pusatkan realisasi proposisi dan seluruh pembentukan respons di Answer Tool.
      - Implementasi akhir: realisasi proposisi dan pembentukan seluruh respons dipusatkan di `src/answer_tool.py` melalui `realisasikan_proposisi()`, `bentuk_respons()`, dan `hasilkan_respons()`. Chatbot mengirim seluruh interaksi ke Answer Tool. `src/response_generator.py` dan tes khususnya telah dihapus setelah migrasi.
      - Pengaman: status selain `jawaban_lengkap` tidak menghasilkan ujaran karakter; proposisi lengkap yang tidak valid ditolak; nilai yang tidak dapat direalisasikan menghasilkan status `gagal_realisasi`; tidak ada akses KB/Retrieval atau pemilihan ujaran berdasarkan intent.
      - Tes: perilaku realisasi dipindahkan ke `tests/test_answer_tool_responses.py`; kontrak Answer Tool dan integrasi Chatbot diperbarui. CI final migrasi: run `46800684163`, success.
      - Bukti CI: commit `69b0b8f1400b4b093a89c2a3bc6431e736765763`, GitHub Actions run [46786011851](https://github.com/bronagerona/NLP-Chat/actions/runs/46786011851) berstatus `completed/success`. CI implementasi sebelumnya pada commit `e52b21a8dee91acdea31866b081edbaee9144843`, run [46785982680](https://github.com/bronagerona/NLP-Chat/actions/runs/46785982680), juga hijau.
      - Bukti: migrasi Answer Tool dan pengalihan Chatbot tercatat pada rekap implementasi 2 Desember 2026. Tidak ada generator jawaban kedua; seluruh respons runtime melewati Answer Tool. Kualitas alami untuk seluruh relasi tetap harus dievaluasi pada butir 8.6.9–8.6.10.
    - [x] 8.6.8.3 Lengkapi kontrak peserta, fakta eksternal, dan pengujian percakapan end-to-end melalui Answer Tool. CI run `46806111621` sukses; 434 tes lulus.
      - [x] 8.6.8.3.1 Sediakan kontrak identitas per giliran dan fakta eksternal eksplisit.
        - [x] 8.6.8.3.1.1 Tetapkan kontrak API, aturan resolusi pronomina peserta, skema fakta eksternal, provenance, dan kompatibilitas. Keputusan rinci telah dicatat pada bagian “Audit dan kontrak identitas peserta per giliran — 8.6.8.3.1.1” di rekap.
          - Kriteria: `speaker_id` dan `addressee_id` ditentukan per giliran; pronomina orang pertama/kedua hanya dipetakan bila identitas terkait tersedia; fakta eksternal memiliki ID, proposisi, sumber/provenance, dan batas validitas/otoritas bila relevan; klaim percakapan dipisahkan dari fakta karakter/dunia; perilaku pemanggilan lama tetap didefinisikan.
        - [x] 8.6.8.3.1.2 Implementasikan kontrak identitas dan fakta eksternal beserta tes kontrak. Chatbot, Dialog Manager, dan Answer Tool telah memakai kontrak bersama; 433 tes dan validasi kamus lulus pada CI run `46805951448`.
          - Kriteria: Chatbot, Dialog Manager, dan Answer Tool memakai kontrak yang sama; identitas pembicara/lawan bicara tersimpan per giliran; fakta eksternal tervalidasi dan tidak dicampur dengan klaim percakapan; identitas tidak diketahui tidak ditebak; tes positif dan kontrol negatif lulus.
        - Kriteria: setiap giliran dapat menyatakan speaker dan addressee secara eksplisit; riwayat menyimpan identitas keduanya; rujukan aku/saya dan kamu/Anda ditafsirkan relatif terhadap pasangan identitas pada giliran tersebut; fakta karakter/dunia hanya masuk melalui input pemanggil yang tervalidasi dan menyimpan provenance; sesi lama tetap kompatibel dengan default yang eksplisit; tidak ada fakta atau identitas yang ditebak.
        - Tes: percakapan alami dengan pergantian pembicara membuktikan fakta tidak tertukar; fakta addressee hanya dapat dijawab bila disediakan secara eksplisit; kontrol negatif memastikan fakta speaker tidak dipindahkan ke addressee.
      - [x] 8.6.8.3.2 Validasi skenario percakapan alami dan integrasi end-to-end. Skenario positif, pergantian perspektif, fakta eksternal, konflik, fakta tidak tersedia, dan regresi kompatibilitas lulus pada CI run `46806111621` (434 tes).
        - Kriteria: setiap lemma diverifikasi terhadap `data/kamus.json`; percakapan memiliki alasan komunikasi dan hubungan antargiliran yang logis; seluruh giliran dijalankan melalui Parser, Semantic Interpreter, Dialog Manager, dan Answer Tool aktual; ekspektasi jawaban cocok dengan perspektif, fakta, dan provenance; skenario tidak dibuat hanya untuk memaksa jalur kode.
      - Kriteria routing: pertanyaan informasi mengirim frame semantik dan `fakta_tersedia` dari Dialog Manager ke Answer Tool; Answer Tool merealisasikan proposisi lengkap secara internal; status non-jawaban tidak menghasilkan ujaran karakter rekaan.
      - Kriteria kompatibilitas: cabang sapaan/fragmen/perintah/pernyataan tetap mengikuti perilaku lama; input kosong tidak mengubah konteks; jalur runtime tetap bebas dari KB/Retrieval dan dialog template.
      - Kriteria rujukan: `aku/saya` mengacu pada `speaker_id` dan `kamu/anda` pada `addressee_id` untuk giliran yang sama; pengikatan tanpa ID tetap unresolved. Pronomina orang ketiga hanya boleh dipakai bila terselesaikan oleh Dialog Manager. Klaim percakapan tetap dibedakan dari fakta objektif dunia.
      - Standar seluruh kalimat uji: setiap lemma harus tersedia di `data/kamus.json`; susunan kalimat harus alami dalam bahasa Indonesia; konteks dan hubungan antarkalimat harus logis; jawaban yang diharapkan harus sesuai perspektif pembicara/lawan bicara dan evidence. Jangan membuat contoh hanya demi memaksa suatu jalur kode.
      - Tes end-to-end wajib memakai keluaran nyata Parser, Semantic Interpreter, Dialog Manager, dan Answer Tool: pasangan pernyataan–pertanyaan dengan entitas yang sama untuk membuktikan jawaban berbasis fakta; contoh lintas perspektif seperti "Aku tidur di rumah. Di mana kamu tidur?" wajib memastikan fakta pembicara tidak dipindahkan ke lawan bicara, kecuali identitas addressee pada giliran pertanyaan secara eksplisit menunjuk pembicara asal. Sertakan kontrol negatif untuk fakta tak tersedia, predikat berbeda, konflik, unknown, pronomina yang belum jelas, serta kompatibilitas sapaan/perintah/fragmen/reset.
      - Kriteria induk: input kosong, unknown, parsial, konflik, dan error tidak menghasilkan fakta atau jawaban rekaan; jawaban yang dihasilkan harus didukung evidence/provenance dari konteks sesi.
    - Kriteria induk: alur lama tetap kompatibel; jawaban karakter dibedakan dari metadata teknis; hasil semantik/konteks yang belum tersedia tidak dipalsukan; input kosong, fragmen sosial, parsial, unknown, dan error tetap mengikuti kontrak aman; tidak ada perubahan perilaku tersembunyi pada modul lain.
  - [x] 8.6.9 Tambahkan tes unit, kontrak, regresi, dan end-to-end untuk Answer Tool. Cakupan fakta, konteks, konflik, ketiadaan informasi, ambiguitas, permintaan, perspektif peserta, grounding/evidence, dan kontrol negatif lulus pada CI run `46806310271` (437 tes).
    - Kriteria: tes mencakup jawaban berbasis fakta tersedia, pemanfaatan konteks lintas giliran, perubahan topik, konflik/ketiadaan fakta, pertanyaan ambigu, pertanyaan tanpa jawaban, permintaan, serta kontrol negatif; tes membuktikan isi jawaban didukung sumber dan tidak ada template/bank dialog; seluruh regresi pipeline dan validasi kamus lulus.  - [x] 8.6.10 Evaluasi kualitas jawaban alami dan dokumentasikan batasnya. Laporan `docs/EVALUASI_KUALITAS_ANSWER_TOOL_V2.md` mencatat replay 9 sesi/22 giliran, hasil per dimensi, gap topik majemuk, pengulangan ujaran, batas grounding, dan keterbatasan penilaian naturalness tanpa skor gabungan.
    - Kriteria: penilaian terpisah untuk ketepatan isi, grounding/provenance, relevansi, kesinambungan konteks, kelengkapan, dan kewajaran bahasa; gunakan contoh uji aktual dan anotasi/kriteria, bukan sekadar tes bahwa fungsi mengembalikan string; laporkan kasus yang belum didukung tanpa skor gabungan yang menutupi kegagalan.
  - [x] 8.6.11 Dokumentasikan kontrak, arsitektur, cara uji, dan keputusan implementasi. Spesifikasi aktual tersedia di `docs/SPEC_ANSWER_TOOL_V2.md`; laporan evaluasi tersedia di `docs/EVALUASI_KUALITAS_ANSWER_TOOL_V2.md`; bukti tes/replay tercatat di rekap.
    - Kriteria: spesifikasi Answer Tool, diagram alur, kontrak input/output, kebijakan grounding, batas non-template, tes, dan hasil CI tersedia; checklist serta rekap diperbarui; tidak ada klaim kemampuan yang belum dibuktikan.
  - [ ] 8.6.12 Ekstrak pengetahuan pola dialog dari korpus secara offline dan evaluasi manfaatnya bagi Joni.
    - Tujuan: mengubah kandidat korpus menjadi representasi relasi dialog yang ringkas, memiliki evidence/ketidakpastian, dan terbukti meningkatkan kemampuan; bukan membuat bank jawaban.
    - Detail antrean dan status pekerjaan: [CHECKLIST_PEMBELAJARAN_DIALOG.md](CHECKLIST_PEMBELAJARAN_DIALOG.md).
    - Selesai: C1 (skema relasi), C2 (ekstraksi hipotesis penuh), C3 (diagnostik agregat), C4 (desain pengetahuan relasi abstrak), dan C5 (uji kontrak abstrak held-out). C4 menyediakan `data/dialog/skema_pengetahuan_relasi.json`, katalog `data/dialog/pengetahuan_relasi_dialog.json`, dan desain `docs/DESAIN_PENGETAHUAN_RELASI_DIALOG_RINGKAS.md`.
    - Hasil lokal C2–C3: 95.043 record (0 invalid), 40.039 record berkandidat (42,13%), 55.004 unknown-only, 36.074 record dengan satu kandidat, dan 3.965 record dengan beberapa kandidat. CI diagnostik sukses [47345115211](https://github.com/bronagerona/NLP-Chat/actions/runs/47345115211).
    - C5: 16 kasus abstrak sintetis (9 positif, 3 negatif, 2 ambigu, 2 tanpa bukti); evaluator `scripts/evaluate_dialog_relation_knowledge.py` dijalankan di CI. Tes held-out sukses [47347315463](https://github.com/bronagerona/NLP-Chat/actions/runs/47347315463).
    - Batas hasil: C5 menguji konsistensi kontrak pada struktur semantik sintetis, bukan pemahaman bahasa alami atau akurasi pada korpus. Label korpus tetap hipotesis berbasis sinyal permukaan, bukan gold semantik atau akurasi terukur. Katalog sembilan relasi tetap berstatus `designed_not_empirically_validated`; `runtime_use:false`.
    - Perluasan uji bahasa alami: 7 pasangan sintetis dijalankan melalui Parser + Semantic Interpreter; 7/7 probe struktural lulus pada CI [run 47348800912](https://github.com/bronagerona/NLP-Chat/actions/runs/47348800912). Ini hanya memvalidasi kesiapan struktur untuk kandidat relasi, bukan keputusan pragmatis atau klasifikasi relasi oleh Answer Tool. Cakupan belum mencakup semua sembilan relasi.
    - Masih terbuka: validasi semantik pada kasus bahasa alami yang belum dilihat sebelum integrasi; integrasi setelah lolos evaluasi; pengukuran peningkatan Joni; audit akhir batas 100 MB.
    - Kriteria: ekstraksi otomatis; tidak ada anotasi manual satu per satu; korpus mentah tidak disalin/diubah; tidak ada dialog template atau model neural runtime; semua keluaran pembelajaran maksimal 100 MB (target data utama maksimal 90 MiB); hasil ekstraksi lulus kontrol positif/negatif sebelum integrasi; peningkatan Joni dibuktikan melalui evaluasi sebelum/sesudah.
  - Kriteria induk: Answer Tool mampu menyusun jawaban karakter secara dinamis dari makna dan informasi yang tersedia; jawaban tidak berasal dari template, bank dialog, skrip, atau fallback ujaran siap pakai; seluruh tes dan CI terkait lulus. Jika kriteria belum tercapai, integrasi game tidak boleh dimulai.


- [ ] 8.3 Jalankan pengujian percakapan multi-giliran secara interaktif.
  - [ ] 8.3.1 Jalankan sesi interaktif awal dengan input bebas.
    - Tambahan bukti negatif proses baru (2026-12-02): setelah `aku minum air` diterima, pertanyaan `apa yang aku minum?` menghasilkan klarifikasi generik tentang pelaku dan tindakan/keadaan, bukan jawaban `air`. Pemahaman pertanyaan objek belum berhasil; penyebab lapisan belum diketahui. Transcript dicatat di rekap.
    - Tambahan bukti positif proses baru (2026-12-02): `aku minum air` menghasilkan `Aku minum air.`. Pernyataan aktivitas sederhana dengan predikat berbeda diterima; belum menguji pertanyaan lanjutan atau kesinambungan fakta minum. Transcript dicatat di rekap.
    - Tambahan bukti proses baru (2026-12-02): setelah proses dijalankan ulang, `Di mana aku tidur?` tetap abstain karena fakta sesi lama tidak tersedia, tetapi sapaan tunggal `halo` gagal dan meminta kalimat lebih lengkap. Ini menunjukkan pengenalan sapaan tidak konsisten antarproses; penyebab lapisan belum diketahui. Transcript dicatat di rekap. Butir tetap terbuka.
    - Kriteria: sesi dijalankan pada commit yang memiliki CI kode sukses; input aktual mencakup pembukaan, pernyataan aktivitas, pertanyaan, dan permintaan tanpa menyalin kalimat target.
    - Catatan uji awal: transcript Termux `TERMUX-AT-001` pada revisi `c07a9d3` telah direkam di `docs/REKAP_PENGUJIAN_V2.md`. Sesi ini baru mencakup sapaan, pernyataan, pertanyaan, unknown, dan fragmen sosial; belum mencakup permintaan yang diuji, sehingga butir tetap belum dicentang.
    - Tambahan bukti: permintaan `Tolong baca buku!` hanya diulang dalam huruf kecil, sehingga pengujian permintaan gagal. Setelah `reset`, sistem mengonfirmasi konteks direset; pertanyaan `Di mana aku tidur?` tidak lagi dijawab `Di rumah` dan menyatakan informasi tidak tersedia. Reset dalam proses yang sama lulus; isolasi antarproses/sesi baru belum diuji. Rincian transcript dan penilaian ada di rekap.
  - [ ] 8.3.2 Uji perubahan topik dan kesinambungan referen dalam satu sesi.
    - Bukti parsial positif: pada `TERMUX-AT-001`, setelah `aku tidur di rumah` dan `aku makan nasi`, pertanyaan `di mana aku tidur?` tetap dijawab `Di rumah.`.
    - Bukti parsial negatif: dengan fakta `aku tidur di rumah`, variasi pertanyaan `aku tidur di mana?` justru memicu klarifikasi makna, sedangkan `di mana aku tidur?` berhasil. Kesinambungan fakta lintas topik terbukti untuk satu bentuk, tetapi pemahaman variasi susunan pertanyaan belum konsisten. Transcript dicatat di `docs/REKAP_PENGUJIAN_V2.md`.
    - Uji ulang setelah variasi gagal: tanpa reset, input `di mana aku tidur?` kembali dijawab `Di rumah.`. Fakta tetap tersedia; perbedaan hasil berasal dari variasi bentuk pertanyaan yang belum dipahami konsisten, bukan bukti hilangnya konteks. Butir tetap terbuka.
    - Kriteria: topik/referen yang jelas dipertahankan; topik baru tidak tercampur dengan topik lama; ambiguitas tidak diselesaikan secara acak.
  - [ ] 8.3.3 Uji klarifikasi, fragmen sosial, unknown, dan fakta tidak tersedia.
    - Bukti parsial: `aku makan sayur` diterima; fragmen lanjutan `sayur` tidak dihubungkan ke konteks dan ditafsirkan sebagai pelaku yang belum memiliki tindakan; `terima kasih` dikenali sebagai fungsi ujaran tetapi hanya menghasilkan metadata internal, bukan respons sosial. Unknown dan fakta tidak tersedia telah diuji sebelumnya. Rincian transcript di `docs/REKAP_PENGUJIAN_V2.md`.
    - Bukti pengulangan pada proses baru (2026-12-02): `terima kasih` kembali menghasilkan `[fungsi ujaran dikenali: ungkapan_terima_kasih]`, bukan balasan alami. Pengenalan fungsi ujaran terkonfirmasi berulang, tetapi realisasi respons sosial tetap gagal; penyebab lapisan belum diketahui. Transcript terbaru dicatat di rekap.
    - Kriteria: hasil parsial/unknown tetap ditandai; klarifikasi spesifik; metadata sosial dengan respons null tidak dihitung sebagai dialog berhasil; tidak ada fakta rekaan.
  - [ ] 8.3.4 Uji reset dan isolasi beberapa sesi.
    - Kriteria: reset menghapus konteks sesi; proses baru tidak mewarisi referen/topik sesi sebelumnya; gangguan perangkat dicatat terpisah.
    - Bukti aktual: setelah proses Termux ditutup dan `python -m src.chat_interface` dijalankan kembali, pertanyaan `Di mana aku tidur?` menghasilkan informasi belum tersedia; fakta `aku tidur di rumah` dari proses lama tidak bocor. Isolasi antarproses lulus untuk skenario ini; rincian transcript ada di rekap. Cakupan butir tetap terbuka untuk pengujian beberapa sesi/referen lain.
  - [ ] 8.3.5 Rekam transcript aktual dan hasil penilaian.
    - Kriteria: input, respons/null, status lapisan, konteks, ID skenario, giliran, commit, CI, dan metadata perangkat dicatat; hasil tidak dipoles menjadi dialog ideal.
  - Kriteria induk: uji mencakup beberapa sesi dan pergantian konteks; dialog yang dihasilkan berasal dari pipeline NLP-Chat; tidak ada dialog template, skrip percakapan, atau fallback kalimat siap pakai.
- [x] 8.4 Rekam dan klasifikasikan kegagalan percakapan dari hasil uji Termux. Klasifikasi perilaku telah dicatat pada bagian “Klasifikasi kegagalan percakapan interaktif — 8.4” di REKAP_PENGUJIAN_V2.md.
  - Kategori yang dicatat: normalisasi bentuk/ejaan; penanganan unknown dan klarifikasi spesifik; pemahaman permintaan; variasi susunan pertanyaan lokasi; pertanyaan objek; fragmen klarifikasi; cakupan sapaan pembuka (sapaan hanya dikenali pada giliran pertama; bukan bukti inkonsistensi antarproses); realisasi respons sosial; dan kecenderungan pengulangan respons pernyataan.
  - Hasil positif yang relevan juga dipertahankan: jawaban fakta lokasi dan kesinambungan lintas topik pada pola yang diuji, abstention untuk alasan yang tidak tersedia, reset konteks, isolasi antarproses untuk fakta lokasi, serta penerimaan pernyataan aktivitas.
  - Batas analisis: keluaran CLI tidak menyediakan trace/status tiap lapisan. Tidak ada temuan yang diatribusikan secara spekulatif ke Tokenizer, Morphology, Parser, Semantic Interpreter, Dialog Manager, atau Answer Tool. Akar penyebab teknis menjadi pekerjaan terarah pada 8.5.
  - Kriteria klasifikasi tingkat perilaku terpenuhi; butir pengujian interaktif 8.3 tetap terbuka dan belum dinyatakan lulus.
- [ ] 8.5 Ubah temuan uji menjadi regresi dan perbaikan terurut di GitHub. Rencana dan kriteria penerimaan awal telah dicatat pada bagian “Rencana regresi dan perbaikan terurut — 8.5” di REKAP_PENGUJIAN_V2.md. Butir induk tetap terbuka sampai implementasi dan verifikasi selesai.
  - [ ] 8.5.1 Prioritas 1 — dukung pertanyaan objek dengan konstruksi “apa yang + S + P”. **Implementasi parser/morfologi dan tes unit lintas Semantic Interpreter/Answer Tool sudah masuk; paket belum selesai.**
    - Implementasi: “yang” dikenali sebagai penanda sintaksis struktural nonleksikal (lemma=None, POS partikel), tanpa menambah atau mengubah kamus 550 lema/12 POS. Parser membentuk O-S-P untuk “Apa yang aku minum?”; pola lama S-P-O “Kamu baca apa?” tetap didukung.
    - Tes CI lulus pada parser/morfologi: commit 7ed2c633bb2478378dc0e9ac9f478417649f3724, run 46823392152.
    - Tes frame Semantic Interpreter lulus: commit 5253aa06828b602af3232e89df1a37a994e7f7ba, run 46823504037.
    - Tes integrasi Answer Tool lulus: fakta cocok menghasilkan objek “air” dengan evidence; tanpa fakta menghasilkan abstention dan proposisi kosong. Commit b3afb6464da1c7580353185c221bf3b1efe41881, run 46823510369.
    - Uji Termux sesi baru: “Aku minum air.” → “Apa yang aku minum?” menghasilkan “Air.”; lulus end-to-end.
    - Uji kompatibilitas “Kamu baca buku” → “Kamu baca apa?” semula abstain. Akar penyebab terverifikasi: CLI tidak mengirim addressee_id sehingga pronomina “kamu” tidak terikat dan klaim tidak disimpan. CLI kini mengirim addressee_id="sistem"; tes integrasi CLI ditambahkan pada ChatInterfaceParticipantTests.
    - Commit CLI: e04199438ce32ea118e853f07d46c9de28bec630. Commit tes integrasi: 052f2854e250127f7fd17af3c3f558ceb5196a08; CI sedang diverifikasi.
    - Uji ulang Termux 2026-12-02 berhasil untuk kedua pasangan dalam satu sesi: “kamu baca buku” → “kamu baca apa?” menghasilkan “Buku.”; “aku minum air” → “apa yang aku minum?” menghasilkan “Air.”. Pengikatan pronomina dan pertanyaan objek terbukti end-to-end.
    - **Masih terbuka hanya untuk verifikasi CI:** run commit tes integrasi `052f2854e250127f7fd17af3c3f558ceb5196a08` dan CI dokumentasi terbaru masih `in_progress` saat pemeriksaan. Jangan centang sampai run kode tepat selesai `success`.
    - Kriteria akhir tetap: Parser, Semantic Interpreter, Dialog Manager, dan Answer Tool menunjukkan struktur/status yang tepat; evidence jawaban cocok dengan fakta; tanpa fakta tidak mengarang; pola lama tetap lulus.
  - [ ] 8.5.2 Prioritas 2 — samakan pemahaman variasi susunan pertanyaan lokasi.
    - Regresi positif: “Di mana aku tidur?” dan “Aku tidur di mana?” menghasilkan target lokasi serta subjek/predikat ekuivalen.
    - Kontrol negatif: tanpa fakta lokasi abstain; fakta subjek/predikat lain tidak boleh dipilih.
    - Kriteria: kedua susunan menghasilkan jawaban yang sama hanya jika didukung fakta yang cocok.
  - [ ] 8.5.3 Prioritas 3 — perbaiki pemahaman permintaan/perintah berpenanda kesantunan.
    - Regresi positif: “Tolong baca buku!” menghasilkan frame permintaan dengan predikat dan objek yang benar.
    - Kontrol: “Baca buku!”, larangan, permohonan, dan deklaratif tidak tertukar; sistem tidak mengklaim tindakan dunia nyata telah dijalankan.
    - Kriteria: status Parser, frame Semantic Interpreter, fungsi ujaran, dan keluaran Answer Tool konsisten; tanpa template.
  - [ ] 8.5.4 Prioritas 4 — dukung fragmen sebagai jawaban klarifikasi hanya ketika slot terkait terbuka.
    - Regresi positif: setelah sistem meminta slot objek dan pengguna menjawab “sayur”, slot yang tepat terisi jika konteksnya tunggal dan jelas.
    - Kontrol negatif: fragmen tanpa slot terbuka atau dengan beberapa kandidat tidak mengubah fakta/referen secara acak.
    - Kriteria: slot klarifikasi, referen, dan fakta sebelum/sesudah giliran dapat diperiksa.
  - [ ] 8.5.5 Prioritas 5 — buat diagnostik unknown/klarifikasi lebih spesifik.
    - Regresi positif: token unknown seperti “mayur” ditandai pada unsur yang tepat dan klarifikasi menunjuk kekurangan yang terdeteksi.
    - Kontrol: kata dikenal “sayur” tidak salah ditandai unknown; gloss kamus tidak menjadi sumber token.
    - Kriteria: bukti unknown dapat ditelusuri; kamus 550 lema tidak berubah.
  - [ ] 8.5.6 Prioritas 6 — tangani realisasi respons sosial tanpa dialog template.
    - Regresi positif: fungsi sosial yang dikenali tidak menampilkan metadata internal sebagai ujaran.
    - Kontrol: jangan menambahkan balasan siap pakai seperti “sama-sama”, bank dialog, atau pemetaan intent-ke-kalimat; jika konteks tidak cukup, status non-jawaban tetap aman.
    - Kriteria: keluaran pengguna tidak membocorkan metadata; respons dinamis hanya bila didukung makna/konteks.
  - [ ] 8.5.7 Prioritas 7 — tingkatkan respons terhadap pernyataan tanpa sekadar mengulang input.
    - Regresi positif: respons dinilai relevan, setia pada frame, wajar, dan grounded pada konteks.
    - Kontrol negatif: tidak menambah fakta/pertanyaan atau balasan karakter yang tidak didukung.
    - Kriteria: evaluasi kualitatif menilai isi dan konteks, bukan hanya keberadaan string.
  - Aturan pelaksanaan: kerjakan berurutan dari 8.5.1; setiap paket menambahkan tes sebelum perubahan runtime, memeriksa status antar-lapisan, menjalankan CI pada commit tepat, lalu uji ulang Termux. Jangan mengubah kamus, KB/Retrieval, atau arsitektur Answer Tool tanpa kebutuhan terbukti dan persetujuan.
- [ ] 8.7 Evaluasi kesiapan percakapan untuk simulasi karakter setelah Answer Tool tersedia.
  - Kriteria: laporan memuat skenario yang berhasil/gagal/parsial, kemampuan menjawab alami, kesinambungan dialog, kesesuaian respons terhadap konteks, grounding fakta, batas kemampuan, serta bukti CI dan uji interaktif; respons teknis/klarifikasi/abstention tidak dihitung sebagai jawaban karakter; tidak ada klaim siap hanya berdasarkan percakapan singkat.

### 9. Integrasi game simulasi kehidupan suami-istri berbasis HTML
- [ ] 9.1 Tetapkan batas integrasi dan kontrak data antara game dan NLP-Chat.
  - Kriteria: tanggung jawab game (waktu, kondisi, aktivitas, identitas karakter, dan peristiwa dunia) dipisahkan dari tanggung jawab NLP-Chat (pemahaman dan pembentukan dialog); format pertukaran data, identitas sesi/karakter, dan penanganan kegagalan terdokumentasi.
- [ ] 9.2 Bangun prototipe dunia HTML minimal dengan dua karakter dan aktivitas mandiri.
  - Kriteria: waktu/dunia simulasi berjalan; suami dan istri dapat memiliki kondisi serta aktivitas masing-masing; aturan aktivitas tidak menentukan kalimat dialog.
- [ ] 9.3 Hubungkan kedua karakter ke NLP-Chat sebagai mesin percakapan.
  - Kriteria: setiap karakter memiliki identitas dan konteks percakapan yang terpisah; percakapan dipicu oleh situasi/tujuan yang relevan; seluruh dialog dihasilkan secara dinamis oleh NLP-Chat, bukan oleh template atau skrip game.
- [ ] 9.4 Simpan log dialog dan peristiwa simulasi untuk evaluasi.
  - Kriteria: log mencatat waktu simulasi, sesi, pembicara, lawan bicara, input/keluaran dialog, konteks/peristiwa pemicu, serta hasil analisis NLP yang tersedia; log dapat ditinjau dan diekspor tanpa mengubah sumber percakapan.
- [ ] 9.5 Uji integrasi, otonomi karakter, dan larangan dialog template.
  - Kriteria: karakter dapat beraktivitas tanpa perintah langsung pemain; percakapan muncul dari kondisi dan interaksi; audit kode memastikan tidak ada bank kalimat, skrip dialog, atau fallback template yang memasok ucapan karakter.
- [ ] 9.6 Evaluasi hasil simulasi dan gunakan log sebagai bahan regresi NLP-Chat.
  - Kriteria: laporan menilai kesinambungan dialog, relevansi terhadap situasi, konsistensi konteks tiap karakter, aktivitas dan interaksi; contoh kegagalan dapat ditelusuri ke log dan dijadikan skenario regresi.

### 10. Sinkronisasi dokumentasi
- [ ] 8.1 Perbarui README dari 500 menjadi fakta kamus aktual 550 lema/12 POS.
- [ ] 8.2 Perbarui dokumen evaluasi percakapan yang masih memakai judul/rujukan Tahap 17 tanpa menciptakan tahap baru.
- [ ] 8.3 Audit dokumentasi Parser, Grammar, Morfologi, Semantic Interpreter, Dialog Manager, dan Response Generator terhadap kode aktual.
- [ ] 8.4 Tandai dengan jelas kemampuan teruji, parsial, belum didukung, serta batas evaluasi.
- [ ] 8.5 Sinkronkan checklist, audit, dan rekap setelah setiap pekerjaan yang relevan.

### 11. Evaluasi kebutuhan ekspansi kamus — TERAKHIR
- [ ] 9.1 Kumpulkan token unknown dari korpus nyata dan kelompokkan menurut frekuensi serta fungsi linguistik.
- [ ] 9.2 Tentukan apakah setiap unknown membutuhkan lema baru, aturan morfologi, normalisasi, nama diri, atau data semantik.
- [ ] 9.3 Ajukan kandidat lema melalui prosedur Lexicon Admission dan minta persetujuan eksplisit sebelum perubahan.
- [ ] 9.4 Jika disetujui, audit POS tunggal, ejaan, duplikasi, dan regresi pipeline untuk setiap batch.
  - Kriteria: kamus tidak berubah tanpa persetujuan; setiap penambahan didukung bukti dan seluruh validasi lulus.

## Riwayat pekerjaan yang sudah selesai

Bagian ini adalah arsip, bukan antrean. Status selesai berikut didukung oleh dokumen dan/atau CI yang tercatat di rekap.

- Checklist v2 dan rekap pengujian v2 dibuat terpisah; tidak membuat Tahap 20.
- Keputusan desain taksonomi peran semantik butir 1.2 diselesaikan; rincian dan batas penetapan ada di `docs/TAKSONOMI_PERAN_SEMANTIK_V2.md`.
- Kebijakan identitas lema, granularitas sense, gloss, sumber bukti, dan status verifikasi butir 1.3 diselesaikan; rinciannya ada di `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md`.
- Kontrak frame semantik v2 butir 1.4 diputuskan; rinciannya ada di `docs/KEPUTUSAN_KONTRAK_FRAME_V2.md`.
- Baseline awal dan audit baca-saja arsitektur/pipeline/kamus diselesaikan; laporan ada di `docs/AUDIT_PENGEMBANGAN_V2.md`.
- Isolasi Knowledge Base/Retrieval dari runtime percakapan, termasuk sapaan awal, diselesaikan dan diberi tes guard; modul/data KB dipertahankan sebagai legacy nonaktif.
- Protokol evaluasi kualitas disusun; belum ada skor kualitas yang diklaim.
- Draf rancangan frame semantik v2 dan skema semantik leksikal dibuat serta ditinjau. Ini **belum** berarti spesifikasi implementasi telah disetujui.
- Dataset anotasi gold enam record dibuat dan direvisi berdasarkan keluaran Parser aktual; statusnya tetap draf.
- Enam tes integritas anotasi gold ditambahkan; tes memvalidasi integritas data dan kesesuaian Parser, bukan akurasi semantik/konteks/respons.
- Perapian checklist sebelumnya diselesaikan, tetapi susunan antrean kerja tunggal ini menggantikan cara navigasi lama yang memisahkan prioritas dan backlog subsistem.

## Aturan proyek yang tidak berubah

- Semua perubahan kode dan dokumen dilakukan langsung di GitHub pada branch `main`; GitHub Actions menjadi verifikasi.
- Termux digunakan untuk uji interaktif NLP-Chat setelah CI kode terkait lulus, bukan untuk mengedit atau memperbaiki repository.
- Percakapan harus dibangun dari pipeline NLP dan konteks secara komposisional; dialog template, skrip percakapan, bank kalimat, dan fallback ucapan siap pakai dilarang pada runtime karakter.
- Knowledge Base/Retrieval tidak digunakan pada runtime percakapan, termasuk sapaan awal. Komponen legacy tidak dihapus tanpa audit dan persetujuan.
- Kamus `data/kamus.json` dipertahankan pada 550 lema dan 12 POS sampai ada bukti serta persetujuan eksplisit untuk perubahan.
- Lemma, POS, dan satu makna utama wajib berada dalam entri yang sama di `data/kamus.json`; tidak boleh ada dataset metadata kamus/semantik terpisah. Knowledge Base tetap komponen terpisah dan tidak digunakan di runtime.
- Fakta, makna, dan rujukan yang tidak didukung tidak boleh ditebak.
- Setiap pekerjaan baru wajib memiliki checkbox dan kriteria penerimaan sebelum implementasi.
- Hasil uji aktual dicatat di `docs/REKAP_PENGUJIAN_V2.md`; bedakan jumlah test method, test dieksekusi, hasil CI, dan evaluasi kualitas.
- Tidak ada rilis/tag tanpa persetujuan eksplisit.

## Cara melanjutkan dari chat baru

Baca bagian **Antrean kerja aktif** dari atas. Temukan checkbox kosong pertama. Kerjakan butir itu saja, tanpa melompati pekerjaan di bawahnya. Bagian riwayat hanya dipakai untuk memahami apa yang sudah terbukti selesai.