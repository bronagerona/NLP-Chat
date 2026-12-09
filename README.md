# NLP-Chat

**NLP-Chat adalah mesin pemahaman bahasa dan percakapan Bahasa Indonesia berbasis NLP deterministik.** Proyek ini dikembangkan untuk menjadi kecerdasan percakapan karakter dalam game simulasi kehidupan.

NLP-Chat bukan model bahasa besar dan tidak menggunakan LLM, Gemma, GRU, jaringan saraf, model student, atau bank jawaban dialog. Sistem membentuk respons dari hasil analisis bahasa, makna, fakta, dan konteks yang tersedia.

## Arah proyek

NLP-Chat berfokus pada:

- Memahami bahasa Indonesia sehari-hari.
- Menganalisis kata, morfologi, struktur kalimat, dan makna.
- Menjaga konteks percakapan antar-giliran.
- Menentukan jawaban berdasarkan fakta dan bukti yang tersedia.
- Menyusun respons secara komposisional, bukan mengambil kalimat dari template atau korpus dialog.
- Menyediakan pengujian yang dapat ditelusuri dan direproduksi.

## Arsitektur runtime

Alur utama:

`Input → Tokenisasi dan Normalisasi → Analisis Leksikal/Morfologi → Parser → Semantic Interpreter → Dialog Context → Answer Tool → Response Generator`

Komponen utama:

- `data/kamus.json`: sumber pengetahuan leksikal dan morfologi.
- `src/parser.py`: analisis struktur kalimat.
- `src/semantic_interpreter.py`: pemetaan struktur menjadi representasi makna.
- `src/dialog_manager.py`: pengelolaan konteks, referen, fakta, dan riwayat giliran; bukan pemilih template.
- `src/answer_tool.py`: penalaran dan pemilihan tindakan respons berdasarkan bukti.
- `src/response_plan.py`: kontrak semantik untuk rencana respons.
- `src/response_generator.py`: realisasi bahasa dari struktur semantik.

Katalog relasi pada `data/dialog/pengetahuan_relasi_dialog.json` hanya mendeskripsikan jenis hubungan antargiliran dan kebijakan abstraknya. Katalog ini bukan korpus percakapan, bukan kamus jawaban, dan tidak menyimpan kalimat respons.

## Batas arsitektur

- Tidak ada LLM, Gemma, GRU, jaringan saraf, atau model student.
- Tidak ada generator neural atau retriever contoh dialog.
- Tidak ada dialog template, bank kalimat jawaban, maupun pencarian jawaban dari korpus percakapan.
- Tidak ada ketergantungan atau integrasi runtime dengan proyek pembelajaran dialog lain.
- Contoh percakapan di direktori pengujian adalah fixture evaluasi, bukan sumber jawaban runtime.

## Pengembangan dan pengujian

Jalankan pengujian dari root repositori:

```bash
python -m unittest discover -s tests -v
python scripts/validate_kamus.py
python scripts/evaluate_answer_tool.py
```

Untuk mencoba antarmuka terminal:

```bash
python -m src.chat_interface
```

NLP-Chat dikembangkan secara bertahap. Hasil pengujian harus dipakai untuk menemukan batas kemampuan dan memperbaiki komponen linguistik; kelulusan tes tidak berarti sistem sudah memahami semua bentuk percakapan.

## Dokumen

- [Audit alur respons](docs/AUDIT_ALUR_RESPONS.md)
- [Audit Answer Tool](docs/AUDIT_ANSWER_TOOL_TAHAP_A.md)
- [Audit cakupan pipeline](docs/AUDIT_CAKUPAN_PIPELINE.md)
- [Panduan uji Termux](docs/PANDUAN_UJI_TERMUX_V2.md)
- [Grammar Rules](docs/GRAMMAR_RULES.md)
- [Parser](docs/PARSER.md)
- [Semantic Interpreter](docs/SEMANTIC_INTERPRETER.md)
- [Response Generator](docs/RESPONSE_GENERATOR.md)

Dokumen evaluasi dan checklist versi lama dapat memuat riwayat eksperimen yang sudah tidak menjadi bagian dari runtime aktif. Jika isinya bertentangan dengan batas arsitektur di README ini, batas arsitektur dan kode runtime saat ini yang menjadi acuan.
