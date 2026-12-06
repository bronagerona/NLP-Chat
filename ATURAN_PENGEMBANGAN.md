# Aturan Pengembangan Joni / NLP-Chat

Dokumen ini berisi batasan wajib selama pengembangan proyek. Aturan berlaku untuk seluruh perubahan kode, eksperimen, pengujian, dan kontribusi ke branch `main`.

## 1. Aturan penggunaan Termux

- **DILARANG menggunakan Termux untuk menulis, mengubah, membuat, menghapus, atau mengelola kode proyek.**
- Termux hanya boleh digunakan untuk **menjalankan dan menguji percakapan Joni secara langsung**.
- Termux bukan lingkungan pengembangan proyek.
- Pembuatan dan perubahan kode dilakukan melalui repositori GitHub dan alur kerja pengembangan yang sesuai.
- Pengujian otomatis, pemeriksaan kode, dan proses pembelajaran yang dapat dijalankan di GitHub Actions sebaiknya dijalankan di sana.

## 2. Larangan sistem dialog template

- **DILARANG membuat sistem percakapan yang bergantung pada dialog template**, bank kalimat siap pakai, skrip percakapan tetap, atau pemilihan jawaban berdasarkan daftar kalimat yang sudah ditentukan.
- Joni harus memproses masukan dan membentuk respons melalui kemampuan mesin NLP serta mekanisme percakapan yang dikembangkan.
- Aturan ini tidak melarang penggunaan contoh dialog sebagai data pembelajaran, evaluasi, atau pengujian.

## 3. Pengecualian untuk pembelajaran

Contoh dialog atau pasangan `Instruction/Response` boleh digunakan khusus untuk:
- bahan pembelajaran dan pembentukan memori pengetahuan dialog;
- data evaluasi dan pengujian kualitas pemahaman atau respons;
- pengujian apakah hasil pembelajaran dapat ditemukan dan digunakan dengan benar.

**Pengecualian ini bukan izin untuk mengubah contoh pembelajaran menjadi sistem template jawaban.** Data pembelajaran berfungsi sebagai sumber pengetahuan, bukan daftar respons tetap yang dipanggil sebagai pengganti proses percakapan.

## 4. Kewajiban sebelum mengubah proyek

Sebelum menambahkan fitur atau mengubah arsitektur:
1. Pastikan perubahan tidak melanggar aturan Termux dan larangan dialog template.
2. Utamakan pengujian otomatis melalui GitHub Actions.
3. Jangan menghubungkan data pembelajaran ke mesin percakapan dengan cara yang membuat Joni sekadar menyalin jawaban tetap tanpa mempertimbangkan konteks.
4. Jika suatu usulan berpotensi melanggar aturan ini, hentikan perubahan dan minta persetujuan terlebih dahulu.

Aturan ini menjadi pedoman pengembangan proyek pada branch `main`.
