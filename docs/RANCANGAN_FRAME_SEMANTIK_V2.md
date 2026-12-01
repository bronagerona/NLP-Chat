# Rancangan Kontrak Frame Semantik dan Lapisan Semantik Leksikal v2
## Dokumen desain — belum menjadi spesifikasi implementasi final

**Status:** rancangan untuk ditinjau; belum diimplementasikan.  
**Cakupan:** Semantic Interpreter dan data semantik leksikal yang terpisah.  
**Batas:** tidak mengubah `data/kamus.json`, Knowledge Base, Parser, Dialog Manager, atau Response Generator pada dokumen ini.

## 1. Tujuan desain

Pipeline memerlukan representasi makna yang mempertahankan dua hal berbeda:

1. **Fungsi sintaksis:** posisi/fungsi unsur yang dihasilkan Parser, seperti S, P, O, Pel, K, dan agen pasif.
2. **Peran semantik:** kontribusi unsur terhadap peristiwa/keadaan, misalnya pelaku, pasien/tema, penerima, alat, lokasi, sumber, tujuan, atau waktu.

Keduanya tidak boleh dianggap identik. Subjek gramatikal tidak selalu pelaku semantik; objek gramatikal tidak selalu pasien. Peran semantik tidak boleh diputuskan hanya dari urutan kata atau POS.

Desain juga memisahkan:
- kamus utama yang menyimpan lema dan satu POS;
- data semantik leksikal yang menyimpan sense dan informasi semantik terverifikasi;
- Knowledge Base yang tetap terpisah dan tidak menjadi mesin jawaban percakapan lanjutan.

## 2. Kondisi kontrak saat ini

Parser menghasilkan unsur dengan informasi seperti:
- `fungsi`: S/P/O/Pel/K atau label khusus sesuai konstruksi;
- `kata`: bentuk permukaan;
- `lemma`: hasil analisis lema;
- `pos`: kategori POS.

Semantic Interpreter saat ini membentuk frame satu klausa dengan field utama:
- `jenis`, `suara`;
- `pelaku`, `predikat`, `objek`, `pelengkap`, `keterangan`;
- pada predikat: `lemma`, `kategori`, `polaritas`, `negasi`;
- untuk pertanyaan: `target_pertanyaan`, dan pada pertanyaan jumlah `kuantitas`;
- untuk perintah: `jenis_perintah`;
- untuk kalimat majemuk: `hubungan` yang berisi konjungsi, label hubungan, dan makna klausa.

Masalah desain yang ditemukan:
- unsur S langsung diberi label `pelaku`;
- unsur O langsung diberi label `objek`;
- identifikasi sense lema belum ada;
- status rujukan pronomina dan peran semantik bercampur dalam objek peran yang sama;
- aspek, waktu, modalitas, kuantifikasi, dan cakupan negasi belum memiliki kontrak menyeluruh;
- bentuk majemuk saat ini hanya mendukung relasi terbatas yang disediakan Parser.

## 3. Usulan kontrak frame semantik

### 3.1 Prinsip

- Frame harus merekam apa yang benar-benar dianalisis, bukan mengisi peran yang tidak memiliki bukti.
- Fungsi sintaksis disimpan apa adanya dari Parser.
- Peran semantik boleh bernilai belum ditentukan.
- Referensi pronominal adalah informasi wacana dan dipisahkan dari peran semantik.
- Sense lema hanya diisi bila pemilihan sense memiliki bukti yang cukup; bila lebih dari satu sense mungkin, tandai ambigu.
- Status keseluruhan tetap dapat menyatakan lengkap, sebagian, atau tidak tersedia.
- Setiap klausa memiliki struktur sendiri; relasi antarklausa menghubungkan klausa, bukan meratakannya menjadi satu predikat.

### 3.2 Bentuk konseptual

Bentuk berikut adalah rancangan struktur, bukan data runtime yang sudah berlaku:

```json
{
  "schema_version": 2,
  "status": "lengkap | sebagian | tidak_tersedia",
  "utterance": {
    "kind": "pernyataan | pertanyaan | perintah | ...",
    "target": null
  },
  "clauses": [
    {
      "clause_id": "c1",
      "relation_to_previous": null,
      "voice": "aktif | pasif | belum_diketahui",
      "predicate": {
        "lemma": [],
        "pos": ["verba"],
        "sense_id": null,
        "sense_status": "belum_ditentukan",
        "polarity": "positif | negatif | larangan | belum_diketahui",
        "negation": [],
        "modality": [],
        "aspect": [],
        "time": null
      },
      "arguments": [
        {
          "syntactic_function": "S | O | Pel | A | ...",
          "semantic_role": null,
          "semantic_role_status": "belum_ditentukan",
          "mention": {
            "surface": [],
            "lemma": [],
            "pos": []
          },
          "reference": {
            "status": "eksplisit | belum_ditentukan | terselesaikan | ambigu",
            "entity_id": null
          }
        }
      ],
      "adjuncts": [
        {
          "syntactic_function": "K",
          "semantic_role": "belum_ditentukan",
          "mention": {
            "surface": [],
            "lemma": [],
            "pos": []
          }
        }
      ]
    }
  ],
  "uncertainty": []
}
```

Nama field dan enum di atas masih dapat berubah setelah uji desain. Jangan menulis kode yang bergantung pada rancangan ini sebelum kontraknya disetujui.

### 3.3 Pemisahan tanggung jawab

| Informasi | Pemilik utama | Catatan |
|---|---|---|
| Fungsi sintaksis S/P/O/Pel/K/A | Parser | Dipertahankan tanpa diganti label semantik |
| Bentuk permukaan, lemma, POS | Analisis leksikal/morfologi dan Parser | Harus dapat ditelusuri ke token sumber |
| Sense dan kelas semantik lema | Lapisan semantik leksikal | Hanya data terverifikasi |
| Peran semantik argumen | Semantic Interpreter | Berdasarkan konstruksi + sense + bukti sintaksis |
| Rujukan pronomina/entitas | Dialog Manager | Status resolusi terpisah dari peran |
| Realisasi respons | Response Generator | Menggunakan frame dan konteks; tidak mencari template intent |
| Fungsi ujaran | Intent Recognition dan Parser | Sinyal jenis ujaran, bukan sumber isi jawaban |

## 4. Usulan skema lapisan semantik leksikal

### 4.1 Prinsip penyimpanan

- File/struktur data baru dan terpisah dari `data/kamus.json`.
- Tidak menyimpan fakta dunia nyata atau jawaban ensiklopedis.
- Satu lema dapat memiliki lebih dari satu sense.
- Setiap sense memiliki identitas stabil dan status verifikasi.
- Data yang belum diverifikasi tidak boleh digunakan untuk menetapkan peran semantik secara pasti.
- POS sense harus konsisten dengan POS lema utama; perbedaan kategori memerlukan audit, bukan koreksi diam-diam.
- Contoh pemakaian dipakai sebagai bukti linguistik, bukan template respons.

### 4.2 Bentuk konseptual

```json
{
  "schema_version": 1,
  "entries": {
    "<lemma>": {
      "pos": "<pos_yang_sama_dengan_kamus>",
      "senses": [
        {
          "sense_id": "<lemma>#<nomor>",
          "gloss": "<rumusan makna yang telah ditinjau>",
          "semantic_class": [],
          "argument_frames": [
            {
              "frame_id": "<identitas_pola>",
              "roles": [
                {
                  "role": "<peran_semantik>",
                  "required": null,
                  "syntactic_realizations": []
                }
              ]
            }
          ],
          "usage_constraints": [],
          "lexical_relations": [],
          "examples": [],
          "verification": {
            "status": "draft | reviewed | verified",
            "evidence": []
          }
        }
      ]
    }
  }
}
```

Semua nilai placeholder di atas bersifat skematis. Belum ada sense atau definisi lema yang ditambahkan melalui dokumen ini.

### 4.3 Field minimum dan field opsional

| Field | Status desain | Fungsi |
|---|---|---|
| `lemma` (key) | Wajib | Menghubungkan entri dengan lema kamus |
| `pos` | Wajib | Memastikan kecocokan POS |
| `sense_id` | Wajib per sense | Identitas stabil untuk sense |
| `gloss` | Wajib saat sense ditinjau | Rumusan makna leksikal |
| `semantic_class` | Opsional/bertahap | Kelas makna yang membantu interpretasi |
| `argument_frames` | Opsional/berbasis bukti | Kerangka peran argumen, bukan aturan parser pengganti |
| `usage_constraints` | Opsional | Batas pemakaian yang telah dibuktikan |
| `lexical_relations` | Opsional | Relasi leksikal yang memiliki dasar |
| `examples` | Disarankan | Contoh penggunaan yang mendukung sense |
| `verification` | Wajib | Status dan bukti peninjauan |

## 5. Aturan pemetaan peran semantik

1. Parser menyatakan fungsi sintaksis; Semantic Interpreter tidak boleh mengubah label S menjadi pelaku secara otomatis.
2. Pemetaan peran harus mempertimbangkan konstruksi, voice, informasi predikat/sense yang tersedia, dan unsur pendamping.
3. Bila bukti tidak cukup, `semantic_role` tetap null dengan status belum ditentukan.
4. Konstruksi pasif harus mempertahankan fungsi sintaksis pasien/subjek dan agen eksplisit secara terpisah; jangan kehilangan asal sintaksisnya setelah pemetaan.
5. Keterangan K tidak otomatis menjadi lokasi/waktu/tujuan hanya karena ada preposisi; klasifikasi harus mengikuti frasa dan konteks yang teruji.
6. Satu argumen tidak boleh diberi beberapa peran pasti tanpa representasi ambiguitas yang eksplisit.
7. Resolusi pronomina tidak menetapkan peran semantik; Dialog Manager hanya menyumbang identitas referen bila jelas.
8. Kerangka argumen leksikal adalah petunjuk/kontrak untuk sense tertentu, bukan lisensi untuk membuat unsur kalimat yang tidak ada.

## 6. Kompatibilitas dan migrasi

- Frame saat ini dianggap kontrak v1 dan tetap dipertahankan selama rancangan v2 ditinjau.
- Tidak boleh mengganti bentuk output Semantic Interpreter secara langsung sebelum inventaris seluruh pemakai frame dan test lama dilakukan.
- Rencana migrasi harus menyebut adapter atau perubahan serentak pada Dialog Manager, Response Generator, dan test.
- Setiap perubahan schema memerlukan versi eksplisit, validasi struktur, dan tes kontrak.
- Tidak boleh menyimpan dua sumber kebenaran yang dapat saling berbeda tanpa aturan sinkronisasi.
- Perubahan implementasi harus dilakukan bertahap setelah desain disetujui dan butir checklist rinci tersedia.

## 7. Rencana validasi desain

Sebelum implementasi, siapkan kasus yang menguji:

- kalimat aktif dan pasif dengan pemeliharaan fungsi sintaksis dan peran semantik;
- predikat yang subjeknya bukan pelaku;
- verba yang memiliki lebih dari satu sense;
- konstruksi yang argumennya tidak lengkap;
- keterangan yang berpotensi memiliki lebih dari satu peran;
- pronomina dengan referen tunggal, ambigu, dan tidak tersedia;
- negasi, modalitas, aspek/waktu, serta pertanyaan;
- kalimat majemuk dengan relasi yang didukung dan yang belum didukung;
- token/lemma unknown dan sense yang belum diverifikasi.

Kriteria keberhasilan desain:
- tidak ada pemetaan peran pasti tanpa bukti;
- fungsi sintaksis tetap dapat dilacak;
- ambiguitas dan ketidakpastian eksplisit;
- data semantik leksikal tidak mengubah kamus POS atau KB;
- kontrak dapat dipakai lintas modul tanpa merusak hasil uji yang sudah ada.

## 8. Keputusan yang masih terbuka

Dokumen ini belum menetapkan keputusan final untuk:
- nama dan enum field final;
- apakah frame v2 menggantikan v1 atau diperkenalkan melalui adapter;
- daftar final kelas semantik dan peran argumen;
- tingkat granularitas sense;
- sumber dan prosedur verifikasi gloss;
- format penyimpanan final (JSON atau format lain).

Keputusan tersebut harus ditetapkan setelah review desain dan contoh kasus. **Belum ada implementasi atau perubahan kamus sebagai bagian dari rancangan ini.**
