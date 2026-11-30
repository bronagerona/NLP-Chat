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
