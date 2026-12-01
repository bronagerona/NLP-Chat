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
