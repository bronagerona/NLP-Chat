# Desain Skema Relasi Antargiliran

## Tujuan dan batas

Skema `data/dialog/skema_relasi_dialog.json` menjadi kontrak data untuk tahap ekstraksi otomatis hubungan dua giliran. Satu record menggambarkan satu kandidat pasangan; record ini **bukan** bukti bahwa dua ujaran berasal dari percakapan nyata atau dari dua pembicara berbeda.

Skema hanya menyimpan indeks giliran, identitas sumber, kode fitur yang diamati, arah dukungan/bantahan, status, dan ukuran bukti. Teks ujaran tidak boleh disalin ke record relasi atau laporan agregat. Data ini offline dan tidak boleh dipakai sebagai bank jawaban atau jalur runtime Joni.

## Taksonomi relasi

Label relasi adalah fungsi yang mungkin menghubungkan giliran pertama dan kedua:

- `answering` — giliran kedua berpotensi menjawab permintaan informasi pada giliran pertama.
- `responding` — tanggapan yang berkaitan, tetapi belum cukup bukti untuk label lebih khusus.
- `correcting` — giliran kedua berpotensi memperbaiki isi atau asumsi giliran pertama.
- `refusing` — giliran kedua berpotensi menolak permintaan/ajakan.
- `confirming` — giliran kedua berpotensi mengonfirmasi proposisi atau pemahaman.
- `topic_continuation` — giliran kedua berpotensi melanjutkan topik tanpa harus menjawab pertanyaan.
- `acknowledging` — giliran kedua berpotensi mengakui/menerima informasi tanpa memastikan kebenaran proposisinya.
- `denying` — giliran kedua berpotensi menyangkal proposisi.
- `clarification_request` — giliran kedua berpotensi meminta rincian yang belum jelas.
- `unknown` — bukti tidak cukup untuk menetapkan hubungan.

Kategori-kategori tersebut bukan daftar kalimat, bukan intent-ke-ucapan, dan bukan aturan respons karakter. `responding` adalah kategori luas; label khusus hanya dipilih jika ada bukti pembeda.

## Status dan keandalan

- `candidate`: ada sinyal permukaan yang memunculkan hipotesis, belum cukup untuk mendukung relasi.
- `supported`: beberapa bukti yang relevan mendukung label dan tidak ada konflik yang belum terselesaikan. Ini tetap dukungan heuristik, bukan kebenaran gold.
- `rejected`: hipotesis label telah dibantah oleh bukti yang berlawanan.
- `unknown`: belum ada dasar yang cukup untuk menentukan relasi.
- `ambiguous`: dua atau lebih relasi masih sama-sama masuk akal.

`evidence_strength` menyatakan kekuatan bukti secara kualitatif (`insufficient/weak/moderate/strong`). Field `calibration` wajib bernilai `uncalibrated`: angka keyakinan terkalibrasi tidak boleh diklaim sebelum ada set evaluasi berlabel yang memadai. Jumlah bukti pendukung dan bukti yang bertentangan dicatat terpisah. Banyaknya sinyal tidak otomatis berarti label benar.

## Evidence dan provenance

- `source.corpus_line` menghubungkan kandidat ke baris sumber lokal.
- `turns` hanya menyimpan indeks dan penanda keberadaan ujaran; tidak menyimpan isi teks.
- `speaker_assignment` default-nya `unresolved`, dengan identitas pembicara null. Pemisah `./` tidak membuktikan pergantian pembicara.
- `feature_code` adalah kode fitur yang dapat direproduksi oleh extractor, bukan kutipan atau teks ujaran.
- `polarity` mencatat apakah fitur mendukung, membantah, atau netral terhadap hipotesis relasi.
- `extraction` mencatat metode dan versi extractor. Kandidat otomatis tidak dianggap telah diverifikasi manusia.

## Aturan untuk implementasi C2

1. Satu pasangan boleh memiliki lebih dari satu hipotesis relasi.
2. Bila bukti bertentangan atau beberapa label sama-sama masuk akal, simpan sebagai `ambiguous`; jangan memilih secara paksa.
3. Bila hanya ada penanda permukaan lemah, status tetap `candidate` atau `unknown`.
4. Jangan menyimpulkan `answering` hanya dari tanda tanya, `confirming` hanya dari kata pembuka, `refusing` hanya dari negasi, atau `topic_continuation` hanya dari kemiripan kata.
5. Jangan mengarang speaker, konteks, tujuan, atau hubungan sebab-akibat yang tidak tersedia.
6. Output ekstraksi dan laporan harus tetap berada dalam satu folder kerja lokal `~/indo_gru_learning`; seluruh keluaran turunan bersama-sama maksimal 100 MB (target data utama maksimal 90 MiB).
7. Tidak ada teks dialog mentah, kalimat respons, template, atau bank jawaban di artefak pengetahuan.

## Contoh bentuk record

Contoh berikut hanya menunjukkan bentuk data, bukan anotasi terhadap dialog korpus:

```json
{
  "schema_version": "1.0",
  "purpose": "offline_inter_turn_relation_analysis",
  "runtime_use": false,
  "contains_dialog_text": false,
  "candidate_id": "local-line-123",
  "source": {
    "corpus_line": 123,
    "delimiter_basis": "single_dot_slash_separator",
    "source_record_id": null
  },
  "turns": [
    {"index": 1, "utterance_present": true},
    {"index": 2, "utterance_present": true}
  ],
  "speaker_assignment": {
    "status": "unresolved",
    "first_turn_speaker": null,
    "second_turn_speaker": null
  },
  "candidate_relations": [
    {
      "relation_type": "unknown",
      "status": "candidate",
      "reliability": {
        "evidence_strength": "weak",
        "calibration": "uncalibrated",
        "supporting_evidence_count": 1,
        "contradicting_evidence_count": 0
      },
      "evidence": [
        {
          "turn_index": 2,
          "feature_code": "surface_signal_example",
          "polarity": "supports",
          "observed": true
        }
      ],
      "alternative_relation_types": []
    }
  ],
  "extraction": {
    "method_id": "future_relation_extractor",
    "method_version": "0.1",
    "signals_only": true,
    "human_verified": false
  }
}
```

Contoh ini sengaja memakai label `unknown` dan kode fitur netral; tidak menyatakan hubungan semantik yang tidak diketahui.

## Kriteria penerimaan C1

- [x] Taksonomi mencakup menjawab, menanggapi, mengoreksi, menolak, mengonfirmasi, dan melanjutkan topik.
- [x] Taksonomi juga menyediakan menyangkal, mengakui, meminta klarifikasi, dan unknown agar label tidak dipaksakan.
- [x] Status kandidat, didukung, ditolak, unknown, dan ambiguous dibedakan.
- [x] Kekuatan bukti dan bukti yang bertentangan dicatat; kalibrasi dinyatakan belum tersedia.
- [x] Provenance sumber dan ketidakpastian identitas pembicara dipertahankan.
- [x] Skema melarang field teks dialog dan menandai data sebagai offline/non-runtime.
- [ ] Ekstraksi nyata, pengukuran agregat, dan pengujian kualitas merupakan pekerjaan C2–C5, bukan bagian yang diklaim selesai oleh desain ini.
