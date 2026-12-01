#!/usr/bin/env python3
"""Validasi struktur kamus NLP-Chat."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

POS_VALID = {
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
}

DEFAULT_KAMUS = Path(__file__).resolve().parents[1] / "data" / "kamus.json"


class DuplicateKeyError(ValueError):
    """Dilempar ketika JSON memiliki key yang sama lebih dari sekali."""


def _object_tanpa_duplikat(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    hasil: dict[str, Any] = {}
    for key, value in pairs:
        if key in hasil:
            raise DuplicateKeyError(f"Key duplikat ditemukan: {key!r}")
        hasil[key] = value
    return hasil


def validasi_data(data: Any, minimal_kata: int = 500, jumlah_kata: int | None = None) -> list[str]:
    """Kembalikan daftar masalah; daftar kosong berarti data valid."""
    masalah: list[str] = []

    if not isinstance(data, dict):
        return ["Struktur utama kamus harus berupa object JSON."]

    if len(data) < minimal_kata:
        masalah.append(
            f"Jumlah kata kurang: ditemukan {len(data)}, minimal {minimal_kata}."
        )
    if jumlah_kata is not None and len(data) != jumlah_kata:
        masalah.append(
            f"Jumlah kata harus tepat {jumlah_kata}: ditemukan {len(data)}."
        )

    for kata, pos in data.items():
        if not isinstance(kata, str) or not kata:
            masalah.append(f"Key kata harus berupa string yang tidak kosong: {kata!r}.")
            continue

        if kata != kata.strip() or any(char.isspace() for char in kata):
            masalah.append(
                f"Entri {kata!r} bukan satu token (mengandung spasi atau whitespace)."
            )

        if kata != kata.lower():
            masalah.append(f"Entri {kata!r} harus menggunakan huruf kecil.")

        if not isinstance(pos, str):
            masalah.append(f"POS untuk {kata!r} harus berupa satu string.")
        elif pos not in POS_VALID:
            masalah.append(f"POS {pos!r} untuk {kata!r} tidak dikenal.")

    pos_ditemukan = {pos for pos in data.values() if isinstance(pos, str)} & POS_VALID
    pos_tidak_ada = POS_VALID - pos_ditemukan
    if pos_tidak_ada:
        masalah.append(
            "Kategori POS belum terwakili: " + ", ".join(sorted(pos_tidak_ada)) + "."
        )

    return masalah


def muat_dan_validasi(
    path: Path, minimal_kata: int = 500, jumlah_kata: int | None = None
) -> tuple[dict, list[str]]:
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file, object_pairs_hook=_object_tanpa_duplikat)
    except FileNotFoundError:
        return {}, [f"File kamus tidak ditemukan: {path}"]
    except json.JSONDecodeError as error:
        return {}, [f"JSON tidak valid: {error}"]
    except DuplicateKeyError as error:
        return {}, [str(error)]

    return data if isinstance(data, dict) else {}, validasi_data(data, minimal_kata, jumlah_kata)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validasi kamus NLP-Chat.")
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_KAMUS,
        help="Lokasi file kamus JSON (default: data/kamus.json).",
    )
    parser.add_argument(
        "--min-kata",
        type=int,
        default=500,
        help="Jumlah minimal entri kata (default: 500).",
    )
    parser.add_argument(
        "--jumlah-kata",
        type=int,
        default=None,
        help="Jumlah entri tepat yang diwajibkan (default: tidak dikunci).",
    )
    args = parser.parse_args()

    data, masalah = muat_dan_validasi(args.file, args.min_kata, args.jumlah_kata)
    if masalah:
        print("VALIDASI GAGAL:")
        for nomor, pesan in enumerate(masalah, start=1):
            print(f"{nomor}. {pesan}")
        return 1

    print("VALIDASI BERHASIL")
    print(f"Jumlah kata: {len(data)}")
    print(f"Kategori POS: {len(set(data.values()))}/{len(POS_VALID)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
