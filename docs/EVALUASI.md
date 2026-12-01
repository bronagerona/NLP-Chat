# Tahap 14 — Pengujian dan Evaluasi

## Cakupan evaluasi

Evaluasi memakai korpus terpisah dari kamus, lalu menjalankan kasus melalui pipeline aktual. Korpus tidak boleh menjadi sumber lemma atau POS.

| Area | Pemeriksaan |
|---|---|
| Struktur dasar | Pola S-P, S-P-O, S-P-K, S-P-Pel, dan S-P-O-K |
| Morfologi | Bentuk berimbuhan yang didukung |
| Bahasa informal | Variasi negasi yang sudah dipetakan normalizer |
| Negasi | Tidak dan bukan |
| Pertanyaan | Pertanyaan subjek, objek, waktu, dan ya/tidak |
| Perintah | Perintah dan larangan |
| Kalimat majemuk | Hubungan antarklausa yang sudah didukung |
| Batas cakupan | Kata di luar kamus dan salah ketik tidak ditebak |

## Aturan evaluasi

1. Hasil aktual dibandingkan dengan status, pola, dan jenis kalimat yang diharapkan.
2. Variasi informal hanya dinilai setara jika memang tercantum dalam aturan normalizer.
3. Salah ketik dan kata yang tidak dikenal tidak otomatis dikoreksi atau dipaksakan menjadi lemma lain.
4. Kalimat ambigu atau di luar cakupan harus tetap ditandai sebagian/tidak cocok sesuai kemampuan parser; jangan menaikkan status menjadi cocok tanpa bukti.
5. Setiap perubahan aturan harus disertai kasus regresi yang relevan.
6. Korpus uji berada di `tests/data/`, bukan di `data/kamus.json`.

## Test evaluasi

`tests/test_evaluation.py` memeriksa cakupan kategori korpus, kecocokan hasil aktual dengan ekspektasi, kesetaraan variasi negasi informal, penanganan salah ketik dan kata tak dikenal, serta respons chatbot untuk pertanyaan yang belum memiliki sumber pengetahuan.

## Batas evaluasi saat ini

Korpus masih berupa kumpulan kasus terkurasi dan belum mewakili seluruh variasi Bahasa Indonesia. Penilaian ambiguitas pragmatis, typo correction, dan pengetahuan faktual belum didukung. Pertanyaan faktual belum dapat dijawab sampai Knowledge Base dan retrieval tersedia.
