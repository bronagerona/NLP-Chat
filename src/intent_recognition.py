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


def kenali_intent(teks, hasil_parser=None, hasil_semantik=None, giliran=0):
    """Kenali fungsi ujaran dan hasil parser/semantik jika tersedia.

    Pencocokan ujaran menggunakan tokenisasi dan normalisasi proyek.
    Hasil parser dan semantic interpreter dipakai sebagai bukti tambahan,
    bukan untuk mengarang intent ketika struktur tidak tersedia. Sapaan hanya\n    dikenali pada giliran pertama sesi (giliran=0).
    """
    if not isinstance(teks, str):
        raise TypeError("Input intent recognition harus berupa string.")
    _validasi_hasil(hasil_parser, "Hasil parser")
    _validasi_hasil(hasil_semantik, "Hasil semantik")
    if not isinstance(giliran, int) or isinstance(giliran, bool) or giliran < 0:
        raise ValueError("Nomor giliran harus berupa bilangan bulat nonnegatif.")

    token = normalisasi(tokenisasi(teks))
    kata = [item for item in token if item.isalpha()]
    if not kata:
        return _hasil("unknown", [], "Tidak ditemukan token kata.", "unknown")

    awal = kata[0]
    dua_awal = kata[:2]
    tiga_awal = kata[:3]

    # Sapaan hanya dikenali sebagai pembuka pada giliran pertama.
    if giliran == 0:
        if awal in _PENANDA_SAPAAN:
            return _hasil("sapaan", kata[:1], "Kata sapaan pada pembuka awal.")
        if awal == "selamat" and len(kata) > 1 and kata[1] in _WAKTU_SAPAAN:
            return _hasil("sapaan", kata[:2], "Ungkapan selamat + waktu pada pembuka awal.")

    # Prioritas 6: permintaan. Hindari salah menganggap predikat 'tolong'
    # pada kalimat deklaratif seperti 'Aku tolong dia' sebagai intent request.
    jenis_parser = hasil_parser.get("jenis_kalimat") if hasil_parser else None
    makna_semantik = hasil_semantik.get("makna") if hasil_semantik else None
    if (
        jenis_parser == "fragmen_sosial"
        and isinstance(makna_semantik, Mapping)
        and makna_semantik.get("jenis") == "tindakan_sosial"
        and isinstance(makna_semantik.get("fungsi_sosial"), str)
    ):
        return _hasil(
            "fragmen_sosial", list(makna_semantik.get("bukti_lemma", [])),
            "Konstruksi fragmen sosial dikenali dari bukti leksikal.",
        )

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
    ungkapan_maaf = dua_awal == ["minta", "maaf"] or awal == "maaf"
    if not ungkapan_maaf and (perintah_parser or penanda_awal or predikat_minta):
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
