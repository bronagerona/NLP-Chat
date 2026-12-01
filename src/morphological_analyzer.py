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
                return kandidat, aturan_terpakai + [aturan], memakai_klitik or klitik
            if kandidat not in sudah_dikunjungi and len(kandidat) < len(bentuk):
                sudah_dikunjungi.add(kandidat)
                antrean.append((
                    kandidat,
                    aturan_terpakai + [aturan],
                    memakai_klitik or klitik,
                    lapis + 1,
                ))

    return None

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
        kandidat, aturan, memakai_klitik = hasil_berantai
        return {
            "kata": token,
            "lemma": kandidat,
            "pos": kamus[kandidat],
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


def analisis_morfologi(hasil_leksikal: Sequence[dict], kamus: Mapping[str, str]) -> list[dict]:
    """Perkaya hasil lexical analyzer dengan pencarian lemma morfologis."""
    if isinstance(hasil_leksikal, (str, bytes)) or not isinstance(hasil_leksikal, Sequence):
        raise TypeError("Hasil leksikal harus berupa urutan hasil analisis.")
    if not isinstance(kamus, Mapping):
        raise TypeError("Kamus harus berupa mapping kata ke POS.")

    hasil = []
    indeks = 0
    while indeks < len(hasil_leksikal):
        item = hasil_leksikal[indeks]
        if not isinstance(item, Mapping):
            raise TypeError("Setiap hasil leksikal harus berupa mapping.")

        # Reduplikasi penuh dikenali dari tiga token berurutan: lema, tanda
        # hubung, lalu pengulangan lema yang sama. Lemanya wajib ada di kamus.
        if indeks + 2 < len(hasil_leksikal):
            tanda_hubung = hasil_leksikal[indeks + 1]
            pengulangan = hasil_leksikal[indeks + 2]
            if not isinstance(tanda_hubung, Mapping) or not isinstance(pengulangan, Mapping):
                raise TypeError("Setiap hasil leksikal harus berupa mapping.")
            token_awal = item.get("token_normal", item.get("kata"))
            token_ulang = pengulangan.get("token_normal", pengulangan.get("kata"))
            token_tengah = tanda_hubung.get("token_normal", tanda_hubung.get("kata"))
            if (
                isinstance(token_awal, str)
                and isinstance(token_ulang, str)
                and token_tengah == "-"
            ):
                analisis_awal = analisis_token_morfologi(token_awal, kamus)
                analisis_ulang = analisis_token_morfologi(token_ulang, kamus)
                lemma_awal = analisis_awal["lemma"]
                lemma_ulang = analisis_ulang["lemma"]
                if lemma_awal is not None and lemma_awal == lemma_ulang:
                    bentuk_berimbuhan = token_awal != lemma_awal or token_ulang != lemma_ulang
                    gabungan = dict(item)
                    gabungan.update({
                        "kata": f'{item.get("kata", token_awal)}-{pengulangan.get("kata", token_ulang)}',
                        "token_normal": f"{token_awal}-{token_ulang}",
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
                    hasil.append(gabungan)
                    indeks += 3
                    continue

        token = item.get("token_normal", item.get("kata"))
        morfologi = analisis_token_morfologi(token, kamus)
        gabungan = dict(item)
        gabungan.update({
            "lemma": morfologi["lemma"],
            "pos": morfologi["pos"],
            "status_morfologi": morfologi["status"],
            "jenis_morfologi": morfologi["jenis"],
            "imbuhan": morfologi["imbuhan"],
        })
        hasil.append(gabungan)
        indeks += 1
    return hasil
