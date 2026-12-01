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
2. Subjek nominal eksplisit menjadi kandidat rujukan aktif untuk giliran berikutnya. Kandidat diperbarui pada setiap giliran, bukan disimpan tanpa batas.
3. Subjek pronominal seperti `dia` hanya dihubungkan ke subjek nominal eksplisit dari giliran sebelumnya jika tidak ada entitas nominal lain yang juga disebut sebagai objek. Jika subjek dan objek sama-sama eksplisit, kandidat rujukan dianggap ambigu dan tidak diselesaikan. Tanpa acuan tunggal yang jelas, status tetap belum ditentukan.
4. Objek pronominal tidak dipetakan otomatis ke subjek sebelumnya karena hubungan itu belum cukup aman.
5. Hanya pertanyaan eliptis tanpa predikat yang menerima `konteks_terkait` dari giliran tepat sebelumnya. Pertanyaan lengkap memakai predikatnya sendiri dan tidak ditimpa topik lama. Ini hanya konteks rujukan, bukan jawaban otomatis.
6. Status semantik `sebagian` ditandai `perlu_klarifikasi`; modul tidak membuat pertanyaan klarifikasi dalam bentuk teks.
7. Hasil semantik yang tidak tersedia tidak diubah menjadi makna tebakan.
8. Referen pronominal tidak melompati giliran tanpa subjek pendukung. Jika subjek pronominal berhasil diselesaikan, referennya diperbarui sebagai konteks giliran saat ini sehingga rantai pronomina yang jelas dapat berlanjut. Pertanyaan eliptis seperti `Kenapa?` boleh memakai topik dan referen dari giliran tepat sebelumnya. Pesan perantara memutus topik dan rujukan; pertanyaan lengkap tidak mewarisi topik lama.
9. Riwayat dibatasi 10 giliran untuk mencegah konteks tumbuh tanpa batas. Reset memulai sesi baru.

## Batas dukungan

- Konteks bersifat lokal pada sesi dan hanya bertahan selama pemanggil mempertahankan objek konteks.
- Belum ada penyimpanan permanen, multi-pengguna, resolusi pronomina jamak, atau penalaran referen kompleks.
- Jika subjek dan objek nominal sama-sama eksplisit pada giliran sebelumnya, modul mengosongkan rujukan aktif; pronomina pada giliran berikutnya dibiarkan belum ditentukan. Jika dua kandidat acuan atau hubungan semantiknya ambigu, modul tidak menebak.
- Pertanyaan lanjutan belum diubah menjadi jawaban; modul hanya melampirkan topik dan pelaku sebelumnya sebagai konteks terkait. Pertanyaan eliptis satu giliran dapat mempertahankan referen untuk konteks pertanyaan, tetapi pesan tanpa makna yang bukan pertanyaan memutus rujukan aktif.
- Response Generator belum diimplementasikan.

## Pengujian

`tests/test_dialog_manager.py` menguji konteks baru, pencatatan giliran, riwayat terbatas, penyimpanan subjek, resolusi dan non-resolusi pronomina, status klarifikasi, reset, dan validasi input.
