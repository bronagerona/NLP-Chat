# Audit Pola Bahasa Belum Didukung — Tahap 18.2

Tanggal: 1 Desember 2026  
Sifat pemeriksaan: read-only terhadap kode dan kamus.  
Rujukan: `data/kamus.json`, `src/parser.py`, `src/semantic_interpreter.py`, `docs/GRAMMAR_RULES.md`, `docs/PARSER.md`, serta test parser dan semantik yang ada.

## 1. Temuan

Kamus sudah menyediakan lema tanya `apa`, `siapa`, `kapan`, `mana`, `mengapa`, `kenapa`, `bagaimana`, `berapa`, dan `bila`. Parser saat ini memiliki pola khusus untuk `siapa`, `apa`, dan `kapan`; pertanyaan dengan `mana`, `mengapa`, `kenapa`, `bagaimana`, `berapa`, serta sinonim waktu `bila` belum memiliki cakupan setara yang lengkap.

Lapisan semantik saat ini juga hanya mengenali target pertanyaan subjek, objek, waktu, dan konfirmasi. Karena itu, penambahan pola tanya baru perlu memperluas label jenis/target semantik secara eksplisit agar tidak sekadar menghasilkan parse yang tampak cocok.

## 2. Prioritas implementasi pertama

Pola berikut dipilih karena seluruh kata yang diperlukan sudah tersedia di kamus dan dapat diuji tanpa menambah lema:

| Pola | Contoh positif | Hasil yang dituju |
|---|---|---|
| Pertanyaan waktu dengan `bila` di awal | `Bila kamu datang?` | `bila` sebagai target waktu, setara dengan `kapan` |
| Pertanyaan alasan dengan `mengapa` di awal | `Mengapa kamu tidur?` | Target pertanyaan alasan; klausa inti S-P |
| Pertanyaan alasan dengan `kenapa` di awal | `Kenapa kamu tidur?` | Target pertanyaan alasan; klausa inti S-P |
| Pertanyaan cara dengan `bagaimana` di awal | `Bagaimana kamu pergi?` | Target pertanyaan cara; klausa inti S-P |
| Pertanyaan lokasi | `Di mana kamu tidur?` | Target lokasi; frasa tanya `di mana` menjadi K |
| Pertanyaan tujuan | `Ke mana kamu pergi?` | Target tujuan; frasa tanya `ke mana` menjadi K |
| Pertanyaan asal | `Dari mana kamu datang?` | Target asal; frasa tanya `dari mana` menjadi K |

Cakupan ini hanya untuk bentuk awal yang diikuti klausa sederhana S-P yang dikenali. Implementasi tidak boleh menebak atau menerima klausa tanpa predikat/subjek.

## 3. Kasus negatif dan batas dukungan

Kasus berikut harus tetap tidak memperoleh status cocok penuh:
- `Mengapa kamu?` — klausa inti tidak memiliki predikat.
- `Bila kamu?` — klausa inti tidak memiliki predikat.
- `Di mana tidur?` — subjek klausa inti tidak dinyatakan dan belum menjadi pola yang ditargetkan.
- `Kamu tidur mengapa?` — kata tanya alasan di akhir belum termasuk cakupan pertama.
- `Berapa buku?` — pertanyaan jumlah memerlukan analisis frasa nominal kuantitas yang belum tersedia; ditunda agar tidak disamakan dengan pertanyaan lokasi/cara.

Kata tanya `berapa` sengaja ditunda ke pekerjaan terpisah karena memerlukan aturan frasa nominal kuantitatif dan pemetaan target semantik jumlah. Pertanyaan dengan beberapa klausa, elipsis, inversi, dan posisi kata tanya lain juga tetap di luar cakupan pertama.

## 4. Kriteria penerimaan implementasi

1. Setiap pola positif di atas diuji melalui pipeline lengkap, bukan pemanggilan parser dengan struktur buatan.
2. Kasus negatif di atas tidak boleh berstatus `cocok` atau menghasilkan target semantik yang dipaksakan.
3. Semantic Interpreter menyatakan target pertanyaan yang spesifik: waktu, alasan, cara, lokasi, tujuan, atau asal.
4. Respons chatbot tidak boleh mengarang jawaban faktual ketika informasi yang diminta tidak tersedia.
5. Kamus 550 lema tidak diubah; tidak ada dialog template atau retrieval Knowledge Base sebagai pengganti analisis NLP.
6. Seluruh regresi lama dan test baru harus lulus GitHub Actions sebelum item implementasi dicentang.

Audit ini hanya menentukan ruang lingkup prioritas. Belum ada perubahan kode, kamus, aturan parser, atau test.


## 5. Spesifikasi pertanyaan jumlah dengan "berapa"

Ruang lingkup batch berikutnya dibatasi pada pertanyaan jumlah dengan pola **S-P-O?**, ketika verba transitif diikuti frasa objek kuantitatif:
- Positif: `Kamu punya berapa buku?`, `Dia membeli berapa roti?`
- Frasa kuantitatif memiliki bentuk `berapa + nomina`; penanda `berapa` harus langsung mendahului nomina yang dikenal.
- Target semantik ditetapkan sebagai `jumlah`; nomina tetap disimpan sebagai objek yang ditanyakan.
- Respons hanya menyatakan bahwa pertanyaan meminta informasi jumlah terkait predikat; sistem tidak menghitung atau mengarang angka.

Kasus negatif/batas:
- `Kamu punya berapa?` — nomina yang dihitung tidak disebutkan.
- `Berapa buku?` — frasa tanpa klausa/predikat belum termasuk pola ini.
- `Kamu tidur berapa buku?` — verba intransitif tidak menerima objek.
- `Kamu punya berapa bagus?` — kata setelah `berapa` bukan nomina.
- Kata tanya di awal, inversi, kuantitas dengan satuan/frasa kompleks, dan pertanyaan jumlah pada predikat nontransitif tetap di luar cakupan.

Kriteria: parser hanya menerima pola tersebut melalui pipeline lengkap; semantik mengembalikan target `jumlah` dan penanda/nomina kuantitas secara eksplisit; Chatbot menyatakan angka belum tersedia tanpa retrieval Knowledge Base atau fakta rekaan. Kamus tidak berubah.

## 6. Hasil implementasi pertanyaan jumlah

Parser kini menerima pola S-P-O berupa verba transitif diikuti `berapa + nomina`, misalnya `Kamu punya berapa buku?`. Semantic Interpreter menetapkan target `jumlah` dan menyimpan penanda serta nomina pada struktur `kuantitas`; Response Generator menyampaikan target tanpa membuat angka. Kasus tanpa nomina, tanpa klausa, nomina yang tidak sesuai POS, dan verba intransitif ditolak dari kecocokan penuh.

Pengujian unit parser, semantik, dan chatbot telah ditambahkan. GitHub Actions pada commit `62e706163aa267104798715446345fb14040f1b3`, workflow run [46610133481](https://github.com/bronagerona/NLP-Chat/actions/runs/46610133481), berstatus **completed / success**: validasi kamus lulus dan **293 test lulus, 0 gagal**. Kamus tetap 550 lema.

## 7. Hasil implementasi batch pertama

Batch pertama telah diterapkan pada `src/parser.py` dan `src/semantic_interpreter.py`:
- `bila` dikenali sebagai pertanyaan waktu.
- `mengapa` dan `kenapa` dikenali sebagai pertanyaan alasan.
- `bagaimana` dikenali sebagai pertanyaan cara.
- `di mana`, `ke mana`, dan `dari mana` dikenali sebagai pertanyaan lokasi, tujuan, dan asal.
- Semua pola mensyaratkan klausa inti S-P yang lengkap; bentuk tanpa klausa lengkap dan kata tanya di akhir tetap tidak cocok penuh.
- Response Generator menggunakan target semantik dan menyatakan informasi belum tersedia; tidak ada retrieval Knowledge Base atau jawaban faktual yang direka.

Test parser, semantic interpreter, dan chatbot menambahkan verifikasi positif-negatif serta alur ujung ke ujung. GitHub Actions untuk commit `3cf3f58b82ff5eee9fa4b9540ea9352b590f4c1a`, workflow run [46609538768](https://github.com/bronagerona/NLP-Chat/actions/runs/46609538768), berstatus **completed / success**: validasi kamus lulus dan **289 test lulus, 0 gagal**.

Pertanyaan jumlah dengan `berapa` tetap ditunda sebagai subpekerjaan tersendiri karena memerlukan analisis frasa nominal kuantitatif. Item induk Tahap 18.2 belum ditutup.
