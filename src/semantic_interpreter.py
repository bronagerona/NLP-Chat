"""Semantic Interpreter untuk representasi makna kalimat hasil parser."""

from collections.abc import Mapping


_NEGASI = {"tidak", "tak", "belum", "bukan", "jangan"}
_NEGASI_NON_LARANGAN = {"tidak", "tak", "belum", "bukan"}
_PENANDA_ASPEK = {"sedang", "sudah", "masih", "pernah"}
_KATA_WAKTU = {
    "sekarang", "kemarin", "besok", "nanti", "tadi", "dulu", "kapan",
    "segera", "selalu", "sering", "jarang", "bila", "setelah", "sebelum",
}


def _validasi_parser(hasil):
    if not isinstance(hasil, Mapping):
        raise TypeError("Hasil parser harus berupa mapping.")
    if hasil.get("status") not in {"cocok", "sebagian", "tidak_cocok"}:
        raise ValueError("Status hasil parser tidak dikenal.")
    if not isinstance(hasil.get("unsur", []), list):
        raise TypeError("Unsur parser harus berupa list.")
    if "klausa" in hasil and not isinstance(hasil["klausa"], list):
        raise TypeError("Klausa parser harus berupa list.")


def _unsur(hasil, fungsi):
    return next(
        (item for item in hasil.get("unsur", []) if item.get("fungsi") == fungsi),
        None,
    )


def _lemmas(item):
    if not item:
        return []
    return [lemma for lemma in item.get("lemma", []) if lemma is not None]


def _pos(item):
    if not item:
        return []
    return item.get("pos", [])


def _makna_untuk_lemmas(lemmas, poses, kamus_records=None):
    """Ambil makna langsung dari record lemma; tidak melakukan pemilihan sense."""
    hasil = []
    records = kamus_records if isinstance(kamus_records, Mapping) else {}
    for lemma, pos in zip(lemmas, poses):
        record = records.get(lemma)
        makna = record.get("makna") if isinstance(record, Mapping) and record.get("pos") == pos else None
        hasil.append(makna if isinstance(makna, str) and makna.strip() else None)
    return hasil


def _peran(item, kamus_records=None):
    if item is None:
        return None
    lemmas = _lemmas(item)
    pos = _pos(item)
    pronominal = "pronomina" in pos
    verbal = "verba" in pos
    jenis = (
        "rujukan_pronominal" if pronominal
        else "pelengkap_verbal" if verbal
        else "entitas_nominal"
    )
    hasil = {
        "lemma": lemmas,
        "kata": list(item.get("kata", [])),
        "jenis": jenis,
        "makna": _makna_untuk_lemmas(lemmas, pos, kamus_records),
    }
    if pronominal:
        hasil["status_rujukan"] = "belum_ditentukan"
    elif verbal:
        hasil["status_rujukan"] = "bukan_rujukan"
    else:
        hasil["status_rujukan"] = "disebutkan_dalam_teks"
    return hasil


def _analisis_predikat(item, kamus_records=None):
    lemmas = _lemmas(item)
    pos = _pos(item)
    negasi = [lemma for lemma in lemmas if lemma in _NEGASI]
    aspek = [lemma for lemma in lemmas if lemma in _PENANDA_ASPEK]
    indeks_inti = [
        indeks for indeks, (lemma, kategori) in enumerate(zip(lemmas, pos))
        if lemma not in _NEGASI and lemma not in _PENANDA_ASPEK
        and kategori != "tanya"
    ]
    inti = [lemmas[indeks] for indeks in indeks_inti]
    pos_inti = [pos[indeks] for indeks in indeks_inti]
    bentuk_asli = item.get("kata", [])
    kata_inti = [
        bentuk_asli[indeks] for indeks in indeks_inti
        if indeks < len(bentuk_asli)
    ]
    if "jangan" in negasi:
        polaritas = "larangan"
    elif negasi:
        polaritas = "negatif"
    else:
        polaritas = "positif"

    if "verba" in pos_inti:
        kategori = "tindakan"
    elif "adjektiva" in pos_inti:
        kategori = "keadaan"
    elif "nomina" in pos_inti and "bukan" in negasi:
        kategori = "identitas"
    else:
        kategori = "belum_diklasifikasikan"

    return {
        "lemma": inti,
        "kata": kata_inti,
        "kategori": kategori,
        "polaritas": polaritas,
        "negasi": negasi,
        "aspek": aspek,
        "makna": _makna_untuk_lemmas(inti, pos_inti, kamus_records),
    }


def _penerima(item, kamus_records=None):
    """Ambil pihak yang ditandai preposisi kepada sebagai peran penerima."""
    lemmas = _lemmas(item)
    if not lemmas or lemmas[0] != "kepada" or len(lemmas) < 2:
        return None
    bagian = {
        "lemma": lemmas[1:],
        "kata": list(item.get("kata", []))[1:],
        "pos": list(item.get("pos", []))[1:],
    }
    return _peran(bagian, kamus_records)


def _keterangan(item, kamus_records=None):
    if item is None:
        return []
    lemmas = _lemmas(item)
    if lemmas and lemmas[0] == "kepada":
        return []
    pos = _pos(item)
    if not lemmas:
        return []
    if any(lemma in _KATA_WAKTU for lemma in lemmas):
        jenis = "waktu"
    elif "perlahan" in lemmas or "perlahan-lahan" in lemmas:
        # Kedua lema ini secara eksplisit menyatakan cara/kecepatan tindakan.
        jenis = "cara"
    elif any(lemma in {"mengapa", "kenapa"} for lemma in lemmas):
        jenis = "alasan"
    elif "bagaimana" in lemmas:
        jenis = "cara"
    elif "preposisi" in pos:
        preposisi = lemmas[0]
        jenis = {
            "di": "tempat",
            "ke": "tujuan",
            "dari": "asal",
            "pada": "waktu_atau_lokasi",
        }.get(preposisi, "frasa_preposisional")
    else:
        jenis = "keterangan_lain"
    return [{
        "lemma": lemmas,
        "jenis": jenis,
        "kata": list(item.get("kata", [])),
        "makna": _makna_untuk_lemmas(lemmas, pos, kamus_records),
    }]


def interpretasi_semantik(hasil_parser, kamus_records=None):
    """Ubah struktur parser menjadi frame semantik tanpa menebak konteks."""
    _validasi_parser(hasil_parser)
    status_parser = hasil_parser["status"]

    if status_parser == "tidak_cocok":
        return {
            "status": "tidak_tersedia",
            "jenis_kalimat": hasil_parser.get("jenis_kalimat"),
            "makna": None,
            "alasan": hasil_parser.get("alasan"),
        }

    if hasil_parser.get("jenis_kalimat") in {
        "pertanyaan_alasan_eliptis", "pertanyaan_akibat_eliptis"
    }:
        target = (
            "akibat"
            if hasil_parser.get("jenis_kalimat") == "pertanyaan_akibat_eliptis"
            else "alasan"
        )
        return {
            "status": "lengkap",
            "jenis_kalimat": hasil_parser.get("jenis_kalimat"),
            "makna": {
                "jenis": "pertanyaan", "target_pertanyaan": target,
                "eliptis": True, "pelaku": None, "predikat": None,
                "objek": None, "pelengkap": None, "keterangan": [],
            },
            "alasan": None,
        }

    if hasil_parser.get("jenis_kalimat") in {"pertanyaan_kabar", "pertanyaan_identitas"}:
        # Kedua bentuk ini merujuk pada lawan bicara, yang ditentukan oleh
        # identitas peserta pada giliran percakapan.
        pelaku = {
            "lemma": ["kamu"],
            "kata": ["kamu"],
            "jenis": "rujukan_pronominal",
            "status_rujukan": "belum_ditentukan",
            "makna": ["Kata ganti untuk orang yang diajak berbicara."],
        }
        if hasil_parser.get("jenis_kalimat") == "pertanyaan_kabar":
            makna = {
                "jenis": "pertanyaan",
                "target_pertanyaan": "predikat",
                "pelaku": pelaku,
                "predikat": None,
                "objek": None,
                "pelengkap": None,
                "keterangan": [],
            }
        else:
            makna = {
                "jenis": "pertanyaan",
                "target_pertanyaan": "objek",
                "pelaku": pelaku,
                "predikat": {
                    "lemma": ["bernama"],
                    "kata": ["bernama"],
                    "kategori": "identitas",
                    "polaritas": "positif",
                    "negasi": [],
                    "aspek": [],
                    "makna": [],
                },
                "objek": None,
                "pelengkap": None,
                "keterangan": [],
            }
        return {
            "status": "lengkap",
            "jenis_kalimat": hasil_parser.get("jenis_kalimat"),
            "makna": makna,
            "alasan": None,
        }

    if hasil_parser.get("jenis_kalimat") == "fragmen_sosial":
        bukti = hasil_parser.get("bukti_leksikal", [])
        lemmas = [item.get("lemma") for item in bukti if isinstance(item, Mapping)]
        fungsi_sosial = {
            ("terima", "kasih"): "ungkapan_terima_kasih",
            ("maaf",): "ungkapan_permintaan_maaf",
            ("permisi",): "ungkapan_permisi",
            ("sampai", "jumpa"): "ungkapan_perpisahan",
            ("selamat", "tinggal"): "ungkapan_perpisahan",
        }.get(tuple(lemmas))
        if fungsi_sosial is None:
            return {
                "status": "tidak_tersedia",
                "jenis_kalimat": "fragmen_sosial",
                "makna": None,
                "alasan": "Bukti leksikal fragmen sosial tidak dikenali.",
            }
        return {
            "status": "lengkap",
            "jenis_kalimat": "fragmen_sosial",
            "makna": {
                "jenis": "tindakan_sosial",
                "fungsi_sosial": fungsi_sosial,
                "bukti_lemma": lemmas,
                "pelaku": None,
                "objek": None,
            },
            "alasan": None,
        }

    if hasil_parser.get("jenis_kalimat") == "fragmen_tujuan":
        keterangan = _unsur(hasil_parser, "K")
        lemmas = _lemmas(keterangan)
        if len(lemmas) < 2 or lemmas[0] != "untuk":
            return {
                "status": "tidak_tersedia",
                "jenis_kalimat": "fragmen_tujuan",
                "makna": None,
                "alasan": "Fragmen tujuan tidak memiliki isi yang dikenali.",
            }
        return {
            "status": "lengkap",
            "jenis_kalimat": "fragmen_tujuan",
            "makna": {
                "jenis": "fragmen_tujuan",
                "keterangan": _keterangan(keterangan, kamus_records),
            },
            "alasan": None,
        }

    if hasil_parser.get("jenis_kalimat") == "fragmen_verbal":
        keterangan = _unsur(hasil_parser, "K")
        lemmas = _lemmas(keterangan)
        if not lemmas or not _pos(keterangan) or _pos(keterangan)[0] != "verba":
            return {
                "status": "tidak_tersedia",
                "jenis_kalimat": "fragmen_verbal",
                "makna": None,
                "alasan": "Fragmen verbal harus diawali predikat yang dikenali.",
            }
        return {
            "status": "lengkap",
            "jenis_kalimat": "fragmen_verbal",
            "makna": {
                "jenis": "fragmen_verbal",
                "keterangan": _keterangan(keterangan, kamus_records),
            },
            "alasan": None,
        }

    if "klausa" in hasil_parser:
        klausa_semantik = []
        for klausa in hasil_parser["klausa"]:
            hasil_klausa = interpretasi_semantik({
                "status": "cocok",
                "pola": klausa.get("pola"),
                "jenis_kalimat": "deklaratif",
                "unsur": klausa.get("unsur", []),
            }, kamus_records=kamus_records)
            klausa_semantik.append({
                "konjungsi": klausa.get("konjungsi"),
                "hubungan": klausa.get("hubungan"),
                "subjek_tersirat": klausa.get("subjek_tersirat", False),
                "makna": hasil_klausa["makna"],
            })
        return {
            "status": "lengkap" if status_parser == "cocok" else "sebagian",
            "jenis_kalimat": hasil_parser.get("jenis_kalimat"),
            "makna": {
                "jenis": "hubungan_antarklausa",
                "hubungan": klausa_semantik,
            },
            "alasan": hasil_parser.get("alasan"),
        }

    subjek = _unsur(hasil_parser, "S")
    predikat = _unsur(hasil_parser, "P")
    objek = _unsur(hasil_parser, "O")
    agen = _unsur(hasil_parser, "A") if hasil_parser.get("suara") == "pasif" else None
    if hasil_parser.get("suara") == "pasif":
        # Pada pasif beragen, S adalah pasien dan frasa "oleh" adalah pelaku.
        subjek, objek = agen, subjek
    pelengkap = _unsur(hasil_parser, "Pel")
    keterangan = _unsur(hasil_parser, "K")
    analisis_p = _analisis_predikat(predikat, kamus_records) if predikat else None
    analisis_modal = None
    jenis_kalimat = hasil_parser.get("jenis_kalimat")
    # Pada konstruksi modal, tindakan berada di Pel; modal tetap
    # disimpan terpisah, baik untuk pertanyaan objek maupun ya/tidak.
    if (
        jenis_kalimat == "pertanyaan_objek"
        and pelengkap is not None
        and "verba" in _pos(pelengkap)
    ):
        analisis_modal = analisis_p
        analisis_p = _analisis_predikat(pelengkap, kamus_records)
    pertanyaan = jenis_kalimat in {
        "pertanyaan_subjek", "pertanyaan_objek",
        "pertanyaan_waktu", "pertanyaan_ya_tidak", "pertanyaan_alasan",
        "pertanyaan_cara", "pertanyaan_lokasi", "pertanyaan_tujuan",
        "pertanyaan_asal", "pertanyaan_penerima", "pertanyaan_jumlah", "pertanyaan_akibat", "pertanyaan_predikat",
        "pertanyaan_pelengkap", "pertanyaan_predikat_setelah",
        "pertanyaan_predikat_sebelum",
    }
    target = {
        "pertanyaan_subjek": "pelaku",
        "pertanyaan_objek": "objek",
        "pertanyaan_waktu": "waktu",
        "pertanyaan_ya_tidak": "konfirmasi",
        "pertanyaan_alasan": "alasan",
        "pertanyaan_akibat": "akibat",
        "pertanyaan_cara": "cara",
        "pertanyaan_lokasi": "lokasi",
        "pertanyaan_tujuan": "tujuan",
        "pertanyaan_asal": "asal",
        "pertanyaan_penerima": "penerima",
        "pertanyaan_jumlah": "jumlah",
        "pertanyaan_predikat": "predikat",
        "pertanyaan_pelengkap": "pelengkap",
        "pertanyaan_predikat_setelah": "predikat",
        "pertanyaan_predikat_sebelum": "predikat",
    }.get(jenis_kalimat)

    makna = {
        "suara": hasil_parser.get("suara", "aktif"),
        "jenis": "pertanyaan" if pertanyaan else (
            "perintah" if jenis_kalimat in {
                "perintah_langsung", "larangan", "permintaan",
                "permohonan", "ajakan",
            } else "pernyataan"
        ),
        "pelaku": _peran(subjek, kamus_records),
        "predikat": analisis_p,
        "objek": _peran(objek, kamus_records),
        "pelengkap": _peran(pelengkap, kamus_records),
        "penerima": _penerima(keterangan, kamus_records),
        "keterangan": _keterangan(keterangan, kamus_records),
    }
    if analisis_modal is not None:
        makna["modal"] = analisis_modal
    if target:
        makna["target_pertanyaan"] = target
    if jenis_kalimat in {"pertanyaan_predikat_setelah", "pertanyaan_predikat_sebelum"} and makna["keterangan"]:
        keterangan_temporal = makna["keterangan"][0]
        lemmas_temporal = keterangan_temporal.get("lemma", [])
        kata_temporal = keterangan_temporal.get("kata", [])
        if lemmas_temporal and lemmas_temporal[0] in {"setelah", "sebelum", "kemudian"}:
            relasi_temporal = "setelah" if lemmas_temporal[0] == "kemudian" else lemmas_temporal[0]
            makna["batasan_temporal"] = {
                "relasi": relasi_temporal,
                "acuan": (
                    {"lemma": lemmas_temporal[1:], "kata": kata_temporal[1:]}
                    if len(lemmas_temporal) > 1 else None
                ),
                **(
                    {"mode": "kejadian_berikutnya"}
                    if lemmas_temporal[0] == "kemudian" else {}
                ),
            }
    if jenis_kalimat == "pertanyaan_jumlah" and objek:
        lemmas_objek = _lemmas(objek)
        makna["kuantitas"] = {
            "penanda": "berapa",
            "nomina": lemmas_objek[1:],
        }
    if jenis_kalimat in {
        "perintah_langsung", "larangan", "permintaan",
        "permohonan", "ajakan",
    }:
        makna["pelaku"] = makna["pelaku"] or {
            "jenis": "subjek_tersirat",
            "status_rujukan": "orang_kedua_tidak_disebutkan",
        }
        makna["jenis_perintah"] = jenis_kalimat

    return {
        "status": "lengkap" if status_parser == "cocok" else "sebagian",
        "jenis_kalimat": jenis_kalimat,
        "makna": makna,
        "alasan": hasil_parser.get("alasan"),
    }
