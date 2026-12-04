# Uji Relasi Dialog melalui Bahasa Indonesia

## Tujuan

Menguji apakah parser dan Semantic Interpreter yang benar-benar dipakai Joni menghasilkan struktur yang dibutuhkan untuk menilai relasi antargiliran. Tahap ini mendahului integrasi pengetahuan relasi ke Answer Tool.

## Artefak

- Kasus uji sintetis: `data/dialog/uji_relasi_bahasa_alami.json`
- Evaluator offline: `scripts/evaluate_dialog_relation_natural_language.py`
- Tes: `tests/test_evaluate_dialog_relation_natural_language.py`

## Cakupan

Tujuh pasangan ujaran sintetis menguji struktur kandidat untuk menjawab, menyangkal, mengonfirmasi, mengoreksi, melanjutkan topik, ambiguitas antara menolak dan menyangkal, serta satu kontrol negatif dengan predikat yang tidak cocok. Semua ujaran dibuat khusus untuk pengujian dan tidak disalin dari korpus sumber.

Evaluator menjalankan `parse_teks` dan `interpretasi_semantik` pada kedua giliran, lalu memeriksa kesesuaian slot semantik dasar seperti target pertanyaan, predikat, objek, pelaku, dan polaritas.

## Batas interpretasi

- Status `candidate_structure` berarti struktur parser cocok dengan pola relasi yang sedang diuji; bukan bukti final bahwa relasi pragmatis itu benar.
- Status `ambiguous_structure` mempertahankan dua kemungkinan fungsi yang belum dapat dipisahkan oleh struktur kalimat saja.
- Status `rejected_structure` menolak kandidat ketika syarat struktural tidak cocok.
- Evaluasi ini belum menguji semua sembilan relasi katalog. Pengakuan, permintaan klarifikasi, dan tanggapan pragmatis memerlukan representasi tindak tutur/konteks yang lebih kaya.
- Tes ini tidak mengukur kualitas kalimat jawaban dan tidak menambah dialog template.
- Evaluator tidak dipakai oleh runtime; katalog pengetahuan tetap belum tervalidasi empiris dan tidak boleh diintegrasikan hanya berdasarkan hasil ini.

