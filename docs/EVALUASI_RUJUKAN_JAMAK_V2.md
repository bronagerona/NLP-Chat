# Evaluasi Rujukan Jamak, Banyak Entitas, Pergantian Topik, Koreksi, dan Elipsis — 4.3

Tanggal: 2026-12-02  
Sumber kode: `src/dialog_manager.py`, `src/parser.py`, `src/semantic_interpreter.py`, `src/chatbot.py`  
Tes: `tests/test_dialog_manager.py`, `tests/test_pipeline_integration.py`

## Ringkasan hasil

Butir 4.3 menguji apakah konteks dipakai secara konservatif: konteks lama tidak boleh menimpa kalimat lengkap/topik baru, koreksi eksplisit harus memperbarui kandidat bila hanya ada satu entitas yang dapat ditentukan, dan elipsis hanya boleh mewarisi konteks langsung yang jelas. Sistem tidak boleh memilih salah satu dari beberapa entitas/referen tanpa bukti.

### Perilaku yang sudah diuji pada Dialog Manager

- Satu entitas eksplisit pada giliran sebelumnya dapat menjadi satu `rujukan_aktif`; satu pronomina pada giliran berikutnya dapat diselesaikan dari kandidat tunggal itu.
- Dua entitas eksplisit pada satu giliran tidak menghasilkan kandidat aktif. Dua pronomina dalam satu giliran juga tidak dipasangkan otomatis ke satu referen.
- Kalimat lengkap dengan predikat baru mengganti `topik_aktif`; konteks lama tidak disertakan sebagai `konteks_terkait`.
- Entitas eksplisit baru mengganti kandidat rujukan sebelumnya. Tes unit lama menguji cabang intent `koreksi` secara langsung; tes integrasi baru membuktikan pergantian kandidat melalui kalimat lengkap yang benar-benar diproses Parser dan Semantic Interpreter.
- Pertanyaan eliptis seperti “Kenapa?” mewarisi topik/rujukan hanya dari giliran tepat sebelumnya. Giliran perantara tanpa makna memutus kesinambungan.

### Batas Parser dan Semantic Interpreter

- Struktur `Budi melihat Ani dan Siti.` tidak cocok sebagai satu pola banyak-entitas yang didukung. Parser mengembalikan status `sebagian`; Semantic Interpreter tidak boleh mengubahnya menjadi struktur lengkap.
- Dua klausa sederhana yang masing-masing didukung Parser dapat dipertahankan sebagai `hubungan_antarklausa`. Semantic Interpreter menyimpan makna setiap klausa secara bersarang.
- Dialog Manager belum menafsirkan entitas/topik dari daftar klausa bersarang tersebut. Karena itu ia tidak memilih satu entitas atau meratakan dua klausa menjadi satu kandidat/topik. Ini batas dukungan saat ini, bukan klaim bahwa rujukan lintas-klausa telah diselesaikan.
- Pengenalan penanda bahasa koreksi seperti “maksudku” atau “ralat” belum menjadi kemampuan khusus intent/parser. Yang teruji pada pipeline adalah bahwa kalimat lengkap baru dengan entitas eksplisit mengganti kandidat sebelumnya; tes unit yang memasok intent `koreksi` secara langsung hanya membuktikan perilaku Dialog Manager setelah intent/semantik tersedia.

## Tes regresi yang ditambahkan

Pada `tests/test_pipeline_integration.py`:

1. Struktur banyak entitas di luar pola yang didukung tetap parsial dan tidak menghasilkan `rujukan_aktif` atau `topik_aktif` hasil tebakan.
2. Dua klausa dengan entitas berbeda tetap menjadi dua klausa dalam makna `hubungan_antarklausa`; Dialog Manager tidak meratakannya menjadi satu referen/topik.
3. Kalimat lengkap baru dengan entitas berbeda mengganti kandidat rujukan dan topik lama.

Tes sebelumnya pada `tests/test_dialog_manager.py` tetap mencakup kandidat tunggal, dua entitas, dua pronomina, pergantian topik, koreksi pada batas Dialog Manager, elipsis, dan pemutusan konteks oleh giliran perantara.

## Verifikasi

- GitHub Actions [46706570343](https://github.com/bronagerona/NLP-Chat/actions/runs/46706570343) — completed/success; **398 tes lulus, 0 gagal**.
- Validasi kamus lulus; jumlah kamus tetap **550 lemma / 12 POS**.
- Perubahan pada evaluasi ini hanya menambah tes dan dokumentasi. Tidak ada perubahan runtime, isi kamus, jumlah lemma/POS, atau integrasi Knowledge Base/Retrieval.

## Kesimpulan dan batas klaim

Perilaku pergantian topik, pergantian kandidat oleh kalimat eksplisit baru, elipsis satu giliran, dan penolakan memilih di antara beberapa entitas telah memiliki bukti tes unit/integrasi sesuai batas masing-masing. Struktur majemuk tetap disimpan terpisah dan tidak diratakan oleh Dialog Manager, tetapi resolusi entitas lintas-klausa belum didukung. Penanda koreksi khusus juga belum dikenali sebagai intent tersendiri. Tidak ada klaim bahwa rujukan jamak atau koreksi bebas telah dipahami sepenuhnya secara end-to-end.
