"""Normalizer token untuk teks Bahasa Indonesia."""

from collections.abc import Sequence


# Variasi informal yang secara eksplisit diperlakukan sebagai negasi "tidak".
# Pemetaan ini bukan daftar kata turunan dan tidak mengubah isi kamus.
_PETA_VARIASI = {
    "nggak": "tidak",
    "gak": "tidak",
    "enggak": "tidak",
    "ga": "tidak",
}


def normalisasi_token(token: str) -> str:
    """Ubah token ke bentuk normal tanpa mengubah tanda baca.

    Bentuk asli token tidak diubah oleh fungsi ini; pemanggil dapat
    menyimpannya terpisah untuk ditampilkan kembali.
    """
    if not isinstance(token, str):
        raise TypeError("Token yang dinormalisasi harus berupa string.")

    token_normal = token.lower()
    return _PETA_VARIASI.get(token_normal, token_normal)


def normalisasi(tokens: Sequence[str]) -> list[str]:
    """Normalisasi urutan token dan kembalikan token dalam bentuk baru."""
    if isinstance(tokens, (str, bytes)) or not isinstance(tokens, Sequence):
        raise TypeError("Input normalizer harus berupa urutan token.")

    return [normalisasi_token(token) for token in tokens]
