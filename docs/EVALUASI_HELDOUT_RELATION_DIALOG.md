# Evaluasi Held-out Pengetahuan Relasi Dialog

## Tujuan

Memeriksa apakah kontrak pengetahuan relasi dapat membedakan dukungan, penolakan, ambiguitas, dan ketiadaan bukti pada struktur semantik yang tidak berasal dari korpus ekstraksi.

## Artefak

- Katalog: `data/dialog/pengetahuan_relasi_dialog.json`
- Kasus sintetis: `data/dialog/uji_relasi_heldout.json`
- Evaluator offline: `scripts/evaluate_dialog_relation_knowledge.py`
- Tes regresi: `tests/test_evaluate_dialog_relation_knowledge.py`
- CI menjalankan evaluator dengan langkah **Evaluate held-out dialog relation knowledge**.

## Cakupan kasus

| Kelompok | Jumlah | Tujuan |
|---|---:|---|
| Positif | 9 | Satu kasus untuk tiap relasi yang didefinisikan |
| Kontrol negatif | 3 | Menolak ketidakcocokan peran atau bukti penyangkal |
| Ambigu | 2 | Mempertahankan konflik antara relasi yang berdekatan |
| Tanpa bukti | 2 | Menghasilkan unknown, bukan memaksakan label |
| **Total** | **16** | |

Kasus berisi kode peran giliran dan jenis evidence, bukan ujaran atau jawaban. Kasus dibuat terpisah dari kandidat korpus sehingga tidak menyalin pasangan atau redaksi korpus.

## Kebijakan keputusan yang diuji

1. Peran Turn 1 dan Turn 2 harus cocok dengan peran yang diizinkan oleh relasi.
2. Ketidakcocokan peran atau bukti penyangkal yang relevan menghasilkan `rejected`.
3. Relasi pesaing yang tercantum pada `ambiguity_with` mempertahankan `ambiguous`.
4. Kurang dari dua jenis evidence pendukung menghasilkan `unknown`.
5. Relasi yang tidak dikenal tetap `unknown`.
6. Hanya kasus dengan peran cocok, tanpa bukti penyangkal, tanpa konflik yang ditandai, dan sedikitnya dua jenis evidence pendukung menghasilkan `supported`.

## Hasil dan batas klaim

Tes held-out dan seluruh langkah CI pada run [47347315463](https://github.com/bronagerona/NLP-Chat/actions/runs/47347315463) selesai dengan sukses. Suite memeriksa 16 kasus dan menuntut seluruh status prediksi sama dengan status harapan; satu mismatch akan menggagalkan tes/CI.

**Interpretasi:** ini adalah validasi konsistensi kontrak pada struktur semantik sintetis. Ini bukan pengukuran akurasi pemahaman bahasa alami, bukan validasi semantik pada 95.043 kandidat korpus, dan bukan bukti bahwa relasi sudah dipelajari secara empiris. Karena itu status katalog tetap `designed_not_empirically_validated` dan seluruh artefak tetap `runtime_use:false`.

Tidak ada teks dialog, kalimat respons, template, atau data korpus yang disimpan dalam kasus uji. Evaluator tidak dipanggil oleh jalur runtime chatbot.
