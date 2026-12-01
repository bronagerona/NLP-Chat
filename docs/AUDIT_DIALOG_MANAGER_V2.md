# Audit Dialog Manager v2

Tanggal audit: 2026-12-01  
Sumber kode: `src/dialog_manager.py`, `src/chatbot.py`  
Tes: `tests/test_dialog_manager.py`, `tests/test_chatbot.py`

## Ringkasan perilaku aktual

Dialog Manager adalah pengelola konteks per sesi. Ia tidak menghasilkan jawaban dan tidak membuat referen sendiri. Setiap objek `Chatbot` membuat konteks baru melalui `konteks_baru()`; `Chatbot.reset()` menghapus konteks sesi tersebut.

### Struktur konteks

| Field | Isi aktual |
|---|---|
| `giliran` | Nomor giliran yang bertambah satu untuk setiap pesan nonkosong yang diproses |
| `riwayat` | Maksimal 10 pesan terakhir, urut dari yang paling lama ke terbaru |
| `rujukan_aktif` | Satu kandidat entitas eksplisit dari subjek giliran yang didukung |
| `topik_aktif` | Daftar lemma predikat dari giliran terakhir yang memiliki makna |
| `intent_terakhir` | Intent dari giliran terakhir |

Setiap item riwayat hanya menyimpan `giliran`, `teks`, `intent`, dan `status_semantik`. Riwayat bukan penyimpanan frame semantik lengkap.

## Kebijakan riwayat

- Batas riwayat adalah 10 pesan, bukan 10 pasangan tanya-jawab.
- Saat giliran ke-11 dan seterusnya masuk, pesan tertua dibuang.
- Riwayat tidak dipakai sebagai mesin pencarian pengetahuan; ia hanya catatan giliran.
- Pesan kosong ditolak di `Chatbot.kirim()` sebelum Dialog Manager dipanggil, sehingga tidak menambah giliran.

## Kebijakan topik aktif

- Topik aktif diambil dari lemma predikat pada makna giliran saat ini.
- Pertanyaan eliptis dikenali ketika intent bernilai `pertanyaan` dan tidak ada predikat saat ini. Dalam kondisi ini topik/rujukan dari giliran tepat sebelumnya boleh dibawa sebagai `konteks_terkait`.
- Pertanyaan lengkap tidak mewarisi topik lama; topik diganti dengan predikat pertanyaan saat ini.
- Giliran perantara tanpa makna/predikat memutus topik aktif. Topik tidak melompati giliran.
- Jika semantik parsial, Dialog Manager memberi status `perlu_klarifikasi`; jika makna tidak tersedia, statusnya `konteks_diperbarui_tanpa_makna`.

## Kebijakan rujukan

- Subjek nominal eksplisit dapat menjadi satu `rujukan_aktif` jika tidak ada objek nominal eksplisit pada giliran yang sama.
- Subjek pronominal seperti `dia` hanya diselesaikan dari kandidat eksplisit pada giliran sebelumnya. Rantai pronomina dapat berlanjut jika rujukan sebelumnya sudah terselesaikan.
- Rujukan tidak melompati giliran perantara yang tidak mendukung kesinambungan.
- Jika subjek dan objek sama-sama eksplisit, sistem tidak memilih salah satunya sebagai rujukan aktif.
- Objek pronominal belum diselesaikan otomatis. Statusnya tetap `belum_ditentukan`.
- Jika konteks kosong atau sesi baru, pronomina tidak diberi referen.

## Batas yang diketahui

1. Resolusi rujukan masih berfokus pada subjek; objek pronominal belum didukung.
2. Pemilihan kandidat hanya aman pada kondisi subjek tunggal dan giliran sebelumnya yang langsung mendukungnya.
3. Pertanyaan eliptis hanya mengambil konteks tepat sebelumnya, bukan menelusuri banyak giliran ke belakang.
4. Topik aktif saat ini hanya berupa lemma predikat; belum ada model topik multi-entitas atau pergantian topik kompleks.
5. Riwayat 10 pesan tidak sama dengan pemahaman konteks 10 pesan. Data semantik lengkap tidak disimpan pada riwayat.

## Bukti pengujian

- `test_riwayat_dibatasi`: setelah 12 pesan, hanya giliran 3–12 yang tersimpan dan bentuk item riwayat tetap minimal.
- `test_menyelesaikan_dia_dari_subjek_sebelumnya`: subjek pronominal dapat mengambil referen eksplisit dari giliran sebelumnya.
- `test_rujukan_tidak_melompati_giliran_tanpa_makna` dan `test_topik_tidak_melompati_giliran_perantara`: giliran perantara memutus kandidat.
- `test_pertanyaan_lanjutan_mengambil_konteks_sebelumnya`: pertanyaan eliptis dapat memakai topik dan pelaku dari giliran sebelumnya.
- `test_pertanyaan_lengkap_tidak_mewarisi_topik_lama`: pertanyaan lengkap memakai topik saat ini.
- `test_objek_pronominal_tidak_ditebak`: objek pronominal tetap belum ditentukan.
- `test_sesi_chatbot_terisolasi_tanpa_kebocoran_rujukan`: objek Chatbot baru tidak mewarisi referen dari objek/sesi lain.
- Tes reset memastikan konteks kembali kosong.

## Keputusan audit

Perilaku yang ada cukup sederhana dan konsisten untuk cakupan saat ini. Belum ada perubahan runtime pada butir audit ini. Perluasan resolusi objek, rujukan jamak, banyak entitas, koreksi, dan elipsis lanjutan tetap pekerjaan butir berikutnya; jangan memperluasnya sebelum ada tes dan kriteria tersendiri.


## Addendum setelah implementasi 4.2

Aturan rujukan kini diperluas secara terbatas: satu entitas eksplisit dapat menjadi kandidat aktif baik ketika muncul sebagai subjek maupun objek. Satu pronomina (subjek atau objek) pada giliran berikutnya dapat diselesaikan dari kandidat tunggal tersebut. Dua entitas eksplisit atau dua pronomina pada satu giliran tidak dipasangkan secara otomatis. Lihat 4.2 pada checklist dan rekap untuk bukti tes/CI.
