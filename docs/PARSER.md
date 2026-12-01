# Parser — Tahap 8

## Tujuan

Parser mengubah keluaran Morphological Analyzer menjadi struktur fungsi sintaksis berdasarkan aturan tertulis di `docs/GRAMMAR_RULES.md`. Parser tidak mengubah kamus, POS, atau lemma.

## Antarmuka

- `parse(hasil_morfologi)`: menerima urutan hasil Morphological Analyzer.
- `parse_teks(teks, kamus)`: menjalankan tokenizer, normalizer, lexical analyzer, morphological analyzer, lalu parser.

Hasil memiliki:
- `status`: `cocok`, `sebagian`, atau `tidak_cocok`.
- `pola`: pola yang cocok penuh, atau `null` jika tidak ada.
- `jenis_kalimat`: `deklaratif`, jenis pertanyaan, atau jenis perintah yang didukung.
- `unsur`: daftar S/P/O/Pel/K, masing-masing berisi token dan lemma.
- `alasan`: keterangan kegagalan atau `null` jika cocok.

## Cakupan implementasi awal

- S berupa satu pronomina/nomina, dengan penunjuk setelah nomina.
- P berupa verba/adjektiva; `tidak`, `tak`, dan `belum` dapat menjadi bagian P.
- S-P.
- S-P-O hanya untuk verba dalam daftar transitif eksplisit di `src/parser.py`, antara lain `baca`, `bawa`, `lihat`, `dengar`, `tulis`, `beli`, `ambil`, `buka`, `cari`, `buat`, `masak`, `makan`, `minum`, `terima`, `jawab`, `tunggu`, `kenal`, `ingat`, `lupa`, `coba`, `ganti`, `minta`, `tolak`, `punya`, `suka`, `cinta`, `benci`, `ajak`, `undang`, `panggil`, `tanya`, `ikut`, `sebut`, `catat`, `simpan`, `gosok`, `cicip`, `kunyah`, `telan`, `korek`, dan `bangun`, dan `parkir`. Sebagian verba bersifat ambitransitif: dapat muncul tanpa objek maupun dengan objek, misalnya `makan`, `minum`, `bangun`, dan `parkir`; `parkir` diuji pada pola `Dia parkir mobil.`, `Dia parkir di rumah.`, dan `Dia memarkir mobil.`.
- S-P-K dengan adverbia atau frasa preposisional.
- S-P-Pel untuk pola verba `jadi` + nomina.
- Valensi verba ditetapkan secara eksplisit: daftar transitif dapat menerima O; daftar intransitif seperti `pergi`, `datang`, `pulang`, `tidur`, `duduk`, `lari`, `masuk`, `keluar`, `istirahat`, `jalan`, `mandi`, `hidup`, `mati`, `belok`, `pindah`, `setuju`, `kembali`, `kumpul`, `bicara`, dan `tari` tidak menerima O langsung pada cakupan ini.
- `nyanyi` tetap belum diklasifikasikan: contoh objek alaminya memerlukan lema `lagu`, yang tidak tersedia dalam kamus 550 lema saat ini. Karena kamus tidak boleh diperluas dalam audit ini, parser tidak menebak valensinya.
- `main` juga tetap belum diklasifikasikan. Contoh umum seperti `main bola` tidak dapat diuji karena `bola` tidak tersedia dalam kamus. Bentuk turunan `mempermainkan orang` memang dipetakan Morphological Analyzer ke lemma `main`, tetapi satu bentuk berimbuhan itu belum cukup untuk menetapkan valensi lema dasar; parser saat ini memakai daftar valensi pada tingkat lemma. Karena itu `main` tidak dimasukkan ke daftar transitif maupun intransitif.

Verba yang belum tercantum dalam daftar valensi tidak otomatis diberi O; sisa nomina dilaporkan sebagai kecocokan sebagian. Pada audit saat ini, 114 lema diklasifikasikan transitif/ambitransitif, 24 intransitif, satu verba berpelengkap (`jadi`), dan 24 masih belum diklasifikasikan. Seluruh 25 lema tersebut sengaja tidak diberi valensi berdasarkan tebakan; pengujian memastikan tidak satu pun otomatis menerima O. Uji otomatis memeriksa seluruh anggota kedua daftar, memastikan semua lemma ber-POS verba dalam kamus, dan memastikan kedua daftar tidak tumpang tindih.
- `jadi` tetap memiliki pola pelengkap nominal, bukan pola objek.
- S-P-O-K.
- Tanda baca di akhir kalimat diabaikan dari unsur sintaksis; tanda seru mengaktifkan pengenalan pola perintah.
- Perintah langsung di awal: `Baca buku!` (P-O); subjek orang kedua dianggap tersirat.
- Larangan: `Jangan makan!` (P).
- Permintaan: `Tolong baca buku!` (P-O).
- Permohonan: `Mohon tunggu!` (P).
- Ajakan: `Ayo pergi!` (P).
- Pada pola perintah, penanda `jangan`, `tolong`, `mohon`, dan `ayo` dikelompokkan bersama predikat untuk menjaga label fungsi yang tersedia; POS kamus tidak diubah.
- Kalimat majemuk setara dua klausa: `dan`, `atau`, dan `tetapi`; masing-masing klausa harus cocok dengan pola sederhana yang sudah didukung.
- Kalimat majemuk bertingkat sebab: klausa utama diikuti `karena` dan klausa sebab; koma opsional hanya boleh tepat sebelum `karena` pada cakupan awal.
- Pada kalimat majemuk setara, koma opsional hanya boleh tepat sebelum konjungsi; koma di dalam klausa atau setelah konjungsi membuat hasil tidak cocok penuh.
- Kalimat majemuk bertingkat syarat: `jika` atau `kalau` di awal, diikuti klausa syarat, koma, lalu klausa utama.
- Hasil majemuk memakai pola `MAJEMUK` dan menyimpan analisis tiap klausa pada properti `klausa`; konjungsi dan hubungan antarklausa dicatat terpisah dari fungsi S/P/O/Pel/K.
- Token `unknown` tidak dilewati atau ditebak.

## Belum didukung

Pertanyaan dengan kata tanya selain pola subjek `siapa`, objek `apa`, dan waktu `kapan` di awal; perintah di luar lima pola di atas; kalimat majemuk dengan lebih dari satu konjungsi, klausa eliptis, dan bentuk di luar pola yang didukung; negasi ganda, negator di posisi yang salah, dan konstruksi di luar pola yang ditetapkan, frasa nominal kompleks, inversi, elipsis, dan penentuan objek untuk verba di luar daftar transitif eksplisit belum didukung oleh parser awal. Verba yang dapat bersifat ambitransitif dicatat dalam daftar transitif karena dapat menerima objek, tetapi tetap boleh membentuk S-P tanpa objek. Kecocokan parsial dilaporkan sebagai `sebagian`, bukan dipaksakan menjadi cocok penuh.

Negasi nominal sederhana `bukan + nomina` didukung hanya sebagai predikat akhir, misalnya `Dia bukan guru.`. `tidak` dan `tak` didukung sebelum predikat verbal/adjektival; `belum` juga didukung sebelum predikat. `jangan` hanya didukung sebagai penanda larangan dalam pola perintah bertanda seru. Negasi ganda dan posisi negator yang tidak sesuai ditolak sebagai kecocokan penuh. 

Daftar verba transitif adalah aturan valensi sintaksis pada parser, bukan entri atau daftar kata turunan di kamus. Cakupannya akan diperluas hanya melalui aturan yang terdokumentasi dan pengujian.


## Korpus pengujian pipeline

Kumpulan kalimat lintas modul disimpan terpisah dari kamus di `tests/data/kalimat_uji_pipeline.json` dan dijalankan oleh `tests/test_pipeline_corpus.py`. Cakupan serta cara menjalankannya dijelaskan di `docs/KORPUS_UJI.md`. Korpus menguji keluaran pipeline, termasuk bentuk berimbuhan yang dipetakan ke lemma kamus dan token tidak dikenal yang tidak boleh ditebak.
