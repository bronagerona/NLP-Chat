# Rekap Pengujian NLP-Chat

Dokumen ini bersama `docs/CHECKLIST.md` menjadi dua catatan kerja yang diperbarui selama pengembangan: checklist untuk status pekerjaan, dan dokumen ini untuk jumlah serta hasil pengujian. **README tidak perlu diperbarui untuk pencatatan rutin tersebut.**

Dokumen ini mencatat jumlah **test method** yang ditemukan oleh `unittest`, dikelompokkan menurut tahap pengembangan yang memiliki tanggung jawab atas pengujian tersebut. Tujuannya agar setiap pengujian jelas berasal dari tahap mana, bukan sekadar menampilkan satu angka total.

## Snapshot hasil CI

| Informasi | Hasil |
|---|---|
| Tanggal verifikasi | 1 Desember 2026 |
| Commit yang diuji | `702d24ab863e7ce2d54e46bc8d16efe9b6be621b` |
| Workflow run | `46562567366` |
| Job | `validate` |
| Validasi kamus | Lulus |
| Unit test | **152 lulus** |
| Gagal | **0** |
| Status CI | **completed / success** |

Angka ini adalah jumlah test method dalam satu rangkaian test suite pada commit tersebut. Ini **bukan** penjumlahan semua pengulangan CI dari waktu ke waktu. Subtest yang berjalan melalui `subTest` merupakan beberapa kasus di dalam satu test method dan tidak dihitung sebagai test method terpisah.

## Rekap jumlah pengujian per tahap

| Tahap | Modul / tanggung jawab | File pengujian | Jumlah |
|---|---|---|---:|
| 1 — Persiapan proyek | Belum ada unit test khusus | — | 0 |
| 2 — Kamus / lexicon | Validasi isi, jumlah, POS, lema, dan konsistensi data kamus | `tests/test_validate_kamus.py` (9), `tests/test_lexicon_data.py` (18) | **27** |
| 3 — Tokenizer | Pemecahan teks menjadi token, tanda baca, angka, singkatan, dan input tidak valid | `tests/test_tokenizer.py` | **9** |
| 4 — Normalizer | Huruf kecil, variasi informal, pelestarian tanda baca dan bentuk asli | `tests/test_normalizer.py` | **10** |
| 5 — Lexical Analyzer | Pencarian lemma/POS, kata tidak dikenal, dan tanda baca | `tests/test_lexical_analyzer.py` | **9** |
| 6 — Morphological Analyzer | Imbuhan, morfofonemik, klitik, reduplikasi yang didukung, dan perlindungan lema kamus | `tests/test_morphological_analyzer.py` | **38** |
| 7 — Grammar Rules | Belum memiliki file unit test mandiri; aturan grammar diuji saat parser diimplementasikan pada Tahap 8 | Dicakup oleh `tests/test_parser.py` (tidak dihitung dua kali) | **0 khusus** |
| 8 — Parser | Pola sintaksis, fungsi S/P/O/Pel/K, negasi, pertanyaan, perintah, kalimat majemuk, valensi verba, posisi koma, dan audit seluruh daftar valensi | `tests/test_parser.py` | **50** |
| 8 — Parser (uji pipeline) | Korpus kalimat yang dijalankan dari teks melalui pipeline lengkap hingga parser | `tests/test_pipeline_corpus.py` | **3** |
| 8 — Parser (uji integrasi) | Pemeriksaan lintas modul dari tokenisasi sampai parser, termasuk lemma, unknown, tanda baca, klausa, dan kestabilan kamus | `tests/test_pipeline_integration.py` | **6** |
| 9–15 | Belum dikerjakan / belum memiliki test suite | — | 0 |
| | **TOTAL** | **9 file pengujian** | **152** |

### Ringkasan per tahap

- Tahap 1: 0
- Tahap 2: 27
- Tahap 3: 9
- Tahap 4: 10
- Tahap 5: 9
- Tahap 6: 38
- Tahap 7: 0 test method khusus
- Tahap 8: 59 (50 unit test parser + 3 test korpus pipeline + 6 test integrasi pipeline)
- Tahap 9–15: 0

**Jumlah: 27 + 9 + 10 + 9 + 38 + 59 = 152 test method.**

## Hubungan Tahap 7 dan Tahap 8

Tahap 7 menghasilkan spesifikasi aturan tata bahasa di `docs/GRAMMAR_RULES.md`, bukan modul kode yang berdiri sendiri. Karena itu belum ada file `tests/test_grammar_rules.py`. Aturan seperti pola S-P, S-P-O, negasi, pertanyaan, perintah, dan konjungsi diperiksa melalui pengujian implementasi parser di Tahap 8. Pengujian tersebut dicatat sebagai milik Tahap 8 agar tidak terjadi penghitungan ganda.

Jika kelak grammar rules dibuat menjadi modul mandiri, test khususnya dapat ditambahkan dan dicatat sebagai Tahap 7. Test yang sudah ada tidak boleh dipindahkan atau dihitung ulang tanpa perubahan nyata pada kepemilikan pengujiannya.

## Daftar file dan jumlah test method

| File | Tahap pemilik | Jumlah |
|---|---:|---:|
| `tests/test_validate_kamus.py` | 2 | 9 |
| `tests/test_lexicon_data.py` | 2 | 18 |
| `tests/test_tokenizer.py` | 3 | 9 |
| `tests/test_normalizer.py` | 4 | 10 |
| `tests/test_lexical_analyzer.py` | 5 | 9 |
| `tests/test_morphological_analyzer.py` | 6 | 38 |
| `tests/test_parser.py` | 8 | 50 |
| `tests/test_pipeline_corpus.py` | 8 | 3 |
| `tests/test_pipeline_integration.py` | 8 | 6 |
| **Total** | | **152** |

## Cara memperbarui rekap

Setiap kali test ditambah, dihapus, atau dipindahkan, perbarui hanya dokumen ini dan `docs/CHECKLIST.md` jika status pekerjaan ikut berubah. README tidak termasuk catatan rutin pengujian.

Langkah pembaruan:

1. Jalankan seluruh test suite dengan `python -m unittest discover -s tests`.
2. Hitung kembali test method `test_*` di setiap file.
3. Tetapkan tahap pemilik berdasarkan modul/tanggung jawab yang diuji.
4. Perbarui tabel per file, tabel per tahap, dan total di dokumen ini.
5. Catat commit dan hasil CI terbaru setelah workflow selesai.
6. Jangan mencatat test sebagai lulus sebelum hasil CI untuk commit terkait menunjukkan `completed / success`.

Perintah untuk menghitung test method per file secara lokal:

```bash
grep -Rho '^[[:space:]]*def test_' tests --include='test_*.py' | wc -l
```

Catatan: perintah di atas menghitung definisi test method, bukan jumlah seluruh subtest yang dieksekusi. Hasil CI tetap menjadi acuan kelulusan.
