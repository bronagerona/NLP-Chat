"""Pencarian Knowledge Base berbasis kecocokan kata kunci yang transparan."""

from collections.abc import Mapping

from src.normalizer import normalisasi
from src.tokenizer import tokenisasi

_KATA_UMUM = {
    "apa", "itu", "ini", "yang", "dan", "atau", "di", "ke", "dari",
    "bagaimana", "berapa", "siapa", "kapan", "mengapa", "kenapa",
    "jelaskan", "tentang", "tolong", "dong", "ya", "kah",
}


def _kata_penting(teks):
    tokens = normalisasi(tokenisasi(teks))
    return {
        token for token in tokens
        if token.isalnum() and token not in _KATA_UMUM
    }


def cari_pengetahuan(teks, knowledge_base, ambang=0.5):
    """Cari record dengan overlap keyword; jangan menebak jika skor lemah/imbang."""
    if not isinstance(teks, str):
        raise TypeError("Pertanyaan harus berupa string.")
    if not isinstance(knowledge_base, Mapping):
        raise TypeError("Knowledge Base harus berupa mapping.")
    if not isinstance(ambang, (int, float)) or not 0 < ambang <= 1:
        raise ValueError("Ambang harus lebih besar dari 0 dan maksimal 1.")

    pertanyaan = _kata_penting(teks)
    if not pertanyaan:
        return {"status": "tidak_ditemukan", "hasil": None, "skor": 0.0}

    kandidat = []
    for record in knowledge_base.get("records", []):
        keywords = {
            kata.lower() for kata in record.get("keywords", [])
            if isinstance(kata, str)
        }
        cocok = pertanyaan & keywords
        skor = len(cocok) / len(pertanyaan)
        if cocok:
            kandidat.append((skor, record, sorted(cocok)))

    if not kandidat:
        return {"status": "tidak_ditemukan", "hasil": None, "skor": 0.0}

    kandidat.sort(key=lambda item: (-item[0], item[1]["id"]))
    skor_teratas = kandidat[0][0]
    teratas = [item for item in kandidat if item[0] == skor_teratas]
    if skor_teratas < ambang:
        return {"status": "tidak_ditemukan", "hasil": None, "skor": skor_teratas}
    if len(teratas) > 1:
        return {
            "status": "ambigu",
            "hasil": None,
            "skor": skor_teratas,
            "kandidat": [item[1]["id"] for item in teratas],
        }

    skor, record, cocok = teratas[0]
    return {
        "status": "ditemukan",
        "hasil": record,
        "skor": skor,
        "kata_cocok": cocok,
    }
