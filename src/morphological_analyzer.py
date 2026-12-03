"""Morphological analyzer berbasis aturan dan verifikasi kamus."""

from collections.abc import Mapping, Sequence


# Urutan dari pola yang lebih spesifik ke pola yang lebih umum.
# Setiap kandidat wajib diverifikasi sebagai lemma di kamus.
_PREFIKS = (
    ("menge", "prefiks menge-"),
    ("meny", "prefiks meny-"),
    ("meng", "prefiks meng-"),
    ("mem", "prefiks mem-"),
    ("men", "prefiks men-"),
    ("penge", "prefiks penge-"),
    ("peny", "prefiks peny-"),
    ("peng", "prefiks peng-"),
    ("pem", "prefiks pem-"),
    ("pen", "prefiks pen-"),
    ("ber", "prefiks ber-"),
    ("ter", "prefiks ter-"),
    ("per", "prefiks per-"),
    ("di", "prefiks di-"),
    ("ke", "prefiks ke-"),
    ("se", "prefiks se-"),
    ("me", "prefiks me-"),
    ("pe", "prefiks pe-"),
)

_SUFIKS = (
    ("kan", "sufiks -kan"),
    ("i", "sufiks -i"),
    ("an", "sufiks -an"),
)

_KONFIKS = (
    ("ke", "an", "konfiks ke-...-an"),
    ("pe", "an", "konfiks pe-...-an"),
    ("per", "an", "konfiks per-...-an"),
    ("ber", "an", "konfiks ber-...-an"),
)

_PELULUHAN = {
    "mem": "p",
    "men": "t",
    "meng": "k",
    "meny": "s",
    "pem": "p",
    "pen": "t",
    "peng": "k",
    "peny": "s",
}

# Bentuk leksikal yang tidak boleh dipaksa menjadi lemma lain ketika
# lema mandirinya belum tersedia di kamus. Jika kelak masuk kamus,
# pemeriksaan kecocokan persis di bawah tetap mengutamakannya.
_BENTUK_JANGAN_DITURUNKAN = frozenset({"meninggal"})


def _kandidat_prefiks(kata: str):
    for prefiks, label in _PREFIKS:
        if kata.startswith(prefiks) and len(kata) > len(prefiks) + 1:
            sisa = kata[len(prefiks):]
            yield sisa, label
            if prefiks == "mem" and sisa and sisa[0] in "aeiou":
                # Bentuk meN- + dasar berawalan m, misalnya memakan:
                # pulihkan m dasar yang tidak ikut diluluhkan.
                yield "m" + sisa, label + " (dasar m-)"
            if prefiks == "meny":
                # Pada dasar berawalan ny-, bunyi ny dipertahankan:
                # menyanyi -> nyanyi. Kandidat tetap wajib cocok ke kamus.
                yield "ny" + sisa, label + " (dasar ny-)"
            huruf_luluh = _PELULUHAN.get(prefiks)
            if huruf_luluh:
                yield huruf_luluh + sisa, label + " (peluluhan)"


def _kandidat_reduplikasi_sebagian(kata: str):
    """Kenali pola terbatas C-e-C... jika sisa bentuk cocok dengan lemma kamus.

    Contoh pola: dedaun -> daun dan pepohon -> pohon.
    Kandidat tetap diverifikasi oleh pencarian lemma; tidak ada daftar kata
    turunan atau pasangan reduplikasi yang disimpan di kamus.
    """
    if (
        len(kata) >= 4
        and kata[0].isalpha()
        and kata[0] not in "aeiou"
        and kata[1] == "e"
        and kata[2] == kata[0]
    ):
        yield kata[2:], "reduplikasi sebagian (pola C-e-C)"


def _kandidat_lemma(kata: str):
    """Hasilkan kandidat lemma beserta aturan, tanpa mengubah kamus."""
    # Reduplikasi sebagian yang diikuti sufiks -an, misalnya pepohonan.
    if kata.endswith("an") and len(kata) > 4:
        bentuk_sementara = kata[:-2]
        for kandidat, label in _kandidat_reduplikasi_sebagian(bentuk_sementara):
            yield kandidat, label + " + sufiks -an"

    # Konfiks yang bentuk luarnya dapat dikenali secara langsung.
    for awal, akhir, label in _KONFIKS:
        if kata.startswith(awal) and kata.endswith(akhir):
            batas_awal = len(awal)
            batas_akhir = len(akhir)
            if len(kata) > batas_awal + batas_akhir + 1:
                yield kata[batas_awal:-batas_akhir], label

    # Sufiks tunggal.
    for sufiks, label in _SUFIKS:
        if kata.endswith(sufiks) and len(kata) > len(sufiks) + 1:
            yield kata[:-len(sufiks)], label

    # Prefiks tunggal didahulukan dari pola C-e-C agar bentuk berprefiks
    # seperti memakan tidak salah dibaca sebagai reduplikasi sebagian.
    yield from _kandidat_prefiks(kata)

    # Reduplikasi sebagian berpola C-e-C, misalnya dedaun -> daun.
    yield from _kandidat_reduplikasi_sebagian(kata)

    # Kombinasi prefiks + sufiks, misalnya membaca / bacaan.
    for sufiks, label_sufiks in _SUFIKS:
        if kata.endswith(sufiks) and len(kata) > len(sufiks) + 2:
            dasar_sementara = kata[:-len(sufiks)]
            for kandidat, label_prefiks in _kandidat_prefiks(dasar_sementara):
                yield kandidat, label_prefiks + " + " + label_sufiks


def _kandidat_klitik(kata: str):
    """Hasilkan satu lapis kandidat setelah melepas klitik."""
    # Proklitik persona yang melekat pada verba: kubaca, kaubaca.
    for klitik, label in (("kau", "proklitik kau-"), ("ku", "proklitik ku-")):
        if kata.startswith(klitik) and len(kata) > len(klitik) + 1:
            yield kata[len(klitik):], label

    # Enklitik kepemilikan/objek: bukuku, rumahmu, membacanya.
    for klitik, label in (("nya", "enklitik -nya"), ("ku", "enklitik -ku"), ("mu", "enklitik -mu")):
        if kata.endswith(klitik) and len(kata) > len(klitik) + 1:
            yield kata[:-len(klitik)], label


def _cari_lemma_berantai(kata: str, kamus: Mapping[str, str], maks_lapis: int = 3):
    """Telusuri kombinasi imbuhan/klitik terbatas sampai lemma kamus ditemukan."""
    antrean = [(kata, [], False, 0)]
    sudah_dikunjungi = {kata}

    while antrean:
        bentuk, aturan_terpakai, memakai_klitik, lapis = antrean.pop(0)
        if lapis >= maks_lapis:
            continue

        # Klitik terluar dilepas lebih dahulu; imbuhan pada sisa bentuk
        # kemudian ditelusuri pada tingkat berikutnya.
        kandidat_berikutnya = [
            (kandidat, aturan, True)
            for kandidat, aturan in _kandidat_klitik(bentuk)
        ]
        kandidat_berikutnya.extend(
            (kandidat, aturan, False)
            for kandidat, aturan in _kandidat_lemma(bentuk)
        )

        for kandidat, aturan, klitik in kandidat_berikutnya:
            if kandidat in kamus:
                return kandidat, kamus[kandidat], aturan_terpakai + [aturan], memakai_klitik or klitik
            turunan = getattr(kamus, "turunan", {})
            if kandidat in turunan:
                data_turunan = turunan[kandidat]
                aturan_bentuk = _aturan_dari_pola(data_turunan["pola"], kandidat)
                return (
                    data_turunan["lemma"],
                    data_turunan["pos"],
                    aturan_terpakai + [aturan] + aturan_bentuk,
                    memakai_klitik or klitik,
                )
            if kandidat not in sudah_dikunjungi and len(kandidat) < len(bentuk):
                sudah_dikunjungi.add(kandidat)
                antrean.append((
                    kandidat,
                    aturan_terpakai + [aturan],
                    memakai_klitik or klitik,
                    lapis + 1,
                ))

    return None

def _aturan_dari_pola(pola: str, bentuk: str) -> list[str]:
    """Ubah pola turunan kamus menjadi label imbuhan/klitik diagnostik."""
    aturan = []
    pola_dasar = pola
    klitik = None
    for akhiran, label in (
        ("-nya", "enklitik -nya"),
        ("-ku", "enklitik -ku"),
        ("-mu", "enklitik -mu"),
    ):
        if pola_dasar.endswith(akhiran):
            pola_dasar = pola_dasar[:-len(akhiran)]
            klitik = label
            break

    prefiks = (
        ("memper", "prefiks memper-"),
        ("meny", "prefiks meny-"), ("meng", "prefiks meng-"),
        ("mem", "prefiks mem-"), ("men", "prefiks men-"),
        ("peny", "prefiks peny-"), ("peng", "prefiks peng-"),
        ("pem", "prefiks pem-"), ("pen", "prefiks pen-"),
        ("pel", "prefiks pel-"), ("pe", "prefiks pe-"),
        ("ber", "prefiks ber-"), ("ter", "prefiks ter-"),
        ("di", "prefiks di-"), ("ke", "prefiks ke-"),
        ("per", "prefiks per-"), ("me", "prefiks me-"),
    )
    for awal, label in prefiks:
        if pola_dasar.startswith(awal):
            if awal in {"me", "men", "mem", "meng", "meny"}:
                label = next(
                    (f"prefiks {p}-" for p in ("meny", "meng", "mem", "men", "me")
                     if bentuk.startswith(p)),
                    label,
                )
            aturan.append(label)
            break
    if pola_dasar.endswith("kan"):
        aturan.append("sufiks -kan")
    elif pola_dasar.endswith("an"):
        aturan.append("sufiks -an")
    elif pola_dasar.endswith("i"):
        aturan.append("sufiks -i")
    if klitik:
        aturan.append(klitik)
    return aturan or ["bentuk turunan terdaftar"]

def analisis_token_morfologi(token: str, kamus: Mapping[str, str]) -> dict:
    """Cari lemma token melalui aturan imbuhan dan pencocokan kamus."""
    if not isinstance(token, str):
        raise TypeError("Token harus berupa string.")
    if not isinstance(kamus, Mapping):
        raise TypeError("Kamus harus berupa mapping kata ke POS.")

    if not token or not token[0].isalnum():
        return {
            "kata": token,
            "lemma": None,
            "pos": "tanda_baca",
            "status": "bukan_kata",
            "jenis": "tanda_baca",
            "imbuhan": [],
        }

    # "yang" dipakai sebagai penanda sintaksis pada konstruksi objek depan.
    # Ia bukan lema kamus dan tidak menambah inventaris leksikal.
    if token == "yang":
        return {
            "kata": token,
            "lemma": None,
            "pos": "partikel",
            "status": "ditemukan",
            "jenis": "penanda_struktural",
            "imbuhan": [],
        }

    # Entri kamus yang cocok persis selalu dipertahankan sebagai lemma.
    # Ini mencegah kata mandiri seperti "sebelum" atau "mengapa" salah
    # dipotong menjadi prefiks + kata lain yang kebetulan ada di kamus.
    if token in kamus:
        return {
            "kata": token,
            "lemma": token,
            "pos": kamus[token],
            "status": "ditemukan",
            "jenis": "kata_dasar",
            "imbuhan": [],
        }

    # Bentuk turunan eksplisit diperiksa sebelum heuristik imbuhan. POS
    # berasal dari bentuk permukaan, bukan diwariskan dari lemma induk.
    turunan = getattr(kamus, "turunan", {})
    if token in turunan:
        data_turunan = turunan[token]
        hasil_aturan = _cari_lemma_berantai(token, kamus)
        if hasil_aturan is not None and hasil_aturan[0] == data_turunan["lemma"]:
            aturan = hasil_aturan[2]
        else:
            aturan = _aturan_dari_pola(data_turunan["pola"], token)
        return {
            "kata": token,
            "lemma": data_turunan["lemma"],
            "pos": data_turunan["pos"],
            "status": "ditemukan",
            "jenis": (
                "kata_berklitik"
                if data_turunan["pola"].endswith(("-ku", "-mu", "-nya"))
                else "kata_berimbuhan"
            ),
            "imbuhan": aturan,
        }

    # Jangan mengembalikan bentuk leksikal yang belum ada di kamus ke
    # lemma lain hanya karena kebetulan cocok dengan pola peluluhan.
    if token in _BENTUK_JANGAN_DITURUNKAN:
        return {
            "kata": token,
            "lemma": None,
            "pos": "unknown",
            "status": "tidak_ditemukan",
            "jenis": "belum_dikenali",
            "imbuhan": [],
        }

    # Telusuri beberapa lapis imbuhan/klitik. Setiap langkah harus
    # mengurangi bentuk dan hasil akhir wajib cocok persis dengan kamus.
    hasil_berantai = _cari_lemma_berantai(token, kamus)
    if hasil_berantai is not None:
        kandidat, pos_hasil, aturan, memakai_klitik = hasil_berantai
        return {
            "kata": token,
            "lemma": kandidat,
            "pos": pos_hasil,
            "status": "ditemukan",
            "jenis": "kata_berklitik" if memakai_klitik else "kata_berimbuhan",
            "imbuhan": aturan,
        }

    return {
        "kata": token,
        "lemma": None,
        "pos": "unknown",
        "status": "tidak_ditemukan",
        "jenis": "belum_dikenali",
        "imbuhan": [],
    }


def analisis_morfologi(
    tokens_asli: Sequence[str],
    tokens_normal: Sequence[str],
    kamus: Mapping[str, str],
) -> list[dict]:
    """Analisis token asli dan normal secara leksikal sekaligus morfologis.

    Pencocokan persis ke kamus dilakukan di sini satu kali sebelum analisis
    imbuhan/klitik. Token asli tetap disimpan untuk keluaran dan token normal
    menjadi dasar pencarian lemma.
    """
    if (
        isinstance(tokens_asli, (str, bytes))
        or not isinstance(tokens_asli, Sequence)
        or isinstance(tokens_normal, (str, bytes))
        or not isinstance(tokens_normal, Sequence)
    ):
        raise TypeError("Token asli dan token normal harus berupa urutan token.")
    if len(tokens_asli) != len(tokens_normal):
        raise ValueError("Jumlah token asli dan token normal harus sama.")
    if not isinstance(kamus, Mapping):
        raise TypeError("Kamus harus berupa mapping kata ke POS.")
    if any(not isinstance(token, str) for token in tokens_asli):
        raise TypeError("Setiap token asli harus berupa string.")
    if any(not isinstance(token, str) for token in tokens_normal):
        raise TypeError("Setiap token normal harus berupa string.")

    hasil = []
    indeks = 0
    while indeks < len(tokens_asli):
        asli = tokens_asli[indeks]
        normal = tokens_normal[indeks]

        # Reduplikasi penuh dikenali dari tiga token berurutan: lemma,
        # tanda hubung, lalu pengulangan lemma yang sama.
        if indeks + 2 < len(tokens_asli) and tokens_normal[indeks + 1] == "-":
            ulang_normal = tokens_normal[indeks + 2]
            analisis_awal = analisis_token_morfologi(normal, kamus)
            analisis_ulang = analisis_token_morfologi(ulang_normal, kamus)
            lemma_awal = analisis_awal["lemma"]
            lemma_ulang = analisis_ulang["lemma"]
            if lemma_awal is not None and lemma_awal == lemma_ulang:
                bentuk_berimbuhan = (
                    normal != lemma_awal or ulang_normal != lemma_ulang
                )
                hasil.append({
                    "kata": f"{asli}-{tokens_asli[indeks + 2]}",
                    "token_normal": f"{normal}-{ulang_normal}",
                    "lemma": lemma_awal,
                    "pos": kamus[lemma_awal],
                    "status_morfologi": "ditemukan",
                    "jenis_morfologi": (
                        "reduplikasi_penuh_berimbuhan"
                        if bentuk_berimbuhan else "reduplikasi_penuh"
                    ),
                    "imbuhan": (
                        analisis_awal["imbuhan"] + analisis_ulang["imbuhan"]
                        + ["reduplikasi penuh"]
                    ),
                })
                indeks += 3
                continue

        morfologi = analisis_token_morfologi(normal, kamus)
        hasil.append({
            "kata": asli,
            "token_normal": normal,
            "lemma": morfologi["lemma"],
            "pos": morfologi["pos"],
            "status_morfologi": morfologi["status"],
            "jenis_morfologi": morfologi["jenis"],
            "imbuhan": morfologi["imbuhan"],
        })
        indeks += 1
    return hasil
