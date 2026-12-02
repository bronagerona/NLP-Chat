"""Pengenal fungsi interaksi yang tidak dimiliki Parser/Semantic Interpreter."""

from collections.abc import Mapping

from src.normalizer import normalisasi
from src.tokenizer import tokenisasi


_PENANDA_SAPAAN = {"halo", "hai"}
_WAKTU_SAPAAN = {"pagi", "siang", "sore", "malam"}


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
    """Kenali hanya sapaan pembuka dan fragmen sosial.

    Pertanyaan, pernyataan, dan perintah tidak diklasifikasikan ulang di sini.
    Jenis ujaran tersebut tetap menjadi tanggung jawab Parser dan Semantic
    Interpreter, lalu dibaca langsung oleh Dialog Manager dan Answer Tool.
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

    if giliran == 0:
        if kata[0] in _PENANDA_SAPAAN:
            return _hasil("sapaan", kata[:1], "Kata sapaan pada pembuka awal.")
        if kata[0] == "selamat" and len(kata) > 1 and kata[1] in _WAKTU_SAPAAN:
            return _hasil("sapaan", kata[:2], "Ungkapan selamat + waktu pada pembuka awal.")

    jenis_parser = hasil_parser.get("jenis_kalimat") if hasil_parser else None
    makna = hasil_semantik.get("makna") if hasil_semantik else None
    if (
        jenis_parser == "fragmen_sosial"
        and isinstance(makna, Mapping)
        and makna.get("jenis") == "tindakan_sosial"
        and isinstance(makna.get("fungsi_sosial"), str)
    ):
        bukti = makna.get("bukti_lemma", [])
        return _hasil(
            "fragmen_sosial",
            list(bukti) if isinstance(bukti, (list, tuple)) else [],
            "Fragmen sosial dikenali dari bukti Parser dan Semantic Interpreter.",
        )

    if isinstance(makna, Mapping) and makna.get("jenis") in {
        "pertanyaan", "pernyataan", "perintah"
    }:
        return _hasil(
            makna["jenis"],
            [],
            "Jenis ujaran diteruskan langsung dari Semantic Interpreter.",
        )

    return _hasil("unknown", [], "Belum ada fungsi interaksi khusus atau frame semantik yang tersedia.", "unknown")
