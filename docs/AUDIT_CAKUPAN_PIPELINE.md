# Audit Cakupan Pipeline terhadap Kamus 550 Lema

Tanggal audit: 1 Desember 2026  
Cakupan: `data/kamus.json`, Lexical Analyzer, Morphological Analyzer, Parser, Semantic Interpreter, dan pengujian terkait.  
Batas audit: pemeriksaan statis atas implementasi, dokumentasi, serta test yang tersedia. Audit ini tidak mengubah kamus atau aturan program.

## 1. Kondisi kamus

Kamus berisi tepat **550 lema unik**. Setiap lema memiliki satu label POS. Distribusinya:

| POS | Jumlah |
|---|---:|
| verba | 177 |
| nomina | 104 |
| adjektiva | 83 |
| adverbia | 49 |
| konjungsi | 28 |
| numeralia | 28 |
| preposisi | 24 |
| pronomina | 15 |
| interjeksi | 15 |
| partikel | 10 |
| tanya | 9 |
| penunjuk | 8 |
| **Total** | **550** |

Jumlah seluruh kategori sesuai dengan jumlah entri kamus. Tidak ditemukan lema duplikat berdasarkan pemeriksaan kunci JSON. Kamus tidak diubah dalam audit ini.

## 2. Cakupan per lapisan

| Lapisan | Kemampuan yang ditemukan | Batas yang teridentifikasi |
|---|---|---|
| Lexical Analyzer | Pencocokan token normal secara langsung ke kamus; mengembalikan lemma dan satu POS; token yang tidak ada menjadi `unknown`. | Tidak melakukan pemetaan imbuhan; itu tanggung jawab Morphological Analyzer. Test khusus berjumlah 9 method dan menguji perilaku pencocokan, unknown, tanda baca, validasi, serta kamus tidak berubah. |
| Morphological Analyzer | Kecocokan kata utuh diprioritaskan; kandidat imbuhan/klitik/reduplikasi diverifikasi terhadap kamus; POS diambil dari lemma. | Hanya aturan yang terdaftar dan kombinasi terbatas yang didukung. Bentuk yang tidak menghasilkan lemma terverifikasi tetap unknown. |
| Parser | Menggunakan POS dan lemma untuk membentuk fungsi sintaksis pada pola yang ditetapkan. | Tidak semua lema atau semua kategori POS dapat mengisi semua fungsi. Valensi verba dibatasi oleh daftar eksplisit; struktur kompleks di luar pola menghasilkan status parsial/tidak cocok. |
| Semantic Interpreter | Mengubah hasil parser menjadi frame pelaku, predikat, objek, pelengkap, keterangan, polaritas, jenis ujaran, dan hubungan antarklausa. | Tidak memperluas struktur yang gagal di parser; tidak melakukan inferensi leksikal bebas. Kategori predikat dan jenis keterangan masih terbatas pada aturan eksplisit. |
| Dialog Manager dan Response Generator | Memanfaatkan frame semantik dan konteks yang telah dikenali untuk membangun respons komposisional. | Kualitas respons dibatasi oleh informasi yang berhasil diperoleh lapisan sebelumnya; sistem tidak memiliki pengetahuan faktual umum dari kamus. |

## 3. Audit Morphological Analyzer

Implementasi memuat aturan prefiks nasal dan nonnasal, sufiks `-kan`, `-i`, `-an`, konfiks terbatas, pemulihan konsonan awal tertentu, klitik `ku-`/`kau-` dan `-ku`/`-mu`/`-nya`, kombinasi imbuhan bertingkat dengan batas kedalaman, serta reduplikasi penuh dan sebagian berpola terbatas.

Bukti pengujian:
- `tests/test_morphological_analyzer.py` memiliki 39 test method.
- Test `test_seluruh_lemma_kamus_dipertahankan_sebagai_kata_dasar` memeriksa seluruh lema kamus agar kecocokan utuh tidak salah dipotong sebagai imbuhan.
- Uji bentuk turunan memeriksa hasil lemma dan memastikan bentuk turunan tidak perlu ditambahkan ke kamus.

**Kesimpulan:** cakupan lema sebagai bentuk dasar diuji menyeluruh pada Morphological Analyzer. Ini bukan bukti bahwa seluruh kemungkinan bentuk turunan dari setiap lema telah didukung.

**Batas yang tercatat:** variasi alomorf/perubahan bunyi yang belum memiliki aturan, reduplikasi berubah bunyi, bentuk tidak baku, serta ambiguitas morfologis yang tidak dapat diputuskan melalui verifikasi lemma belum didukung.

## 4. Audit Parser dan valensi verba

Kamus memiliki **177 lema ber-POS verba**. Parser mengklasifikasikan:
- **116** verba dalam daftar transitif/ambitransitif yang dapat menerima objek;
- **24** verba dalam daftar intransitif yang tidak menerima objek langsung pada cakupan parser saat ini;
- **1** verba berpelengkap nominal, yaitu `jadi`;
- **36** verba belum tercakup oleh ketiga klasifikasi tersebut.

Jumlah tersebut tepat: 116 + 24 + 1 + 36 = 177. Daftar transitif dan intransitif tidak tumpang tindih. Verba yang belum diklasifikasikan tidak otomatis diberi objek; sisa unsur dilaporkan sebagai kecocokan parsial.

Pola utama yang terimplementasi dan diuji meliputi:
- deklaratif S-P, S-P-O, S-P-K, S-P-Pel, dan S-P-O-K;
- variasi K-S-P dengan satu keterangan depan sederhana;
- pasif beragen eksplisit S-P-A;
- pertanyaan subjek `siapa`, objek `apa`, waktu `kapan` di awal, dan ya/tidak sederhana;
- lima konstruksi perintah: langsung, larangan, permintaan, permohonan, dan ajakan;
- kalimat majemuk dua klausa dengan `dan`, `atau`, `tetapi`, `karena`, `jika`, dan `kalau`.

Bukti pengujian:
- `tests/test_parser.py`: 61 test method, termasuk audit daftar valensi dan penolakan objek otomatis untuk verba yang belum diklasifikasikan.
- `tests/test_pipeline_corpus.py`: 3 test method untuk korpus pipeline.
- `tests/test_free_conversation.py`: 4 test method untuk korpus percakapan multi-giliran.

**Kesimpulan:** Parser tidak memiliki cakupan sintaksis universal atas seluruh 177 verba. Daftar valensi adalah batas penting yang menentukan apakah nomina setelah verba dapat dianalisis sebagai objek.

## 5. Audit Semantic Interpreter dan percakapan

Semantic Interpreter memiliki 18 test method pada `tests/test_semantic_interpreter.py`. Cakupan yang diuji termasuk tindakan/keadaan/identitas, negasi, keterangan tempat/waktu, pertanyaan, perintah, rujukan pronominal yang belum terselesaikan, pasif beragen, dan hubungan antarklausa.

Korpus percakapan bebas memiliki lima sesi dan sebelas giliran menurut `docs/FREE_CONVERSATION_EVALUATION.md`. Pengujian memeriksa status parser/semantik, respons nonkosong dan relevan, kesinambungan konteks untuk rujukan pelaku yang jelas, topik pertanyaan lanjutan, negasi, serta isolasi Knowledge Base.

**Batas yang tercatat:** objek pronominal belum diselesaikan; pasif tanpa agen eksplisit, token unknown, struktur majemuk lebih kompleks, dan inferensi fakta yang tidak tersedia belum didukung. Lima sesi tersebut merupakan sampel uji, bukan bukti percakapan bebas tanpa batas.

## 6. Ketidaksesuaian dokumentasi yang ditemukan

Audit menemukan dua angka dokumentasi yang perlu dibenahi sebagai pekerjaan terpisah:
1. `docs/MORFOLOGI.md` masih menyebut kamus tepat 500 lema dan pengujian seluruh 500 entri, sedangkan kamus saat ini berisi 550 lema dan test Morphological Analyzer memeriksa seluruh kamus yang dimuat.
2. `docs/PARSER.md` dan bagian historis `docs/REKAP_PENGUJIAN.md` menyebut 22 verba belum diklasifikasikan. Perhitungan ulang terhadap kamus dan daftar di `src/parser.py` menunjukkan 36 verba belum masuk daftar transitif, intransitif, atau verba berpelengkap `jadi`.

Dokumentasi tersebut **belum diubah** dalam audit ini. Koreksinya harus menjadi butir checklist tersendiri sebelum dilakukan.

## 7. Kesimpulan audit

1. Kamus 550 lema valid sebagai sumber pencocokan langsung; Morphological Analyzer memiliki uji yang memeriksa seluruh lema sebagai bentuk dasar.
2. Cakupan morfologi bersifat konservatif dan terbatas pada aturan yang eksplisit.
3. Keterbatasan terbesar yang terlihat pada pemanfaatan POS verba berada di Parser: 36 dari 177 verba belum memiliki klasifikasi valensi/struktur khusus pada daftar yang diaudit.
4. Semantic Interpreter hanya dapat mengolah struktur yang berhasil dikenali Parser; Dialog Manager dan Response Generator juga bergantung pada hasil tersebut.
5. Kemampuan percakapan saat ini tetap terbatas pada pola, lema, dan konteks yang diimplementasikan serta diuji. Tidak ada dasar untuk menyebut sistem telah mendukung percakapan bebas tanpa batas.

Audit ini bersifat read-only terhadap kode dan kamus. Tidak ada perubahan pada `data/kamus.json` maupun aturan NLP.
