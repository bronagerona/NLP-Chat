# Spesifikasi Answer Tool v2

**Status:** spesifikasi implementasi aktual, 2 Desember 2026.  
**Pemilik keputusan respons:** `src/answer_tool.py`.  
**Realisasi bahasa aktual:** `src/response_generator.py`, dipanggil oleh Answer Tool.  
**Bukan:** rencana menambah generator kedua, dialog template, bank dialog, Knowledge Base, atau Retrieval.

## 1. Tujuan dan batas tanggung jawab

Answer Tool menerima interpretasi semantik, konteks dialog, identitas peserta, dan fakta yang memiliki provenance. Ia:
1. menentukan apakah ujaran membutuhkan jawaban informasi;
2. mencocokkan predikat, subjek/identitas peserta, relasi, dan fakta yang tersedia;
3. menolak menebak ketika subjek/relasi/fakta tidak cukup jelas;
4. meminta klarifikasi ketika fakta yang cocok bertentangan;
5. membentuk respons dari frame semantik/konteks atau merealisasikan nilai proposisi jawaban.

Answer Tool tidak:
- melakukan tokenisasi, normalisasi, parsing, atau interpretasi semantik;
- menyimpan konteks/fakta sesi (tanggung jawab Dialog Manager);
- memuat kamus (tanggung jawab Dictionary Loader);
- mencari fakta dari internet, KB, atau Retrieval;
- memilih balasan dari template, bank dialog, skrip, atau pemetaan intent-ke-kalimat;
- membiarkan Response Generator mengambil keputusan dialog atau menambah konten semantik.

## 2. Alur runtime

```text
Masukan
  -> Chat Interface
  -> Chatbot
      -> Tokenizer
      -> Normalizer
      -> Morphological Analyzer
      -> Parser
      -> Semantic Interpreter
      -> Intent Recognition (sapaan pembuka/fragmen sosial)
      -> Dialog Manager (konteks, referen, identitas, fakta + provenance)
      -> Answer Tool
          -> bentuk_jawaban() untuk pertanyaan informasi
          -> realisasikan_proposisi() untuk jawaban faktual lengkap
          -> bentuk_respons() untuk respons berbasis frame/konteks
  -> Chat Interface menampilkan hasil
```

Chatbot adalah orkestrator. Semua keputusan respons melewati Answer Tool. Modul Response Generator adalah tahap realisasi subordinat, bukan pemilik keputusan kedua.

## 3. Kontrak pemanggilan Chatbot

API publik per giliran:

```python
hasil = chatbot.kirim(
    teks,
    variasi_realisasi=0,
    speaker_id=None,
    addressee_id=None,
    fakta_karakter=None,
)
```

- Pemanggilan lama `chatbot.kirim(teks)` tetap valid.
- `speaker_id` yang tidak diberikan memakai identitas default sesi pada konstruktor Chatbot.
- `addressee_id` boleh `None`; jika tidak diketahui, sistem tidak boleh menebak identitas lawan bicara.
- Speaker dan addressee harus berupa ID string non-kosong yang berbeda.
- `variasi_realisasi` menerima integer 0 atau 1.
- `fakta_karakter` adalah daftar fakta eksternal untuk giliran saat ini; daftar itu divalidasi Dialog Manager dan tidak otomatis disimpan lintas giliran.

## 4. Snapshot yang diterima Answer Tool

Chatbot membentuk snapshot untuk satu giliran:

```python
snapshot = {
    "turn": {
        "text": "...",
        "speaker": "participant-a",
        "addressee": "participant-b",
    },
    "semantic_interpretation": {
        "status": "lengkap",
        "makna": {...},  # frame yang sudah diperkaya Dialog Manager
    },
    "available_facts": [
        {
            "fact_id": "turn-1",
            "proposition": {...},
            "provenance": {...},
            "certainty": "dinyatakan_pembicara",
        }
    ],
    "dialog_context": {...},
}
```

`available_facts` adalah gabungan fakta percakapan yang lolos syarat Dialog Manager dan fakta eksternal tervalidasi untuk giliran aktif. Fakta percakapan dan fakta eksternal tetap dibedakan melalui provenance. Fakta eksternal tidak masuk ke `konteks["fakta"]`.

### Kontrak fakta

Setiap fakta wajib memiliki:
- `fact_id`: ID unik;
- `proposition`: struktur subjek, predikat, objek/pelengkap, dan adjunct/relasi;
- `provenance.source`: sumber eksplisit;
- `certainty`: status kepastian eksplisit.

Fakta percakapan menyimpan `speaker_id`, nomor giliran, dan teks sumber. Fakta eksternal dapat menyertakan `entity_id`, snapshot, waktu berlaku, atau metadata otoritas bila tersedia. Validasi saat ini mewajibkan ID, proposisi, sumber, dan certainty; penyaringan waktu/otoritas yang lebih rinci belum diimplementasikan.

### Kontrak identitas

- `aku/saya` → `speaker_id` pada giliran saat ini.
- `kamu/anda` → `addressee_id` pada giliran saat ini.
- Jika ID yang diperlukan tidak tersedia, pronomina tetap belum terselesaikan.
- Answer Tool mencocokkan `participant_id`, bukan menyamakan kata `aku` dan `kamu` secara leksikal.
- Pronomina orang ketiga mengikuti resolusi konservatif Dialog Manager; referen ambigu tidak dipaksakan.

## 5. API internal Answer Tool

### `bentuk_jawaban(snapshot)`

Menghasilkan proposisi jawaban terstruktur, bukan kalimat. Status utama:
- `jawaban_lengkap`: tepat satu nilai jawaban yang didukung fakta;
- `informasi_tidak_tersedia`: tidak ada fakta sah yang cocok;
- `perlu_klarifikasi`: subjek belum teridentifikasi atau beberapa fakta cocok memberikan nilai berbeda;
- `belum_dipahami`: frame, predikat, atau target relasi belum cukup dikenali;
- `bukan_kebutuhan_informasi`: frame bukan pertanyaan informasi.

Hasil membawa `proposition`, `evidence`, `unknown_slots`, `reason`, dan `realization_status`.

### `realisasikan_proposisi(hasil_jawaban)`

Hanya merealisasikan hasil berstatus `jawaban_lengkap`. Nilai respons diambil dari `proposition.nilai`; evidence dipertahankan. Status non-jawaban tidak menghasilkan ujaran karakter.

### `bentuk_respons(hasil_intent, hasil_semantik, hasil_dialog, variasi_realisasi=0)`

Membentuk respons dari frame semantik dan konteks. Intent berfungsi sebagai metadata/fungsi interaksi, bukan kunci untuk memilih kalimat template. Fragmen sosial yang belum memiliki realisasi dinamis dikenali tanpa membuat balasan siap pakai. Sapaan dibentuk dari bukti token sapaan yang benar-benar ditemukan.

### `hasilkan_respons(snapshot, hasil_intent, hasil_semantik, hasil_dialog, variasi_realisasi=0)`

Satu pintu keputusan respons:
- pertanyaan informasi → `bentuk_jawaban`; jika lengkap → `realisasikan_proposisi`; selain itu → jalur klarifikasi/abstention;
- ujaran lain → kandidat respons dipilih Answer Tool lalu direalisasikan oleh `src/response_generator.py`.

## 6. Kebijakan grounding dan abstention

1. Jawaban faktual harus memiliki fakta yang cocok pada predikat, subjek/identitas peserta, dan relasi yang ditanyakan.
2. Fakta tanpa provenance tidak digunakan.
3. Subjek pertanyaan yang tidak diketahui tidak boleh memilih fakta peserta secara acak.
4. Fakta dengan subjek kosong tidak mendukung pertanyaan tentang peserta tertentu.
5. Target pertanyaan yang tidak dikenali tidak ditebak.
6. Tidak ada fakta cocok → `informasi_tidak_tersedia`.
7. Beberapa fakta cocok dengan nilai berbeda → `perlu_klarifikasi`; evidence semua kandidat dipertahankan, proposisi jawaban tidak dibuat.
8. Fakta eksternal hanya berlaku pada giliran ketika disuplai pemanggil.
9. Klaim yang diucapkan peserta bukan otomatis fakta objektif dunia.
10. Tidak ada akses KB/Retrieval.

## 7. Batas dialog non-template

- Isi respons berasal dari frame semantik, konteks, dan fakta yang tersedia.
- Tidak ada daftar balasan siap pakai atau pemetaan intent ke kalimat karakter.
- Klarifikasi teknis boleh menyebut kekurangan makna yang terdeteksi; ini bukan balasan karakter yang diklaim alami.
- Respons sosial yang belum dapat dibentuk dari makna yang tersedia dapat ditandai dikenali tanpa respons; jangan menggantinya dengan template “sama-sama” atau balasan lain.
- Respons terhadap pernyataan/perintah masih memiliki keterbatasan: beberapa realisasi mengulang atau memparafrasakan masukan. Ini belum memenuhi sasaran percakapan karakter alami dan menjadi temuan evaluasi terbuka.

## 8. Bukti implementasi dan batas saat ini

- `src/response_generator.py` masih ada dan dipanggil dari `src/answer_tool.py`; karena itu realisasi bahasa belum berada seluruhnya di dalam file Answer Tool. Keputusan kandidat tetap dimiliki Answer Tool.
- Kontrak identitas peserta/fakta eksternal telah diuji pada skenario pergantian speaker/addressee dan fakta dunia eksternal.
- Tes unit, kontrak, regresi, dan integrasi: CI run [46806310271](https://github.com/bronagerona/NLP-Chat/actions/runs/46806310271), **437 tes lulus**.
- Replay korpus evaluasi dan skenario tambahan: CI run [46806638759](https://github.com/bronagerona/NLP-Chat/actions/runs/46806638759), **SUCCESS**.
- Evaluasi kualitatif dan batas: `docs/EVALUASI_KUALITAS_ANSWER_TOOL_V2.md`.
- Dataset kamus tetap 550 lema/12 POS; `data/kamus.json` tidak diubah.

Keterbatasan yang sudah terukur:
- korpus utama 9 sesi/22 giliran tidak memiliki jawaban faktual lengkap;
- realisasi pernyataan/perintah masih dapat mengulang masukan;
- klarifikasi token unknown belum selalu menunjuk unsur yang tepat;
- konteks topik dua klausa majemuk belum dipertahankan;
- naturalness belum memiliki anotasi independen atau skor resmi.

**Spesifikasi ini mendokumentasikan implementasi yang benar-benar ada; bukan klaim bahwa semua keterbatasan telah diselesaikan.**


## 11. Evidence relasi antargiliran

Dialog Manager menyimpan proyeksi frame relasi dari tiap giliran dalam riwayat sesi dan membandingkan giliran baru dengan giliran sebelumnya melalui `src/dialog_relation.py`. Proyeksi ini berisi status parse/semantik, tipe kalimat, lemma subjek/predikat/objek, polaritas, target pertanyaan, dan fungsi sosial; teks ujaran tidak disalin ke objek relasi.

Hasil klasifikasi membawa:
- status konservatif: `candidate_structure`, `context_dependent`, `ambiguous_structure`, `insufficient_evidence`, atau `not_parseable`;
- kandidat relasi yang sempit dan jenis evidence yang memicunya;
- tidak ada inferensi identitas pembicara dari teks atau dari statistik korpus.

Answer Tool meneruskan hasil tersebut ke `decision_basis.dialog_relation` pada Response Plan yang sama. Relasi tidak membuat jalur respons baru, tidak mengganti fakta, tidak mengubah isi/redaksi respons, dan tidak mengakses KB/Retrieval. Metadata ini menyediakan konteks evidence bagi keputusan berikutnya; dampak terhadap kualitas respons belum diklaim dan harus diukur pada evaluasi C7.

Classifier yang sama dipakai oleh evaluator bahasa alami, sehingga probe CI menguji implementasi yang benar-benar dipakai runtime. Cakupannya masih sempit: hasil probe struktural atau context-dependent bukan bukti kepastian pragmatis dan tidak memvalidasi seluruh sembilan kategori katalog.
