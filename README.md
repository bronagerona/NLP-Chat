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

Kamus berada di `data/kamus.json` dan saat ini berisi 500 entri kata dengan 12 kategori POS. Setiap entri memiliki tepat satu label POS. Validasi ejaan dan cakupan kosakata masih menjadi pekerjaan lanjutan.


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
