"""Loader kanonis untuk kamus dengan satu record per lemma.

Kontrak setiap record hanya memuat lemma, pos, dan makna. Proyeksi untuk
pipeline lama dibuat secara eksplisit dari lemma/POS; teks makna tidak pernah
menjadi bagian dari inventaris kosakata.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


POS_VALID = frozenset({
    "nomina",
    "verba",
    "adjektiva",
    "adverbia",
    "pronomina",
    "penunjuk",
    "konjungsi",
    "preposisi",
    "numeralia",
    "interjeksi",
    "partikel",
    "tanya",
})

DEFAULT_KAMUS = Path(__file__).resolve().parents[1] / "data" / "kamus.json"
_FIELD_RECORD = frozenset({"lemma", "pos", "makna"})


class KesalahanKamusKanonis(ValueError):
    """Dilempar ketika struktur kamus tidak memenuhi kontrak kanonis."""


def validasi_data_kamus(data: Any) -> dict[str, dict[str, str | None]]:
    """Validasi dokumen kanonis dan kembalikan indeks lemma ke record.

    Makna boleh null selama migrasi data lama dan sebelum pengisian 3.5.8.
    Jika tersedia, makna wajib berupa string nonkosong. Tidak ada field
    metadata lain yang diizinkan.
    """
    if not isinstance(data, dict) or set(data) != {"entries"}:
        raise KesalahanKamusKanonis(
            "Struktur kamus harus berupa object dengan satu field 'entries'."
        )

    entries = data["entries"]
    if not isinstance(entries, list):
        raise KesalahanKamusKanonis("Field 'entries' harus berupa array.")

    records: dict[str, dict[str, str | None]] = {}
    for index, entry in enumerate(entries):
        lokasi = f"entries[{index}]"
        if not isinstance(entry, dict):
            raise KesalahanKamusKanonis(f"{lokasi} harus berupa object.")
        if set(entry) != _FIELD_RECORD:
            raise KesalahanKamusKanonis(
                f"{lokasi} wajib memiliki tepat field lemma, pos, dan makna."
            )

        lemma = entry["lemma"]
        pos = entry["pos"]
        makna = entry["makna"]

        if not isinstance(lemma, str) or not lemma:
            raise KesalahanKamusKanonis(f"{lokasi}.lemma harus berupa string nonkosong.")
        if lemma != lemma.strip() or any(char.isspace() for char in lemma):
            raise KesalahanKamusKanonis(
                f"{lokasi}.lemma harus berupa satu token tanpa whitespace."
            )
        if lemma != lemma.lower():
            raise KesalahanKamusKanonis(f"{lokasi}.lemma harus menggunakan huruf kecil.")
        if lemma in records:
            raise KesalahanKamusKanonis(f"Lemma duplikat: {lemma!r}.")

        if not isinstance(pos, str) or pos not in POS_VALID:
            raise KesalahanKamusKanonis(
                f"{lokasi}.pos harus salah satu dari 12 kategori POS kanonis."
            )

        if makna is not None and (
            not isinstance(makna, str) or not makna.strip()
        ):
            raise KesalahanKamusKanonis(
                f"{lokasi}.makna harus berupa string nonkosong atau null."
            )

        records[lemma] = {
            "lemma": lemma,
            "pos": pos,
            "makna": makna,
        }

    return records


def muat_kamus_kanonis(path: str | Path = DEFAULT_KAMUS) -> dict[str, dict[str, str | None]]:
    """Muat dan validasi file kamus dalam format kanonis."""
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise KesalahanKamusKanonis(f"JSON kamus tidak valid: {error}") from error
    except OSError as error:
        raise KesalahanKamusKanonis(f"Tidak dapat membaca kamus: {error}") from error
    return validasi_data_kamus(data)


def proyeksi_lemma_pos(
    records: Mapping[str, Mapping[str, Any]],
) -> dict[str, str]:
    """Buat mapping kompatibilitas lemma -> POS tanpa membaca field makna."""
    proyeksi: dict[str, str] = {}
    for lemma, record in records.items():
        if not isinstance(record, Mapping):
            raise KesalahanKamusKanonis(f"Record untuk {lemma!r} harus berupa mapping.")
        record_lemma = record.get("lemma")
        pos = record.get("pos")
        if record_lemma != lemma or not isinstance(pos, str) or pos not in POS_VALID:
            raise KesalahanKamusKanonis(
                f"Record {lemma!r} tidak memiliki pasangan lemma/POS kanonis."
            )
        proyeksi[lemma] = pos
    return proyeksi


def ambil_record_lemma(
    records: Mapping[str, Mapping[str, Any]], lemma: str
) -> Mapping[str, Any] | None:
    """Ambil satu record kanonis; tidak melakukan pencarian berdasarkan makna."""
    return records.get(lemma)
