"""Parser deklaratif dasar untuk pola sintaksis yang didukung."""

from collections.abc import Mapping, Sequence


_NEGATOR_VERBAL = {"tidak", "belum"}
_VERBA_TRANSITIF_DASAR = {"baca", "bawa"}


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
    """Ambil nomina/pronomina satu kata, atau nomina + penunjuk."""
    if indeks >= len(items):
        return None
    awal = items[indeks]
    if _pos(awal) not in {"nomina", "pronomina"} or _lemma(awal) is None:
        return None

    akhir = indeks + 1
    if (
        _pos(awal) == "nomina"
        and akhir < len(items)
        and _pos(items[akhir]) == "penunjuk"
        and _lemma(items[akhir]) is not None
    ):
        akhir += 1
    return akhir, items[indeks:akhir]


def _frasa_keterangan(items, indeks):
    """Kenali K sederhana berupa adverbia atau frasa preposisional."""
    if indeks >= len(items):
        return None
    item = items[indeks]
    if _pos(item) == "adverbia" and _lemma(item) is not None:
        return indeks + 1, items[indeks:indeks + 1]

    if _pos(item) == "preposisi" and _lemma(item) is not None:
        nominal = _frasa_nominal(items, indeks + 1)
        if nominal is not None:
            akhir, _ = nominal
            return akhir, items[indeks:akhir]
    return None


def _unsur(fungsi, items):
    return {
        "fungsi": fungsi,
        "kata": [_token(item) for item in items],
        "lemma": [_lemma(item) for item in items],
    }


def _hasil(status, pola=None, unsur=None, alasan=None, jenis="deklaratif"):
    return {
        "status": status,
        "pola": pola,
        "jenis_kalimat": jenis,
        "unsur": unsur or [],
        "alasan": alasan,
    }


def parse(hasil_morfologi):
    """Parse satu kalimat dari keluaran Morphological Analyzer.

    Menghasilkan status 'cocok', 'sebagian', atau 'tidak_cocok'.
    Parser tidak menebak lemma/POS dan hanya menerapkan pola deklaratif
    dasar yang secara eksplisit didukung.
    """
    _validasi_hasil(hasil_morfologi)
    items = list(hasil_morfologi)

    # Tanda baca akhir merupakan metadata kalimat, bukan unsur sintaksis.
    while items and _bukan_kata(items[-1]):
        items.pop()

    if not items:
        return _hasil("tidak_cocok", alasan="Kalimat tidak memiliki token kata.")

    # Token tanda baca di tengah kalimat dan token unknown tidak boleh
    # dilewati agar parser tidak membentuk struktur palsu.
    for item in items:
        if _bukan_kata(item):
            return _hasil("sebagian", alasan="Tanda baca di tengah kalimat belum didukung.")
        if _lemma(item) is None or _pos(item) == "unknown":
            return _hasil("sebagian", alasan=f"Token tidak dikenal: {_token(item)}.")

    subjek = _frasa_nominal(items, 0)
    if subjek is None:
        return _hasil("tidak_cocok", alasan="Subjek awal bukan frasa nomina/pronomina yang didukung.")

    indeks, bagian_s = subjek
    unsur = [_unsur("S", bagian_s)]
    if indeks >= len(items):
        return _hasil("sebagian", unsur=unsur, alasan="Predikat tidak ditemukan.")

    # Negator verbal/adjektival merupakan bagian dari unsur P.
    awal_p = indeks
    if _lemma(items[indeks]) in _NEGATOR_VERBAL and _pos(items[indeks]) == "adverbia":
        indeks += 1
        if indeks >= len(items):
            return _hasil("sebagian", unsur=unsur, alasan="Predikat setelah negator tidak ditemukan.")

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
            return _hasil("cocok", "S-P", unsur)
        return _hasil("sebagian", unsur=unsur, alasan="Predikat tidak sesuai pola dasar.")

    indeks += 1
    unsur.append(_unsur("P", items[awal_p:indeks]))

    if indeks == len(items):
        return _hasil("cocok", "S-P", unsur)

    # Pola S-P-Pel dibatasi pada verba jadi sesuai spesifikasi.
    if _lemma(predikat) == "jadi":
        pelengkap = _frasa_nominal(items, indeks)
        if pelengkap is not None:
            akhir, bagian = pelengkap
            if akhir == len(items):
                unsur.append(_unsur("Pel", bagian))
                return _hasil("cocok", "S-P-Pel", unsur)

    # O hanya dikenali pada verba transitif yang secara eksplisit
    # ditetapkan dalam cakupan parser tahap awal.
    if _pos(predikat) == "verba" and _lemma(predikat) in _VERBA_TRANSITIF_DASAR:
        objek = _frasa_nominal(items, indeks)
        if objek is not None:
            akhir, bagian = objek
            unsur.append(_unsur("O", bagian))
            indeks = akhir
            if indeks == len(items):
                return _hasil("cocok", "S-P-O", unsur)
            keterangan = _frasa_keterangan(items, indeks)
            if keterangan is not None:
                akhir_k, bagian_k = keterangan
                if akhir_k == len(items):
                    unsur.append(_unsur("K", bagian_k))
                    return _hasil("cocok", "S-P-O-K", unsur)
            return _hasil("sebagian", unsur=unsur, alasan="Sisa kalimat setelah objek belum cocok dengan pola K.")

    # K sederhana dapat mengikuti predikat pada pola S-P-K.
    keterangan = _frasa_keterangan(items, indeks)
    if keterangan is not None:
        akhir, bagian = keterangan
        if akhir == len(items):
            unsur.append(_unsur("K", bagian))
            return _hasil("cocok", "S-P-K", unsur)

    return _hasil("sebagian", unsur=unsur, alasan="Ada token tersisa yang tidak cocok dengan pola deklaratif dasar.")


def parse_teks(teks, kamus):
    """Jalankan pipeline tokenisasi sampai parser untuk satu teks."""
    from src.lexical_analyzer import analisis_leksikal
    from src.morphological_analyzer import analisis_morfologi
    from src.normalizer import normalisasi
    from src.tokenizer import tokenisasi

    tokens_asli = tokenisasi(teks)
    tokens_normal = normalisasi(tokens_asli)
    leksikal = analisis_leksikal(tokens_asli, tokens_normal, kamus)
    morfologi = analisis_morfologi(leksikal, kamus)
    return parse(morfologi)
