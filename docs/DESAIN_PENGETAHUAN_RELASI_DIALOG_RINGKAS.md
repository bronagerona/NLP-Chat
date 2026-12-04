# Desain Pengetahuan Relasi Dialog Ringkas

## Tujuan

C4 menetapkan bentuk representasi abstrak agar pola hubungan antargiliran dapat diuji secara terpisah dari korpus. Representasi ini bukan bank dialog, bukan kamus, bukan daftar respons, dan belum menjadi pengetahuan runtime Joni.

## Artefak

- Skema: `data/dialog/skema_pengetahuan_relasi.json`.
- Katalog awal: `data/dialog/pengetahuan_relasi_dialog.json`.

Katalog memuat definisi abstrak untuk answering, responding, correcting, refusing, confirming, topic_continuation, acknowledging, denying, dan clarification_request. Setiap definisi menyatakan fungsi relasi, peran giliran pertama/kedua, persyaratan semantik, jenis bukti pendukung, bukti penyangkal, relasi yang berpotensi tertukar, dan kebijakan keputusan.

## Prinsip representasi

1. **Relasi, bukan redaksi.** Tidak ada kutipan ujaran, contoh kalimat korpus, kalimat balasan, atau pasangan input-output.
2. **Makna sebelum sinyal.** Penanda permukaan hanya dapat memunculkan kandidat. Dukungan relasi memerlukan kesesuaian tindakan wacana, referen, proposisi, slot, atau cakupan negasi yang relevan.
3. **Bukti berlawanan ikut dihitung.** Ketidakcocokan slot/referen, negasi di klausa yang tidak terkait, atau pergeseran topik dapat menggugurkan hipotesis.
4. **Ambiguitas dipertahankan.** Relasi yang berdekatan tidak dipaksa menjadi satu label; sistem harus dapat menahan keputusan.
5. **Identitas pembicara tidak diasumsikan.** Bila relasi membutuhkan perspektif pembicara, identitas harus tersedia dari sumber yang dapat dipercaya; delimiter korpus tidak cukup.
6. **Tidak menghasilkan respons.** Pengetahuan hanya menggambarkan hubungan semantik-pragmatik antargiliran. Ia tidak memuat tujuan respons karakter atau kalimat realisasi.
7. **Belum runtime.** Kedua artefak menandai `runtime_use:false`; integrasi hanya boleh dipertimbangkan setelah C5.

## Perbedaan dari hasil ekstraksi korpus

Ekstraksi C2–C3 menghasilkan hipotesis berdasarkan fitur permukaan. Katalog C4 adalah definisi konseptual yang disusun untuk membuat evaluasi dan implementasi terarah. Katalog ini **tidak** berarti 95.043 pasangan telah dipahami secara semantik, tidak mengubah kandidat menjadi label gold, dan tidak mengklaim aturan ini telah dipelajari atau divalidasi dari korpus.

## Alur keputusan yang dituju

1. Bentuk representasi makna Turn 1 dan Turn 2.
2. Tentukan tindakan wacana dan referen yang tersedia.
3. Cocokkan persyaratan semantik relasi, bukan sekadar kata yang sama.
4. Periksa bukti pendukung dan bukti penyangkal.
5. Jika lebih dari satu relasi masih masuk akal, pertahankan beberapa hipotesis/ambiguitas.
6. Jika persyaratan atau bukti tidak cukup, hasilkan unknown/abstain.
7. Simpan provenance dan status validasi; jangan membangkitkan kalimat jawaban.

Ini adalah alur konseptual C4, bukan klaim bahwa pipeline runtime tersebut sudah dibuat.

## Batas validasi

Semua sembilan relasi berstatus `designed_not_empirically_validated`. C5 harus menguji kasus positif, negatif, ambigu, dan tanpa bukti pada skenario yang tidak dipakai untuk menyusun definisi. Ukuran keberhasilan adalah ketepatan membedakan relasi dan kemampuan abstain, bukan kemiripan redaksi dengan korpus.

## Batas ukuran dan privasi

Katalog dan skema bersifat kecil, tidak mengandung teks dialog, dan tidak menyimpan korpus mentah. Keluaran lokal tetap berada di satu folder kerja dan harus tunduk pada batas keras 100 MB. Artefak GitHub ini adalah definisi struktur, bukan salinan data korpus lokal.
