# Audit Konsistensi Antar-Record Anotasi Gold v2 — butir 2.3

## Status

Pemeriksaan editorial dan struktural terhadap 22 record dalam tests/data/anotasi_gold_v2.json, menggunakan PEDOMAN_ANOTASI_GOLD_V2.md dan SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md. Dataset tetap draf; audit ini bukan penilaian akurasi linguistik dan bukan inter-annotator agreement.

## Hasil pemeriksaan

### 1. Identitas dan kronologi sumber

- 22 record mencakup 9 sesi/22 giliran, satu record per pasangan session_id/turn_id.
- Teks dan riwayat diperiksa terhadap urutan sumber.
- Teks identik pada sesi berbeda tetap record terpisah karena konteksnya berbeda.
- Tidak ditemukan pasangan sesi/giliran ganda atau riwayat yang menyimpang pada pemeriksaan integritas otomatis.

### 2. Konsistensi referensi

Ditemukan satu inkonsistensi konvensi pada tiga record pembuka sesi tambahan:
- gold_019, gold_020, gold_022 memakai reference_expectation=explicit untuk mention subjek yang memang disebut eksplisit pada giliran saat ini.
- Record lain menggunakan not_required untuk kasus tanpa anafora yang perlu diresolusikan.

Menurut pedoman 2.3, explicit adalah status reference pada mention, bukan nilai reference_expectation tingkat giliran. Ketiga record dinormalisasi menjadi reference_expectation=not_required. Entitas Anak tetap dicatat sebagai entitas eksplisit yang dapat menjadi kandidat pada giliran selanjutnya. Frame mention tetap explicit dan entity_id tetap null.

Pemeriksaan relasi referensi lainnya:
- resolved harus menunjuk entity ID yang tersedia dalam konteks record;
- ambiguous mempertahankan kandidat dan tidak memilih entity ID;
- unresolved tidak mewariskan kandidat yang tidak lagi didukung;
- mention explicit tidak diberi entity ID.
Aturan ini sekarang menjadi assertion tes integritas.

### 3. Sense dan peran semantik

Semua predicate sense pada 22 record tetap undetermined. Semua semantic role argumen/adjung tetap null dengan status undetermined. Tidak ditemukan label assigned yang melampaui bukti. Fungsi sintaksis S/P/O/K tetap terpisah dari semantic role.

### 4. Status Parser dan provenance

- Enam record awal 2.1 tetap ditandai verified_by_parser_test dan diperiksa terhadap Parser oleh tes yang ada.
- Enam belas record perluasan hanya membawa label status korpus; pattern/functions tetap null dan tidak diklaim sebagai struktur Parser yang telah diverifikasi.
- Target frame v2 tetap dibedakan dari output Parser v1.
- Status complete/partial/unavailable pada target frame dipetakan dari label status sumber, bukan dipakai untuk mengklaim akurasi struktur yang belum diuji.

### 5. Struktur frame, relasi, unknown, dan respons

Tes integritas memastikan field inti frame tersedia, ID klausa unik, edge relasi menunjuk klausa yang ada, unknown token memiliki permukaan nonkosong, dan kriteria respons tersedia pada setiap record. Kriteria respons tidak mengharuskan satu string balasan atau template.

Kasus negasi tetap memisahkan operator negasi dari lemma predikat. Kasus unknown mayur tetap tidak membentuk klausa sintaksis buatan. Kasus pesan perantara mempertahankan referen unresolved. Kasus ambigu tidak memilih salah satu entitas.

## Koreksi yang diterapkan

Hanya normalisasi reference_expectation pada gold_019, gold_020, dan gold_022, serta penambahan metadata annotation_policy untuk mengunci definisi tersebut. Tidak ada perubahan pada teks, riwayat, target frame, parser_observation, response_criteria, korpus sumber, atau runtime.

## Batas audit

- Pemeriksaan ini membuktikan konsistensi struktur dan penerapan aturan yang dapat diuji, bukan kebenaran semua interpretasi semantik.
- Belum ada anotasi independen oleh dua anotator; tidak ada skor kesepakatan antar-anotator.
- Enam belas record perluasan belum memiliki verifikasi rinci terhadap keluaran Parser.
- Sense dan semantic role belum diberi label pasti karena data leksikal verified belum tersedia.
- Korpus tidak memiliki contoh koreksi eksplisit.

## Dampak

Perubahan terbatas pada data anotasi, tes integritas, dan dokumentasi. Tidak ada perubahan runtime src/, kamus (550 lema/12 POS), data sense runtime, Knowledge Base/Retrieval, atau korpus sumber. Tidak ada skor kualitas dihitung.
