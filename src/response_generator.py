"""Realisasi komposisional Response Plan menjadi bahasa Indonesia.

Modul ini hanya mengungkapkan isi semantik yang sudah dipilih Answer Tool.
Ia tidak memilih kandidat, menambah fakta, atau menentukan tujuan dialog.
"""

from collections.abc import Mapping


def _kata(peran):
    if not isinstance(peran, Mapping):
        if isinstance(peran, (str, int, float)):
            return [str(peran)]
        return []
    if peran.get("status_rujukan") == "terselesaikan_dari_konteks":
        rujukan = peran.get("rujukan")
        if isinstance(rujukan, Mapping):
            hasil = rujukan.get("kata") or rujukan.get("lemma")
            if isinstance(hasil, list) and hasil:
                return [str(item) for item in hasil if str(item).strip()]
    hasil = peran.get("kata") or peran.get("lemma")
    return (
        [str(item) for item in hasil if str(item).strip()]
        if isinstance(hasil, list) else []
    )


def _kapital(kata, awal):
    hasil = list(kata)
    if hasil:
        hasil[0] = hasil[0][:1].upper() + hasil[0][1:] if awal else hasil[0][:1].lower() + hasil[0][1:]
    return hasil


def _predikat(peran, suara=None):
    if not isinstance(peran, Mapping):
        return []
    bentuk = peran.get("lemma") if suara == "pasif" else (peran.get("kata") or peran.get("lemma"))
    return [str(item) for item in bentuk if str(item).strip()] if isinstance(bentuk, list) else []



def _klausa(frame, variasi=0, kapital_pelaku=True, subjek_tersirat=False):
    if not isinstance(frame, Mapping) or frame.get("jenis") not in {"pernyataan", "perintah"}:
        return None
    predikat = _predikat(frame.get("predikat"), frame.get("suara"))
    if not predikat:
        return None
    if frame.get("jenis") == "perintah":
        predikat = _kapital(predikat, False)
    pelaku = [] if subjek_tersirat else _kapital(_kata(frame.get("pelaku")), kapital_pelaku)
    objek = _kapital(_kata(frame.get("objek")), False)
    pelengkap = _kata(frame.get("pelengkap"))
    penerima = _kapital(_kata(frame.get("penerima")), False)
    keterangan = []
    for unsur in frame.get("keterangan", []):
        keterangan.extend(_kata(unsur))
    # Keterangan yang berasal dari awal kalimat dipindahkan ke belakang
    # predikat; huruf awalnya harus dinormalkan menjadi huruf kecil.
    keterangan = _kapital(keterangan, False)
    analisis = frame.get("predikat")
    negasi = analisis.get("negasi", []) if isinstance(analisis, Mapping) else []
    negasi = [str(item) for item in negasi] if isinstance(negasi, list) else []
    inti = pelaku + negasi + predikat + (pelengkap + objek if pelengkap else objek)
    if penerima:
        inti += ["kepada"] + penerima
    if not inti:
        return None
    if variasi == 1 and keterangan:
        return " ".join(_kapital(keterangan, True)) + ", " + " ".join(inti)
    return " ".join(inti + keterangan)


def _hubungan_antarklausa(frame, variasi=0):
    hubungan = frame.get("hubungan")
    if not isinstance(hubungan, list) or len(hubungan) != 2:
        return None
    awal, akhir = hubungan
    if not isinstance(awal, Mapping) or not isinstance(akhir, Mapping):
        return None
    konjungsi = awal.get("konjungsi")
    relasi = {
        "dan": "penambahan", "atau": "pilihan", "tetapi": "pertentangan",
        "karena": "sebab", "jika": "syarat", "kalau": "syarat",
        "lalu": "urutan_waktu", "kemudian": "urutan_waktu",
        "daripada": "perbandingan", "jadi": "akibat",
    }
    if not isinstance(konjungsi, str) or konjungsi not in relasi:
        return None
    if awal.get("hubungan") != relasi[konjungsi]:
        return None
    if akhir.get("hubungan") != "utama" or akhir.get("konjungsi") is not None:
        return None
    bersyarat = konjungsi in {"jika", "kalau"}
    klausa_awal = _klausa(awal.get("makna"), variasi, not bersyarat)
    klausa_akhir = _klausa(
        akhir.get("makna"), variasi, False,
        bool(akhir.get("subjek_tersirat")),
    )
    if not klausa_awal or not klausa_akhir:
        return None
    if bersyarat:
        return konjungsi.capitalize() + " " + klausa_awal + ", " + klausa_akhir + "."
    if konjungsi == "daripada":
        return "Daripada " + klausa_awal + ", " + klausa_akhir + "."
    if konjungsi == "jadi":
        return klausa_awal + ", jadi " + klausa_akhir + "."
    return klausa_awal + " " + konjungsi + " " + klausa_akhir + "."


def _frame_tunggal(frame, variasi=0):
    """Bangun klausa sederhana; frame kompleks diserahkan ke fallback lama."""
    if not isinstance(frame, Mapping):
        return None
    if frame.get("jenis") == "hubungan_antarklausa":
        return _hubungan_antarklausa(frame, variasi)
    klausa = _klausa(frame, variasi)
    return klausa + "." if klausa else None


def _jawaban_fakta(proposition):
    if not isinstance(proposition, Mapping) or proposition.get("jenis") != "jawaban":
        return None
    nilai = proposition.get("nilai")
    if isinstance(nilai, Mapping) and nilai.get("jenis") == "identitas_persona":
        nama = _kata(nilai.get("nama"))
        peran = _kata(nilai.get("peran"))
        if not nama or not peran:
            return None
        return (
            "Aku " + " ".join(_kapital(nama, True))
            + ", " + " ".join(_kapital(peran, True)) + "."
        )
    if proposition.get("relasi") == "alasan" and isinstance(nilai, Mapping):
        klausa = _frame_tunggal(nilai)
        if klausa:
            return "Karena " + klausa[:1].lower() + klausa[1:]
        return None
    if proposition.get("relasi") == "akibat" and isinstance(nilai, Mapping):
        klausa = _frame_tunggal(nilai)
        if klausa:
            return "Akibatnya, " + klausa[:1].lower() + klausa[1:]
        return None
    kata = _kata(nilai)
    if not kata:
        return None
    if proposition.get("relasi") == "penerima":
        return "Kepada " + " ".join(_kapital(kata, False)) + "."
    return " ".join(_kapital(kata, True)) + "."


def _pertanyaan_tujuan(content):
    """Realisasikan pertanyaan tujuan dari struktur semantik, bukan teks siap pakai."""
    if not isinstance(content, Mapping):
        return None
    subjek = _kapital(_kata(content.get("pelaku")), False)
    predikat = _predikat(content.get("predikat"), content.get("suara"))
    tujuan = _kata(content.get("tujuan"))
    if not subjek or not predikat or not tujuan:
        return None
    klausa = " ".join(subjek + predikat + tujuan)
    return "Apa tujuan " + klausa + "?"


def realisasikan_response_plan(response_plan, variasi=0):
    """Kembalikan kalimat atau None bila tipe/struktur belum didukung."""
    if not isinstance(response_plan, Mapping):
        raise TypeError("Response Plan harus berupa mapping.")
    if response_plan.get("status") != "siap_direalisasikan":
        return None
    jenis = response_plan.get("content_type")
    isi = response_plan.get("content")
    if jenis == "jawaban_berdasarkan_fakta":
        return _jawaban_fakta(isi)
    if jenis == "pertanyaan_tujuan":
        return _pertanyaan_tujuan(isi)
    if jenis == "konsep_penilaian":
        adjektiva = _kata(isi.get("adjektiva")) if isinstance(isi, Mapping) else []
        return " ".join(_kapital(adjektiva, True)) + " tidak?" if adjektiva else None
    if jenis == "frame_preferensi":
        frame = {"jenis": "pernyataan", **isi} if isinstance(isi, Mapping) else None
        klausa = _frame_tunggal(frame)
        return klausa[:-1] + "?" if klausa else None
    if jenis == "alasan_batas_persona":
        if not isinstance(isi, Mapping):
            return None
        persona = isi.get("persona")
        aktivitas = isi.get("aktivitas")
        if (
            not isinstance(persona, Mapping)
            or persona.get("wujud") != "perangkat_lunak"
            or persona.get("memiliki_tubuh_fisik") is not False
            or not isinstance(aktivitas, Mapping)
            or aktivitas.get("lemma") != ["cicip"]
        ):
            return None
        return "Karena aku perangkat lunak dan tidak memiliki tubuh fisik untuk mencicipi makanan."
    if jenis == "pengakuan_fakta_pengguna":
        klausa = _frame_tunggal(isi, variasi)
        if klausa:
            return "Berarti " + klausa[:1].lower() + klausa[1:]
        return None
    if jenis == "frame_semantik":
        return _frame_tunggal(isi, variasi)
    if jenis == "fragmen_semantik":
        if not isinstance(isi, Mapping) or isi.get("jenis") != "fragmen_tujuan":
            return None
        bagian = []
        for unsur in isi.get("keterangan", []):
            bagian.extend(_kata(unsur))
        return " ".join(_kapital(bagian, True)) + "." if bagian else None
    if jenis == "proposisi_kontekstual":
        return _frame_tunggal(isi, variasi)
    if jenis == "kumpulan_proposisi":
        if not isinstance(isi, list) or len(isi) < 2:
            return None
        kalimat = [_frame_tunggal(frame, variasi) for frame in isi]
        if any(not isinstance(teks, str) or not teks.strip() for teks in kalimat):
            return None
        return " ".join(kalimat)
    return None
