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
- [Contoh kalimat kamus](docs/CONTOH_KALIMAT.md) — contoh penggunaan kata dan status cakupan 500 entri.
- [Checklist pengembangan](docs/CHECKLIST.md) — status seluruh pekerjaan proyek.
