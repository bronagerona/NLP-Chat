# Audit Pemetaan Parser ke Semantic Interpreter — Butir 3.1

**Tanggal:** 2026-12-01  
**Status:** audit baca-saja; tidak mengaktifkan frame v2.  
**Sumber kode:** `src/parser.py`, `src/semantic_interpreter.py`.  
**Sumber verifikasi:** `tests/test_parser.py`, `tests/test_semantic_interpreter.py`.  
**Acuan kontrak:** `docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md`, khususnya kontrak klausa, pemisahan fungsi sintaksis/peran/rujukan, serta aturan unknown dan parsial.

## 1. Ruang lingkup dan cara membaca hasil

Audit mengikuti cabang Parser yang benar-benar ada, lalu menelusuri bagaimana Semantic Interpreter mengambil field hasilnya. Label “didukung” berarti ada cabang implementasi dan bukti tes yang sesuai; bukan klaim cakupan Bahasa Indonesia secara umum. Pola yang menghasilkan `sebagian` dicatat sebagai dukungan parsial, bukan pola lengkap. Tidak ada perubahan pada runtime, kamus, korpus, data sense, atau Knowledge Base/Retrieval.

Parser mengeluarkan status `cocok/sebagian/tidak_cocok`, pola, jenis kalimat, unsur berlabel fungsi sintaksis, alasan, dan pada konstruksi tertentu field `suara` atau `klausa`. Setiap unsur menyimpan bentuk permukaan, lemma, dan POS. Semantic Interpreter mengubah bentuk tersebut menjadi kontrak legacy v1 berupa `pelaku`, `predikat`, `objek`, `pelengkap`, dan `keterangan`; itu bukan frame v2 dan bukan penetapan semantic role yang tervalidasi.

## 2. Inventaris pola Parser dan hasil pemetaan

| Kelompok pola Parser | Bentuk/fungsi yang dikeluarkan Parser | Transformasi Semantic Interpreter | Status pemetaan dan batas |
|---|---|---|---|
| Deklaratif dasar `S-P` | S, P; P dapat verba/adjektiva | S → `pelaku`; P → `predikat` | Terpetakan secara struktural, tetapi S otomatis disebut pelaku. Untuk subjek bukan agen atau predikat keadaan, label ini bukan semantic role yang aman. |
| Transitif `S-P-O` | S, P, O untuk verba dalam daftar transitif | S → `pelaku`; P → `predikat`; O → `objek` | Struktur unsur terpakai, tetapi fungsi S/O tidak dipertahankan. O tidak dibedakan menjadi theme/patient/recipient/content dan sebagainya. |
| Keterangan akhir `S-P-K`, `S-P-O-K` | K sederhana berupa adverbia atau frasa preposisional | K → list `keterangan` melalui klasifikasi leksikal | Dipetakan terbatas. Jenis keterangan ditentukan oleh daftar kata/preposisi pertama, bukan interpretasi sense/konteks; hanya satu unsur K diambil. |
| Keterangan depan `K-S-P` | K, S, P | K → `keterangan`; S → `pelaku`; P → `predikat` | Dipetakan dengan batas yang sama. Pola depan hanya satu K sederhana lalu S-P dan tidak menerima sisa unsur. |
| Eksistensial `P-S`, `P-S-K` | P=`ada`, S=frasa nominal, K opsional; `jenis_kalimat=eksistensial` | S tetap dibaca sebagai `pelaku`; K dipetakan sebagai keterangan; `makna.jenis` tetap pernyataan | Kehilangan analisis eksistensial: unsur S adalah entitas yang ada, bukan otomatis pelaku. Jenis eksistensial hanya ada pada metadata luar Parser. |
| Pasif beragen `S-P-A` | S=pasien, P=verba pasif, A=frasa setelah `oleh`; `suara=pasif` | Interpreter menukar sumber: A → `pelaku`, S → `objek` | Normalisasi legacy mengubah urutan semantik secara heuristik, tetapi fungsi sintaksis asal S/A hilang dari frame. Pasif tanpa agen hanya parsial dan tidak memasuki pemetaan pasif ini. |
| Modal `S-P-Pel` | P modal; Pel verbal atau nominal sesuai aturan verba modal | P → predikat; Pel → `pelengkap` | Batas Pel dipertahankan, tetapi modalitas tidak dipisahkan sebagai fitur. Modal tetap menjadi lemma inti predikat. |
| Pelengkap `jadi`, `S-P-Pel` | Pel berupa frasa nominal | Pel → `pelengkap` | Struktur legacy dipertahankan; relasi predikatif/result/identity belum dianalisis sebagai semantic role v2. |
| Negasi verbal/adjektival dan nominal `bukan` | Negator berada dalam unsur P | Negator dipisah dari lemma inti; menghasilkan `polaritas` dan daftar `negasi` | Negator yang dikenali dipertahankan, tetapi scope/target negasi tidak direpresentasikan. |
| Pertanyaan subjek | `siapa` sebagai S; P sesudahnya | Jenis pertanyaan dan target `pelaku` | Slot target pertanyaan tersedia, tetapi istilah pelaku mengulang asumsi S=pelaku. |
| Pertanyaan objek | `apa` sebagai O pada verba transitif | Jenis pertanyaan dan target `objek`; O berisi `apa` | Slot objek/target dipertahankan. Tidak ada representasi nilai jawaban yang belum diketahui dalam skema legacy. |
| Pertanyaan jumlah | O berisi `berapa + nomina`; jenis `pertanyaan_jumlah` | Target `jumlah`, objek tetap memuat seluruh frasa, field `kuantitas` menyalin penanda dan nomina | Kuantitas diduplikasi di objek dan `kuantitas`; bukan kuantifikasi terpasang pada mention sesuai v2. |
| Pertanyaan waktu/alasan/cara/lokasi/tujuan/asal | Penanda tanya di awal dimasukkan sebagai K, lalu S-P | Jenis pertanyaan dan target; K diklasifikasi menjadi jenis keterangan | Target dan K tersedia, tetapi interpretasi K bersifat aturan leksikal. Pola depan hanya menerima klausa S-P lengkap. |
| Pertanyaan ya/tidak | Tanda tanya pada pola S-P; termasuk konstruksi `bukan` terbatas | `makna.jenis=pertanyaan`, target konfirmasi | Jenis ujaran dipertahankan; tidak ada representasi jawaban/epistemik lebih lanjut. |
| Perintah, larangan, permintaan, permohonan, ajakan | P atau P-O; penanda awal dapat dikeluarkan dari unsur P; subtype di `jenis_kalimat` | Pelaku tersirat dibuat untuk orang kedua; subtype disalin ke `jenis_perintah` | Penanda fungsi ujaran dan subjek tersirat tersedia. Penanda awal tidak menjadi field sumber tersendiri pada frame legacy. |
| Kalimat majemuk dua klausa | `klausa[]` dua elemen dengan konjungsi, hubungan, pola, unsur; top-level `unsur=[]` | Rekursi per klausa, hasil disimpan sebagai `hubungan_antarklausa` | Hubungan dan urutan klausa dipertahankan. ID klausa/edge tidak ada; setiap klausa dipaksa `jenis_kalimat=deklaratif`, sehingga subtype anak hilang. Parser hanya mengizinkan relasi/posisi konjungsi tertentu dan tepat dua klausa. |

## 3. Pemetaan field secara lintas pola

| Field Parser | Cara dipakai oleh Semantic Interpreter | Yang dipertahankan | Yang hilang/berubah |
|---|---|---|---|
| `status` | `cocok→lengkap`, `sebagian→sebagian`, `tidak_cocok→tidak_tersedia` | Tingkat keberhasilan global | Tidak ada rincian status per unsur/komponen. |
| `pola` | Tidak dibaca untuk membentuk frame | Tidak ada | Label pola sintaksis hilang dari hasil semantik. |
| `jenis_kalimat` | Menentukan jenis ujaran, target pertanyaan, dan subtype perintah | Metadata jenis di luar dan sebagian makna | Pada klausa majemuk, subtype tiap klausa tidak diteruskan. |
| `unsur[].fungsi` | Dicari dengan label S/P/O/Pel/K/A | Dipakai sementara untuk memilih slot | Fungsi sintaksis sumber tidak disimpan pada objek hasil. Hanya satu unsur per fungsi yang dicari oleh `_unsur`. |
| `unsur[].kata` | Disalin ke `kata` pada entitas/pelengkap/keterangan | Bentuk permukaan unsur yang terpetakan | Tidak ada token index/span; unsur unknown tidak menjadi mention. |
| `unsur[].lemma` | Difilter; lemma negator dipisah dari inti predikat | Lemma inti, negator, lemma K/argumen | POS dan alignment lemma-token tidak dipertahankan konsisten. |
| `unsur[].pos` | Menentukan kategori predikat/jenis mention dan klasifikasi K | Dipakai sementara | POS asal tidak disimpan pada frame. |
| `suara` | Default aktif; pada pasif menukar sumber S dan A | Label suara aktif/pasif | Hubungan eksplisit antara slot legacy dan fungsi sintaksis asal tidak tersedia. |
| `klausa[].konjungsi/hubungan` | Disalin ke entri hubungan antarklausa | Penanda dan label hubungan | Tidak menjadi edge dengan ID klausa sumber/tujuan. |
| `klausa[].pola/unsur` | Diinterpretasi ulang secara rekursif | Isi semantik legacy per klausa | Pola/fungsi sintaksis hilang; subtype klausa anak diganti deklaratif. |
| `alasan` | Disalin ke hasil luar | Alasan global Parser | Tidak ditautkan ke token, mention, atau klausa penyebab. |

## 4. Kasus parsial, unknown, dan tidak tersedia

| Kondisi Parser | Perilaku Interpreter aktual | Temuan |
|---|---|---|
| `cocok` | Status semantik `lengkap` | “Lengkap” hanya berarti status Parser cocok menurut aturan legacy; bukan kelengkapan sense, role, reference, scope, atau fitur frame v2. |
| `sebagian` dengan unsur yang dikenali | Frame dibangun dari unsur yang ada; status `sebagian`; alasan disalin | Unsur yang berhasil dapat dipakai, tetapi tidak ada daftar komponen yang hilang atau status per mention. |
| `sebagian` dengan `unsur=[]`, misalnya unknown menghentikan parse | Interpreter tetap membuat objek `makna` dengan slot pelaku/predikat/objek/pelengkap null dan keterangan kosong | Token unknown tidak dipertahankan; alasan hanya teks global. Status tetap sebagian, tidak dinaikkan menjadi lengkap. |
| `tidak_cocok` | `status=tidak_tersedia`, `makna=null` | Tidak ada klausa/mention semantik; alasan global dipertahankan. |
| Majemuk parsial | Bila Parser mengeluarkan `klausa`, Interpreter mengiterasi daftar itu dan status luar mengikuti status Parser | Tidak ada pemetaan uncertainty per klausa/relasi; jalur majemuk mengasumsikan tiap klausa sebagai deklaratif. |

Contoh yang sudah memiliki tes langsung pada Semantic Interpreter:
- `Aku makan mayur.` → status `sebagian`, alasan tersedia; tes `test_parser_sebagian_tidak_dinaikkan_menjadi_lengkap`.
- Parser `tidak_cocok` → `tidak_tersedia` dan `makna=null`; tes `test_parser_tidak_cocok_tidak_menghasilkan_makna`.
- Pronomina `Dia tidur.` → status rujukan `belum_ditentukan`; tes `test_pronomina_tidak_ditebak_rujukannya`.
- Pasif `Surat ditulis oleh aku.` → pemetaan legacy pelaku/objek; tes `test_pasif_dinormalisasi_ke_peran_pelaku_dan_objek`.
- Majemuk `Aku makan, tetapi dia tidur.` → dua makna klausa dan relasi; tes `test_kalimat_majemuk_mempertahankan_hubungan`.

## 5. Gap terhadap spesifikasi frame v2

| Kebutuhan normatif v2 | Kondisi aktual | Implikasi |
|---|---|---|
| Sumber fungsi sintaksis dipertahankan pada setiap mention | Fungsi S/P/O/Pel/K/A hanya dipakai untuk memilih slot legacy | Tidak dapat menelusuri kembali fungsi asal dari frame. |
| Semantic role terpisah dan boleh undetermined/ambiguous | Slot `pelaku/objek/pelengkap` mengemas asumsi fungsi/semantik | Bukan semantic role v2; tidak boleh dianggap pemetaan terverifikasi. |
| Reference terpisah dari kategori mention dan role; entity ID/candidate | Hanya tipe berbasis POS dan status pronomina sederhana | Tidak ada entity ID, kandidat jamak, atau status explicit/resolved/ambiguous/unresolved sesuai kontrak. |
| Sense dan bukti leksikal | Tidak ada sense ID/status/candidates | Sense belum dianalisis. |
| Polaritas, operator negasi, scope, modalitas, aspek, temporal | Polaritas dan daftar negator sederhana; modal tetap lemma predikat; waktu sebagai jenis K | Scope, fitur temporal/aspek, dan modalitas belum direpresentasikan terpisah. |
| Kuantifikasi melekat pada mention dengan scope | Field `kuantitas` terpisah dan objek menggandakan frasa | Belum sesuai model kuantifikasi v2. |
| Daftar klausa dengan ID dan relasi terarah | Dua klausa berupa list berurutan dengan label hubungan | Tidak ada ID klausa, source/target edge, atau provenance per klausa. |
| Unknown token dan uncertainty terstruktur | Alasan teks global; unknown dapat hilang dari hasil Parser | Token/komponen penyebab tidak dapat ditelusuri sebagai unknown terstruktur. |
| Parse status dan semantic status independen | Status semantik diturunkan langsung dari status Parser | Parse cocok otomatis menjadi semantik lengkap meski sense/role/reference belum dianalisis. |
| Provenance dan span sumber | Tidak ada token index/span/ID sumber | Alignment ke token/unsur asal terbatas pada salinan kata/lemma. |

## 6. Kesimpulan audit

1. Parser dan Semantic Interpreter memiliki jalur pemetaan legacy yang nyata untuk pola-pola dalam tabel, tetapi hasilnya belum merupakan frame semantik v2.
2. Status `lengkap` pada Interpreter tidak boleh diperlakukan sebagai kelengkapan semantik normatif. Ia hanya mengikuti `status=cocok` Parser.
3. Asumsi terbesar adalah S→pelaku dan O→objek generik; kasus eksistensial, keadaan, pasif, dan verba beragam menunjukkan perlunya memisahkan fungsi sintaksis dari semantic role.
4. Unknown/parsial dipertahankan hanya pada tingkat status/alasan global. Token unknown, unsur yang hilang, dan sumber ketidakpastian belum terstruktur.
5. Keluaran majemuk mempertahankan dua klausa dan label hubungan, tetapi belum memiliki ID klausa/relasi terarah dan kehilangan subtype klausa saat interpretasi rekursif.
6. Audit ini menjadi masukan untuk implementasi butir 3.2–3.6. Tidak ada perubahan runtime, tes kode, kamus (`data/kamus.json` tetap 550 lema/12 POS), data sense, KB/Retrieval, atau korpus.

## 7. Batas bukti

- Audit mencocokkan implementasi dan tes yang tersedia; tidak mengklaim semua variasi bahasa alami tercakup.
- Tidak ada skor akurasi semantic role, sense, reference, scope, atau respons yang dihitung.
- Tes existing membuktikan perilaku contoh tertentu, bukan exhaustive correctness untuk seluruh kombinasi pola.
- Frame v2 tetap spesifikasi; runtime masih menggunakan representasi legacy v1.
