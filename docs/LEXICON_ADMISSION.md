# Lexicon Admission

## Tujuan
Lexicon Admission adalah gerbang pemeriksaan untuk usulan lema baru. Tool menjaga data/kamus.json tetap berisi lema dasar atau lema leksikal yang disetujui, dengan tepat satu POS per lema. Tool **tidak pernah menambahkan, menghapus, atau mengubah** isi kamus utama.

## Status hasil
- **DITOLAK** — ada masalah struktural, POS tidak valid, token tidak sesuai format, atau duplikasi.
- **PERLU_TINJAUAN** — pemeriksaan otomatis dasar lolos, tetapi keputusan linguistik dan kebutuhan proyek belum dapat dipastikan oleh pemeriksaan bentuk saja.
- **DITERIMA** — bukan status yang dikeluarkan otomatis pada versi ini. Penerimaan membutuhkan tinjauan dan persetujuan manusia.

## Pemeriksaan otomatis versi awal
1. File kandidat dan kamus harus berupa object JSON.
2. Daftar calon_lema harus berupa array dan jumlahnya cocok dengan field jumlah.
3. Setiap calon berupa satu token huruf kecil (a-z).
4. Setiap calon memiliki tepat satu POS berupa string dari 12 kategori proyek.
5. Calon tidak boleh sudah ada di kamus utama.
6. Calon tidak boleh berulang di dalam daftar yang sama.

Pemeriksaan bentuk token tidak cukup untuk membuktikan bahwa sebuah kata merupakan lema dasar. Tool belum dapat menilai makna, frekuensi pemakaian, kualitas sumber kebahasaan, kebutuhan pengujian, atau dampak semantik secara mandiri. Semua itu wajib ditinjau manusia. Lolos pemeriksaan otomatis bukan bukti kata layak diterima.

## Format berkas calon
Gunakan kamus/kandidat_lema.json dengan struktur:
```json
{
  "status": "calon",
  "jumlah": 1,
  "calon_lema": [{"lema": "bola", "pos": "nomina"}]
}
```
Daftar calon tetap terpisah dari data/kamus.json.

## Menjalankan
Dari root repository:
```bash
python scripts/lexicon_admission.py
python scripts/lexicon_admission.py --calon kamus/kandidat_lema.json --kamus data/kamus.json --output laporan_admisi.json
python -m unittest tests.test_lexicon_admission -v
```
Laporan menampilkan status keseluruhan dan alasan per calon. Exit code nonzero digunakan jika daftar ditolak atau file input tidak dapat dibaca.

## Alur penerimaan yang diwajibkan
1. Siapkan calon lema beserta alasan kebutuhan dan contoh pemakaian yang relevan.
2. Periksa ejaan, makna, status lema dasar/lema leksikal, dan bukti pemakaian.
3. Pastikan satu POS kanonis dan tidak ada duplikasi.
4. Tinjau kebutuhan pengujian serta dampak terhadap morfologi, grammar, parser, dan modul lain.
5. Bahas semua hasil PERLU_TINJAUAN; catat alasan menerima, menolak, atau menunda.
6. Minta persetujuan eksplisit sebelum mengubah kamus.
7. Setelah disetujui, lakukan perubahan kamus secara terpisah, jalankan validator dan seluruh regression test, lalu perbarui jumlah serta dokumentasi.

**Batas keselamatan:** Lexicon Admission tidak menulis ke data/kamus.json, tidak membuat kata turunan, dan tidak mengubah target jumlah kamus. Persetujuan manusia tetap wajib.
