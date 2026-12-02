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
    tokens = _POLA_TOKEN.findall(teks)
    hasil = []
    for token in tokens:
        bentuk = token.casefold()
        for preposisi in ("dari", "di", "ke"):
            if bentuk == preposisi + "mana":
                # Pisahkan penulisan gabung yang lazim dijumpai pada
                # frasa tanya preposisional; analisis leksikal tetap
                # memakai lemma preposisi dan kata tanya yang sudah ada.
                hasil.extend((token[:len(preposisi)], token[len(preposisi):]))
                break
        else:
            hasil.append(token)
    return hasil
