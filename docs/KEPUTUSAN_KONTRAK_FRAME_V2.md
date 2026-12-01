# Keputusan Kontrak Frame Semantik v2

> **STATUS PEMUTAKHIRAN:** Pernyataan lama tentang `sense_id`, `sense_status`, `sense_gloss`, schema/dataset terpisah, atau verifikasi sense di bawah ini telah digantikan. Kontrak aktif: Semantic Interpreter dan Frame membaca satu field `makna` dari record lemma/POS di `data/kamus.json`; tidak ada sense ID atau sense selection. Bagian historis tetap dipertahankan untuk jejak keputusan, bukan acuan implementasi.


## Addendum sumber makna leksikal — 2026-12-01

Makna utama predikat tidak lagi berasal dari dataset semantik terpisah. `data/kamus.json` adalah sumber tunggal yang memuat lemma, satu POS, dan satu string `makna` untuk setiap entri. Semantic Interpreter membaca gloss dari entri kamus yang sama; tidak ada resolver atau fallback dataset leksikal terpisah. Predicate tetap boleh menyimpan `sense_status=selected|undetermined` dan `sense_gloss` sebagai hasil frame, tetapi `sense_id` berbasis dataset terpisah tidak diperlukan dan harus ditinjau/dihapus pada migrasi 3.5.7. Satu lemma tidak memiliki sense kedua atau ambiguitas antar-sense. Lexical Admission wajib mengisi makna dalam entri yang sama. Tidak ada kewajiban verifikasi KBBI/sumber eksternal. KB/Retrieval tetap terisolasi.


## Addendum kontrak makna utama — 2026-12-01

Koreksi ini mengesampingkan field dan contoh sense lama yang mengizinkan multi-sense:
- Predicate memakai `sense_id`, `sense_status` (`selected` atau `undetermined`), dan `sense_gloss`.
- `sense_candidates[]` dihapus dari predicate; status `ambiguous` tidak digunakan untuk sense leksikal.
- Satu lemma/POS kanonis mempunyai satu makna utama yang dipilih berdasarkan penggunaan paling lazim; tidak ada proses pemilihan antar-sense atau verifikasi KBBI.
- Status ambiguous pada semantic role/reference tetap sah jika beberapa analisis non-leksikal memang didukung.
- Makna yang belum tersedia boleh tetap undetermined; itu bukan abstention akibat dua sense.

Lihat `docs/KEBIJAKAN_SENSE_LEKSIKAL_V2.md` dan schema dataset v2 untuk kontrak data terkini.


**Status:** keputusan desain untuk butir 1.4; menjadi input finalisasi spesifikasi pada butir 1.6. Belum diimplementasikan.
**Dasar:** audit aktual `AUDIT_KONTRAK_FRAME_V2.md`, rancangan `RANCANGAN_FRAME_SEMANTIK_V2.md`, taksonomi peran `TAKSONOMI_PERAN_SEMANTIK_V2.md`, dan kebijakan sense `KEBIJAKAN_SENSE_LEKSIKAL_V2.md`.
**Batas:** tidak mengubah runtime, Parser, kamus, KB/Retrieval, Dialog Manager, Response Generator, atau dataset gold.

## 1. Keputusan inti

1. Frame v2 memakai **satu daftar klausa**. Setiap klausa memiliki predikat, argumen, adjunct, fitur gramatikal/semantik, dan identitas lokal.
2. Fungsi sintaksis asal disimpan terpisah dari peran semantik. Peran semantik boleh null dengan status eksplisit.
3. Rujukan wacana terpisah dari fungsi sintaksis dan peran semantik. Frame dapat menyimpan status referensi; Dialog Manager yang menetapkan entity ID.
4. Predikat menyimpan lemma/POS dan sense terpilih atau status sense yang belum ditentukan/ambigu. Sense hanya dianggap pasti bila status leksikalnya verified.
5. Polaritas, negasi, modalitas, aspek, dan waktu merupakan dimensi terpisah. Cakupan yang tidak dapat ditentukan tetap unknown.
6. Kuantifikasi melekat pada mention/argumen yang dikuantifikasi, bukan menjadi salinan objek atau target pertanyaan.
7. Status parse dan status interpretasi semantik dipisahkan agar parser parsial tidak disalahartikan sebagai frame lengkap.
8. Unknown token, unsur tak terpetakan, dan alasan ketidakpastian harus dipertahankan, bukan dibuang ke satu string alasan global.
9. Struktur klausa majemuk menyimpan relasi terarah antar-ID klausa. Jumlah klausa tidak dibatasi oleh skema; dukungan aktual tetap dibatasi kemampuan Parser.
10. Informasi yang tidak tersedia pada kontrak Parser saat ini boleh bernilai null/unknown. Interpreter/adapter dilarang mengarang span, sense, tense, scope, atau relasi yang tidak disediakan bukti.

## 2. Struktur top-level

| Field | Wajib | Definisi |
|---|---|---|
| `schema_version` | Ya | Integer versi kontrak, nilai 2 |
| `parse_status` | Ya | Status keluaran Parser yang dinormalisasi: `complete`, `partial`, `unavailable` |
| `semantic_status` | Ya | Status interpretasi: `complete`, `partial`, `unavailable` |
| `utterance` | Ya | Jenis ujaran, target pertanyaan, tipe perintah/permintaan bila teranalisis |
| `clauses` | Ya | Daftar klausa terurut; boleh kosong jika tidak ada klausa yang berhasil dianalisis |
| `clause_relations` | Ya | Relasi terarah antarklausa; daftar kosong jika tidak ada |
| `unknown_tokens` | Ya | Token yang tidak dikenali/ditafsirkan, beserta sumber jika tersedia |
| `uncertainty` | Ya | Daftar masalah, ambiguitas, atau komponen yang belum ditentukan |
| `provenance` | Ya | Jejak sumber Parser/versi pipeline bila tersedia |

Status:
- `complete`: seluruh komponen yang relevan untuk analisis ini terwakili dan tidak ada kekurangan material yang diketahui.
- `partial`: ada struktur yang berhasil dianalisis tetapi satu atau lebih komponen relevan hilang/tidak pasti.
- `unavailable`: tidak ada struktur klausa yang dapat digunakan.
- Status parse dan semantik dinilai independen. Parse complete tidak otomatis berarti semantik complete.

## 3. Struktur klausa

Setiap record `clauses[]` memiliki:
- `clause_id`: ID lokal unik dalam satu utterance (`c1`, `c2`, ...); tidak dipakai sebagai ID lintas percakapan.
- `clause_kind`: deklaratif, interogatif, imperatif, komplemen, atau `unknown`, hanya bila didukung.
- `voice`: aktif, pasif, atau `unknown`.
- `predicate`: satu record predikat utama.
- `arguments[]`: unsur argumen yang dikenali Parser.
- `adjuncts[]`: unsur keterangan yang dikenali Parser.
- `features`: modalitas/aspek/waktu/kuantifikasi yang memiliki bukti dan scope.
- `source`: hubungan dengan output Parser; span boleh null jika Parser belum menyediakan offset.

### 3.1 Predikat

Field:
- `surface`, `lemma`, `pos`;
- `sense_id`, `sense_status`, `sense_candidates[]`;
- `polarity`: `positive`, `negative`, `prohibitive`, `unknown`;
- `negation[]`: operator negasi, posisi/sumber, scope, dan status scope;
- `modality[]`: jenis modalitas, operator/mention, scope, status;
- `aspect[]`: aspek yang benar-benar ditandai, operator/mention, scope, status;
- `temporal[]`: ekspresi waktu yang teramati, relasi/interpretasi waktu bila didukung, status.

`polarity` adalah ringkasan polaritas klausa/predikasi. Detail operator dan cakupan tetap ada pada `negation[]`; jangan menyimpulkan bahwa setiap negator selalu menegasikan seluruh klausa.

### 3.2 Argumen dan adjunct

Setiap mention pada `arguments[]` dan `adjuncts[]` menyimpan:
- `mention_id`: ID lokal unik dalam klausa;
- `surface`, `lemma[]`, `pos[]`;
- `syntax_function`: label asli Parser (S/P/O/Pel/K/A atau label yang benar-benar dikeluarkan Parser); tidak dinormalisasi menjadi peran;
- `semantic_role`: label dari taksonomi 1.2 atau null;
- `semantic_role_status`: `assigned`, `undetermined`, `ambiguous`;
- `semantic_role_candidates[]`: hanya kandidat yang didukung bila ambiguous;
- `reference`: status mention dan entity ID opsional dari Dialog Manager;
- `quantification`: kuantor/kuantitas dan target cakupannya bila teramati;
- `source`: ID unsur Parser dan span/token index jika tersedia.

Pemisahan `arguments` dan `adjuncts` mengikuti hasil analisis sintaksis yang ada. Semantic Interpreter tidak boleh memindahkan unsur dari satu kelompok ke kelompok lain hanya karena peran semantiknya tampak cocok.

### 3.3 Rujukan

`reference.status` menggunakan:
- `explicit`: mention menyebut referen secara eksplisit, tanpa menyatakan resolusi lintas giliran;
- `resolved`: Dialog Manager telah memilih entity ID tunggal dengan bukti;
- `ambiguous`: lebih dari satu kandidat tetap layak;
- `unresolved`: tidak ada kandidat memadai atau informasi tidak cukup.

`entity_id` hanya boleh terisi untuk `resolved`. Status ini tidak mengubah semantic_role.

## 4. Relasi antarklausa

Setiap `clause_relations[]` menyimpan:
- `from_clause_id` dan `to_clause_id`;
- `relation` (misalnya koordinasi, sebab, waktu, syarat, tujuan) hanya jika dikenali;
- `conjunction`/penanda yang teramati;
- `status` dan `evidence`.

Relasi harus mengacu pada ID klausa yang benar-benar ada. Tidak ada relasi yang dibuat dari intuisi ketika parser tidak memisahkan klausa. Skema tidak mengunci jumlah klausa; parser boleh tetap mendukung subset konstruksi.

## 5. Unknown, parsial, dan ketidakpastian

- `unknown_tokens[]` mempertahankan bentuk token yang tidak dikenal serta posisi sumber bila tersedia.
- `uncertainty[]` mencatat `scope` (token/mention/predikat/klausa/utterance), `reason`, dan kandidat jika memang ada.
- Unknown token tidak boleh diam-diam dihapus atau diberi lemma buatan.
- Parse parsial tanpa unsur yang dikenali boleh menghasilkan `clauses: []` dan `semantic_status: unavailable`; token unknown tetap tercatat.
- Bila satu klausa dikenali tetapi sense/peran/scope tidak jelas, klausa dipertahankan dan status semantik menjadi partial.
- `null` berarti tidak ada nilai yang dapat ditetapkan; daftar kosong berarti telah diperiksa dan tidak ada anggota yang teramati. Keduanya tidak boleh dipertukarkan.

## 6. Kuantifikasi

Kuantifikasi melekat pada mention yang dicakup:
- kuantor leksikal (mis. semua, beberapa, setiap);
- nilai numerik/ukuran jika dapat dianalisis;
- cakupan terhadap mention atau klausa;
- status cakupan.

Target pertanyaan jumlah disimpan di `utterance.question_target` atau metadata target pertanyaan; kuantitas jawaban yang belum diketahui tidak dibuat-buat. Informasi kuantifikasi pada mention tidak boleh disalin menjadi objek semantik baru.

## 7. Contoh konseptual

### 7.1 Predikat dengan peran belum diketahui

```json
{
  "syntax_function": "S",
  "semantic_role": null,
  "semantic_role_status": "undetermined"
}
```

Ini lebih benar daripada memaksa S menjadi `agent`.

### 7.2 Sense ambigu

```json
{
  "sense_id": null,
  "sense_status": "ambiguous",
  "sense_candidates": ["lemma#verba#1:s1", "lemma#verba#1:s2"]
}
```

Kandidat hanya dicantumkan bila kedua sense terverifikasi dan sama-sama cocok dengan bukti konteks.

### 7.3 Parser parsial

```json
{
  "parse_status": "partial",
  "semantic_status": "unavailable",
  "clauses": [],
  "unknown_tokens": [{"surface": "mayur", "source": null}],
  "uncertainty": [{"scope": "utterance", "reason": "token_unknown_menghalangi_analisis"}]
}
```

Contoh ini menunjukkan bahwa tidak adanya klausa hasil parse harus dipertahankan; S/P tidak boleh direka.

## 8. Keputusan desain butir 1.4

Arahan untuk melanjutkan setelah rancangan dan batasnya ditampilkan ditafsirkan sebagai persetujuan atas kontrak konservatif ini:
1. Satu frame berisi daftar klausa dan relasi terarah; setiap klausa memisahkan predicate, arguments, adjuncts, dan features.
2. Fungsi sintaksis, peran semantik, dan referensi wacana menjadi tiga sumbu independen.
3. Sense, peran, polaritas, negasi/scope, modalitas, aspek, waktu, kuantifikasi, serta relasi klausa memiliki field/status sendiri; ketidakpastian eksplisit.
4. Parse status dan semantic status dipisah. Unknown token, unresolved mention, dan informasi sumber dipertahankan.
5. Null, daftar kosong, unknown, undetermined, ambiguous, dan unavailable memiliki makna berbeda.
6. Field yang belum didukung Parser saat ini tetap null/tidak tersedia; skema tidak memberi izin kepada Interpreter untuk menebak.
7. Contoh pada dokumen bersifat konseptual dan bukan klaim bahwa runtime saat ini sudah menghasilkan frame v2.

**Batas pekerjaan:** keputusan kontrak saja. Belum ada implementasi skema, adapter, migrasi konsumen, atau perubahan data/kamus. Butir 1.5 tetap harus membahas kompatibilitas/migrasi v1 ke v2; butir 1.6 akan menggabungkan keputusan 1.1–1.5 menjadi spesifikasi implementasi.


## Addendum final: kontrak makna sederhana — 2026-12-01

Keputusan ini menggantikan seluruh ketentuan lama tentang sense pada dokumen:
- Satu entri kamus = satu `lemma` + satu `pos` + satu `makna`.
- Satu lemma memiliki tepat satu POS dan satu makna utama. Makna tidak menambah POS dan tidak membuat entri baru.
- Predicate/frame tidak menyimpan `sense_id`, `sense_status`, atau `sense_candidates`. Jika diperlukan, frame menyimpan satu nilai makna yang diambil langsung dari kamus.
- Semantic Interpreter tidak melakukan sense selection atau sense disambiguation; ia menggabungkan makna kamus dengan struktur kalimat dari Parser.
- Unknown/parsial dipakai bila lemma atau struktur belum dapat dipetakan. Ambiguous hanya boleh berkaitan dengan analisis struktur/rujukan yang benar-benar belum dapat dipastikan, bukan beberapa makna kamus.
- Hanya tiga field kamus yang diizinkan: `lemma`, `pos`, `makna`.

Seluruh uraian sense pada bagian lama berstatus riwayat desain dan bukan kontrak aktif.
