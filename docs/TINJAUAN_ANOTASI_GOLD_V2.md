# Tinjauan Anotasi Gold v2

## Status

**Draf hasil audit data; belum menjadi gold set final.** Tinjauan ini memeriksa enam record dalam `tests/data/anotasi_gold_v2.json` terhadap prinsip pemisahan sintaksis, semantik, dan konteks. Tidak ada kode runtime, kamus, korpus sumber, atau Knowledge Base yang diubah.

## Temuan audit

1. **Label peran semantik terlalu dini.** Versi awal memberi label `pelaku`, `pengalami`, atau `tema`, bahkan memakai gabungan `pelaku/pengalami`. Taksonomi peran dan pemetaan sense predikat belum disepakati. Label tersebut berisiko menjadi jawaban yang dipaksakan, bukan target gold yang dapat dipertanggungjawabkan.
2. **Fungsi sintaksis predikat tidak eksplisit.** Unsur predikat disimpan di field tersendiri, tetapi tidak mencatat bahwa fungsi sintaksisnya adalah `P`. Versi anotasi 2 menambahkan `syntactic_function: P`.
3. **Negasi tercampur dengan permukaan predikat.** Pada `Aku tidak minum air.`, bentuk `tidak minum` sebelumnya dicatat sebagai permukaan predikat. Anotasi kini memisahkan predikat leksikal `minum` dari `negation_markers: [tidak]`; polaritas dan cakupan tetap berada pada anotasi semantik.
4. **Rujukan tunggal perlu syarat eksplisit.** Kandidat `Anak` pada `Dia tidur.` hanya dapat dipakai jika state Dialog Manager memang mempertahankan satu antecedent aktif. Catatan ini tidak boleh dibaca sebagai klaim bahwa setiap riwayat yang memuat satu nomina otomatis menyelesaikan pronomina.
5. **Rujukan ambigu tetap tidak dipilih.** Pada `Anak melihat ibu. / Dia tidur.`, dua kandidat `Anak` dan `ibu` dipertahankan dan resolusi harus tetap kosong/ambigu.
6. **Unknown tetap bukan objek teridentifikasi.** Pada `Aku makan mayur.`, token `mayur` tetap unknown; fungsi O tidak boleh diberikan hanya karena token berada setelah verba transitif.

## Perubahan pada dataset

- Naikkan `schema_version` anotasi menjadi 2.
- Semua label peran semantik yang belum tervalidasi dikosongkan (`null`) dan statusnya menjadi `belum_ditentukan`. Fungsi sintaksis S/O tetap dicatat apa adanya.
- Tambahkan fungsi sintaksis P pada setiap predikat.
- Pisahkan penanda negasi dari permukaan predikat leksikal pada record negasi.
- Tambahkan catatan tinjauan dan aturan anotasi yang melarang label peran semantik diperlakukan sebagai gold sebelum taksonomi serta bukti linguistik disepakati.
- Pertahankan seluruh enam skenario: pernyataan dasar, objek, negasi, unknown/parsial, rujukan tunggal bersyarat, dan rujukan ambigu.

## Batas kesimpulan

Audit ini **tidak** menetapkan taksonomi peran semantik final dan tidak membuktikan bahwa seluruh label sintaksis pada keenam record sudah cocok dengan keluaran runtime terbaru. Data tetap berstatus draf. Sebelum dijadikan gold set final, record harus diverifikasi terhadap keluaran Parser aktual, state Dialog Manager aktual, dan tinjauan linguistik independen. Tidak ada skor kualitas yang dihitung.

## Dampak pada sistem

- Tidak ada perubahan pada `src/`, pipeline runtime, atau test method kode.
- Tidak ada perubahan pada `data/kamus.json`; jumlah tetap 550 lema/12 POS.
- Knowledge Base/Retrieval tetap terisolasi dan tidak disentuh.
- Dataset hanya artefak evaluasi, bukan data runtime, sumber fakta, atau template respons.


## Tinjauan butir 2.1 — enam record terhadap spesifikasi normatif frame v2

**Status tinjauan:** keenam record sudah ditinjau; dataset tetap bukan gold set final.  
**Acuan:** `docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md`.  
**Pemisahan bukti:** `parser_observation` mencatat kontrak Parser v1 yang diperiksa; `target_frame_v2` adalah target anotasi menurut kontrak v2, bukan keluaran runtime.

| Record | Bukti Parser v1 | Target frame v2 | Keputusan tinjauan |
|---|---|---|---|
| gold_001 — Anak makan. | cocok; fungsi S-P | satu klausa, predikat makan, argumen Anak/S; sense dan role undetermined | Tidak menambahkan objek atau fakta; semantik partial karena sense/role belum verified |
| gold_002 — Aku baca buku. | cocok; fungsi S-P-O | satu klausa, predikat baca, argumen Aku/S dan buku/O; role tetap undetermined | Fungsi O tidak otomatis menjadi patient/theme; referen Aku eksplisit tetapi tidak diikat ke entity ID |
| gold_003 — Aku tidak minum air. | cocok; fungsi S-P-O; unsur P Parser berisi token `tidak minum` | predikat leksikal minum, polarity negative, operator tidak dengan scope predicate; argumen Aku/S dan air/O | Memisahkan analisis leksikal target dari permukaan unsur P aktual Parser v1; tidak mengklaim Parser sudah memisahkan negator |
| gold_004 — Aku makan mayur. | sebagian; Parser berhenti pada unknown `mayur`, tanpa unsur/klausa | parse partial, semantic unavailable, clauses kosong, unknown_tokens memuat mayur | Tidak merekayasa S/P/O; tidak menyebut semantic partial karena tidak ada klausa yang dapat dipertahankan |
| gold_005 — Dia tidur. | cocok; fungsi S-P | satu klausa, referen Dia ditargetkan resolved ke entity e1 (Anak) dari giliran sebelumnya | Resolusi adalah target gold bersyarat pada replay riwayat melalui DM; belum diukur oleh tes integritas yang ada |
| gold_006 — Dia tidur. | cocok; fungsi S-P | satu klausa, referen Dia ambiguous; kandidat e1 Anak dan e2 ibu | Ambiguitas wacana dipertahankan. DM v1 tidak menyimpan kandidat jamak setelah giliran S-O, sehingga state runtime diperkirakan unresolved; bukan bukti runtime ambiguous |

### Keputusan lintas-record

1. Keenam record kini memiliki `target_frame_v2` sesuai struktur normatif: status parse/semantik, utterance, klausa, predicate, arguments, adjuncts, features, clause relations, unknown tokens, uncertainty, dan provenance. Target konteks wacana disimpan terpisah pada `context_target_v2`, bukan sebagai field tambahan di payload frame normatif.
2. Semua sense predikat tetap `undetermined`; tidak ada sense verified yang dapat mendasari pemilihan sense.
3. Semua semantic role tetap `null` dengan status `undetermined`. Pengesahan taksonomi tidak otomatis menjadi bukti bahwa suatu predikat/sense mengizinkan label tertentu.
4. Record dengan klausa yang dapat dianalisis diberi `semantic_status: partial` karena sense dan/atau role belum dapat ditetapkan. gold_004 diberi `semantic_status: unavailable` sesuai kontrak untuk parse parsial tanpa klausa yang dapat digunakan.
5. Span dan token index tidak tersedia pada keluaran Parser v1; nilainya tetap null, tidak dibuat-buat.
6. Field `expected` lama dipertahankan sebagai proyeksi anotasi pra-kontrak untuk kompatibilitas historis. Acuan target normatif kini `target_frame_v2`; keduanya tidak boleh dianggap sebagai keluaran runtime yang sama.

### Batas verifikasi

- Tes lama membuktikan teks berasal dari korpus, status Parser sesuai, himpunan fungsi sintaksis sesuai, peran yang belum berbukti tidak dipaksakan, negasi dipisahkan dalam anotasi, serta unknown/ambigu tidak dipaksakan.
- Tes baru memeriksa struktur dasar enam `target_frame_v2`, pemetaan status Parser, unknown, negasi, dan status referensi target.
- Belum ada tes yang mengukur akurasi semantic role, pemilihan sense, resolusi referen end-to-end, kualitas respons, atau konsistensi antar-anotator.
- gold_005 dan gold_006 memuat ekspektasi konteks yang ditinjau dari teks serta inspeksi logika Dialog Manager; keduanya belum dijalankan sebagai replay end-to-end dalam pekerjaan 2.1.
- Dataset tetap draf dan tidak menghasilkan skor kualitas atau klaim akurasi.

### Dampak

Tidak ada perubahan pada runtime, kamus 550 lema/12 POS, data semantik leksikal, Knowledge Base/Retrieval, atau korpus percakapan sumber. Perubahan terbatas pada anotasi gold, tes integritas anotasi, dan dokumentasi tinjauan.
