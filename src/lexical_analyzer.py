"""Lexical analyzer berbasis pencocokan kamus."""

from collections.abc import Mapping


def analisis_token(token_asli: str, token_normal: str, kamus: Mapping[str, str]) -> dict:
    """Cocokkan satu token normal dengan kamus tanpa menebak bentuk dasar.

    Lemma untuk kecocokan langsung sama dengan token_normal. Pemetaan kata
    berimbuhan ke bentuk dasar menjadi tanggung jawab Morphological Analyzer.
    """
    if not isinstance(token_asli, str) or not isinstance(token_normal, str):
        raise TypeError("Token asli dan token normal harus berupa string.")
    if not isinstance(kamus, Mapping):
        raise TypeError("Kamus harus berupa mapping kata ke POS.")

    if not token_normal or not token_normal[0].isalnum():
        return {
            "kata": token_asli,
            "token_normal": token_normal,
            "lemma": None,
            "pos": "tanda_baca",
            "status": "bukan_kata",
        }

    pos = kamus.get(token_normal)
    if pos is None:
        return {
            "kata": token_asli,
            "token_normal": token_normal,
            "lemma": None,
            "pos": "unknown",
            "status": "tidak_ditemukan",
        }

    return {
        "kata": token_asli,
        "token_normal": token_normal,
        "lemma": token_normal,
        "pos": pos,
        "status": "ditemukan",
    }


def analisis_leksikal(tokens_asli, tokens_normal, kamus: Mapping[str, str]) -> list[dict]:
    """Analisis urutan token asli dan token normal secara berpasangan."""
    if isinstance(tokens_asli, (str, bytes)) or isinstance(tokens_normal, (str, bytes)):
        raise TypeError("Token asli dan token normal harus berupa urutan token.")
    if len(tokens_asli) != len(tokens_normal):
        raise ValueError("Jumlah token asli dan token normal harus sama.")

    return [
        analisis_token(asli, normal, kamus)
        for asli, normal in zip(tokens_asli, tokens_normal)
    ]
