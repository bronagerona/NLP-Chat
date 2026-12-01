"""Intent Recognition berbasis pola eksplisit Bahasa Indonesia."""

from collections.abc import Mapping

from src.normalizer import normalisasi
from src.tokenizer import tokenisasi


_JENIS_TANYA = {
    "pertanyaan_subjek",
    "pertanyaan_objek",
    "pertanyaan_waktu",
    "pertanyaan_ya_tidak",
}
_PENANDA_SAPAAN = {"halo", "hai"}
_WAKTU_SAPAAN = {"pagi", "siang", "sore", "malam"}
_PENANDA_PERMINTAAN = {"tolong", "mohon", "minta"}


def _validasi_hasil(hasil, nama):
    if hasil is not None and not isinstance(hasil, Mapping):
        raise TypeError(f"{nama} harus berupa mapping atau None.")


def _hasil(intent, bukti, alasan, status="dikenali"):
    return {
        "status": status,
        "intent": intent,
        "bukti": bukti,
        "alasan": alasan,
    }


def kenali_intent(teks, hasil_parser=None, hasil_semantik=None):
    """Kenali intent dari ujaran dan hasil parser/semantik jika tersedia.

    Pencocokan ujaran menggunakan tokenisasi dan normalisasi proyek.
    Hasil parser dan semantic interpreter dipakai sebagai bukti tambahan,
    bukan untuk mengarang intent ketika struktur tidak tersedia.
    """
    if not isinstance(teks, str):
        raise TypeError("Input intent recognition harus berupa string.")
    _validasi_hasil(hasil_parser, "Hasil parser")
    _validasi_hasil(hasil_semantik, "Hasil semantik")

    token = normalisasi(tokenisasi(teks))
    kata = [item for item in token if item.isalpha()]
    if not kata:
        return _hasil("unknown", [], "Tidak ditemukan token kata.", "unknown")

    awal = kata[0]
    dua_awal = kata[:2]
    tiga_awal = kata[:3]

    # Prioritas 1: ungkapan maaf yang eksplisit.
    if awal == "maaf" or dua_awal == ["minta", "maaf"]:
        return _hasil("permintaan_maaf", kata[:2], "Ungkapan maaf eksplisit.")

    # Prioritas 2: ungkapan terima kasih.
    if dua_awal == ["terima", "kasih"]:
        return _hasil("ucapan_terima_kasih", dua_awal, "Frasa terima kasih eksplisit.")

    # Prioritas 3: ungkapan perpisahan.
    if dua_awal == ["sampai", "jumpa"] or dua_awal == ["selamat", "tinggal"]:
        return _hasil("perpisahan", dua_awal, "Frasa perpisahan eksplisit.")

    # Prioritas 4: sapaan.
    if awal in _PENANDA_SAPAAN:
        return _hasil("sapaan", kata[:1], "Kata sapaan eksplisit.")
    if awal == "selamat" and len(kata) > 1 and kata[1] in _WAKTU_SAPAAN:
        return _hasil("sapaan", kata[:2], "Ungkapan selamat + waktu.")

    # Prioritas 5: perkenalan diri dengan pola nama saya/aku.
    if tiga_awal[:2] in (["nama", "saya"], ["nama", "aku"]):
        return _hasil("perkenalan", kata[:2], "Pola pengenalan nama diri.")

    # Prioritas 6: permintaan. Hindari salah menganggap predikat 'tolong'
    # pada kalimat deklaratif seperti 'Aku tolong dia' sebagai intent request.
    jenis_parser = hasil_parser.get("jenis_kalimat") if hasil_parser else None
    predikat_semantik = []
    if hasil_semantik:
        makna = hasil_semantik.get("makna")
        if isinstance(makna, Mapping):
            predikat = makna.get("predikat")
            if isinstance(predikat, Mapping):
                predikat_semantik = predikat.get("lemma", [])
    perintah_parser = jenis_parser in {"permintaan", "permohonan"}
    penanda_awal = awal in _PENANDA_PERMINTAAN
    predikat_minta = "minta" in predikat_semantik
    if perintah_parser or penanda_awal or predikat_minta:
        bukti = [awal] if penanda_awal else (
            ["minta"] if predikat_minta else [jenis_parser]
        )
        return _hasil("permintaan", bukti, "Penanda permintaan atau predikat minta dikenali.")

    # Prioritas 7: pertanyaan. Parser menjadi bukti utama; tanda tanya
    # tetap dapat dikenali sebagai intent meskipun pola sintaksis belum didukung.
    if jenis_parser in _JENIS_TANYA:
        return _hasil("pertanyaan", [jenis_parser], "Parser mengenali jenis pertanyaan.")
    if token and token[-1] == "?":
        return _hasil("pertanyaan", ["?"], "Tanda tanya ditemukan; struktur sintaksis belum tentu didukung.")

    return _hasil("unknown", [], "Tidak ada pola intent awal yang cocok.", "unknown")
