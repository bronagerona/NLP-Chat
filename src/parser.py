"""Parser deklaratif dasar untuk pola sintaksis yang didukung."""

from collections.abc import Mapping, Sequence


_NEGATOR_VERBAL = {"tidak", "tak", "belum"}
_PENANDA_ASPEK = {"sedang", "sudah", "masih", "pernah"}
_VERBA_TRANSITIF_DASAR = {
    "baca", "bawa", "lihat", "dengar", "tulis", "beli", "jual",
    "bayar", "beri", "ambil", "taruh", "buka", "tutup", "cari",
    "buat", "masak", "cuci", "pakai", "kirim", "bantu", "pilih",
    "tonton", "potong", "pinjam", "antar", "jemput", "kunjung",
    "rawat", "jaga", "hitung", "iris", "rebus", "panggang",
    "jahit", "aduk", "tuang", "angkat", "dorong", "lempar",
    "tangkap", "pukul", "tendang", "peluk", "cium", "sentuh",
    "pegang", "tekan", "geser", "putar", "sewa", "sebar",
    "susun", "tata", "atur", "ukur", "timbang", "simak",
    "siram", "tanam", "tuai", "gali", "bakar", "goreng",
    "cetak", "cukur", "sikat", "rakit", "bongkar", "pasang",
    "cabut", "ikat", "pahat", "tusuk", "ketuk", "olah",
    "jilat", "santap", "makan", "minum",
    "terima", "tolong", "parkir", "nyanyi", "main", "jawab", "tunggu", "tahu", "kenal", "suka", "cinta", "benci", "percaya", "mulai", "ingat", "lupa", "coba", "ganti", "minta", "tolak", "punya", "paham", "ajak", "undang", "panggil", "tanya", "ikut", "sebut", "catat", "simpan", "ajar", "gosok", "cicip", "kunyah", "telan", "korek", "bangun", "buru", "buang", "gulung", "hapus", "hubung", "ketik", "kejar", "lipat", "panjat", "periksa", "rancang", "susul", "tukar", "ucap", "unduh", "unggah", "jumpa", "dapat", "pikir", "mohon", "harap", "bilang", "hirup",
}
_VERBA_MODAL_DENGAN_PELENGKAP = {"ingin", "mau", "bisa", "harus", "perlu", "boleh", "hendak"}
_VERBA_INTRANSITIF_DASAR = {
    "pergi", "datang", "pulang", "tidur", "duduk",
    "lari", "masuk", "keluar", "istirahat", "tumbuh", "menang",
    "kalah", "gagal", "jalan", "mandi", "hidup", "mati", "belok", "pindah", "setuju", "kembali", "kumpul", "bicara", "tari", "terbang", "naik", "turun", "tinggal", "selesai",
}


def _validasi_hasil(hasil):
    if isinstance(hasil, (str, bytes)) or not isinstance(hasil, Sequence):
        raise TypeError("Hasil morfologi harus berupa urutan token.")
    for item in hasil:
        if not isinstance(item, Mapping):
            raise TypeError("Setiap token hasil morfologi harus berupa mapping.")


def _lemma(item):
    return item.get("lemma")


def _pos(item):
    return item.get("pos")


def _token(item):
    return item.get("kata", item.get("token_normal"))


def _bukan_kata(item):
    return _pos(item) == "tanda_baca" or item.get("status_morfologi") == "bukan_kata"


def _frasa_nominal(items, indeks):
    """Ambil frasa nominal sederhana: rangkaian nomina/pronomina + penunjuk."""
    if indeks >= len(items):
        return None
    awal = items[indeks]
    if _pos(awal) not in {"nomina", "pronomina"} or _lemma(awal) is None:
        return None

    akhir = indeks + 1
    # Beberapa nomina berurutan dapat membentuk satu frasa nominal,
    # misalnya "hasil iklan" atau "buku cerita". Jangan berhenti pada
    # nomina pertama lalu keliru membacanya sebagai predikat.
    if _pos(awal) == "nomina":
        while (
            akhir < len(items)
            and _pos(items[akhir]) == "nomina"
            and _lemma(items[akhir]) is not None
        ):
            akhir += 1
        if (
            akhir < len(items)
            and _pos(items[akhir]) == "penunjuk"
            and _lemma(items[akhir]) is not None
        ):
            akhir += 1
    return akhir, items[indeks:akhir]


def _frasa_objek(items, indeks):
    """Ambil frasa objek nominal dengan pewatas kuantitas atau adjektiva."""
    if indeks >= len(items):
        return None

    # Numeralia yang mendahului nomina membentuk satu frasa objek,
    # misalnya "sedikit nasi" atau "dua buku".
    if (
        _pos(items[indeks]) == "numeralia"
        and _lemma(items[indeks]) is not None
        and indeks + 1 < len(items)
        and _pos(items[indeks + 1]) == "nomina"
        and _lemma(items[indeks + 1]) is not None
    ):
        akhir = indeks + 2
        if akhir < len(items) and _pos(items[akhir]) == "adjektiva" and _lemma(items[akhir]) is not None:
            akhir += 1
        return akhir, items[indeks:akhir]

    nominal = _frasa_nominal(items, indeks)
    if nominal is None:
        return None
    akhir, bagian = nominal
    if (
        akhir == indeks + 1
        and akhir < len(items)
        and _pos(items[akhir]) == "adjektiva"
        and _lemma(items[akhir]) is not None
    ):
        return akhir + 1, items[indeks:akhir + 1]
    return akhir, bagian


def _frasa_kuantitas(items, indeks):
    """Ambil frasa objek kuantitatif sederhana: berapa + nomina."""
    if indeks + 1 >= len(items):
        return None
    penanda, nomina = items[indeks], items[indeks + 1]
    if (
        _lemma(penanda) != "berapa"
        or _pos(penanda) != "tanya"
        or _lemma(nomina) is None
        or _pos(nomina) != "nomina"
    ):
        return None
    return indeks + 2, items[indeks:indeks + 2]


def _verba_transitif(item):
    """Tentukan kemampuan mengambil O dari metadata valensi atau lemma dasar."""
    valensi = item.get("valensi")
    if valensi == "transitif":
        return True
    if valensi == "intransitif":
        return False
    return _lemma(item) in _VERBA_TRANSITIF_DASAR


def _verba_pasif(item):
    """Kenali pasif hanya dari metadata sintaksis eksplisit."""
    return item.get("suara") == "pasif" and _verba_transitif(item)


def _frasa_pelengkap_modal(items, indeks, verba_modal):
    """Ambil pelengkap verbal/nominal yang didukung untuk verba modal."""
    if indeks >= len(items):
        return None
    item = items[indeks]
    if _lemma(item) is None:
        return None
    if _pos(item) == "verba":
        return indeks + 1, items[indeks:indeks + 1]
    if _pos(item) in {"nomina", "pronomina"} and verba_modal in {"ingin", "mau", "perlu"}:
        return _frasa_nominal(items, indeks)
    return None


def _frasa_keterangan(items, indeks):
    """Kenali K sederhana berdasarkan kelas/fungsi gramatikal atau frasa preposisional."""
    if indeks >= len(items):
        return None
    item = items[indeks]
    if _pos(item) in {"adverbia", "numeralia"} and _lemma(item) is not None:
        # Negator tidak boleh disalahartikan sebagai keterangan setelah P.
        if _lemma(item) in (_NEGATOR_VERBAL | {"bukan", "jangan"}):
            return None
        return indeks + 1, items[indeks:indeks + 1]

    if _pos(item) == "preposisi" and _lemma(item) is not None:
        # Frasa preposisional dapat memiliki satu preposisi relasional
        # tambahan sebelum frasa nominal, misalnya "di dekat rumah".
        awal_nominal = indeks + 1
        if (
            awal_nominal < len(items)
            and _pos(items[awal_nominal]) == "preposisi"
            and _lemma(items[awal_nominal]) is not None
        ):
            awal_nominal += 1
        nominal = _frasa_nominal(items, awal_nominal)
        if nominal is not None:
            akhir, _ = nominal
            return akhir, items[indeks:akhir]
    return None


def _unsur(fungsi, items):
    return {
        "fungsi": fungsi,
        "kata": [_token(item) for item in items],
        "lemma": [_lemma(item) for item in items],
        "pos": [_pos(item) for item in items],
    }


def _hasil(status, pola=None, unsur=None, alasan=None, jenis="deklaratif"):
    return {
        "status": status,
        "pola": pola,
        "jenis_kalimat": jenis,
        "unsur": unsur or [],
        "alasan": alasan,
    }


def _parse_perintah(items, tanda_akhir):
    """Kenali konstruksi perintah dari penanda gramatikal dan unsur pelengkapnya."""
    awal = 0
    # Interjeksi pembuka seperti "hei" dapat mendahului penanda larangan.
    if (
        len(items) > 1
        and _pos(items[0]) == "interjeksi"
        and _lemma(items[0]) != "ayo"
        and _lemma(items[1]) == "jangan"
        and _pos(items[1]) == "adverbia"
    ):
        awal = 1
    if awal >= len(items):
        return None

    awal_penanda = awal
    jenis = "perintah_langsung"
    lemma_awal = _lemma(items[awal])

    if lemma_awal == "jangan" and _pos(items[awal]) == "adverbia":
        awal += 1
        jenis = "larangan"
    elif lemma_awal == "tolong" and _pos(items[awal]) == "verba":
        awal += 1
        jenis = "permintaan"
    elif lemma_awal == "mohon" and _pos(items[awal]) == "verba":
        awal += 1
        jenis = "permohonan"
    elif lemma_awal == "ayo" and _pos(items[awal]) == "interjeksi":
        awal += 1
        jenis = "ajakan"
    elif _pos(items[awal]) != "verba":
        return None

    # Penanda gramatikal larangan dan permintaan sopan sudah cukup untuk
    # mengenali fungsi perintah tanpa mewajibkan tanda seru.
    # Perintah langsung dan ajakan tanpa penanda tetap memerlukan "!".
    if tanda_akhir != "!" and jenis not in {"larangan", "permintaan", "permohonan"}:
        return None

    if awal >= len(items) or _lemma(items[awal]) is None:
        return _hasil("sebagian", alasan="Penanda perintah tidak diikuti predikat yang dikenali.", jenis=jenis)

    # Larangan juga dapat menargetkan keadaan (adjektiva), misalnya
    # "jangan sedih". Partikel penegas di akhir tetap dipertahankan.
    if jenis == "larangan" and _pos(items[awal]) == "adjektiva":
        sisa = items[awal + 1:]
        if all(_pos(item) == "partikel" for item in sisa):
            return _hasil(
                "cocok", "P",
                [_unsur("P", items[awal_penanda:])],
                jenis=jenis,
            )

    if _pos(items[awal]) != "verba":
        return _hasil("sebagian", alasan="Penanda perintah tidak diikuti predikat verbal yang dikenali.", jenis=jenis)

    predikat = items[awal]
    unsur = [_unsur("P", items[awal_penanda:awal + 1])]
    indeks = awal + 1

    if indeks == len(items):
        return _hasil("cocok", "P", unsur, jenis=jenis)

    if _verba_transitif(predikat):
        objek = _frasa_objek(items, indeks)
        if objek is not None:
            akhir, bagian = objek
            unsur.append(_unsur("O", bagian))
            indeks = akhir
            if indeks == len(items):
                return _hasil("cocok", "P-O", unsur, jenis=jenis)

    keterangan = _frasa_keterangan(items, indeks)
    if keterangan is not None:
        akhir, bagian = keterangan
        if akhir == len(items):
            unsur.append(_unsur("K", bagian))
            pola = "P-O-K" if any(x["fungsi"] == "O" for x in unsur) else "P-K"
            return _hasil("cocok", pola, unsur, jenis=jenis)

    return _hasil("sebagian", unsur=unsur, alasan="Bentuk perintah memiliki unsur lanjutan yang belum didukung.", jenis=jenis)


def _parse_perbandingan(items):
    """Kenali konstruksi pilihan 'daripada V, lebih ADJ V' secara struktural."""
    if (
        len(items) < 5
        or _lemma(items[0]) != "daripada"
        or _pos(items[0]) != "preposisi"
    ):
        return None

    koma = [
        i for i, item in enumerate(items)
        if _bukan_kata(item) and _token(item) == ","
    ]
    if len(koma) != 1:
        return None
    batas = koma[0]
    kiri = items[1:batas]
    kanan = items[batas + 1:]
    if (
        len(kiri) != 1
        or _pos(kiri[0]) != "verba"
        or _lemma(kiri[0]) is None
        or len(kanan) < 3
        or _pos(kanan[0]) != "adverbia"
        or _lemma(kanan[0]) != "lebih"
        or _pos(kanan[1]) != "adjektiva"
        or _lemma(kanan[1]) is None
        or _pos(kanan[2]) != "verba"
        or _lemma(kanan[2]) is None
    ):
        return None

    return {
        "status": "cocok",
        "pola": "PERBANDINGAN-PILIHAN",
        "jenis_kalimat": "majemuk_bertingkat",
        "unsur": [],
        "klausa": [
            {
                "konjungsi": "daripada",
                "hubungan": "perbandingan",
                "pola": "P",
                "jenis_kalimat": "deklaratif",
                "unsur": [_unsur("P", kiri)],
            },
            {
                "konjungsi": None,
                "hubungan": "utama",
                "pola": "P",
                "jenis_kalimat": "deklaratif",
                "unsur": [_unsur("P", kanan)],
            },
        ],
        "alasan": None,
    }


def _parse_majemuk(items, tanda_akhir):
    """Parse dua klausa sederhana yang dihubungkan konjungsi terpilih."""
    konjungsi = [
        (i, _lemma(item))
        for i, item in enumerate(items)
        if (
            (_pos(item) == "konjungsi" and _lemma(item) is not None)
            # "jadi" tetap ber-POS verba dalam kamus; pada posisi setelah
            # klausa lengkap dan koma, ia dapat berfungsi sebagai penghubung hasil.
            or (_lemma(item) == "jadi" and _pos(item) == "verba")
        )
    ]
    if len(konjungsi) != 1:
        return None

    posisi, kata_hubung = konjungsi[0]
    koma = [
        i for i, item in enumerate(items)
        if _bukan_kata(item) and _token(item) == ","
    ]

    if kata_hubung in {"dan", "atau", "tetapi"}:
        # Koma, bila digunakan, hanya boleh menjadi pemisah tepat
        # sebelum konjungsi; jangan menghapus koma dari posisi sembarang.
        if len(koma) > 1 or (koma and koma[0] != posisi - 1):
            return _hasil("sebagian", alasan="Koma pada kalimat majemuk setara harus berada tepat sebelum konjungsi.")
        kiri = items[:posisi]
        kanan = items[posisi + 1:]
        hubungan = {"dan": "penambahan", "atau": "pilihan", "tetapi": "pertentangan"}[kata_hubung]
        jenis = "majemuk_setara"
    elif kata_hubung in {"lalu", "kemudian"}:
        # Konjungsi urutan menghubungkan dua klausa yang terjadi berurutan.
        if len(koma) > 1 or (koma and koma[0] != posisi - 1):
            return _hasil("sebagian", alasan="Koma pada kalimat berurutan harus berada tepat sebelum konjungsi.")
        kiri = items[:posisi]
        kanan = items[posisi + 1:]
        hubungan = "urutan_waktu"
        jenis = "majemuk_setara"
    elif kata_hubung == "jadi":
        # Dalam posisi antarklausa setelah koma, "jadi" menandai hasil/
        # simpulan. Tanpa struktur ini, lema tetap diproses sebagai verba.
        if len(koma) != 1 or koma[0] != posisi - 1:
            return None
        kiri = items[:posisi - 1]
        kanan = items[posisi + 1:]
        hubungan = "akibat"
        jenis = "majemuk_bertingkat"
    elif kata_hubung == "karena" and posisi > 0:
        # Pada cakupan awal, koma opsional hanya diizinkan sebelum karena.
        if len(koma) > 1 or (koma and koma[0] != posisi - 1):
            return _hasil("sebagian", alasan="Koma pada klausa sebab harus berada tepat sebelum konjungsi.")
        kiri = items[:posisi]
        kanan = items[posisi + 1:]
        hubungan = "sebab"
        jenis = "majemuk_bertingkat"
    elif kata_hubung in {"jika", "kalau"}:
        if posisi == 0:
            if len(koma) != 1 or koma[0] <= 1 or koma[0] >= len(items) - 1:
                return _hasil("sebagian", alasan="Klausa syarat di depan perlu diikuti koma dan klausa utama.")
            kiri = items[1:koma[0]]
            kanan = items[koma[0] + 1:]
            urutan_syarat_depan = True
        else:
            if len(koma) > 1 or (koma and koma[0] != posisi - 1):
                return _hasil("sebagian", alasan="Koma pada klausa syarat di belakang harus berada tepat sebelum konjungsi.")
            batas_klausa_utama = posisi - 1 if koma else posisi
            kiri = items[:batas_klausa_utama]
            kanan = items[posisi + 1:]
            urutan_syarat_depan = False
        hubungan = "syarat"
        jenis = "majemuk_bertingkat"
    else:
        return None

    if not kiri or not kanan:
        return _hasil("sebagian", alasan="Konjungsi belum menghubungkan dua klausa lengkap.")

    if kata_hubung in {"jika", "kalau"} and not urutan_syarat_depan:
        # Kondisi yang muncul setelah klausa utama dinormalisasi ke urutan
        # frame kondisi-utama agar satu representasi semantik dipakai.
        hasil_kiri = parse(kanan)
        hasil_kanan = parse(kiri)
    else:
        hasil_kiri = parse(kiri)
        hasil_kanan = parse(kanan)
    subjek_tersirat = False

    # Dalam hubungan urutan waktu, subjek klausa kedua boleh dilesapkan
    # bila klausa pertama memiliki subjek eksplisit di posisi awal.
    # Subjek diwariskan secara struktural, bukan ditebak dari konteks lama.
    if (
        hasil_kanan["status"] != "cocok"
        and hubungan in {"urutan_waktu", "penambahan"}
        and hasil_kiri["status"] == "cocok"
        and hasil_kiri.get("unsur")
        and hasil_kiri["unsur"][0].get("fungsi") == "S"
    ):
        unsur_subjek = hasil_kiri["unsur"][0]
        jumlah_token_subjek = len(unsur_subjek.get("lemma", []))
        if (
            jumlah_token_subjek > 0
            and len(kiri) >= jumlah_token_subjek
            and _pos(kanan[0]) == "verba"
        ):
            hasil_kanan = parse(kiri[:jumlah_token_subjek] + kanan)
            subjek_tersirat = hasil_kanan["status"] == "cocok"

    if hasil_kiri["status"] != "cocok" or hasil_kanan["status"] != "cocok":
        return _hasil("sebagian", alasan="Kedua klausa harus cocok dengan pola sederhana yang didukung.", jenis=jenis)

    return {
        "status": "cocok",
        "pola": "MAJEMUK",
        "jenis_kalimat": jenis,
        "unsur": [],
        "klausa": [
            {
                "konjungsi": kata_hubung,
                "hubungan": hubungan,
                "pola": hasil_kiri["pola"],
                "jenis_kalimat": hasil_kiri.get("jenis_kalimat", "deklaratif"),
                "suara": hasil_kiri.get("suara", "aktif"),
                "unsur": hasil_kiri["unsur"],
            },
            {
                "konjungsi": None,
                "hubungan": "utama",
                "pola": hasil_kanan["pola"],
                "jenis_kalimat": hasil_kanan.get("jenis_kalimat", "deklaratif"),
                "suara": hasil_kanan.get("suara", "aktif"),
                "unsur": hasil_kanan["unsur"],
                "subjek_tersirat": subjek_tersirat,
            },
        ],
        "alasan": None,
    }


def _parse_eksistensial(items):
    """Kenali konstruksi eksistensial terbatas 'ada + frasa nominal (+ K)'."""
    if not items or _lemma(items[0]) != "ada" or _pos(items[0]) != "verba":
        return None

    nominal = _frasa_nominal(items, 1)
    unsur = [_unsur("P", items[:1])]
    if nominal is None:
        return _hasil("sebagian", unsur=unsur, alasan="Predikat eksistensial 'ada' harus diikuti frasa nominal.")

    akhir, bagian = nominal
    unsur.append(_unsur("S", bagian))
    if akhir == len(items):
        return _hasil("cocok", "P-S", unsur, jenis="eksistensial")

    keterangan = _frasa_keterangan(items, akhir)
    if keterangan is not None:
        akhir_k, bagian_k = keterangan
        if akhir_k == len(items):
            unsur.append(_unsur("K", bagian_k))
            return _hasil("cocok", "P-S-K", unsur, jenis="eksistensial")

    return _hasil("sebagian", unsur=unsur, alasan="Unsur setelah frasa nominal eksistensial belum didukung.", jenis="eksistensial")


def _penanda_yang(item):
    """Kenali 'yang' sebagai penanda sintaksis nonleksikal di luar kamus."""
    bentuk = item.get("token_normal", item.get("kata", ""))
    return (
        str(bentuk).casefold() == "yang"
        and _lemma(item) is None
        and _pos(item) == "partikel"
        and item.get("status_morfologi") == "ditemukan"
        and item.get("jenis_morfologi") == "penanda_struktural"
    )


def _parse_pertanyaan_subjek_yang(items, pertanyaan):
    """Kenali pola S-P-O: 'siapa yang + verba transitif + objek'."""
    if not pertanyaan or len(items) < 4:
        return None
    if not (
        _lemma(items[0]) == "siapa"
        and _pos(items[0]) == "tanya"
        and _penanda_yang(items[1])
    ):
        return None

    predikat = items[2]
    if _pos(predikat) != "verba" or not _verba_transitif(predikat):
        return _hasil(
            "sebagian",
            unsur=[_unsur("S", items[:1])],
            alasan="Pertanyaan pelaku dengan penanda 'yang' harus diikuti verba transitif yang didukung.",
            jenis="pertanyaan_subjek",
        )

    objek = _frasa_objek(items, 3)
    if objek is None:
        return _hasil(
            "sebagian",
            unsur=[_unsur("S", items[:1]), _unsur("P", items[2:3])],
            alasan="Pertanyaan pelaku dengan verba transitif harus diikuti objek yang dikenali.",
            jenis="pertanyaan_subjek",
        )

    akhir_o, bagian_o = objek
    if akhir_o != len(items):
        return _hasil(
            "sebagian",
            unsur=[
                _unsur("S", items[:1]),
                _unsur("P", items[2:3]),
                _unsur("O", bagian_o),
            ],
            alasan="Token setelah objek pertanyaan pelaku belum didukung.",
            jenis="pertanyaan_subjek",
        )

    unsur = [
        _unsur("S", items[:1]),
        _unsur("P", items[2:3]),
        _unsur("O", bagian_o),
    ]
    return _hasil("cocok", "S-P-O", unsur, jenis="pertanyaan_subjek")


def _parse_pertanyaan_objek_depan(items, pertanyaan):
    """Kenali pola O-S-P: 'apa yang + subjek + verba transitif'."""
    if not pertanyaan or len(items) < 4:
        return None
    if not (
        _lemma(items[0]) == "apa"
        and _pos(items[0]) == "tanya"
        and _penanda_yang(items[1])
    ):
        return None

    subjek = _frasa_nominal(items, 2)
    if subjek is None:
        return _hasil("sebagian", alasan="Penanda 'yang' harus diikuti subjek yang dikenali.", jenis="pertanyaan_objek")
    akhir_s, bagian_s = subjek
    if akhir_s + 1 != len(items):
        return _hasil("sebagian", unsur=[_unsur("S", bagian_s)], alasan="Pertanyaan objek depan harus diikuti satu predikat verbal.", jenis="pertanyaan_objek")

    predikat = items[akhir_s]
    if _pos(predikat) != "verba" or not _verba_transitif(predikat):
        return _hasil("sebagian", unsur=[_unsur("S", bagian_s)], alasan="Predikat pertanyaan objek depan harus berupa verba transitif yang didukung.", jenis="pertanyaan_objek")

    unsur = [
        _unsur("O", items[:1]),
        _unsur("S", bagian_s),
        _unsur("P", items[akhir_s:]),
    ]
    return _hasil("cocok", "O-S-P", unsur, jenis="pertanyaan_objek")


def _parse_pertanyaan_predikat_setelah(items, pertanyaan):
    """Kenali pertanyaan tindakan dengan acuan eksplisit atau kelanjutan urutan.

    Bentuk: apa yang + subjek + verba + setelah/sebelum + verba,
    atau apa yang + subjek + verba + kemudian.
    """
    if not pertanyaan or len(items) < 5:
        return None
    if (
        _lemma(items[0]) != "apa" or _pos(items[0]) != "tanya"
        or not _penanda_yang(items[1])
    ):
        return None

    subjek = _frasa_nominal(items, 2)
    if subjek is None:
        return None
    akhir_s, bagian_s = subjek
    if akhir_s + 2 > len(items):
        return None

    predikat = items[akhir_s]
    penanda_waktu = items[akhir_s + 1]
    acuan_waktu = items[akhir_s + 2] if akhir_s + 2 < len(items) else None
    relasi_waktu = _lemma(penanda_waktu)
    if (
        _pos(predikat) != "verba" or _lemma(predikat) is None
        or relasi_waktu not in {"setelah", "sebelum", "kemudian"}
        or _pos(penanda_waktu) != "konjungsi"
    ):
        return None

    if relasi_waktu == "kemudian":
        # "Kemudian" tanpa verba acuan meminta kejadian berikutnya dalam
        # rantai temporal yang sudah dinyatakan, bukan kejadian sembarang.
        if akhir_s + 2 != len(items):
            return None
        akhir_acuan = akhir_s + 2
    else:
        if acuan_waktu is None or _pos(acuan_waktu) != "verba" or _lemma(acuan_waktu) is None:
            return None
        # Acuan boleh berupa verba saja atau verba beserta objeknya.
        akhir_acuan = akhir_s + 3
        if _verba_transitif(acuan_waktu):
            objek_acuan = _frasa_objek(items, akhir_acuan)
            if objek_acuan is not None:
                akhir_acuan, _ = objek_acuan
        if akhir_acuan != len(items):
            return None

    unsur = [
        _unsur("S", bagian_s),
        _unsur("P", items[akhir_s:akhir_s + 1]),
        _unsur("K", items[akhir_s + 1:akhir_acuan]),
    ]
    jenis_relasi = "setelah" if relasi_waktu == "kemudian" else relasi_waktu
    return _hasil(
        "cocok", "S-P-K", unsur,
        jenis=f"pertanyaan_predikat_{jenis_relasi}",
    )


def _parse_pertanyaan_predikat(items, pertanyaan):
    """Kenali pertanyaan predikat setelah penanda aspek: S + aspek + apa."""
    if not pertanyaan or len(items) < 3:
        return None
    subjek = _frasa_nominal(items, 0)
    if subjek is None:
        return None
    akhir_s, bagian_s = subjek
    awal_p = akhir_s
    while (
        akhir_s < len(items)
        and _pos(items[akhir_s]) == "adverbia"
        and _lemma(items[akhir_s]) in _PENANDA_ASPEK
    ):
        akhir_s += 1
    if akhir_s == awal_p or akhir_s + 1 != len(items):
        return None
    if _lemma(items[akhir_s]) != "apa" or _pos(items[akhir_s]) != "tanya":
        return None
    unsur = [
        _unsur("S", bagian_s),
        _unsur("P", items[awal_p:]),
    ]
    return _hasil("cocok", "S-P", unsur, jenis="pertanyaan_predikat")


def _parse_pertanyaan_pelengkap(items, pertanyaan):
    """Kenali pertanyaan pelengkap pada konstruksi verba modal: S + P + apa."""
    if not pertanyaan or len(items) != 3:
        return None
    subjek = _frasa_nominal(items, 0)
    if subjek is None:
        return None
    akhir_s, bagian_s = subjek
    if akhir_s + 2 != len(items):
        return None
    predikat = items[akhir_s]
    pelengkap_tanya = items[akhir_s + 1]
    if (
        _pos(predikat) != "verba"
        or _lemma(predikat) not in _VERBA_MODAL_DENGAN_PELENGKAP
        or _lemma(pelengkap_tanya) != "apa"
        or _pos(pelengkap_tanya) != "tanya"
    ):
        return None
    unsur = [
        _unsur("S", bagian_s),
        _unsur("P", items[akhir_s:akhir_s + 1]),
        _unsur("Pel", items[akhir_s + 1:]),
    ]
    return _hasil("cocok", "S-P-Pel", unsur, jenis="pertanyaan_pelengkap")


def _parse_pertanyaan_cara_belakang(items, pertanyaan):
    """Kenali pertanyaan cara dengan kata tanya 'bagaimana' di akhir."""
    if not pertanyaan or len(items) < 3:
        return None
    if _lemma(items[-1]) != "bagaimana" or _pos(items[-1]) != "tanya":
        return None

    subjek = _frasa_nominal(items, 0)
    if subjek is None:
        return None
    akhir_s, bagian_s = subjek
    if akhir_s + 2 != len(items):
        return None

    predikat = items[akhir_s]
    if _pos(predikat) not in {"verba", "adjektiva"} or _lemma(predikat) is None:
        return None

    unsur = [
        _unsur("S", bagian_s),
        _unsur("P", items[akhir_s:akhir_s + 1]),
        _unsur("K", items[-1:]),
    ]
    return _hasil("cocok", "S-P-K", unsur, jenis="pertanyaan_cara")


def _parse_pertanyaan_waktu_belakang(items, pertanyaan):
    """Kenali pola S-P-K dengan kata tanya 'kapan' di akhir."""
    if not pertanyaan or len(items) < 3:
        return None
    if _lemma(items[-1]) != "kapan" or _pos(items[-1]) != "tanya":
        return None

    subjek = _frasa_nominal(items, 0)
    if subjek is None:
        return None
    akhir_s, bagian_s = subjek
    if akhir_s + 2 != len(items):
        return None

    predikat = items[akhir_s]
    if _pos(predikat) not in {"verba", "adjektiva"} or _lemma(predikat) is None:
        return None

    unsur = [
        _unsur("S", bagian_s),
        _unsur("P", items[akhir_s:akhir_s + 1]),
        _unsur("K", items[-1:]),
    ]
    return _hasil("cocok", "S-P-K", unsur, jenis="pertanyaan_waktu")


def _parse_pertanyaan_depan(items):
    """Kenali kata/frasa tanya awal yang diikuti klausa sederhana S-P."""
    if len(items) < 2:
        return None

    pertama = _lemma(items[0])
    if _pos(items[0]) != "tanya":
        pertama = None

    if (
        len(items) >= 4
        and pertama is None
        and _lemma(items[0]) == "kepada"
        and _pos(items[0]) == "preposisi"
        and _lemma(items[1]) == "siapa"
        and _pos(items[1]) == "tanya"
    ):
        hasil_klausa = parse(items[2:])
        if hasil_klausa["status"] != "cocok" or hasil_klausa.get("pola") not in {"S-P", "S-P-O"}:
            return _hasil(
                "sebagian",
                unsur=[_unsur("K", items[:2]), *hasil_klausa.get("unsur", [])],
                alasan="Pertanyaan penerima harus diikuti klausa S-P atau S-P-O yang lengkap.",
                jenis="pertanyaan_penerima",
            )
        return _hasil(
            "cocok", "K-S-P" if hasil_klausa.get("pola") == "S-P" else "K-S-P-O",
            [_unsur("K", items[:2]), *hasil_klausa["unsur"]],
            jenis="pertanyaan_penerima",
        )

    # Bentuk eliptis "Apa akibatnya?" menyerahkan acuan penyebab
    # kepada Dialog Manager; parser tidak menebak kejadian yang dimaksud.
    if (
        pertama == "apa"
        and len(items) == 2
        and _lemma(items[1]) == "akibat"
        and _pos(items[1]) == "nomina"
    ):
        return _hasil(
            "cocok", "TANYA-AKIBAT-ELIPTIS",
            [_unsur("K", items)],
            jenis="pertanyaan_akibat_eliptis",
        )

    # Pertanyaan akibat mengikat klausa penyebab yang disebutkan
    # secara eksplisit: "apa akibat (dari) aku sakit?".
    if (
        pertama == "apa"
        and len(items) >= 4
        and _lemma(items[1]) == "akibat"
        and _pos(items[1]) == "nomina"
    ):
        awal_klausa = 2
        if (
            len(items) > 2
            and _lemma(items[2]) == "dari"
            and _pos(items[2]) == "preposisi"
        ):
            awal_klausa = 3
        hasil_klausa = parse(items[awal_klausa:])
        if hasil_klausa["status"] != "cocok" or hasil_klausa.get("pola") != "S-P":
            return _hasil(
                "sebagian",
                unsur=[_unsur("K", items[:awal_klausa]), *hasil_klausa.get("unsur", [])],
                alasan="Pertanyaan akibat harus menyebut klausa penyebab S-P yang lengkap.",
                jenis="pertanyaan_akibat",
            )
        return _hasil(
            "cocok", "TANYA-AKIBAT-S-P",
            [_unsur("K", items[:awal_klausa]), *hasil_klausa["unsur"]],
            jenis="pertanyaan_akibat",
        )

    if pertama == "bila":
        awal_klausa = 1
        label_k = items[:1]
        jenis = "pertanyaan_waktu"
    elif pertama in {"mengapa", "kenapa"}:
        awal_klausa = 1
        label_k = items[:1]
        jenis = "pertanyaan_alasan"
    elif pertama == "bagaimana":
        awal_klausa = 1
        label_k = items[:1]
        jenis = "pertanyaan_cara"
    elif (
        len(items) >= 3
        and _pos(items[0]) == "preposisi"
        and _lemma(items[0]) in {"di", "ke", "dari"}
        and _pos(items[1]) == "tanya"
        and _lemma(items[1]) == "mana"
    ):
        awal_klausa = 2
        label_k = items[:2]
        jenis = {
            "di": "pertanyaan_lokasi",
            "ke": "pertanyaan_tujuan",
            "dari": "pertanyaan_asal",
        }[_lemma(items[0])]
    else:
        return None

    hasil_klausa = parse(items[awal_klausa:])
    unsur = [_unsur("K", label_k), *hasil_klausa.get("unsur", [])]
    if hasil_klausa["status"] != "cocok" or hasil_klausa.get("pola") != "S-P":
        return _hasil(
            "sebagian",
            unsur=unsur,
            alasan="Kata tanya awal harus diikuti klausa sederhana S-P yang lengkap.",
            jenis=jenis,
        )

    return _hasil("cocok", "K-S-P", unsur, jenis=jenis)


def parse(hasil_morfologi, allow_verbal_fragment=False):
    """Parse satu kalimat dari hasil pencocokan kata oleh Parser.

    Menghasilkan status 'cocok', 'sebagian', atau 'tidak_cocok'.
    Parser tidak menebak lemma/POS dan hanya menerapkan pola yang
    secara eksplisit didukung.
    """
    _validasi_hasil(hasil_morfologi)
    items = list(hasil_morfologi)

    # Simpan jenis tanda baca akhir sebelum dikeluarkan dari unsur sintaksis.
    tanda_akhir = None
    if items and _bukan_kata(items[-1]):
        tanda_akhir = _token(items[-1])
        items.pop()
    pertanyaan = tanda_akhir == "?"

    if not items or not any(not _bukan_kata(item) for item in items):
        return _hasil("tidak_cocok", alasan="Kalimat tidak memiliki token kata.")

    # Hanya satu tanda baca penutup yang didukung. Jangan diam-diam
    # membuang koma/tanda baca tambahan di akhir kalimat.
    if _bukan_kata(items[-1]):
        return _hasil("sebagian", alasan="Rangkaian tanda baca akhir belum didukung.")

    # Pertanyaan sosial "apa kabar?" menanyakan keadaan lawan bicara.
    if (
        pertanyaan and len(items) == 2
        and _lemma(items[0]) == "apa" and _pos(items[0]) == "tanya"
        and _lemma(items[1]) == "kabar" and _pos(items[1]) == "nomina"
    ):
        return _hasil(
            "cocok", "TANYA-KABAR",
            [_unsur("T", items[:1]), _unsur("S", items[1:])],
            jenis="pertanyaan_kabar",
        )

    # "Siapa namamu?" adalah pertanyaan identitas dengan klitik posesif -mu.
    if (
        pertanyaan and len(items) == 2
        and _lemma(items[0]) == "siapa" and _pos(items[0]) == "tanya"
        and _lemma(items[1]) == "nama" and _pos(items[1]) == "nomina"
        and items[1].get("jenis_morfologi") == "klitik_pronominal"
        and str(items[1].get("token_normal", "")).endswith("mu")
    ):
        return _hasil(
            "cocok", "TANYA-IDENTITAS",
            [_unsur("T", items[:1]), _unsur("S", items[1:])],
            jenis="pertanyaan_identitas",
        )

    # Pertanyaan alasan eliptis merujuk pada ujaran sebelumnya.
    if (
        len(items) == 1
        and _lemma(items[0]) in {"kenapa", "mengapa"}
        and _pos(items[0]) == "tanya"
        and pertanyaan
    ):
        return _hasil(
            "cocok", "FRAGMEN-PERTANYAAN-ALASAN",
            [_unsur("K", items)], jenis="pertanyaan_alasan_eliptis",
        )

    # Fragmen tujuan sebagai jawaban ringkas, misalnya "Untuk belajar."
    if (
        len(items) >= 2
        and _lemma(items[0]) == "untuk"
        and _pos(items[0]) == "preposisi"
        and all(_lemma(item) is not None for item in items[1:])
        and all(_pos(item) in {"verba", "nomina", "adjektiva", "adverbia"} for item in items[1:])
        and tanda_akhir in {None, ".", "!"}
    ):
        return _hasil(
            "cocok", "FRAGMEN-TUJUAN",
            [_unsur("K", items)], jenis="fragmen_tujuan",
        )

    perbandingan = _parse_perbandingan(items)
    if perbandingan is not None:
        return perbandingan

    # Pertanyaan tindakan dengan batasan temporal: apa yang + S + P + setelah/sebelum + V.
    pertanyaan_predikat_temporal = _parse_pertanyaan_predikat_setelah(items, pertanyaan)
    if pertanyaan_predikat_temporal is not None:
        return pertanyaan_predikat_temporal

    majemuk = _parse_majemuk(items, tanda_akhir)
    if majemuk is not None:
        return majemuk

    # Token tanda baca di tengah kalimat dan token unknown tidak boleh
    # dilewati agar parser tidak membentuk struktur palsu.
    for item in items:
        if _bukan_kata(item):
            return _hasil("sebagian", alasan="Tanda baca di tengah kalimat belum didukung.")
        if _penanda_yang(item):
            continue
        if _lemma(item) is None or _pos(item) == "unknown":
            return _hasil("sebagian", alasan=f"Token tidak dikenal: {_token(item)}.")

    # Ungkapan terima kasih merupakan fragmen sosial, bukan klausa S-P.
    # Pengenalan dibatasi pada dua lema/POS yang tepat; tidak membentuk unsur sintaksis.
    pola_frasa_sosial = {
        ("terima", "kasih"): ("verba", "nomina"),
        ("sampai", "jumpa"): ("preposisi", "verba"),
        ("selamat", "tinggal"): ("interjeksi", "verba"),
    }
    lemmas_sosial = tuple(_lemma(item) for item in items)
    poses_sosial = tuple(_pos(item) for item in items)
    pasangan_sosial = (
        lemmas_sosial in pola_frasa_sosial
        and poses_sosial == pola_frasa_sosial[lemmas_sosial]
        and tanda_akhir in {None, ".", "!"}
    )
    interjeksi_sosial = (
        len(items) == 1
        and _lemma(items[0]) in {"maaf", "permisi"}
        and _pos(items[0]) == "interjeksi"
        and tanda_akhir in {None, ".", "!"}
    )
    if pasangan_sosial or interjeksi_sosial:
        hasil_sosial = _hasil(
            "cocok", "FRAGMEN-SOSIAL", [],
            jenis="fragmen_sosial",
        )
        hasil_sosial["bukti_leksikal"] = [
            {"lemma": _lemma(item), "pos": _pos(item)} for item in items
        ]
        return hasil_sosial

    # Konstruksi eksistensial 'ada + FN (+ K)' berbeda dari S-P-O.
    eksistensial = _parse_eksistensial(items)
    if eksistensial is not None:
        return eksistensial

    # Perintah dikenali dari tanda seru dan pola awal yang ditetapkan.
    perintah = _parse_perintah(items, tanda_akhir)
    if perintah is not None:
        return perintah

    # Fragmen verbal dapat berupa predikat tunggal atau frasa predikat
    # dengan objek, misalnya "mandi" dan "makan nasi". Fungsi pragmatisnya
    # (termasuk jawaban tujuan) ditentukan dari konteks percakapan.
    if (
        len(items) >= 1
        and _pos(items[0]) == "verba"
        and _lemma(items[0]) is not None
        and tanda_akhir in {None, ".", "!"}
    ):
        if len(items) == 1:
            return _hasil(
                "cocok", "FRAGMEN-VERBAL",
                [_unsur("K", items)], jenis="fragmen_verbal",
            )
        sisa_dikenali = (
            allow_verbal_fragment
            and all(_lemma(item) is not None for item in items[1:])
            and all(_pos(item) in {"nomina", "pronomina", "adjektiva"} for item in items[1:])
        )
        if sisa_dikenali:
            return _hasil(
                "cocok", "FRAGMEN-VERBAL",
                [_unsur("K", items)], jenis="fragmen_verbal",
            )

    # Pertanyaan pelaku dengan penanda depan: "siapa yang + P + O".
    pertanyaan_subjek_yang = _parse_pertanyaan_subjek_yang(items, pertanyaan)
    if pertanyaan_subjek_yang is not None:
        return pertanyaan_subjek_yang

    # Pertanyaan objek dengan penanda depan: "apa yang + S + P".
    pertanyaan_objek_depan = _parse_pertanyaan_objek_depan(items, pertanyaan)
    if pertanyaan_objek_depan is not None:
        return pertanyaan_objek_depan

    # Pertanyaan predikat dengan penanda aspek setelah subjek: S + aspek + apa.
    # Pertanyaan pelengkap pada konstruksi verba modal: S + P + apa.
    pertanyaan_pelengkap = _parse_pertanyaan_pelengkap(items, pertanyaan)
    if pertanyaan_pelengkap is not None:
        return pertanyaan_pelengkap

    pertanyaan_predikat = _parse_pertanyaan_predikat(items, pertanyaan)
    if pertanyaan_predikat is not None:
        return pertanyaan_predikat

    # Pertanyaan cara dengan kata tanya di akhir: S-P-K.
    pertanyaan_cara_belakang = _parse_pertanyaan_cara_belakang(items, pertanyaan)
    if pertanyaan_cara_belakang is not None:
        return pertanyaan_cara_belakang

    # Pertanyaan waktu dengan kata tanya di akhir: S-P-K.
    pertanyaan_waktu_belakang = _parse_pertanyaan_waktu_belakang(items, pertanyaan)
    if pertanyaan_waktu_belakang is not None:
        return pertanyaan_waktu_belakang

    # Pertanyaan dengan kata/frasa tanya di awal dan klausa sederhana S-P.
    pertanyaan_depan = _parse_pertanyaan_depan(items) if pertanyaan else None
    if pertanyaan_depan is not None:
        return pertanyaan_depan

    # Pertanyaan subjek: kata tanya siapa mengisi posisi S.
    if (
        pertanyaan and len(items) >= 2
        and _lemma(items[0]) == "siapa" and _pos(items[0]) == "tanya"
        and _pos(items[1]) in {"verba", "adjektiva"}
    ):
        unsur = [_unsur("S", items[:1]), _unsur("P", items[1:])]
        return _hasil("cocok", "S-P", unsur, jenis="pertanyaan_subjek")

    # Pertanyaan waktu dengan kapan di awal: K + S + P.
    if (
        pertanyaan and len(items) >= 3
        and _lemma(items[0]) == "kapan" and _pos(items[0]) == "tanya"
    ):
        subjek = _frasa_nominal(items, 1)
        if subjek is not None:
            akhir_s, bagian_s = subjek
            if akhir_s < len(items) and akhir_s + 1 == len(items):
                predikat = items[akhir_s]
                if _pos(predikat) in {"verba", "adjektiva"}:
                    unsur = [
                        _unsur("K", items[:1]),
                        _unsur("S", bagian_s),
                        _unsur("P", items[akhir_s:]),
                    ]
                    return _hasil("cocok", "K-S-P", unsur, jenis="pertanyaan_waktu")

    # Variasi deklaratif dengan keterangan di depan: K-S-P.
    # Cakupan awal hanya menerima satu K sederhana di awal dan S-P sesudahnya.
    keterangan_depan = _frasa_keterangan(items, 0)
    if keterangan_depan is not None:
        akhir_k, bagian_k = keterangan_depan
        unsur_depan = [_unsur("K", bagian_k)]
        subjek_depan = _frasa_nominal(items, akhir_k)
        if subjek_depan is None:
            return _hasil("sebagian", unsur=unsur_depan, alasan="Keterangan depan belum diikuti subjek yang dikenali.")
        akhir_s, bagian_s = subjek_depan
        unsur_depan.append(_unsur("S", bagian_s))
        if akhir_s >= len(items):
            return _hasil("sebagian", unsur=unsur_depan, alasan="Predikat setelah subjek belum ditemukan.")
        predikat_depan = items[akhir_s]
        if _pos(predikat_depan) not in {"verba", "adjektiva"} or _lemma(predikat_depan) is None:
            return _hasil("sebagian", unsur=unsur_depan, alasan="Predikat setelah keterangan depan dan subjek belum sesuai pola.")
        unsur_depan.append(_unsur("P", items[akhir_s:akhir_s + 1]))
        if akhir_s + 1 == len(items):
            return _hasil("cocok", "K-S-P", unsur_depan)
        return _hasil("sebagian", unsur=unsur_depan, alasan="Token setelah pola K-S-P belum didukung.")
    subjek = _frasa_nominal(items, 0)
    if subjek is None:
        return _hasil("tidak_cocok", alasan="Subjek awal bukan frasa nomina/pronomina yang didukung.")

    indeks, bagian_s = subjek
    unsur = [_unsur("S", bagian_s)]
    if indeks >= len(items):
        return _hasil("sebagian", unsur=unsur, alasan="Predikat tidak ditemukan.")

    # Negasi dan penanda aspek sebelum verba merupakan bagian dari unsur P.
    # Penanda aspek dikenali dari kelas/fungsi gramatikalnya, bukan dari dialog.
    awal_p = indeks
    while (
        indeks < len(items)
        and _pos(items[indeks]) == "adverbia"
        and _lemma(items[indeks]) in (_NEGATOR_VERBAL | _PENANDA_ASPEK)
    ):
        indeks += 1
    jumlah_negasi = sum(
        1 for item in items[awal_p:indeks]
        if _lemma(item) in _NEGATOR_VERBAL
    )
    if jumlah_negasi > 1:
        return _hasil(
            "sebagian", unsur=unsur,
            alasan="Lebih dari satu penanda negasi dalam satu predikat belum didukung.",
        )
    if indeks >= len(items):
        return _hasil("sebagian", unsur=unsur, alasan="Predikat setelah penanda negasi/aspek tidak ditemukan.")

    predikat = items[indeks]
    if _pos(predikat) not in {"verba", "adjektiva"} or _lemma(predikat) is None:
        # Konstruksi nominal negatif sederhana: Dia bukan guru.
        if (
            awal_p == indeks
            and _lemma(predikat) == "bukan"
            and _pos(predikat) == "adverbia"
            and indeks + 1 < len(items)
            and _pos(items[indeks + 1]) == "nomina"
            and _lemma(items[indeks + 1]) is not None
            and indeks + 2 == len(items)
        ):
            unsur.append(_unsur("P", items[indeks:]))
            return _hasil("cocok", "S-P", unsur, jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif")
        return _hasil("sebagian", unsur=unsur, alasan="Predikat tidak sesuai pola dasar.")

    indeks += 1
    unsur.append(_unsur("P", items[awal_p:indeks]))

    # Konstruksi pasif beragen eksplisit: pasien + di-verba + oleh + agen.
    # Agen dipetakan kembali ke peran pelaku pada frame semantik.
    if _verba_pasif(predikat):
        if indeks < len(items) and _lemma(items[indeks]) == "oleh" and _pos(items[indeks]) == "preposisi":
            agen = _frasa_nominal(items, indeks + 1)
            if agen is not None:
                akhir_agen, bagian_agen = agen
                if akhir_agen == len(items):
                    unsur.append(_unsur("A", bagian_agen))
                    hasil = _hasil("cocok", "S-P-A", unsur)
                    hasil["suara"] = "pasif"
                    return hasil
        return _hasil(
            "sebagian",
            unsur=unsur,
            alasan="Konstruksi pasif pada cakupan ini memerlukan agen eksplisit dengan penanda 'oleh'.",
        )

    # Verba modal memerlukan pelengkap; verba "suka" juga dapat
    # mengambil pelengkap verbal, misalnya "suka menyendiri".
    # Pelengkap dipisahkan dari predikat agar tidak keliru dibaca sebagai objek.
    # Metadata valensi bentuk turunan lebih spesifik daripada perilaku
    # lemma dasar. Misalnya "menginginkan" dan "memerlukan" transitif,
    # bukan modal yang meminta Pel seperti "ingin" dan "perlu".
    valensi_eksplisit = predikat.get("valensi") in {"transitif", "intransitif"}
    perlu_pelengkap_verbal = (
        not valensi_eksplisit
        and (
            _lemma(predikat) in _VERBA_MODAL_DENGAN_PELENGKAP
            or (
                _lemma(predikat) == "suka"
                and indeks < len(items)
                and _pos(items[indeks]) == "verba"
            )
        )
    )
    if perlu_pelengkap_verbal:
        pelengkap = _frasa_pelengkap_modal(items, indeks, _lemma(predikat))
        if pelengkap is not None:
            akhir, bagian = pelengkap
            unsur.append(_unsur("Pel", bagian))
            if akhir == len(items):
                return _hasil(
                    "cocok", "S-P-Pel", unsur,
                    jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
                )

            # Pelengkap verbal transitif dapat diikuti objek, misalnya
            # "ingin menyampaikan sesuatu". Valensi ditentukan dari metadata sintaksis verba yang dikenali.
            if (
                len(bagian) == 1
                and _pos(bagian[0]) == "verba"
                and _verba_transitif(bagian[0])
            ):
                # Pada pertanyaan modal, "apa" dapat mengisi objek verba
                # yang menjadi pelengkap, misalnya "Kamu mau makan apa?".
                if (
                    pertanyaan
                    and akhir + 1 == len(items)
                    and _lemma(items[akhir]) == "apa"
                    and _pos(items[akhir]) == "tanya"
                ):
                    unsur.append(_unsur("O", items[akhir:]))
                    return _hasil(
                        "cocok", "S-P-Pel-O", unsur,
                        jenis="pertanyaan_objek",
                    )

                objek_pelengkap = _frasa_objek(items, akhir)
                if objek_pelengkap is not None:
                    akhir_o, bagian_o = objek_pelengkap
                    unsur.append(_unsur("O", bagian_o))
                    if akhir_o == len(items):
                        return _hasil(
                            "cocok", "S-P-Pel-O", unsur,
                            jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
                        )
                    keterangan_o = _frasa_keterangan(items, akhir_o)
                    if keterangan_o is not None:
                        akhir_k, bagian_k = keterangan_o
                        if akhir_k == len(items):
                            unsur.append(_unsur("K", bagian_k))
                            return _hasil(
                                "cocok", "S-P-Pel-O-K", unsur,
                                jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
                            )

            # Keterangan dapat mengikuti pelengkap verbal pada konstruksi modal,
            # misalnya "harus menjemputku di rumah".
            keterangan = _frasa_keterangan(items, akhir)
            if keterangan is not None:
                akhir_k, bagian_k = keterangan
                if akhir_k == len(items):
                    unsur.append(_unsur("K", bagian_k))
                    return _hasil(
                        "cocok", "S-P-Pel-K", unsur,
                        jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
                    )
            return _hasil("sebagian", unsur=unsur, alasan="Token setelah pelengkap modal belum didukung.")
        return _hasil("sebagian", unsur=unsur, alasan="Predikat modal memerlukan pelengkap verbal atau nominal yang didukung.")

    if indeks == len(items):
        return _hasil(
            "cocok", "S-P", unsur,
            jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
        )

    # Pertanyaan objek: kata tanya apa mengisi posisi O setelah verba
    # transitif yang secara eksplisit didukung.
    if (
        pertanyaan and indeks + 1 == len(items)
        and _pos(predikat) == "verba"
        and _verba_transitif(predikat)
        and _lemma(items[indeks]) == "apa"
        and _pos(items[indeks]) == "tanya"
    ):
        unsur.append(_unsur("O", items[indeks:]))
        return _hasil("cocok", "S-P-O", unsur, jenis="pertanyaan_objek")

    # Pertanyaan jumlah: verba transitif diikuti frasa "berapa + nomina".
    if (
        pertanyaan
        and _pos(predikat) == "verba"
        and _lemma(predikat) in _VERBA_TRANSITIF_DASAR
    ):
        kuantitas = _frasa_kuantitas(items, indeks)
        if kuantitas is not None:
            akhir, bagian = kuantitas
            unsur.append(_unsur("O", bagian))
            if akhir == len(items):
                return _hasil("cocok", "S-P-O", unsur, jenis="pertanyaan_jumlah")
            return _hasil(
                "sebagian", unsur=unsur,
                alasan="Token setelah frasa kuantitatif belum didukung.",
                jenis="pertanyaan_jumlah",
            )

    # Pola S-P-Pel dibatasi pada verba jadi sesuai spesifikasi.
    if _lemma(predikat) == "jadi" and not _verba_transitif(predikat):
        pelengkap = _frasa_nominal(items, indeks)
        if pelengkap is not None:
            akhir, bagian = pelengkap
            if akhir == len(items):
                unsur.append(_unsur("Pel", bagian))
                return _hasil("cocok", "S-P-Pel", unsur)

    # O hanya dikenali pada verba transitif yang secara eksplisit
    # ditetapkan dalam cakupan parser tahap awal.
    if _pos(predikat) == "verba" and _verba_transitif(predikat):
        objek = _frasa_objek(items, indeks)
        if objek is not None:
            akhir, bagian = objek
            unsur.append(_unsur("O", bagian))
            indeks = akhir
            if indeks == len(items):
                return _hasil(
                    "cocok", "S-P-O", unsur,
                    jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
                )
            keterangan = _frasa_keterangan(items, indeks)
            if keterangan is not None:
                akhir_k, bagian_k = keterangan
                if akhir_k == len(items):
                    unsur.append(_unsur("K", bagian_k))
                    return _hasil(
                        "cocok", "S-P-O-K", unsur,
                        jenis="pertanyaan_ya_tidak" if pertanyaan else "deklaratif",
                    )
            return _hasil("sebagian", unsur=unsur, alasan="Sisa kalimat setelah objek belum cocok dengan pola K.")

    # K sederhana dapat mengikuti predikat pada pola S-P-K.
    keterangan = _frasa_keterangan(items, indeks)
    if keterangan is not None:
        akhir, bagian = keterangan
        if akhir == len(items):
            unsur.append(_unsur("K", bagian))
            return _hasil("cocok", "S-P-K", unsur)

    return _hasil("sebagian", unsur=unsur, alasan="Ada token tersisa yang tidak cocok dengan pola deklaratif dasar.")

def _analisis_kamus_langsung(teks, kamus):
    """Petakan bentuk permukaan hanya melalui lemma/turunan yang terdaftar."""
    from src.normalizer import normalisasi
    from src.tokenizer import tokenisasi

    tokens_asli = tokenisasi(teks)
    turunan = getattr(kamus, "turunan", {})

    # Pisahkan preposisi yang keliru ditulis menempel pada nomina,
    # hanya jika kedua bagiannya memang terdaftar di kamus.
    tokens_terurai = []
    for posisi, token in enumerate(tokens_asli):
        normal = normalisasi([token])[0]

        # Pertahankan potongan awal bentuk berhubung jika gabungan tiga
        # tokennya terdaftar utuh sebagai turunan. Ini mencegah awalan
        # "ke-" pada bentuk seperti "kebarat-baratan" dibaca sebagai
        # preposisi yang menempel.
        bentuk_hubung_terdaftar = (
            posisi + 2 < len(tokens_asli)
            and tokens_asli[posisi + 1] == "-"
            and f"{normal}-{normalisasi([tokens_asli[posisi + 2]])[0]}" in turunan
        )
        if bentuk_hubung_terdaftar:
            tokens_terurai.append(token)
            continue

        if normal not in kamus and normal not in turunan:
            for preposisi in ("dari", "di", "ke"):
                sisa = normal[len(preposisi):] if normal.startswith(preposisi) else ""
                if (
                    sisa
                    and kamus.get(preposisi) == "preposisi"
                    and (sisa in kamus or sisa in turunan)
                ):
                    tokens_terurai.extend((
                        token[:len(preposisi)],
                        token[len(preposisi):],
                    ))
                    break
            else:
                tokens_terurai.append(token)
        else:
            tokens_terurai.append(token)

    tokens_asli = tokens_terurai
    tokens_normal = normalisasi(tokens_asli)
    hasil = []
    indeks = 0

    while indeks < len(tokens_asli):
        asli = tokens_asli[indeks]
        normal = tokens_normal[indeks]

        # Reduplikasi hanya digabung jika bentuk lengkapnya tercatat di kamus.
        if indeks + 2 < len(tokens_asli) and tokens_normal[indeks + 1] == "-":
            bentuk_ulang = f"{normal}-{tokens_normal[indeks + 2]}"
            data_ulang = turunan.get(bentuk_ulang)
            if data_ulang is not None:
                hasil.append({
                    "kata": f"{asli}-{tokens_asli[indeks + 2]}",
                    "token_normal": bentuk_ulang,
                    "lemma": data_ulang["lemma"],
                    "pos": data_ulang["pos"],
                    "status_morfologi": "ditemukan",
                    "jenis_morfologi": "reduplikasi_terdaftar",
                })
                indeks += 3
                continue

        if not normal or not normal[0].isalnum():
            item = {"kata": asli, "token_normal": normal, "lemma": None,
                    "pos": "tanda_baca", "status_morfologi": "bukan_kata",
                    "jenis_morfologi": "tanda_baca"}
        elif normal == "yang":
            item = {"kata": asli, "token_normal": normal, "lemma": None,
                    "pos": "partikel", "status_morfologi": "ditemukan",
                    "jenis_morfologi": "penanda_struktural"}
        elif normal in kamus:
            item = {"kata": asli, "token_normal": normal, "lemma": normal,
                    "pos": kamus[normal], "status_morfologi": "ditemukan",
                    "jenis_morfologi": "kata_dasar"}
        elif normal in turunan:
            data = turunan[normal]
            item = {"kata": asli, "token_normal": normal,
                    "lemma": data["lemma"], "pos": data["pos"],
                    "status_morfologi": "ditemukan",
                    "jenis_morfologi": "turunan_terdaftar",
                    **({"valensi": data["valensi"]} if "valensi" in data else {}),
                    **({"suara": data["suara"]} if "suara" in data else {})}
        else:
            # Klitik pronominal -ku, -mu, dan -nya dikenali secara produktif
            # pada token yang dasarnya sudah dikenal kamus. Ini tidak menambah
            # entri kamus dan tidak mengubah aturan untuk bentuk yang sudah
            # terdaftar secara eksplisit.
            dasar_klitik = None
            for klitik in ("nya", "ku", "mu"):
                if normal.endswith(klitik) and len(normal) > len(klitik):
                    calon_dasar = normal[:-len(klitik)]
                    if calon_dasar in kamus:
                        dasar_klitik = {
                            "lemma": calon_dasar,
                            "pos": kamus[calon_dasar],
                        }
                        break
                    if calon_dasar in turunan:
                        data_dasar = turunan[calon_dasar]
                        dasar_klitik = {
                            "lemma": data_dasar["lemma"],
                            "pos": data_dasar["pos"],
                            **({"valensi": data_dasar["valensi"]} if "valensi" in data_dasar else {}),
                            **({"suara": data_dasar["suara"]} if "suara" in data_dasar else {}),
                        }
                        break
            if dasar_klitik is not None:
                item = {
                    "kata": asli,
                    "token_normal": normal,
                    "lemma": dasar_klitik["lemma"],
                    "pos": dasar_klitik["pos"],
                    "status_morfologi": "ditemukan",
                    "jenis_morfologi": "klitik_pronominal",
                    "bentuk_dasar": normal[:-3] if normal.endswith("nya") else normal[:-2],
                    **({"valensi": dasar_klitik["valensi"]} if "valensi" in dasar_klitik else {}),
                    **({"suara": dasar_klitik["suara"]} if "suara" in dasar_klitik else {}),
                }
            else:
                item = {"kata": asli, "token_normal": normal, "lemma": None,
                        "pos": "unknown", "status_morfologi": "tidak_ditemukan",
                        "jenis_morfologi": "belum_dikenali"}
        hasil.append(item)
        indeks += 1
    return hasil


def parse_teks(teks, kamus, allow_verbal_fragment=False):
    """Jalankan tokenisasi, pencocokan kamus langsung, lalu parser."""
    return parse(
        _analisis_kamus_langsung(teks, kamus),
        allow_verbal_fragment=allow_verbal_fragment,
    )
