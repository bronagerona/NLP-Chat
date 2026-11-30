"""Tokenizer sederhana untuk teks Bahasa Indonesia."""

import re

# Token kata, angka (termasuk desimal sederhana), atau tanda baca.
_POLA_TOKEN = re.compile(
    r"\d+(?:[.,]\d+)?|[^\W\d_]+|[^\w\s]",
    flags=re.UNICODE,
)


def tokenisasi(teks: str) -> list[str]:
    """Pisahkan teks menjadi token tanpa mengubah kapitalisasi aslinya.

    Spasi dan whitespace lain diabaikan. Tanda baca dipertahankan sebagai
    token tersendiri. Normalisasi huruf kecil dilakukan oleh modul normalizer,
    bukan oleh tokenizer.
    """
    if not isinstance(teks, str):
        raise TypeError("Input tokenizer harus berupa string.")
    return _POLA_TOKEN.findall(teks)
