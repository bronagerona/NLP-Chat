> **Status diperbarui:** dokumen ini adalah arsip draf desain. Spesifikasi normatif yang disetujui pada checklist 1.6 berada di [SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md](SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md). Jika ada perbedaan, spesifikasi normatif tersebut yang berlaku. Draf ini dipertahankan untuk jejak proses desain; bukan acuan implementasi aktif.\n\n# Rancangan Kontrak Frame Semantik dan Lapisan Semantik Leksikal v2
## Dokumen desain — hasil tinjauan, menunggu persetujuan sebelum implementasi

**Status:** telah ditinjau dan dirapikan sebagai usulan kontrak; belum disetujui untuk implementasi.  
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

Nama field konseptual pada contoh tetap usulan; keputusan kontrak normatif dijelaskan pada Bagian 8A. Jangan menulis kode yang bergantung pada rancangan ini sebelum kontraknya disetujui.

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


## 8A. Keputusan desain hasil tinjauan

Keputusan berikut direkomendasikan sebagai dasar spesifikasi implementasi. Ini mengurangi ambiguitas antar-modul tanpa mengunci semua detail linguistik yang belum memiliki bukti.

1. **Pisahkan tiga sumbu data:** fungsi sintaksis berasal dari Parser; peran semantik ditafsirkan Semantic Interpreter; rujukan dikelola Dialog Manager. Ketiganya tidak saling menggantikan.
2. **Satu frame memuat daftar klausa.** Setiap klausa memiliki predikat, argumen, dan adjunct sendiri. Relasi antarklausa disimpan sebagai relasi terarah yang menunjuk ID klausa, bukan hanya label hubungan yang kehilangan pasangan klausa.
3. **Argumen dan adjunct dibedakan berdasarkan analisis sintaksis**, tetapi keduanya tetap menyimpan fungsi sintaksis asal dan mention sumber. Jangan memindahkan keterangan menjadi peran semantik tanpa bukti.
4. **Peran semantik boleh kosong.** Gunakan status eksplisit seperti tertentu, belum ditentukan, atau ambigu; jangan mengisi peran default dari S/O.
5. **Rujukan tidak disamakan dengan peran.** Mention dapat eksplisit tanpa ID entitas; ID entitas hanya diisi Dialog Manager jika resolusi tunggal dan didukung konteks. Referen ambigu/tidak tersedia tetap demikian.
6. **Sense dipilih hanya jika ada bukti.** ID sense boleh kosong; status sense membedakan belum dipilih, terpilih, dan ambigu. Sense yang belum diverifikasi tidak boleh memaksa peran atau kerangka argumen.
7. **Modalitas, aspek, waktu, polaritas, dan negasi menjadi dimensi terpisah.** Nilai yang tidak dianalisis tetap tidak diketahui, bukan disimpulkan dari bentuk permukaan secara berlebihan.
8. **Skema leksikal menggunakan key lema + daftar sense dengan ID stabil.** POS harus cocok dengan data/kamus.json; validasi lintas data dilakukan otomatis. Satu lema boleh punya banyak sense.
9. **Status verifikasi harus menyimpan jejak bukti.** Minimal mencatat sumber/jenis bukti, contoh, proses peninjauan, dan status. Data berstatus draft tidak boleh dipakai sebagai pengetahuan pasti oleh runtime.
10. **Migrasi dilakukan dengan adapter v1 ke v2 terlebih dahulu.** Output v1 tetap tersedia selama pemakai lama belum dipindahkan; adapter tidak boleh mengarang field yang tidak ada di v1. Penghapusan v1 baru dipertimbangkan setelah seluruh konsumen dan tes kontrak berpindah.

### 8B. Kontrak tanggung jawab antarmodul yang direkomendasikan

| Modul | Boleh menetapkan | Tidak boleh mengambil alih |
|---|---|---|
| Parser | Fungsi sintaksis, batas frasa/klausa, relasi struktur yang didukung | Peran semantik final atau referen wacana |
| Lapisan semantik leksikal | Sense terverifikasi, kelas semantik, kerangka argumen leksikal | Struktur kalimat aktual atau fakta dunia nyata |
| Semantic Interpreter | Frame klausa, pemetaan peran berbasis bukti, polaritas/modalitas yang teranalisis, ketidakpastian | Resolusi entitas lintas giliran |
| Dialog Manager | Status konteks dan resolusi referen yang memiliki kandidat tunggal | Mengubah fungsi sintaksis atau memilih sense tanpa bukti |
| Response Generator | Realisasi isi frame dan konteks yang tersedia | Menambah argumen, referen, atau fakta yang tidak ada |

### 8C. Batas yang sengaja belum dikunci

Taksonomi final peran semantik, daftar kelas semantik, granularitas sense untuk setiap lema, dan sumber otoritatif gloss belum dapat diputuskan hanya dari audit kode. Keputusan tersebut harus diuji pada sampel korpus dan ditinjau secara linguistik. Karena itu, desain menetapkan mekanisme untuk menyimpan nilai yang belum diketahui, bukan memaksakan daftar label final terlalu dini.

## 8. Keputusan yang masih terbuka

Dokumen ini belum mengunci rincian implementasi berikut:
- persetujuan atas kontrak rekomendasi pada Bagian 8A sebelum implementasi;
- detail teknis adapter v1 ke v2 dan urutan migrasi konsumen;
- daftar final kelas semantik dan peran argumen setelah validasi korpus;
- tingkat granularitas sense untuk lema yang polisemis;
- sumber dan prosedur verifikasi gloss yang dapat diaudit;
- format penyimpanan final (JSON direkomendasikan untuk konsistensi awal, tetapi perlu validasi kebutuhan tooling).

Keputusan tersebut harus ditetapkan setelah review desain dan contoh kasus. **Belum ada implementasi atau perubahan kamus sebagai bagian dari rancangan ini.** Persetujuan desain diperlukan sebelum membuat skema runtime atau memigrasikan konsumen.
