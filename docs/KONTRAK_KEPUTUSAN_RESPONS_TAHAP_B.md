# Kontrak Keputusan Respons Joni — Tahap B

**Status:** spesifikasi rancangan untuk pengembangan berikutnya.  
**Cakupan:** kontrak antara Answer Tool dan realisasi bahasa.  
**Larangan:** dokumen ini tidak menetapkan kalimat jawaban, dialog template, atau bank respons.

## 1. Pembagian tanggung jawab

### Answer Tool — pemilik keputusan

Answer Tool bertanggung jawab menentukan:
- tujuan komunikatif giliran;
- tindak tutur;
- kontribusi yang relevan terhadap percakapan;
- posisi/sikap hanya jika didukung persona atau fakta;
- peserta yang menjadi sumber dan sasaran ujaran;
- konten semantik yang hendak disampaikan;
- bukti dan batas pengetahuan;
- alasan ketika sistem perlu bertanya, abstain, atau tidak menambahkan konten.

### Realisasi bahasa — penyusun bentuk

Realisasi bahasa hanya bertanggung jawab:
- menyusun struktur semantik menjadi frasa/klausa;
- menerapkan urutan konstituen, kesesuaian, negasi, modalitas, aspek, dan relasi klausa;
- mengatur pronomina berdasarkan identitas peserta yang sudah diputuskan;
- menghasilkan bentuk gramatikal yang setia pada konten.

Realisasi bahasa tidak boleh:
- memilih tujuan percakapan;
- menambah fakta atau sikap;
- mengubah jawaban menjadi pertanyaan lanjutan atas inisiatifnya sendiri;
- mengisi konten yang tidak disediakan;
- memilih kalimat karakter dari daftar template.

## 2. Bentuk kontrak yang dituju

Response Plan tetap berupa data terstruktur, bukan kalimat akhir. Kontrak konseptual memiliki kelompok berikut:

| Kelompok | Isi | Sumber keputusan |
|---|---|---|
| `goal` | Tujuan komunikatif giliran | Answer Tool |
| `speech_act` | Jenis tindak tutur | Answer Tool |
| `contribution` | Peran kontribusi pada percakapan | Answer Tool |
| `stance` | Sikap/posisi yang dinyatakan, bila ada | Persona + fakta + konteks |
| `participants` | Penutur dan sasaran ujaran | Identitas dialog |
| `content` | Frame/proposisi/pertanyaan semantik | Semantic Interpreter + Answer Tool |
| `grounding` | Evidence, provenance, dan status dukungan | Basis fakta |
| `constraints` | Hal yang tidak boleh diasumsikan atau direalisasikan | Persona + status pengetahuan |
| `realization` | Fitur gramatikal yang diperlukan | Semantik + aturan bahasa |

Kelompok tersebut adalah kontrak data, bukan katalog jawaban. Nilai yang tidak diketahui harus tetap tidak diketahui; jangan mengisinya dengan tebakan.

## 3. Jenis kontribusi percakapan

Kontribusi menjelaskan *apa fungsi isi respons terhadap giliran sebelumnya*, bukan bentuk kalimatnya. Kategori awal yang perlu didukung:

- `provide_requested_information`: memberi nilai yang diminta dengan evidence.
- `add_relevant_information`: menambahkan fakta relevan yang memang diketahui.
- `acknowledge_content`: menunjukkan bahwa isi ujaran dipahami tanpa mengklaim setuju.
- `express_grounded_stance`: menyampaikan sikap persona yang memiliki dasar eksplisit.
- `request_missing_information`: meminta unsur yang diperlukan tetapi belum tersedia.
- `decline_unsupported_claim`: tidak menyatakan hal yang tidak didukung.
- `continue_shared_topic`: melanjutkan topik dengan kontribusi yang memiliki relevansi semantik.
- `no_lexical_contribution`: tidak ada konten leksikal yang dapat dibenarkan pada giliran itu.

Kategori ini tidak otomatis menentukan redaksi. Satu kontribusi dapat direalisasikan dengan beragam struktur gramatikal sesuai konteks.

## 4. Grounding dan batas klaim

Setiap konten deklaratif yang menyatakan fakta harus memiliki salah satu dasar:
- fakta percakapan dengan provenance;
- fakta persona yang didefinisikan secara eksplisit;
- fakta eksternal yang disediakan oleh sumber tepercaya dan ditandai asalnya.

Pernyataan sikap tidak boleh disamakan dengan fakta objektif. Jika Joni belum memiliki preferensi atau posisi yang ditetapkan, Answer Tool tidak boleh menciptakannya hanya agar percakapan terasa hidup.

Status grounding minimum:
- `supported`: semua klaim faktual memiliki evidence;
- `partially_supported`: hanya sebagian konten didukung; konten tak didukung harus dipisahkan atau dihilangkan;
- `unsupported`: tidak ada dasar yang cukup;
- `not_applicable`: konten bukan klaim faktual, misalnya pertanyaan murni.

## 5. Peserta dan sudut pandang

Kontrak perlu membedakan:
- `speaker`: siapa yang akan mengucapkan respons;
- `addressee`: siapa yang dituju;
- `referents`: peserta/entitas yang disebut dalam konten.

Perubahan pronomina seperti `kamu` menjadi `aku` hanya boleh terjadi jika identitas peserta memastikan sudut pandang itu. Realisasi bahasa tidak boleh menebak identitas.

## 6. Aturan abstensi dan klarifikasi

- Jika konten yang diminta tidak memiliki evidence, Answer Tool memilih abstensi atau meminta informasi yang benar-benar hilang.
- Jika ada beberapa fakta yang bertentangan, jangan memilih salah satunya secara acak.
- Jika Semantic Interpreter hanya memahami sebagian frame, identifikasi slot yang belum tersedia.
- Jika tidak ada kontribusi yang relevan dan dapat dibenarkan, jangan memaksakan balasan substantif.
- Klarifikasi harus mengacu pada slot/unsur yang benar-benar belum dipahami; jangan menyalahkan unsur yang sudah dikenali.

## 7. Evaluasi kontrak

Evaluasi harus memisahkan dimensi:
1. **Decision correctness:** apakah tujuan dan kontribusi tepat?
2. **Semantic fidelity:** apakah konten mempertahankan makna yang diputuskan?
3. **Grounding:** apakah klaim memiliki evidence dan provenance?
4. **Participant fidelity:** apakah sudut pandang dan rujukan peserta tepat?
5. **Realization quality:** apakah bentuk bahasa gramatikal dan wajar?
6. **Non-template behavior:** apakah variasi berasal dari struktur semantik dan tata bahasa, bukan pemilihan kalimat siap pakai?

Jangan menggabungkan seluruh dimensi menjadi satu skor tanpa pelaporan terpisah.

## 8. Tahapan implementasi

1. Selaraskan dokumentasi arsitektur dengan implementasi yang benar-benar ada.
2. Tambahkan metadata kontrak hanya ketika sumber nilainya sudah tersedia di kandidat Answer Tool.
3. Uji kontrak pada kasus fakta, pernyataan, pertanyaan, permintaan, koreksi, penolakan, elipsis, dan pergantian peserta.
4. Setelah kontrak stabil, kembangkan realisasi komposisional secara bertahap.
5. Jangan menghapus jalur realisasi lama sebelum pengganti umum lulus regresi.

## 9. Batas yang tetap berlaku

- Tidak membuat dialog template atau kalimat karakter siap pakai.
- Tidak menganggap corpus kandidat sebagai kebenaran semantik.
- Tidak menambahkan model neural ke runtime.
- Tidak mengubah kamus untuk menyelesaikan masalah keputusan dialog.
- Tidak menyimpan teks korpus mentah di repository.
- Seluruh keluaran pembelajaran tetap di bawah 100 MB; target data utama maksimal 90 MiB.

## 10. Status

Ini adalah spesifikasi kontrak yang dituju, bukan klaim bahwa seluruh field sudah diimplementasikan. Implementasi harus mengikuti sumber data yang benar-benar tersedia. Field tanpa dasar tidak boleh diisi dengan nilai rekaan.


## Metadata kontribusi pada implementasi awal

Implementasi awal kini menambahkan `contribution` dan `decision_basis` pada kandidat dan Response Plan. Metadata ini membedakan jawaban berbukti, informasi kontekstual berbukti, pengakuan, kelanjutan topik, penanganan kekosongan informasi, respons instruksi, dan realisasi yang hanya mengulang makna frame masukan. `decision_basis.evidence_ids` membawa ID bukti yang memang disediakan kandidat.

Khusus `repeat_or_restate_input_meaning`, metadata menyatakan bahwa dasar respons hanya frame semantik saat ini. Ini **bukan** bukti bahwa respons tersebut relevan dan bukan berarti perilakunya sudah dihapus. Tahap berikutnya harus menggunakan metadata ini untuk mengembangkan keputusan kontribusi tanpa mengarang konten atau mematikan jawaban faktual yang sudah benar.


### Pemilihan kandidat berdasarkan kontribusi

Pemilihan kandidat kini menggunakan urutan bertingkat: (1) kesesuaian tujuan dan peran percakapan, (2) jenis kontribusi, lalu (3) jumlah ID bukti yang tersedia. Kandidat yang hanya mengulang frame masukan ditempatkan di bawah kandidat yang menjawab, menambah informasi berbukti, atau melanjutkan topik. Pengacakan hanya berlaku bila ketiganya setara.

Pengulangan tetap dapat dipilih bila memang satu-satunya kandidat yang tersedia. Mekanisme ini tidak membuat fakta atau kalimat baru; ia hanya memilih di antara kandidat yang sudah dibentuk Answer Tool.


### Komposisi jawaban dari beberapa fakta persona

Pada pertanyaan yang sudah memiliki jawaban negatif berbukti, Answer Tool dapat memeriksa fakta persona lain yang bertopik semantik terkait. Fakta tambahan hanya digabungkan bila identitas persona cocok, fakta dapat diubah menjadi frame lengkap, topiknya beririsan, dan tidak ditemukan konflik polaritas pada proposisi yang sama. Frame dan ID bukti dibawa bersama ke Response Plan; Response Generator hanya merealisasikan kumpulan proposisi tersebut.

Jika tidak ada fakta tambahan yang lolos, jawaban utama tetap digunakan. Mekanisme ini tidak menyimpulkan preferensi, keinginan, atau aktivitas yang tidak tercatat sebagai fakta.


### Batas pencocokan objek dan pelengkap

Pada pencarian fakta untuk pertanyaan, objek atau pelengkap yang eksplisit pada pertanyaan menjadi batas pencocokan ketika fakta juga menyimpan nilai pada slot tersebut. Jika keduanya tersedia tetapi berbeda, fakta tidak dianggap cocok. Jika fakta tidak menyimpan slot tersebut, ia masih dapat menjadi bukti umum selama batas lain cocok; sistem tidak menganggap slot yang tidak tercatat sebagai nilai yang diketahui.


### Komposisi jawaban positif persona

Pada pertanyaan yang ditujukan kepada Joni dan memiliki jawaban faktual positif, Answer Tool dapat menggabungkan beberapa fakta persona yang memiliki keterkaitan topik dengan pertanyaan. Semua fakta diubah menjadi frame semantik, sudut pandang subjek dipetakan ke orang pertama, dan setiap frame membawa bukti tersendiri. Komposisi hanya digunakan jika fakta yang menjadi dasar jawaban langsung termasuk dalam kumpulan fakta terkait dan terdapat lebih dari satu fakta yang lolos. Jika syarat ini tidak terpenuhi, jalur jawaban faktual sebelumnya dipertahankan.


### Keterkaitan fakta berdasarkan peran semantik

Pemilihan fakta persona terkait tidak lagi memakai irisan token bebas. Keterkaitan diperiksa melalui kecocokan predikat dengan predikat, objek/pelengkap sebagai unsur konten yang dapat saling berpadanan, atau relasi modal ketika tindakan pada pelengkap menjadi predikat pada fakta terpisah. Keterangan juga harus cocok pada jenis dan nilainya. Kecocokan objek/pelengkap tetap dipertahankan karena merupakan relasi semantik yang sah; kata yang sama tetapi berpindah ke peran yang tidak berhubungan tidak cukup. Aturan yang sama berlaku ketika Joni menanggapi pernyataan pengguna maupun ketika menjawab pertanyaan tentang dirinya.


### Pertanyaan kejadian lanjutan tanpa acuan eksplisit

Parser dan Answer Tool mendukung pertanyaan seperti “Apa yang aku lakukan kemudian?” ketika konteks menyimpan rantai kejadian berurutan. Penanda “kemudian” menjadi batasan untuk mengambil kejadian setelah kejadian sebelumnya dalam rantai yang sama. Pemilihan tetap dibatasi oleh urutan kejadian, giliran sumber, dan identitas pelaku; tidak mengambil tindakan dari giliran atau peserta lain. Bentuk ini melengkapi pertanyaan yang menyebut acuan secara eksplisit seperti “setelah makan” dan “sebelum mandi”.
