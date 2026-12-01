# Dialog Manager — Tahap 11

## Tujuan

Dialog Manager mengelola konteks percakapan per sesi, menghitung giliran, menyimpan riwayat terbatas, dan menghubungkan rujukan pronominal sederhana bila acuannya jelas. Modul ini tidak menghasilkan kalimat balasan; itu tugas Response Generator pada Tahap 12.

## Antarmuka

- `konteks_baru()`: membuat konteks kosong untuk sesi baru.
- `kelola_dialog(konteks, teks, hasil_semantik=None, intent=None)`: memproses satu giliran dan mengembalikan konteks baru beserta status dialog dan frame makna yang telah diperkaya.
- `reset_konteks(konteks=None)`: menghapus konteks sesi dan mengembalikan konteks kosong.

Konteks menyimpan nomor giliran, maksimal 10 pesan terakhir, rujukan nominal aktif, topik predikat terakhir, dan intent terakhir. Fungsi mengembalikan konteks baru sehingga pemanggil dapat menyimpan atau membuangnya secara eksplisit.

## Aturan konteks

1. Giliran bertambah satu untuk setiap pesan yang diproses, termasuk pesan tanpa hasil semantik.
2. Subjek nominal eksplisit menjadi kandidat rujukan aktif untuk giliran berikutnya.
3. Subjek pronominal seperti `dia` hanya dihubungkan ke subjek nominal eksplisit dari giliran sebelumnya. Tanpa acuan, status tetap belum ditentukan.
4. Objek pronominal tidak dipetakan otomatis ke subjek sebelumnya karena hubungan itu belum cukup aman.
5. Status semantik `sebagian` ditandai `perlu_klarifikasi`; modul tidak membuat pertanyaan klarifikasi dalam bentuk teks.
6. Hasil semantik yang tidak tersedia tidak diubah menjadi makna tebakan.
7. Riwayat dibatasi 10 giliran untuk mencegah konteks tumbuh tanpa batas. Reset memulai sesi baru.

## Batas dukungan

- Konteks bersifat lokal pada sesi dan hanya bertahan selama pemanggil mempertahankan objek konteks.
- Belum ada penyimpanan permanen, multi-pengguna, resolusi pronomina jamak, atau penalaran referen kompleks.
- Jika dua kandidat acuan atau hubungan semantiknya ambigu, modul tidak menebak.
- Pertanyaan lanjutan belum diubah menjadi jawaban; modul hanya menyediakan topik dan konteks yang tersedia.
- Response Generator belum diimplementasikan.

## Pengujian

`tests/test_dialog_manager.py` menguji konteks baru, pencatatan giliran, riwayat terbatas, penyimpanan subjek, resolusi dan non-resolusi pronomina, status klarifikasi, reset, dan validasi input.
