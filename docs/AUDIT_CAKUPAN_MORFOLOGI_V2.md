# Audit Cakupan Morphological Analyzer V2 — 6.2.4

Tanggal: 2026-12-02  
Sumber implementasi: `src/morphological_analyzer.py`  
Sumber tes: `tests/test_morphological_analyzer.py`  
Sumber korpus: `tests/data/percakapan_bebas.json`

## Tujuan dan batas

Audit ini memetakan cakupan yang benar-benar tampak pada aturan dan tes saat ini. Label **teruji** berarti ada tes unit eksplisit; bukan berarti seluruh kelas morfologi bahasa Indonesia telah didukung. Label **korpus** berarti bentuk itu muncul pada korpus percakapan yang digunakan proyek. Korpus saat ini terutama menguji kata dasar dan tidak menjadi bukti luas untuk afiksasi.

Kamus tetap 550 lemma/12 POS dan tidak diubah. Analyzer tetap mengembalikan lemma hanya jika kandidat cocok persis dengan lemma kamus. Audit ini dokumentasi-baca-saja; tidak mengubah runtime.

## Ringkasan kategori

| Kategori | Aturan aktual | Bukti tes eksplisit | Status / batas |
|---|---|---|---|
| Prefiks nasal meN- | `menge-`, `meny-`, `meng-`, `mem-`, `men-`, serta varian `me-` | `mem-`: membaca, memakan, memasak; `men-`: menulis/menari; `meng-`: mengambil/mengukur/mengirim/menggali/menggoreng/menghitung/mengangkat; `meny-`: menyanyi/menyanyikan | Sebagian teruji. `menge-` dan `me-` tidak memiliki contoh tes khusus yang terlihat. |
| Prefiks nasal peN- | `penge-`, `peny-`, `peng-`, `pem-`, `pen-` | penulisan, pemukulan, penyusunan; kandidat peluluhan diverifikasi ke kamus | Sebagian teruji melalui bentuk berlapis; tiap alomorf belum memiliki pasangan uji luas. |
| Peluluhan nasal | `mem→p`, `men→t`, `meng→k`, `meny→s` dan varian peN- | memukul, menari, mengirim, menyiram; menulis; penulisan, pemukulan, penyusunan | Teruji pada contoh terbatas. Kondisi fonologis/pengecualian dan batas produktivitas belum dipetakan menyeluruh. |
| Nasal tanpa peluluhan | kandidat sisa langsung setelah prefiks nasal | mengambil, mengukur; contoh mengangkat dan sejenisnya | Teruji pada beberapa dasar berawalan vokal/konsonan tertentu, bukan inventaris lengkap. |
| Prefiks nonnasal | ber-, ter-, per-, di-, ke-, se-, pe- | berlari, dibaca; bentuk lain tidak memiliki matriks tes khusus pada file tes yang diaudit | Ber- dan di- terbukti pada contoh. Ter-/per-/ke-/se-/pe- tunggal belum terverifikasi memadai. |
| Sufiks | -kan, -i, -an | bacaan; menyanyikan; kombinasi memperbaiki/mempermainkan | -an dan beberapa kombinasi teruji. Tidak ada matriks mandiri untuk semua sufiks dan semua POS. |
| Konfiks | ke-...-an, pe-...-an, per-...-an, ber-...-an | kebaikan; pembacaan sebagai prefiks+sufiks pada contoh tertentu | Ke-an teruji. Konfiks lain belum dibuktikan secara khusus sebagai aturan konfiks; beberapa contoh yang tampak mirip dapat diproses lewat kombinasi prefiks+sufiks. |
| Kombinasi afiks berlapis | antrean pencarian hingga tiga lapis; prefiks/sufiks/konfiks dapat dikombinasikan | memperbaiki, mempermainkan, penulisan, pemukulan, penyusunan | Teruji pada contoh terbatas; urutan afiks dan kedalaman maksimum bukan cakupan morfologi umum. |
| Proklitik | ku-, kau- | kubaca, kaubaca | Teruji pada dua bentuk. Variasi ejaan/konteks dan bentuk lain belum diuji. |
| Enklitik | -nya, -ku, -mu | bukuku, rumahmu, bukunya; membacaku, membacanya; memperbaikinya | Teruji pada nomina/verba dan rantai terbatas. Tidak mencakup seluruh fungsi/ambiguitas klitik. |
| Partikel | -lah, -kah, -tah, pun tidak ditangani sebagai kelompok tersendiri pada analyzer | Tidak ditemukan tes eksplisit | Belum didukung/ belum diverifikasi. Jangan menyamakan partikel dengan sufiks yang sudah ada. |
| Reduplikasi penuh | penggabungan tiga token: lemma, tanda hubung, pengulangan | buku-buku; berjalan-jalan; membaca-baca; buku-bukunya | Teruji untuk pola bertanda hubung dan contoh berimbuhan terbatas. Reduplikasi tanpa tanda hubung/variasi ortografis belum terbukti. |
| Reduplikasi sebagian | pola terbatas C-e-C; kandidat wajib cocok kamus | dedaun→daun; pepohonan→pohon; kontrol xexyz | Teruji pada pola sangat terbatas. Bukan dukungan untuk semua reduplikasi sebagian atau bentuk mirip. |
| Bentuk leksikal pengecualian | daftar guard eksplisit saat ini memuat `meninggal` | meninggal tidak boleh dipotong menjadi tinggal | Kasus khusus teruji; daftar pengecualian bukan model produktif untuk semua kata leksikal. |
| Unknown / false positive | kandidat hanya diterima bila lemma tersedia di kamus; bentuk palsu dan lema yang tidak tersedia tetap unknown | sexy z/memxyz/bukuanxyz/berxyzkan, mengxabc, xexyz, xyzabc; menarik/mengurus dicatat sebagai kekurangan cakupan lemma | Mekanisme konservatif diuji, tetapi false positive di luar contoh yang ada tetap mungkin. |

## Inventaris prefiks yang dideklarasikan

| Prefiks | Fungsi label di kode | Status tes |
|---|---|---|
| menge-, meny-, meng-, mem-, men- | alomorf nasal verbal | meny-/meng-/mem-/men- punya contoh eksplisit; menge- belum |
| penge-, peny-, peng-, pem-, pen- | alomorf nasal nominal/derivasional | beberapa contoh berlapis; belum ada matriks lengkap tiap alomorf |
| ber-, ter-, per-, di-, ke-, se-, me-, pe- | prefiks nonnasal | ber- dan di- punya contoh langsung; sisanya belum terverifikasi memadai |

Daftar di atas adalah daftar aturan program, bukan klaim bahwa setiap bentuk otomatis valid. Penerimaan kandidat tetap bergantung pada keberadaan lemma dalam kamus dan urutan pencarian.

## Bukti korpus percakapan

Korpus `tests/data/percakapan_bebas.json` berisi 9 sesi/22 giliran. Contoh yang relevan untuk audit morfologi terutama kata dasar seperti `makan`, `baca`, `tidur`, `minum`, `melihat`, `datang`, `setuju`, dan kata fungsi. Korpus tersebut **bukan** kumpulan uji afiksasi sistematis: tidak ada cakupan representatif untuk alomorf nasal, klitik, atau reduplikasi. Karena itu bukti dukungan kategori di laporan ini berasal dari tes unit, bukan dari skor korpus.

## Kasus unknown dan batas kamus

- `meninggal`: ditahan sebagai unknown agar tidak dipotong menjadi `tinggal`; lema `meninggal` belum ada di kamus.
- `menarik` dan `mengurus`: `tarik` dan `urus` belum ada di kamus yang diaudit; tidak boleh dipakai untuk menyimpulkan aturan analyzer salah.
- Bentuk palsu seperti `memxyz`, `mengxabc`, `xexyz`, dan `xyzabc` harus tetap unknown.
- `memakan` dan `memasak`: lemma masing-masing `makan` dan `masak`; label analisis prefiks `mem-`, bukan reduplikasi sebagian.

## Gap dan risiko yang masih terbuka

1. Belum ada matriks uji sistematis untuk seluruh prefiks yang dideklarasikan, terutama menge-, peN- per alomorf, me-, ter-, per-, ke-, se-, dan pe-.
2. Kondisi peluluhan dan nonpeluluhan belum diuji lintas lingkungan fonologis, jenis dasar, dan pengecualian.
3. Sufiks -kan/-i/-an belum diuji sebagai matriks mandiri dengan kontrol false positive dan beragam kelas kata.
4. Konfiks pe-an/per-an/ber-an belum dibuktikan terpisah dari jalur kombinasi prefiks+sufiks.
5. Partikel -lah/-kah/-tah/pun belum menjadi kategori analyzer yang diuji.
6. Klitik baru diuji pada contoh ku-/kau- dan -ku/-mu/-nya; ambiguitas bentuk dan variasi penulisan belum dievaluasi.
7. Reduplikasi penuh hanya dibuktikan pada tokenisasi bertanda hubung; reduplikasi sebagian hanya pada pola C-e-C terbatas.
8. Guard leksikal `meninggal` bersifat kasus khusus. Perlu bukti sebelum memperluas daftar pengecualian atau menggeneralisasi aturan.
9. Belum ada evaluasi morfologi menyeluruh berbasis korpus percakapan; tes unit tidak boleh diperlakukan sebagai skor kualitas korpus.

## Kesimpulan 6.2.4

Inventaris implementasi, bukti tes, bukti korpus, unknown, dan gap telah dipisahkan. Cakupan yang terbukti saat ini bersifat terbatas pada contoh tes yang disebutkan. Tidak ada perubahan runtime, kamus, atau KB/Retrieval. Audit ini tidak menyatakan analyzer mendukung morfologi bahasa Indonesia secara menyeluruh.

## Sumber yang diperiksa

- `src/morphological_analyzer.py` — aturan kandidat prefiks, sufiks, konfiks, peluluhan, klitik, reduplikasi, pencarian berantai, dan guard `meninggal`.
- `tests/test_morphological_analyzer.py` — tes unit eksplisit yang dirujuk pada tabel.
- `data/kamus.json` — sumber lemma/POS; jumlah kamus dipertahankan sesuai validasi proyek.
- `tests/data/percakapan_bebas.json` — korpus 9 sesi/22 giliran.
