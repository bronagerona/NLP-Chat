# Pelatihan Joni di Google Colab

Folder ini memuat jalur eksperimen *teacher–student*. Gemma hanya dipakai saat
membuat data supervisi; runtime Joni tidak memanggil Gemma.

## Model

- Guru: `google/gemma-3-1b-it` (akses Hugging Face harus disetujui; token disimpan
  di Colab Secrets sebagai `HF_TOKEN`).
- Murid awal: `Qwen/Qwen2.5-0.5B-Instruct`. Bobot dasar kecil ini diadaptasi
  dengan LoRA dari contoh yang dihasilkan guru.
- Parser, Semantic Interpreter, dan Dialog Manager NLP-Chat tetap menjadi
  fondasi bukti dan konteks. Model murid bertugas membangun respons bahasa.

Ini eksperimen, bukan jaminan Joni langsung setara Gemma. Model Qwen adalah
fondasi awal murid; hasilnya baru layak disebut mandiri setelah lulus evaluasi
dengan Gemma benar-benar tidak aktif.

## Cara menjalankan

1. Buka Google Colab, pilih runtime GPU jika tersedia.
2. Simpan token Hugging Face sebagai Colab Secret `HF_TOKEN`; akun harus sudah
   mendapat akses Gemma 3.
3. Clone repo atau unggah `colab/train_joni.py` ke Colab.
4. Pasang dependensi:

   ```bash
   pip install -U transformers datasets accelerate peft bitsandbytes huggingface_hub
   ```

5. Letakkan korpus clean TXT yang sudah ada di Google Drive. Mount Drive di
   notebook, lalu berikan path file itu ke skrip. Skrip membaca streaming dan
   tidak mengubah atau menyalin korpus sumber.
6. Jalankan tahap teacher dan training:

   ```bash
   python colab/train_joni.py --source "/content/drive/MyDrive/clean.txt" --workdir "/content/joni-training" --max-examples 2000 --phase all
   ```

   Untuk memisahkan tahap:
   - `--phase teacher`: menghasilkan supervisi JSONL dari cuplikan korpus.
   - `--phase train`: melatih adapter murid dari JSONL yang sudah dibuat.
   - `--phase all`: menjalankan keduanya.

## Batas dan keamanan data

- Tahap teacher memerlukan akses Gemma dan umumnya GPU. Tahap training QLoRA
  memerlukan GPU CUDA dengan dukungan bitsandbytes. CPU-only dapat dipakai untuk
  persiapan/validasi data, tetapi bukan jalur realistis untuk melatih model
  0.5B dalam waktu Colab biasa.
- Output supervisi dibatasi 300 MiB. Skrip berhenti sebelum melewati batas. Batas ini berlaku untuk data supervisi JSONL di direktori kerja Colab/Drive, bukan kuota GitHub; korpus mentah dan hasil training tidak dimasukkan ke repository.
- Korpus sumber tidak disalin, tidak diubah, dan tidak dimasukkan ke GitHub.
- Contoh yang dihasilkan guru adalah data pelatihan, bukan dialog template runtime.
  Joni tetap harus menghasilkan respons secara dinamis.
- Jangan mengunggah model hasil training atau korpus ke repo. Simpan artefak di
  Google Drive/Colab; nantinya ekspor/konversi GGUF dilakukan sebagai tahap
  terpisah setelah evaluasi.
- Tahap ini belum mengubah runtime Joni untuk memakai model murid. Integrasi
  runtime baru boleh dilakukan setelah hasil model tersedia dan diuji.

## Kriteria keberhasilan

1. Data supervisi valid, beragam, dan tidak melampaui batas ukuran.
2. Murid bisa menghasilkan jawaban relevan untuk input yang tidak identik dengan
   data latihan.
3. Parser/fakta tetap menjadi sumber bukti; model tidak boleh mengarang fakta
   pribadi atau mengklaim pengalaman fisik Joni.
4. Uji dilakukan pada percakapan holdout yang tidak dipakai untuk training.
5. Uji akhir dijalankan dengan Gemma dimatikan. Jika Joni hanya berhasil saat
   Gemma aktif, eksperimen dinyatakan belum berhasil.
