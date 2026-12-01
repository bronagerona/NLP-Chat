# Lexicon Admission

## Tujuan
Lexicon Admission adalah gerbang pemeriksaan untuk usulan lema baru, termasuk batch puluhan atau ratusan calon. Tool menjaga data/kamus.json tetap berisi lema dasar atau lema leksikal yang disetujui, dengan tepat satu POS per lema. Tool **tidak pernah menambahkan, menghapus, atau mengubah** isi kamus utama.

## Cara kerja batch
Satu kali GitHub Actions menjalankan seluruh daftar pada kamus/kandidat_lema.json. Tidak perlu mengirim calon satu per satu. Workflow berjalan saat file kandidat, kamus, pemeriksa, atau test berubah di push/PR ke main, dan dapat dijalankan manual melalui Actions > Lexicon Admission > Run workflow.

Workflow menghasilkan dua artefak:
- laporan_admisi.json — hasil terstruktur untuk diproses lebih lanjut.
- laporan_admisi.md — ringkasan batch dan tabel seluruh calon.
Keduanya tersedia sebagai artifact bernama laporan-lexicon-admission selama 30 hari.

## Status hasil
- **DITOLAK** — ada masalah format, POS tidak valid, atau duplikasi dengan kamus/daftar calon.
- **PERLU_TINJAUAN** — lolos pemeriksaan otomatis dasar; masih perlu penilaian linguistik.
- **DITERIMA** — tidak pernah diberikan otomatis oleh versi ini. Penerimaan memerlukan tinjauan dan persetujuan manusia.

## Pemeriksaan otomatis
1. File kandidat dan kamus harus berupa object JSON.
2. Daftar calon_lema harus berupa array dan jumlahnya cocok dengan field jumlah.
3. Setiap calon berupa satu token huruf kecil (a-z).
4. Setiap calon memiliki tepat satu POS berupa string dari 12 kategori proyek.
5. Calon tidak boleh sudah ada di kamus utama.
6. Calon tidak boleh berulang di dalam daftar yang sama.
7. Laporan menampilkan distribusi POS dan alasan status setiap lema.

Pemeriksaan otomatis tidak dapat membuktikan bahwa kata merupakan lema dasar, menetapkan POS secara linguistik hanya dari ejaan, menilai frekuensi/pemakaian, atau memastikan dampak grammar/parser. Hal tersebut memerlukan tinjauan linguistik manusia dan contoh pemakaian. Lolos otomatis bukan bukti kata layak diterima.

## Menjalankan lokal
```bash
python scripts/lexicon_admission.py
python scripts/lexicon_admission.py --output artifacts/laporan_admisi.json --markdown-output artifacts/laporan_admisi.md
python -m unittest tests.test_lexicon_admission -v
```

## Alur penerimaan
1. Siapkan calon lema dan alasan kebutuhan.
2. Jalankan batch otomatis untuk seluruh daftar.
3. Tinjau hasil batch; fokus pada lema yang ditolak atau perlu keputusan linguistik.
4. Periksa status lema dasar/lema leksikal, ejaan, makna, POS kanonis, bukti pemakaian, dan kebutuhan pengujian.
5. Tinjau dampak terhadap morfologi, grammar, parser, dan modul lain.
6. Catat keputusan manusia: diterima, ditolak, atau ditunda.
7. Minta persetujuan eksplisit sebelum mengubah kamus.
8. Setelah disetujui, lakukan perubahan kamus secara terpisah, jalankan validator dan seluruh regression test, lalu perbarui dokumentasi.

**Batas keselamatan:** workflow hanya memeriksa dan menghasilkan laporan. Ia tidak menulis ke data/kamus.json, tidak membuat kata turunan, dan tidak mengubah target jumlah kamus. Persetujuan manusia tetap wajib.
