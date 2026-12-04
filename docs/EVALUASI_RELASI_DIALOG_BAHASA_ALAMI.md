# Uji Relasi Dialog melalui Bahasa Indonesia

## Tujuan

Menguji apakah parser dan Semantic Interpreter yang benar-benar dipakai Joni menghasilkan struktur yang dibutuhkan untuk menilai relasi antargiliran. Tahap ini mendahului integrasi pengetahuan relasi ke Answer Tool.

## Artefak

- Kasus uji sintetis: `data/dialog/uji_relasi_bahasa_alami.json`
- Evaluator offline: `scripts/evaluate_dialog_relation_natural_language.py`
- Tes: `tests/test_evaluate_dialog_relation_natural_language.py`

## Cakupan

Delapan belas pasangan ujaran sintetis menguji struktur kandidat untuk menjawab, menyangkal, mengonfirmasi, mengoreksi, melanjutkan topik, ambiguitas antara menolak dan menyangkal, serta satu kontrol negatif dengan predikat yang tidak cocok. Dua probe terima kasih membedakan konteks tindakan membantu (`bantu`) dari pernyataan tidur yang tidak memberi bukti bantuan. Empat probe tambahan menguji permintaan maaf dan perpisahan. Parser belum dapat membentuk klausa lengkap dari contoh konteks kesalahan, sehingga probe permintaan maaf itu secara jujur ditandai `not_parseable`, bukan dipaksakan menjadi `context_dependent`. Probe perpisahan dengan petunjuk kepergian menghasilkan `context_dependent`, sedangkan konteks tidak terkait menghasilkan `insufficient_evidence`. Dua probe pengakuan menguji ujaran penjelasan (`jelas`) yang diikuti pernyataan pemahaman (`paham`), beserta kontrol konteks tidak terkait. Hasil yang mungkin tetap `context_dependent` atau `insufficient_evidence`; ini bukan pengenal pragmatis umum. Tiga probe klarifikasi menguji: giliran pertama yang belum lengkap (`Aku mau.`) diikuti pertanyaan yang menanyakan pelengkap yang hilang (`Kamu mau apa?`); kontrol dengan giliran pertama yang sudah lengkap; dan kontrol pertanyaan biasa yang tidak berbagi predikat. Semua ujaran dibuat khusus untuk pengujian dan tidak disalin dari korpus sumber.

Evaluator menjalankan `parse_teks` dan `interpretasi_semantik` pada kedua giliran, lalu memeriksa kesesuaian slot semantik dasar seperti target pertanyaan, predikat, objek, pelaku, dan polaritas.

## Batas interpretasi

- Status `candidate_structure` berarti struktur parser cocok dengan pola relasi yang sedang diuji; bukan bukti final bahwa relasi pragmatis itu benar.
- Status `ambiguous_structure` mempertahankan dua kemungkinan fungsi yang belum dapat dipisahkan oleh struktur kalimat saja.
- Status `rejected_structure` menolak kandidat ketika syarat struktural tidak cocok.
- Tanggapan sosial dibedakan berdasarkan fungsi semantik, bukan disatukan sebagai satu kategori. Probe terima kasih dan perpisahan dapat diuji dengan petunjuk konteks sempit (`bantu`, `pergi`). Probe permintaan maaf masih terhambat karena klausa konteks kesalahan belum dapat diparse lengkap. Hasil `context_dependent` hanya menunjukkan kecocokan petunjuk, bukan kepastian maksud pragmatis.
- Pengakuan/pemahaman diuji terbatas pada petunjuk penjelasan (`jelas`) yang diikuti pemahaman (`paham`). Ini hanya probe sempit dan belum menjadi klasifikasi umum; makna `paham` sendiri tidak membuktikan fungsi pengakuan.
- Probe klarifikasi hanya memberi status `context_dependent` ketika giliran pertama berstatus semantik sebagian, pertanyaan berikutnya meminta pelengkap/objek yang hilang, dan predikatnya sama. Ini belum membuktikan maksud pembicara; relasi tetap memerlukan konteks dialog yang lebih luas.
- Kontrol memastikan pertanyaan biasa atau giliran pertama yang sudah lengkap tidak otomatis diberi label klarifikasi; hasilnya `insufficient_evidence`.
- Tes ini tidak mengukur kualitas kalimat jawaban dan tidak menambah dialog template.
- Evaluator tidak dipakai oleh runtime; katalog pengetahuan tetap belum tervalidasi empiris dan tidak boleh diintegrasikan hanya berdasarkan hasil ini.

