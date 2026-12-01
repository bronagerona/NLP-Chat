# Spesifikasi Frame Semantik v2 — Riwayat dan Kontrak Aktif

> **CATATAN KONTRAK AKTIF:** Bagian lama yang memodelkan sense, sense ID, dataset leksikal terpisah, atau pemilihan makna merupakan riwayat desain dan tidak berlaku. Untuk leksikon, hanya berlaku kontrak satu lemma = satu POS = satu makna utama dalam tiga field `lemma`, `pos`, `makna` di `data/kamus.json`. Tidak ada sense ID/status/kandidat atau validator dataset semantik terpisah. Addendum arsitektur kamus tunggal dan addendum final di bagian bawah adalah aturan normatif terbaru.


## Addendum isolasi field leksikal — 2026-12-01

Field `lemma`, `pos`, dan `makna` tidak boleh diperlakukan sebagai satu kumpulan teks yang setara. Hanya `lemma` yang membentuk inventaris kata untuk tokenizer, lookup kamus, morphological analyzer, dan Parser. `pos` merupakan label kategori gramatikal bagi lemma, sedangkan `makna` hanya metadata teks bagi Semantic Interpreter setelah identitas lemma ditetapkan. Isi `makna` tidak boleh dipindai untuk menemukan kata, ditambahkan ke vocabulary, dipakai sebagai kandidat lemma, atau mengubah hitungan entri. Semua akses kamus harus memilih field secara eksplisit. Perubahan gloss harus bersifat inert terhadap tokenisasi dan pengenalan lemma. Kata di dalam gloss hanya dikenali jika juga tercatat sebagai `lemma` pada entri tersendiri.


## Addendum arsitektur kamus tunggal — 2026-12-01

Addendum ini mengesampingkan seluruh bagian spesifikasi yang mensyaratkan dataset semantik leksikal terpisah, termasuk rujukan ke schema dan validator terpisah. Struktur frame v2 tetap berlaku kecuali sumber makna predikat.

- `data/kamus.json` menjadi satu-satunya sumber kebenaran leksikal; setiap entri memuat lemma, satu POS kanonis, dan satu string `makna` utama.
- Tidak ada dataset, schema, katalog, cache sumber, atau metadata kamus/semantik terpisah yang harus dipelihara atau disinkronkan.
- Satu lemma memiliki satu POS dan satu makna utama. Tidak ada multi-sense, homonim paralel, kandidat sense, atau ambiguitas antar-sense.
- Gloss adalah rumusan internal yang ringkas dan lazim; KBBI, korpus, sumber eksternal, status verifikasi, dan evidence refs tidak diwajibkan.
- Semantic Interpreter mengambil `makna` langsung dari entri kamus yang telah dikenali Parser. Kegagalan pemetaan tetap undetermined; makna tidak boleh menambah argumen, mengubah fungsi sintaksis, atau memasok fakta dunia.
- Lexical Admission menambahkan lemma/POS/makna sebagai satu entri atomik dan menolak entri tanpa makna. Dengan demikian kata baru tidak memicu pekerjaan pengisian metadata terpisah.
- `data/kamus.json` tetap 550 lemma/12 POS selama migrasi. Knowledge Base/Retrieval tetap terisolasi dari runtime.
- Bentuk serialisasi JSON final harus mengikuti audit seluruh konsumen kamus pada butir 3.5.7; tidak boleh ada dua sumber kebenaran sementara setelah migrasi dinyatakan selesai.


**Status: DISETUJUI sebagai spesifikasi desain untuk implementasi bertahap.**  
**Dasar:** keputusan checklist 1.1–1.5 dan dokumen audit/keputusan yang dirujuk di bawah.  
**Batas:** persetujuan spesifikasi ini bukan izin untuk mengubah runtime, kamus, atau data sense sekarang. Implementasi hanya dilakukan sesuai antrean berikutnya setelah bagian evaluasi gold (bagian 2 checklist) diselesaikan.


## Addendum koreksi kebijakan makna leksikal — 2026-12-01

Bagian ini **menggantikan seluruh ketentuan terdahulu yang bertentangan tentang multi-sense dan verifikasi sense**. Ketentuan lain tentang semantic role, sintaksis, klausa, dan rujukan tetap berlaku.

1. Satu lemma kanonis memiliki tepat satu POS dan tepat satu makna utama.
2. Makna utama adalah pemakaian yang paling lazim dan berguna dalam percakapan Bahasa Indonesia. Makna sekunder, homonim paralel, dan kandidat sense tidak dimodelkan.
3. Data leksikal memakai satu objek `sense` per record, bukan array `senses[]`.
4. Predicate frame memakai `sense_id`, `sense_status` (`selected` atau `undetermined`), dan `sense_gloss`. Field `sense_candidates` dihapus. Status `ambiguous` tetap dapat dipakai untuk semantic role/reference bila memang ada beberapa analisis, tetapi tidak untuk persaingan antar-sense.
5. Sense diambil langsung berdasarkan lemma dan POS kanonis. `undetermined` hanya berarti data makna utama belum tersedia atau token tidak dapat dipetakan, bukan karena beberapa sense bersaing.
6. Gloss disusun sebagai rumusan editorial internal. Pengisian tidak mewajibkan KBBI, korpus, sumber eksternal, evidence_refs, atau status verified.
7. `data/kamus.json` tidak berubah: tetap 550 lemma dan 12 POS. Dataset makna tetap terpisah dan bukan Knowledge Base/Retrieval.
8. Contoh, skenario, tabel, dan aturan multi-sense di bagian lama dokumen ini dinyatakan superseded dan tidak boleh digunakan sebagai kontrak implementasi setelah addendum ini.

Kontrak data normatif terbaru berada pada `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md`, schema v2 pada `schemas/semantik_leksikal_v2.schema.json`, dan validator pada `scripts/validate_lexical_semantics.py`.

## 1. Hierarki dan tujuan

Dokumen ini menjadi acuan normatif tunggal untuk struktur frame v2 dan format data semantik leksikal. Draf sebelumnya `RANCANGAN_FRAME_SEMANTIK_V2.md` tetap sebagai riwayat proses desain; bila ada contoh/istilah berbeda, dokumen spesifikasi ini yang berlaku.

Keputusan sumber:
- `AUDIT_KONTRAK_FRAME_V2.md`: keluaran aktual Parser/Semantic Interpreter v1 dan kehilangan informasinya.
- `TAKSONOMI_PERAN_SEMANTIK_V2.md`: label peran semantik dan aturan pemetaan.
- `KEBIJAKAN_SENSE_LEKSIKAL_V2.md`: identitas lema/sense, granularitas, gloss, bukti, dan status.
- `KEPUTUSAN_KONTRAK_FRAME_V2.md`: field dan semantik nilai frame.
- `STRATEGI_MIGRASI_FRAME_V1_V2.md`: adapter, migrasi bertahap, regresi, dan rollback.

## 2. Prinsip arsitektur wajib

1. Parser menetapkan struktur, fungsi sintaksis, dan batas klausa yang benar-benar didukungnya.
2. Lapisan semantik leksikal menyimpan informasi linguistik tentang sense; bukan Knowledge Base, bukan basis fakta dunia, dan bukan mesin jawaban.
3. Semantic Interpreter membentuk frame dari hasil Parser, sense terverifikasi, konstruksi, dan bukti yang tersedia.
4. Dialog Manager menangani konteks dan resolusi rujukan lintas giliran; tidak menetapkan fungsi sintaksis atau memilih sense tanpa bukti.
5. Response Generator merealisasikan frame dan konteks secara komposisional. Intent hanya metadata/fungsi ujaran, bukan pemilih dialog template.
6. Knowledge Base/Retrieval tetap terisolasi dari runtime percakapan, termasuk sapaan; tidak ada fallback KB.
7. `data/kamus.json` tetap sumber kebenaran untuk lema dan satu POS proyek. Lapisan semantik hanya merujuk lema yang sudah ada; tidak menambah lema atau mengubah POS.
8. Informasi yang tidak tersedia/tidak cukup bukti tetap unknown, undetermined, atau ambiguous; tidak boleh direka.

## 3. Kontrak frame v2

### 3.1 Field top-level

Setiap frame wajib memiliki:

| Field | Tipe | Ketentuan |
|---|---|---|
| `schema_version` | integer | Selalu 2. |
| `parse_status` | enum | `complete`, `partial`, `unavailable`; mencerminkan Parser. |
| `semantic_status` | enum | `complete`, `partial`, `unavailable`; independen dari parse status. |
| `utterance` | object | Jenis ujaran dan target pertanyaan/perintah jika dianalisis. |
| `clauses` | array | Klausa terurut; boleh kosong bila tidak ada klausa yang dapat dipertahankan. |
| `clause_relations` | array | Relasi terarah antarklausa; kosong bila tidak ada. |
| `unknown_tokens` | array | Token yang tidak dikenali/ditafsirkan beserta sumber bila ada. |
| `uncertainty` | array | Ketidakpastian terlokalisasi, alasan, dan kandidat bila ada. |
| `provenance` | object | Versi/sumber Parser dan pipeline bila tersedia. |

`complete` berarti seluruh komponen relevan yang dianalisis terwakili tanpa kekurangan material yang diketahui; `partial` berarti ada struktur berguna tetapi ada komponen material yang hilang/tidak pasti; `unavailable` berarti tidak ada struktur klausa yang dapat digunakan. Parse complete tidak otomatis berarti semantic complete.

### 3.2 Utterance

Field:
- `kind`: `declarative`, `interrogative`, `imperative`, atau `unknown`.
- `question_target`: target pertanyaan bila dianalisis, selain itu null.
- `command_type`: jenis perintah/permintaan bila dianalisis, selain itu null.
- `intent_label`: metadata opsional; tidak boleh memilih template jawaban.

### 3.3 Klausa

Setiap `clauses[]` memiliki:
- `clause_id`: ID lokal unik dalam satu utterance, misalnya `c1`; bukan ID entitas lintas giliran.
- `clause_kind`: jenis klausa bila diketahui, selain itu `unknown`.
- `voice`: `active`, `passive`, atau `unknown`.
- `predicate`: satu objek predikat.
- `arguments[]`: mention yang dianalisis Parser sebagai argumen.
- `adjuncts[]`: mention yang dianalisis Parser sebagai keterangan.
- `features`: fitur tingkat klausa yang tidak melekat pada mention tertentu.
- `source`: rujukan ke output Parser; span/token index null jika Parser tidak menyediakannya.

Pemisahan arguments/adjuncts mengikuti hasil sintaksis Parser. Semantic Interpreter tidak boleh memindahkan unsur antar-kelompok berdasarkan dugaan peran.

### 3.4 Predicate

Field wajib:
- `surface`, `lemma`, `pos`: nilai teramati atau null jika tidak tersedia.
- `sense_id`: sense terpilih atau null.
- `sense_status`: `selected`, `undetermined`, atau `ambiguous`.
- `sense_candidates[]`: hanya kandidat yang didukung saat ambiguous.
- `polarity`: `positive`, `negative`, `prohibitive`, atau `unknown`.
- `negation[]`: operator negasi, sumber, cakupan, dan status cakupan.
- `modality[]`: modalitas, operator/mention, cakupan, dan status.
- `aspect[]`: aspek yang benar-benar ditandai, sumber, dan status.
- `temporal[]`: ekspresi waktu teramati dan interpretasi waktu hanya jika didukung.

Sense berstatus selected hanya boleh menunjuk sense leksikal berstatus verified. Bila tidak ada sense verified, gunakan undetermined. Bila beberapa sense verified sama-sama cocok, gunakan ambiguous. Sense tidak boleh menciptakan argumen atau memperbaiki parse gagal.

### 3.5 Arguments dan adjuncts

Setiap mention memiliki:
- `mention_id`: ID lokal unik dalam klausa.
- `surface`: teks mention atau null.
- `lemma[]`, `pos[]`: hasil analisis; array kosong bila tidak ada hasil.
- `syntax_function`: label asli Parser (S/P/O/Pel/K/A atau label khusus yang benar-benar dihasilkan), null bila tidak tersedia.
- `semantic_role`: satu label taksonomi atau null.
- `semantic_role_status`: `assigned`, `undetermined`, atau `ambiguous`.
- `semantic_role_candidates[]`: kandidat didukung, hanya bila ambiguous.
- `reference`: status rujukan dan entity ID opsional.
- `quantification`: kuantifikasi yang melekat pada mention, null bila tidak dianalisis.
- `source`: ID unsur Parser/span/token index bila tersedia.

Taksonomi label resmi awal (definisi dan batas ada di `TAKSONOMI_PERAN_SEMANTIK_V2.md`):
- peserta inti: `agent`, `experiencer`, `theme`, `patient`, `stimulus`, `recipient`, `beneficiary`, `goal`, `source`, `instrument`, `content`, `existent`;
- keterangan: `location`, `time`, `manner`, `cause`, `purpose`, `duration`, `frequency`;
- predikatif: `attribute`, `identity`, `result`.

Aturan wajib:
- S bukan otomatis agent; O bukan otomatis patient/theme; Pel bukan otomatis content; K bukan otomatis location/time; A bukan otomatis agent.
- P adalah fungsi predikat, bukan peran peserta.
- Pemetaan membutuhkan bukti gabungan sense terverifikasi, konstruksi, frasa, dan konteks.
- `assigned` memerlukan tepat satu label didukung.
- Jika bukti kurang: role null dan status undetermined.
- Jika beberapa kandidat didukung: role null, status ambiguous, kandidat dicatat.

### 3.6 Reference

`reference` memiliki `status` dan `entity_id`:
- `explicit`: mention disebut secara eksplisit; tidak berarti resolusi lintas giliran.
- `resolved`: Dialog Manager memilih satu entity ID dengan bukti.
- `ambiguous`: beberapa kandidat tetap layak.
- `unresolved`: kandidat memadai tidak tersedia.
Entity ID hanya terisi bila status resolved. Referensi tidak mengubah semantic role.

### 3.7 Features dan relasi klausa

- `features` menyimpan aspek/waktu/modalitas/kuantifikasi tingkat klausa bila tidak melekat pada mention tertentu dan ada bukti.
- Kuantifikasi nominal disimpan pada `mention.quantification`, bukan diduplikasi sebagai argumen baru.
- Setiap `clause_relations[]` menyimpan `from_clause_id`, `to_clause_id`, `relation`, `conjunction`, `status`, dan `evidence`. ID asal/tujuan harus ada dalam clauses.
- Skema tidak membatasi jumlah klausa; dukungan nyata tetap bergantung pada Parser. Array tak terbatas bukan klaim kemampuan parser.

### 3.8 Unknown, null, empty, uncertainty

- `unknown_tokens[]` setidaknya menyimpan `surface` dan `source` (null jika tidak tersedia).
- `uncertainty[]` menyimpan `scope`, `reason`, dan `candidates` bila ada.
- null = nilai tidak dapat ditetapkan/tidak tersedia.
- Array kosong = komponen telah diperiksa dan tidak ada item teramati.
- `undetermined` = bukti belum cukup; `ambiguous` = beberapa analisis didukung; `unavailable` = komponen tidak dapat disediakan.
- Parse parsial tanpa klausa boleh memiliki clauses kosong, semantic_status unavailable, dan unknown token tetap dipertahankan.

## 4. Skema data semantik leksikal

### 4.1 Prinsip

Dataset terpisah dari `data/kamus.json` dan Knowledge Base. Top-level `schema_version: 1` adalah versi format dataset leksikal (bukan versi frame). Struktur top-level terdiri dari `lexemes[]` dan `sources[]`.

Setiap lema harus sama persis dengan lema kanonis yang sudah ada di `data/kamus.json`; POS harus sama persis dengan satu POS proyek. Dataset ini tidak boleh menambah lema/POS, menyimpan fakta dunia, jawaban, atau template dialog. Homonim yang terbukti dapat menjadi lexeme terpisah dengan lemma/POS sama dan ID berbeda.

### 4.2 Lexeme dan sense

Setiap lexeme memiliki:
- `lexeme_id`: ID stabil unik, format rekomendasi `<lemma>#<pos>#<nomor>`.
- `lemma`: lema kanonis.
- `pos`: satu POS yang cocok persis dengan kamus.
- `senses[]`: satu atau lebih sense.

Setiap sense memiliki:
- `sense_id`: ID stabil unik, format rekomendasi `<lexeme_id>:s<nomor>`; nomor hanya bertambah dan tidak digunakan ulang.
- `gloss`: parafrasa editorial ringkas atau null jika belum dapat dirumuskan tanpa spekulasi.
- `semantic_class[]`: kelas semantik yang terdefinisi; boleh kosong.
- `argument_frames[]`: pola argumen yang didukung; boleh kosong.
- `usage_constraints[]`: batas penggunaan yang didukung; boleh kosong.
- `lexical_relations[]`: relasi leksikal yang didukung; boleh kosong.
- `examples[]`: contoh yang memiliki jenis dan jejak sumber.
- `verification`: status, evidence_refs, review_note.

Setiap argument frame memiliki `frame_id`, `roles[]`, `constraints[]`. Setiap role memiliki `role` dari taksonomi resmi, `required` (true/false/null bila belum diketahui), dan `syntactic_realizations[]` yang benar-benar didukung bukti. Kerangka argumen bukan aturan Parser dan tidak boleh menambahkan argumen yang tidak hadir pada frame kalimat.

### 4.3 Status verifikasi

Status:
- `draft`: kandidat belum diperiksa; tidak digunakan runtime.
- `reviewed`: telah ditinjau tetapi belum memenuhi syarat verified; tidak digunakan sebagai sense pasti.
- `verified`: identitas lema/POS, gloss, pembedaan sense, dan bukti memadai; dapat digunakan runtime dalam batas frame yang didukung.
- `rejected`: kandidat ditolak; riwayat dapat dipertahankan.
- `deprecated`: dinonaktifkan; ID lama tidak dihapus/digunakan ulang.

Setiap verification memiliki `status`, `evidence_refs[]`, dan `review_note`. Perubahan status terlacak melalui Git history. Hanya verified boleh memengaruhi pemilihan sense/peran runtime.

### 4.4 Sumber dan contoh

Setiap `sources[]` memiliki `source_id` stabil, `source_type`, `title`, `publisher` (boleh null), `url` atau identitas bibliografi/record, `version_or_edition`, `accessed_on`, dan `locator` (entri/halaman/ID bagian). Bukti yang digunakan harus dapat ditelusuri.

Setiap contoh memiliki `example_id`, `text`, `example_type` (`corpus`, `constructed`, `reference`), `source_ref` (null untuk contoh buatan), dan `note`. Contoh buatan harus dilabeli constructed, tidak diklaim sebagai kutipan korpus.

Gloss adalah parafrasa editorial Bahasa Indonesia, bukan salinan definisi, jawaban chatbot, fakta ensiklopedis, atau template. KBBI Daring resmi menjadi rujukan leksikografis utama; Koin/korpus terkurasi menjadi bukti penggunaan; sumber linguistik kredibel dan korpus proyek menjadi bukti tambahan. Frekuensi korpus saja tidak membuktikan definisi atau pemisahan sense.

## 5. Contoh positif, kontrol negatif, ambigu, dan parsial

Contoh berikut adalah target kontrak, bukan klaim bahwa runtime sekarang sudah menghasilkan frame v2.

### 5.1 Positif — eksistensial

Input: `Ada buku di meja.`
- Parser harus tetap menjadi sumber fungsi sintaksis.
- Jika konstruksi dan sense terverifikasi mendukung, buku dapat diberi `existent`, dan frasa tempat dapat diberi `location`.
- Jika bukti belum cukup, peran tetap null/undetermined. S/K tidak otomatis menentukan peran.

### 5.2 Kontrol negatif — fungsi sintaksis bukan peran

Input: `Rina menyukai musik.`
- Jangan menetapkan Rina sebagai `agent` hanya karena S.
- Jangan menetapkan musik sebagai `patient` atau `theme` hanya karena O.
- Jika sense verified `menyukai` mendukung, kandidat yang sesuai dapat dipilih; jika belum, status tetap undetermined.

### 5.3 Ambigu — beberapa sense

Jika dua sense verified dari lema predikat sama-sama cocok dan konteks tidak membedakan:
- `sense_id: null`, `sense_status: ambiguous`;
- `sense_candidates` berisi ID sense yang sama-sama didukung;
- peran yang bergantung pada sense tersebut tidak boleh dipastikan.
Jangan memilih sense pertama atau sense terpopuler tanpa bukti kontekstual.

### 5.4 Parsial/unknown — perilaku Parser aktual

Input: `Aku makan mayur.` pada audit Parser yang ada.
- `parse_status: partial`, `semantic_status: unavailable`;
- `clauses: []`;
- `unknown_tokens` tetap memuat `mayur`;
- tidak boleh merekayasa S/P/O.

Contoh kontrol leksikal:
- Positif: lema dan POS cocok persis dengan kamus, sense memiliki gloss editorial serta bukti valid, status verified.
- Negatif: lema tidak ada dalam kamus, POS tidak cocok, gloss salinan mentah, atau tidak ada bukti; record tidak boleh verified.
- Ambigu: dua sense verified tetap kandidat jika konteks tidak membedakan.
- Belum tersedia: lema dikenal tetapi belum ada sense verified; frame memakai undetermined, bukan sense otomatis.

## 6. Migrasi dan kompatibilitas

Frame v1 dibekukan sebagai legacy selama masih ada konsumen. Frame v2 memakai `schema_version: 2`. Adapter satu arah v1→v2 harus eksplisit, konservatif, loss-aware, tidak memutasi input, dan mempertahankan payload sumber sebagai provenance. Field yang hilang di v1 (fungsi sintaksis asal, peran tervalidasi, sense, scope, dll.) tetap unknown/undetermined. Jangan memaksa v2→v1 yang lossy. Migrasi Semantic Interpreter, Dialog Manager, Response Generator, pipeline, dan tes dilakukan bertahap. Fixture v1 tetap dipertahankan sampai audit membuktikan tidak ada konsumen tersisa. Detail regresi/rollback mengikuti `STRATEGI_MIGRASI_FRAME_V1_V2.md`.

## 7. Validasi wajib untuk implementasi

Validator dataset leksikal memeriksa:
1. schema_version;
2. lexeme_id/sense_id unik dan stabil;
3. lemma/POS cocok persis dengan kamus;
4. sense merujuk lexeme yang benar;
5. status berada dalam enum;
6. verified memiliki gloss non-null dan evidence_refs valid;
7. role dalam argument frame berasal dari taksonomi;
8. evidence/source/example references valid;
9. contoh constructed ditandai benar;
10. tidak ada fakta dunia, jawaban, atau template.

Validator frame memeriksa:
1. schema_version 2 dan enum status;
2. clause_id/mention_id unik dalam cakupan lokal;
3. relasi hanya menunjuk klausa yang ada;
4. sense_id hanya menunjuk sense verified yang sesuai lemma/POS;
5. entity_id hanya ada saat reference resolved;
6. assigned memiliki satu role didukung; ambiguous memiliki kandidat; undetermined tidak memaksakan role;
7. null/empty/unknown dibedakan;
8. source/span tidak direka.

Tes implementasi mencakup positif, kontrol negatif, parsial, unknown, ambigu, aktif/pasif, eksistensial, negasi, modalitas/aspek/waktu jika didukung, kuantifikasi, relasi klausa, rujukan, adapter v1→v2, dan regresi konsumen. Tes integritas dataset tidak boleh diklaim sebagai skor akurasi.

## 8. Batas yang belum diputuskan

Tidak dikunci dalam spesifikasi ini:
- daftar semantic_class final di luar taksonomi peran;
- argument frame untuk setiap sense sampai tersedia bukti dan tinjauan;
- sense/gloss aktual untuk setiap lema;
- perluasan cakupan Parser (klausa bertingkat, elipsis, >2 klausa, pola lain);
- algoritme scope negasi/modalitas/aspek/waktu yang belum didukung Parser/korpus;
- confidence score numerik dan span token sebelum kontrak Tokenizer/Parser mendukungnya;
- resolusi rujukan jamak/multi-entitas/lintas sesi;
- nama file data runtime dan pilihan library implementasi, yang diputuskan pada pekerjaan implementasi setelah audit repo.

Tidak termasuk tujuan: mengubah kamus 550 lema/12 POS, mengintegrasikan KB/Retrieval, membuat template dialog, atau mengklaim kemampuan/akurasi sebelum evaluasi.

## 9. Kriteria penerimaan spesifikasi 1.6

- Keputusan 1.1–1.5 disatukan dan konsisten.
- Field, tipe, enum, tanggung jawab modul, dan validasi frame serta dataset leksikal ditetapkan.
- Contoh positif, kontrol negatif, ambigu, parsial, dan unknown tersedia.
- Batas belum diputuskan dan non-goals eksplisit.
- Tidak ada perubahan runtime, kamus, data sense, KB, atau tes kode dalam persetujuan spesifikasi.

**Kesimpulan:** spesifikasi desain siap menjadi acuan implementasi terurut setelah fondasi evaluasi gold pada bagian 2 checklist selesai. Ini tidak mengaktifkan frame v2 di runtime dan tidak mencentang pekerjaan implementasi 3.x.


## Addendum final: Semantic Interpreter memakai makna kamus langsung — 2026-12-01

Ketentuan ini menggantikan seluruh ketentuan lama pada dokumen yang memodelkan sense sebagai entitas terpisah.

1. Entri kamus hanya memiliki `lemma`, `pos`, dan `makna`.
2. Satu lemma memiliki tepat satu POS dan tepat satu makna utama. Makna tidak pernah membuat POS atau lemma baru.
3. Predicate/frame merujuk pada `lemma`, `pos`, dan satu `makna` yang diambil langsung dari kamus. Tidak ada `sense_id`, `sense_candidates`, sense status, atau pemilihan antar-sense.
4. Semantic Interpreter menggabungkan satu makna kata dengan struktur Parser. Perbedaan pemahaman kalimat ditangani dari struktur kalimat, bukan dengan menggandakan makna kamus.
5. Status unknown/parsial boleh dipakai bila lemma tidak dikenal atau struktur kalimat tidak cukup didukung. Status ambiguous tidak digunakan untuk persaingan makna leksikal.
6. Field tambahan dan dataset semantik terpisah dilarang. KB/Retrieval tetap di luar runtime.

Bagian lama yang menyebut sense, sense ID, sense candidates, verified sense, atau schema dataset sense merupakan riwayat rancangan dan tidak berlaku untuk implementasi setelah addendum ini.
