# Hasil Uji Percakapan NLP-Chat

> Arsip ringkas transkrip percakapan yang berhasil pada pengujian interaktif. Dokumen ini hanya menyimpan hasil lulus; riwayat kegagalan, diagnosis, dan proses debugging berada di riwayat commit atau dokumen audit teknis.

## Aturan pencatatan

- Simpan hanya transkrip yang benar-benar berhasil diuji.
- Pertahankan teks percakapan sedekat mungkin dengan hasil aktual.
- Cantumkan tanggal dan cakupan singkat bila diketahui.
- Hasil satu pola tidak berarti semua variasi bahasa sudah didukung.
- Keberhasilan percakapan interaktif, tes otomatis, dan CI adalah bukti yang berbeda. Dokumen ini berfokus pada percakapan interaktif.

---

## 1. Tanya jawab berdasarkan fakta percakapan

### 1.1 Mengambil objek

```text
Kamu: aku makan nasi
Joni: Aku makan nasi.
Kamu: apa yang aku makan?
Joni: Nasi.
```

### 1.2 Mengambil lokasi

```text
Kamu: aku tidur di rumah
Joni: Aku tidur di rumah.
Kamu: di mana aku tidur?
Joni: Di rumah.
```

Bentuk gabung `dimana` juga berhasil:

```text
Kamu: aku tidur di rumah
Joni: Aku tidur di rumah.
Kamu: dimana aku tidur?
Joni: Di rumah.
```

### 1.3 Mengambil pelaku

```text
Kamu: ibu membaca buku
Joni: Ibu membaca buku.
Kamu: siapa yang membaca buku?
Joni: Ibu.
```

### 1.4 Mengambil predikat atau tindakan

```text
Kamu: ibu makan
Joni: Ibu makan.
Kamu: ibu sedang apa?
Joni: Makan.
```

### 1.5 Mengambil waktu

```text
Kamu: aku datang besok
Joni: Aku datang besok.
Kamu: kapan aku datang?
Joni: Besok.
```

Variasi kata tanya di akhir kalimat:

```text
Kamu: aku datang besok
Joni: Aku datang besok.
Kamu: aku datang kapan?
Joni: Besok.
```

### 1.6 Mengambil pelengkap verba modal

```text
Kamu: aku ingin makan
Joni: Aku ingin makan.
Kamu: aku ingin apa?
Joni: Makan.
```

### 1.7 Mengambil jawaban dari beberapa fakta dalam satu sesi

```text
Kamu: aku datang besok
Joni: Aku datang besok.
Kamu: aku datang kapan?
Joni: Besok.
Kamu: aku minum nasi
Joni: Aku minum nasi.
Kamu: aku minum apa?
Joni: Nasi.
Kamu: aku baca buku
Joni: Aku baca buku.
Kamu: aku baca apa?
Joni: Buku.
```

### 1.8 Urutan peristiwa sebelum dan sesudah

```text
Kamu: aku makan nasi kemudian aku mandi
Joni: Aku makan nasi kemudian aku mandi.
Kamu: apa yang aku lakukan setelah makan?
Joni: Mandi.
Kamu: apa yang aku lakukan sebelum mandi?
Joni: Makan nasi.
```

### 1.9 Abstensi ketika fakta tidak tersedia

Sistem tidak mengarang jawaban setelah konteks direset:

```text
Kamu: aku datang besok
Joni: Aku datang besok.
Kamu: reset
Joni: Konteks percakapan sudah direset.
Kamu: kapan aku datang?
Joni: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan waktu terkait datang; jawabannya tidak dapat dipastikan dari konteks saat ini.
```

---

## 2. Pemahaman bentuk kata dan struktur kalimat

### 2.1 Bentuk berimbuhan

```text
Kamu: ibu membaca buku
Joni: Ibu baca buku.
Kamu: ibu membaca apa?
Joni: Buku.
```

### 2.2 Keterangan kuantitas dan variasi subjek

```text
Kamu: aku makan banyak
Joni: Aku makan banyak.
Kamu: aku makan sedikit
Joni: Aku makan sedikit.
Kamu: kalian makan banyak
Joni: Kalian makan banyak.
Kamu: ia makan sedikit
Joni: Ia makan sedikit.
Kamu: engkau makan banyak
Joni: Engkau makan banyak.
Kamu: mereka makan sedikit
Joni: Mereka makan sedikit.
```

### 2.3 Frasa objek kuantitatif

```text
Kamu: mereka makan sedikit nasi
Joni: Mereka makan sedikit nasi.
Kamu: mereka minum air
Joni: Mereka minum air.
Kamu: mereka minum sedikit air
Joni: Mereka minum sedikit air.
Kamu: mereka makan nasi sedikit
Joni: Mereka makan nasi sedikit.
Kamu: kalian makan banyak nasi
Joni: Kalian makan banyak nasi.
Kamu: dia minum sedikit air
Joni: Dia minum sedikit air.
```

### 2.4 Kalimat majemuk dengan urutan waktu

```text
Kamu: saya makan nasi kemudian saya mandi
Joni: Saya makan nasi kemudian saya mandi.
```

Subjek klausa kedua dapat dilesapkan:

```text
Kamu: mereka minum air kemudian makan nasi
Joni: Mereka minum air kemudian makan nasi.
```

### 2.5 Subjek tersirat pada klausa dengan “dan”

```text
Kamu: aku naik ke gunung dan makan daging
Joni: Aku naik ke gunung dan makan daging.
```

### 2.6 Klausa syarat di belakang klausa utama

```text
Kamu: aku percaya kamu kalau kau makan nasi
Joni: Kalau kau makan nasi, aku percaya kamu.
```

### 2.7 Perbandingan pilihan

```text
Kamu: daripada makan, lebih baik minum
Joni: Daripada makan, lebih baik minum.
```

### 2.8 Hubungan hasil dan larangan keadaan

```text
Kamu: aku cinta kamu, jadi jangan sedih ya
Joni: Aku cinta kamu, jadi jangan sedih ya.
```

---

## 3. Perintah, permintaan, dan larangan

### 3.1 Larangan dengan interjeksi pembuka

```text
Kamu: hei jangan main ke hutan
Joni: jangan main ke hutan.
```

### 3.2 Permintaan sopan dengan objek dan lokasi

```text
Kamu: tolong jemput aku di rumah
Joni: tolong jemput aku di rumah.
```

### 3.3 Larangan dengan frasa preposisional bertingkat

```text
Kamu: jangan menyanyi di dekat ku
Joni: jangan nyanyi di dekat ku.
```

### 3.4 Modal kewajiban dan enklitik `-ku`

```text
Kamu: anda harus menjemputku di rumah
Joni: Anda harus menjemputku di rumah.
```

---

## 4. Dialog dan persona Joni

### 4.1 Menanggapi preferensi pengguna

```text
Kamu: aku makan nasi
Joni: Enak tidak?
Kamu: ya. aku suka nasi
Joni: Berarti kamu suka nasi.
```

### 4.2 Variasi tanggapan terhadap pernyataan konsumsi

**Tanggal:** 2026-12-04

Kalimat yang sama menghasilkan variasi tanggapan:

```text
Kamu: aku makan nasi
Joni: Enak tidak?
Kamu: aku makan nasi
Joni: Enak tidak?
Kamu: aku makan nasi
Joni: Kamu suka nasi?
```

### 4.3 Mengakui preferensi pengguna secara komposisional

**Tanggal:** 2026-12-04

```text
Kamu: aku suka makan nasi
Joni: Berarti kamu suka makan nasi.
Kamu: aku suka minum air
Joni: Berarti kamu suka minum air.
```

### 4.4 Menjelaskan batas kemampuan sensoris

**Tanggal:** 2026-12-04

```text
Kamu: kamu suka nasi?
Joni: Aku tidak bisa mencicipi nasi.
Kamu: kenapa?
Joni: Karena aku perangkat lunak dan tidak memiliki tubuh fisik untuk mencicipi makanan.
```

### 4.3 Menanggapi pertanyaan tentang makan dengan batas persona

Contoh respons yang pernah muncul pada pengujian:

```text
Kamu: Aku mau makan nasi. Kamu mau makan apa?
Joni: Aku tidak makan seperti manusia. Tapi aku penasaran, kamu biasanya minum apa saat makan nasi?
```

Alternatif respons yang juga pernah tercatat:

```text
Kamu: Aku mau makan nasi. Kamu mau makan apa?
Joni: Aku tidak makan seperti manusia, tetapi aku bisa menemanimu ngobrol. Kamu suka minum apa?
```

### 4.4 Menjawab alasan tanpa konteks pendukung

**Tanggal:** 2026-12-03

```text
Kamu: mengapa engkau pulang?
Joni: Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan alasan terkait pulang; jawabannya tidak dapat dipastikan dari konteks saat ini.
```

---

## Catatan cakupan

Arsip ini merangkum pola-pola yang telah berhasil pada sesi pengujian tertentu. Keberhasilan satu contoh tidak otomatis menjamin semua variasi kata, imbuhan, urutan unsur, pronomina, atau konteks percakapan. Untuk detail implementasi dan validasi otomatis, lihat riwayat commit, regression test, dan dokumen audit teknis di folder `docs/`.
