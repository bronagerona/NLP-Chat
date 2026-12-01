# Checklist Pengembangan NLP-Chat v2
## Peta Pengembangan Sistem NLP dan Percakapan

Dokumen ini mendampingi pekerjaan pengembangan lanjutan tanpa membuat nomor tahap baru. Lihat riwayat isi lengkap pada commit sebelumnya.

## Pekerjaan anotasi gold awal

- [ ] Susun subset anotasi gold terkurasi dari korpus percakapan yang ada, dengan satu record per giliran dan target terpisah untuk struktur sintaksis, frame semantik, konteks/rujukan, serta kriteria kesetiaan respons.
  - Kriteria: setiap label dapat ditelusuri ke teks dan konteks; fungsi sintaksis tidak disamakan dengan peran semantik; unknown/ambigu/parsial/tidak tersedia dibedakan; tidak ada teks jawaban baku; sampel positif, negatif/parsial, dan rujukan kontekstual tercakup.
  - Batas: hanya data evaluasi; jangan mengubah kamus 550 lema, Knowledge Base, kode runtime, atau korpus percakapan sumber. Anotasi harus ditandai sebagai draf sampai ditinjau.
