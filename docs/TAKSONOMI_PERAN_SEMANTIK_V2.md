# Taksonomi Peran Semantik dan Aturan Pemetaan — v2

**Status:** keputusan desain butir 1.2; disepakati sebagai taksonomi awal untuk spesifikasi frame v2. Belum menjadi gold annotation final atau implementasi runtime.  
**Terkait:** checklist v2 butir 1.2; audit `AUDIT_KONTRAK_FRAME_V2.md`; rancangan `RANCANGAN_FRAME_SEMANTIK_V2.md`.

## 1. Tujuan dan prinsip

Taksonomi ini memisahkan tiga hal yang pada implementasi lama mudah tercampur:

1. **Fungsi sintaksis**: posisi/fungsi unsur dalam struktur kalimat yang ditetapkan Parser, misalnya S, P, O, Pel, K, dan A.
2. **Peran semantik**: kontribusi peserta atau keterangan terhadap makna suatu predikat/klausa yang ditafsirkan Semantic Interpreter.
3. **Rujukan wacana**: identitas entitas yang mungkin dirujuk oleh suatu mention, ditangani Dialog Manager.

Satu unsur dapat memiliki fungsi sintaksis tertentu tanpa peran semantiknya diketahui. Peran semantik tidak boleh diturunkan hanya dari label S/O/Pel/K/A.

## 2. Taksonomi yang disepakati

Label di bawah merupakan inventaris resmi awal untuk desain frame v2. Label hanya diisi bila bukti mencukupi; taksonomi ini bukan daftar yang harus selalu terisi. `theme` dan `patient` dipertahankan terpisah. `existent` dipertahankan khusus untuk konstruksi eksistensial yang teridentifikasi. `attribute`, `identity`, dan `result` dipertahankan sebagai relasi predikatif yang berbeda dari peran peserta inti.

### 2.1 Peran peserta inti (core participant roles)

| Label | Makna operasional | Contoh ilustratif | Batas penetapan |
|---|---|---|---|
| `agent` | Peserta yang secara sengaja/aktif melakukan atau mengendalikan tindakan | `Rina menulis surat.` → Rina | Jangan diberikan hanya karena unsur adalah S atau A; predikat harus mendukung tindakan/agensi |
| `experiencer` | Peserta yang mengalami persepsi, emosi, sensasi, atau keadaan mental | `Rina menyukai musik.` → Rina | Perlu sense predikat yang sesuai; jangan samakan dengan agent |
| `theme` | Entitas yang terlibat, berpindah, hadir, atau menjadi pokok keadaan tanpa penekanan perubahan akibat tindakan | `Buku itu berada di meja.` → buku | Pilih hanya bila kerangka predikat mendukung; jangan jadikan label default semua O |
| `patient` | Entitas yang terkena tindakan/perubahan atau mengalami dampak | `Rina memecahkan gelas.` → gelas | Bedakan dari theme bila perubahan/terdampak memang bagian makna predikat |
| `stimulus` | Hal yang memicu pengalaman/persepsi/emosi | `Rina menyukai musik.` → musik | Tidak otomatis semua objek verba pengalaman adalah stimulus tanpa sense yang mendukung |
| `recipient` | Penerima sesuatu atau tujuan transfer | `Rina memberi Budi buku.` → Budi | Harus ada makna transfer/penerimaan |
| `beneficiary` | Pihak yang memperoleh manfaat atau untuk siapa tindakan dilakukan | `Rina memasak untuk Budi.` → Budi | Frasa berpreposisi saja tidak cukup; harus terbaca sebagai penerima manfaat |
| `goal` | Titik/entitas tujuan gerak atau perpindahan | `Rina pergi ke Bandung.` → Bandung | Bedakan tujuan gerak dari lokasi statis atau tujuan abstrak |
| `source` | Titik/entitas asal perpindahan atau sumber | `Rina datang dari Bandung.` → Bandung | Preposisi `dari` adalah petunjuk, bukan bukti tunggal |
| `instrument` | Sarana yang digunakan untuk melakukan tindakan | `Rina memotong roti dengan pisau.` → pisau | Frasa `dengan` bisa bermakna lain; perlu konteks/predikat |
| `content` | Isi proposisional, ujaran, pikiran, atau pesan | `Rina mengatakan bahwa ia lelah.` → isi ujaran | Bedakan isi dari entitas yang menjadi tema |
| `existent` | Entitas yang dinyatakan ada/terdapat dalam konstruksi eksistensial | `Ada buku di meja.` → buku | Jangan dipaksa menjadi agent; cocok untuk pola eksistensial yang teridentifikasi |

### 2.2 Peran keterangan (oblique/adjunct roles)

| Label | Makna operasional | Contoh ilustratif | Batas penetapan |
|---|---|---|---|
| `location` | Tempat berlangsung/berada | `Rina membaca di kamar.` → kamar | Preposisi tempat dan konteks harus mendukung |
| `time` | Waktu atau rentang waktu | `Rina membaca kemarin.` → kemarin | Tidak semua numeralia/tanggal otomatis waktu |
| `manner` | Cara tindakan berlangsung | `Rina menjawab dengan tenang.` → dengan tenang | Bedakan instrumen dan cara |
| `cause` | Penyebab suatu kejadian/keadaan | `Rina terlambat karena hujan.` → hujan | Bedakan sebab dari alasan ujaran bila konteks belum jelas |
| `purpose` | Tujuan yang hendak dicapai dari tindakan | `Rina belajar untuk ujian.` → untuk ujian | Jangan disamakan dengan goal perpindahan |
| `duration` | Lama berlangsungnya kejadian | `Rina tidur selama dua jam.` → dua jam | Memerlukan penanda/deteksi durasi |
| `frequency` | Kekerapan kejadian | `Rina berlatih setiap hari.` → setiap hari | Jangan simpulkan dari satu keterangan waktu biasa |

### 2.3 Peran predikatif/pelengkap

| Label | Makna operasional | Contoh ilustratif | Batas penetapan |
|---|---|---|---|
| `attribute` | Sifat/keadaan yang dipredikasikan tentang suatu entitas | `Buku itu bagus.` → bagus sebagai atribut buku | Predikat adjektival tidak membuat S menjadi agent |
| `identity` | Identitas/kategori yang disamakan dengan subjek | `Rina adalah dokter.` → dokter | Perlu konstruksi identifikasi, bukan sekadar nomina pada Pel |
| `result` | Keadaan/hasil yang timbul dari tindakan/perubahan | `Mereka mengecat pagar merah.` → merah | Hanya bila predikat dan konstruksi mendukung makna hasil |

## 3. Relasi antara fungsi sintaksis dan peran semantik

Pemetaan berikut adalah **ruang kandidat**, bukan aturan deterministik.

| Fungsi sintaksis Parser | Peran yang mungkin | Aturan |
|---|---|---|
| S | agent, experiencer, theme, patient, existent, atau belum ditentukan | Pilih berdasarkan sense predikat, konstruksi, dan bukti; jangan default ke agent |
| O | theme, patient, stimulus, recipient, content, atau peran lain yang didukung sense | O hanya fungsi sintaksis; jangan default ke patient/theme |
| Pel | content, attribute, identity, result, atau belum ditentukan | Periksa hubungan predikat-pelengkap; verba modal/keinginan dapat membutuhkan analisis klausa pelengkap |
| K | location, time, manner, cause, purpose, duration, frequency, goal, source, instrument, beneficiary, atau belum ditentukan | Gunakan frasa lengkap, preposisi, predikat, dan konteks; jangan klasifikasi dari kata depan saja |
| A | sering kandidat agent pada pasif beragen eksplisit, tetapi dapat pula belum ditentukan | Label A tidak otomatis agent; harus didukung makna predikat |
| P | predikat/kepala klausa, bukan peran peserta | Disimpan terpisah dari argumen dan adjunct |

Satu fungsi sintaksis dapat berkorespondensi dengan peran berbeda. Sebaliknya, satu peran semantik dapat direalisasikan melalui fungsi sintaksis berbeda, misalnya agent dapat muncul sebagai S pada aktif atau A pada pasif beragen eksplisit.

## 4. Contoh pemetaan yang disarankan

| Kalimat | Fungsi sintaksis | Peran semantik yang disarankan | Catatan |
|---|---|---|---|
| `Rina menulis surat.` | Rina=S; menulis=P; surat=O | Rina=agent; surat=theme (atau patient bila sense menekankan perubahan) | Sense `menulis` perlu menetapkan pilihan yang konsisten |
| `Surat ditulis oleh Rina.` | surat=S; ditulis=P; Rina=A | surat=theme/patient; Rina=agent | Fungsi S/A tetap tersimpan |
| `Buku itu bagus.` | buku=S; bagus=P | buku=theme/carrier; bagus=attribute pada predikasi | Jangan labeli buku sebagai agent |
| `Rina menyukai musik.` | Rina=S; menyukai=P; musik=O | Rina=experiencer; musik=stimulus | Perlu sense predikat pengalaman |
| `Ada buku di meja.` | ada=P; buku=S; di meja=K | buku=existent; meja=location | Contoh yang membuktikan S bukan selalu agent |
| `Rina memberi Budi buku.` | Rina=S; memberi=P; Budi/O atau Pel sesuai Parser; buku sebagai unsur lain sesuai parse | Rina=agent; Budi=recipient; buku=theme | Jangan mengarang fungsi Parser; contoh ini memerlukan pola sintaksis yang benar-benar didukung |
| `Rina ingin tidur.` | Rina=S; ingin=P; tidur=Pel | Rina=experiencer/holder-of-desire; tidur=content/propositional complement | Perlu sense dan konstruksi pelengkap; jangan samakan Pel dengan objek |
| `Rina membaca di kamar.` | Rina=S; membaca=P; di kamar=K | Rina=agent; kamar=location | Keterangan tetap terhubung ke klausa/predikat |

Contoh di atas adalah target analisis konseptual, bukan klaim bahwa Parser saat ini sudah mengenali seluruh konstruksi tersebut.

## 5. Aturan keputusan dan ketidakpastian

1. **Jangan memetakan dari fungsi sintaksis saja.** S→agent, O→patient, Pel→content, K→location, dan A→agent tidak boleh menjadi aturan otomatis.
2. **Gunakan sense/kerangka argumen predikat jika tersedia dan terverifikasi.** Bila sense belum dipilih atau kerangka argumen belum ada, peran dapat dibiarkan null.
3. **Gunakan konstruksi sebagai bukti tambahan.** Aktif/pasif, eksistensial, kopular, pengalaman, transfer, gerak, dan klausa pelengkap dapat membatasi kandidat peran.
4. **Gunakan frasa lengkap, bukan preposisi tunggal.** Misalnya `di` sering menandai lokasi tetapi makna frasa dan predikat tetap harus diperiksa.
5. **Jangan memaksa satu label ketika ada beberapa analisis masuk akal.** Simpan status `ambigu` dan kandidat yang didukung, atau null bila kandidat belum dapat disusun.
6. **Bedakan ketiadaan bukti dari konflik bukti.** `belum_ditentukan` berarti belum cukup informasi; `ambigu` berarti ada lebih dari satu analisis yang masih layak.
7. **Jangan menambah argumen yang tidak hadir.** Kerangka leksikal boleh menyatakan argumen yang diharapkan, tetapi frame kalimat hanya mengisi mention yang benar-benar teramati atau dipulihkan secara sah.
8. **Rujukan pronominal bukan peran semantik.** Mention `dia` dapat memiliki peran tertentu dalam klausa tanpa identitas referen diketahui.
9. **Peran ditetapkan pada tingkat klausa/predikat.** Untuk kalimat majemuk, argumen setiap klausa terikat ke predikat/klausa masing-masing.
10. **Jangan menyimpulkan label dari POS.** POS membantu analisis bentuk, bukan menetapkan agent, experiencer, theme, dan seterusnya.

## 6. Representasi status minimum yang diusulkan

Untuk setiap mention/argumen/adjunct:

- `syntax_function`: fungsi Parser asal (misalnya `S`, `O`, `Pel`, `K`, `A`), atau null bila belum diketahui.
- `semantic_role`: satu label dari taksonomi atau null.
- `semantic_role_status`: `assigned`, `undetermined`, atau `ambiguous`.
- `semantic_role_candidates`: daftar kandidat hanya bila status ambiguous dan kandidat memang didukung.
- `evidence`: ringkasan bukti (sense predikat, konstruksi, frasa/preposisi, konteks terverifikasi); format final ditetapkan pada desain skema.

Nama field ini masih usulan untuk kontrak v2; belum mengubah output runtime.

## 7. Keputusan desain butir 1.2

Arahan pengguna untuk melanjutkan setelah draf dan rekomendasi ditampilkan ditafsirkan sebagai persetujuan atas pilihan desain yang direkomendasikan berikut. Keputusan ini menetapkan taksonomi awal, bukan klaim bahwa seluruh label sudah dapat dikenali oleh sistem.

1. `theme` dan `patient` **dipertahankan terpisah**. `theme` digunakan untuk entitas yang terlibat/berpindah/menjadi pokok keadaan tanpa entailment perubahan atau dampak; `patient` digunakan bila predikat menyatakan entitas terkena tindakan atau mengalami perubahan/dampak. Bila sense predikat tidak cukup membedakan keduanya, status tetap `undetermined` atau `ambiguous`, bukan dipilih berdasarkan intuisi.
2. `existent` **dipertahankan** untuk entitas yang diperkenalkan/dinyatakan ada dalam konstruksi eksistensial yang dikenali. Ini bukan label default untuk semua subjek kalimat dengan verba `ada` di luar konstruksi yang sesuai.
3. `attribute`, `identity`, dan `result` **dipertahankan sebagai relasi predikatif khusus**. `attribute` menyatakan sifat/keadaan; `identity` menyatakan identifikasi/kategori; `result` menyatakan keadaan hasil yang dipredikasikan akibat suatu peristiwa. Ketiganya tidak boleh disamakan hanya karena sama-sama muncul sebagai Pel atau predikat nonverbal.
4. Status `assigned`, `undetermined`, dan `ambiguous` **disetujui**. Untuk `ambiguous`, kandidat hanya dicatat bila masing-masing punya bukti; `undetermined` dipakai bila bukti belum cukup untuk menyusun kandidat yang dapat dipertanggungjawabkan.
5. Fungsi sintaksis S/P/O/Pel/K/A tetap disimpan terpisah. P adalah kepala predikasi, bukan peran peserta. Pemetaan membutuhkan bukti gabungan dari sense predikat yang terverifikasi, konstruksi, frasa, dan konteks; tidak ada pemetaan otomatis berdasarkan fungsi sintaksis, POS, atau preposisi tunggal.
6. Taksonomi ini menjadi dasar untuk pekerjaan 1.3–1.6. Penambahan atau penggabungan label di masa depan harus disertai bukti korpus, definisi operasional, contoh pembeda, serta kontrol negatif; tidak boleh dilakukan diam-diam saat implementasi.

**Batas pekerjaan:** keputusan ini hanya menyelesaikan desain butir 1.2. Tidak mengubah Parser, Semantic Interpreter, Dialog Manager, Response Generator, kamus, Knowledge Base, korpus, atau anotasi gold. Implementasi dan pemilihan sense tetap menunggu butir desain berikutnya.
