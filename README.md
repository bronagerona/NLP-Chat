# NLP-Chat

Proyek **Rule-Based NLP Bahasa Indonesia** yang menggunakan kamus dan aturan eksplisit, bukan model bahasa besar.

## Prinsip versi awal

- Satu kata memiliki tepat satu label POS.
- Kata ambigu diberi satu POS utama yang ditetapkan sebagai aturan proyek.
- Pemrosesan dilakukan dengan aturan yang dapat dibaca dan diuji.
- Target leksikon: 500 kata umum Bahasa Indonesia.

## Alur sistem

```
Input → Tokenizer → Analisis leksikal/POS → Analisis morfologi
      → Parser & mesin aturan → Interpretasi → Respons chatbot
```

## Menjalankan

Gunakan Python 3.10 atau lebih baru:

```bash
python main.py
```

Kamus berada di `data/kamus.json` dan berisi 500 entri kata dengan 12 kategori POS. Setiap entri memiliki tepat satu label POS. Audit kamus dicatat di `docs/AUDIT_KAMUS.md`.


## Validasi kamus

Jalankan validator dari direktori utama repository:

```bash
python scripts/validate_kamus.py
```

Validator memeriksa jumlah minimal 500 entri, key JSON duplikat, format satu token per entri, huruf kecil, satu label POS yang valid, dan keterwakilan seluruh 12 kategori POS.

Untuk menjalankan unit test:

```bash
python -m unittest discover -s tests -v
```


## Tokenizer

Modul tokenizer berada di `src/tokenizer.py`. Tokenizer memisahkan kata, angka, dan tanda baca tanpa mengubah kapitalisasi asli.

Kebijakan saat ini:
- Spasi dan baris baru menjadi pemisah dan tidak ikut menjadi token.
- Tanda baca menjadi token tersendiri.
- Angka desimal sederhana seperti `12,5` dipertahankan sebagai satu token.
- Kata berhubung seperti `anak-anak` dipisah menjadi tiga token.
- Singkatan seperti `Dr.` dipisah menjadi token kata dan tanda titik.
- Normalisasi huruf kecil dilakukan pada tahap analisis leksikal/normalizer, bukan oleh tokenizer.


## Dokumentasi kamus

- [Audit kualitas kamus](docs/AUDIT_KAMUS.md) — catatan koreksi ejaan dan POS yang sudah dilakukan.
- [Checklist pengembangan](docs/CHECKLIST.md) — status seluruh pekerjaan proyek.

## Normalizer

Modul normalizer berada di `src/normalizer.py` dan dijalankan setelah tokenizer.

Kebijakan saat ini:
- Mengubah huruf menjadi lowercase.
- Menyeragamkan variasi informal negasi `nggak`, `gak`, `enggak`, dan `ga` menjadi `tidak`.
- Mempertahankan tanda baca apa adanya.
- Tidak mengubah kata lain atau menghapus imbuhan.
- Token asli tetap disimpan pada hasil analisis; token normal digunakan untuk pencarian POS.
- Spasi berlebih sudah diabaikan oleh tokenizer sehingga tidak muncul sebagai token.

Jalankan pengujian normalizer bersama seluruh unit test:

```bash
python -m unittest discover -s tests -v
```


## Lexical Analyzer

Modul lexical analyzer berada di `src/lexical_analyzer.py` dan dijalankan setelah tokenizer serta normalizer.

Kebijakan saat ini:
- Mencocokkan token normal dengan entri yang sudah ada di `data/kamus.json`.
- Mengembalikan bentuk asli, token normal, lemma untuk kecocokan langsung, dan satu POS.
- Token yang tidak ada di kamus diberi status `tidak_ditemukan` dan POS `unknown`.
- Tanda baca dibedakan dari kata biasa dengan status `bukan_kata`.
- Tidak menebak atau menghapus imbuhan. Pemetaan bentuk turunan ke lemma dasar adalah tugas Morphological Analyzer.
- Tidak menambah atau mengubah entri kamus.

Jalankan seluruh unit test:

```bash
python -m unittest discover -s tests -v
```


## Morphological Analyzer

Modul morphological analyzer berada di `src/morphological_analyzer.py` dan berjalan setelah lexical analyzer.

Cakupan implementasi awal:
- Memeriksa kata dasar terlebih dahulu; kata yang sudah ada di kamus tidak diubah.
- Mengenali prefiks yang telah ditetapkan dalam tabel aturan, termasuk variasi prefiks nasal.
- Mengenali sufiks `-kan`, `-i`, dan `-an`.
- Mengenali pola konfiks awal `ke-...-an`, `pe-...-an`, `per-...-an`, dan `ber-...-an`.
- Mencoba kombinasi prefiks dan sufiks untuk menemukan lemma.
- Memeriksa setiap kandidat terhadap kamus; tidak menebak lemma dan tidak menambahkan bentuk turunan ke kamus.
- Mengembalikan lemma, satu POS dari entri lemma, jenis analisis, dan aturan imbuhan yang cocok.
- Jika tidak ada kandidat yang cocok, token tetap berstatus `unknown`.

Batasan tahap ini:
- Reduplikasi dan variasi morfofonemik yang lebih kompleks belum didukung.
- Aturan imbuhan merupakan cakupan awal, bukan klaim bahwa seluruh morfologi Bahasa Indonesia sudah tercakup.
- Kamus tetap menjadi sumber validasi lemma dan tidak diubah oleh analyzer.

Jalankan seluruh unit test:

```bash
python -m unittest discover -s tests -v
```
