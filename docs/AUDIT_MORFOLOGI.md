# Audit Kamus Morfologi NLP-Chat

Tanggal: 3 Desember 2026  
Cakupan: `data/kamus_morfologi.json`, `data/kamus.json`, `src/morphological_analyzer.py`, `main.py`, dan tes Morphological Analyzer.

## Ringkasan

Audit menemukan bahwa struktur dasar file kamus morfologi cukup konsisten, tetapi data tersebut belum terhubung ke pipeline. Karena itu, jumlah 617 bentuk turunan belum berarti sistem sudah mengenali atau memberi POS berdasarkan 617 bentuk tersebut.

## Hasil pemeriksaan struktur

| Pemeriksaan | Hasil |
|---|---:|
| Lemma dalam kamus morfologi | 100 |
| Bentuk turunan | 617 |
| Lemma tidak ditemukan di kamus inti | 0 |
| POS lemma berbeda dari kamus inti | 0 |
| Bentuk turunan duplikat | 0 |
| Bentuk turunan bertabrakan dengan lemma inti | 0 |
| Record dengan field di luar skema yang dipakai | 0 |
| Lemma tanpa turunan | 0 |

Pemeriksaan di atas lolos. Kamus inti berisi 551 lemma dan tidak diubah oleh audit ini.

## Temuan penting

### 1. Kamus morfologi belum digunakan oleh pipeline — kritis

`main.py` hanya memuat `data/kamus.json` melalui Dictionary Loader v2. `src/morphological_analyzer.py` menerima mapping lemma ke POS dan membentuk kandidat dengan aturan imbuhan internal. Tidak ditemukan pemuatan atau pemakaian `data/kamus_morfologi.json` pada jalur tersebut.

Dampak:
- Daftar bentuk turunan yang dicatat di file morfologi belum menjadi sumber pengenalan kata.
- Field `pola` belum dipakai oleh Analyzer atau Generator.
- Perubahan atau penambahan bentuk dalam file morfologi tidak otomatis mengubah perilaku sistem.

### 2. POS bentuk turunan tidak diterapkan oleh Analyzer — kritis

Dari 617 bentuk turunan, 231 memiliki POS berbeda dari POS lemma induknya. Ini wajar untuk data turunan, misalnya `makan → makanan` (verba menjadi nomina) dan `kerja → bekerja` (nomina menjadi verba).

Namun Analyzer saat ini mengembalikan POS dari lemma induk, bukan POS bentuk permukaan. Akibatnya, bentuk seperti `makanan` berpotensi dikembalikan sebagai `verba`, padahal record turunannya menetapkan `nomina`. Informasi POS turunan yang sudah disimpan belum digunakan.

### 3. Aturan Analyzer tidak selalu menemukan lemma yang dimaksud — tinggi

Penelusuran statis terhadap aturan kandidat Analyzer menemukan 17 dari 617 bentuk yang tidak kembali ke lemma yang dicatat:
- 13 bentuk tidak memperoleh lemma.
- 4 bentuk berisiko diarahkan ke lemma lain yang kebetulan cocok lebih awal.

Contoh salah arah:
- `pemohon` dapat diarahkan ke `pohon`, bukan `mohon`.
- `ajakan` dapat diarahkan ke `aja`, bukan `ajak`.
- `memindahkan` dan `pemindahan` dapat diarahkan ke `indah`, bukan `pindah`.

Contoh yang tidak terurai ke lemma yang dimaksud antara lain `belajar`, `pelajar`, `pelajaran`, `bekerja`, `bepergian`, `bermula`, `permulaan`, `mati-matian`, `ketidaksetujuan`, `keikutsertaan`, `mengikutsertakan`, `diikutsertakan`, dan `terawat`.

Ini merupakan penelusuran statis yang mengikuti urutan aturan dan batas lapis pada kode saat ini; bukan hasil uji runtime satu per satu.

### 4. Beberapa bentuk turunan perlu ditinjau secara linguistik — tinggi

Contoh yang patut diperiksa sebelum dipakai sebagai data acuan:
- `tari → ditari`
- `kalah → dikalah`
- `gagal → tergagal`
- `gagal → penggagal`
- `bantu → membantukan`
- `bantu → dibantukan`
- `mau → dimaui`

Daftar ini adalah kandidat pemeriksaan, bukan perubahan otomatis. Bentuk yang tidak lazim atau tidak tepat sebaiknya tidak dipertahankan hanya demi melengkapi jumlah turunan.

### 5. Label pola belum memiliki kontrak Generator — sedang

Ditemukan banyak label pola berbeda, termasuk label khusus seperti `bel-`, `pel-`, `pel-an`, `mempe--kan`, `dipe--kan`, `ber-ke-an`, dan `ke-tidak-an`. File belum menyediakan aturan Generator yang mendefinisikan bagaimana setiap label membentuk kembali bentuk permukaan.

Label tersebut saat ini hanya metadata. Jangan menganggapnya sudah dapat dipakai untuk menghasilkan kata sampai ada kontrak dan pengujian Generator.

## Pemeriksaan CI

Commit data terakhir sebelum dokumen audit ini, `7c67f07965d68ffd7b6e9d23e25adfe1244dd88e`, memiliki GitHub Actions berstatus sukses. Job yang berjalan memvalidasi kamus inti, unit test umum, dan evaluasi Answer Tool. Workflow tersebut belum memvalidasi struktur atau perilaku `kamus_morfologi.json`; jadi status CI hijau bukan bukti bahwa 617 bentuk turunan telah teruji.

## Keputusan dan tindak lanjut

1. Jangan menambah batch lemma baru sebelum temuan kualitas dan integrasi ini ditangani.
2. Buat validator khusus kamus morfologi untuk struktur, satu POS per bentuk, kecocokan lemma inti, dan duplikasi.
3. Periksa ulang bentuk-bentuk turunan yang ditandai; jangan mengubah kamus inti atau menambah lemma inti tanpa persetujuan.
4. Tetapkan pemetaan permukaan → lemma → POS turunan sebagai sumber data Analyzer, agar POS bentuk permukaan tidak diwarisi begitu saja dari lemma.
5. Setelah Analyzer memakai data tersebut, tambahkan tes regresi untuk seluruh bentuk turunan dan kasus salah arah.
6. Rancang Generator setelah kontrak label pola disepakati dan dapat diuji bolak-balik dengan bentuk permukaan yang sama.

## Batas perubahan audit

Audit ini hanya mencatat temuan. Tidak ada perubahan pada `data/kamus.json`, `data/kamus_morfologi.json`, Analyzer, atau Generator.
