#!/usr/bin/env python3
"""Pemeriksaan kebijakan dataset kamus untuk CI.

Validasi struktur dan skema sepenuhnya dimiliki Dictionary Loader v2.
Skrip ini hanya memeriksa kebijakan jumlah entri dan cakupan 12 kategori POS.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.dictionary_loader_v2 import (
    KesalahanKamusKanonis,
    muat_record_kamus,
    proyeksi_lemma_pos,
    POS_VALID as POS_KANONIS,
)

POS_VALID = set(POS_KANONIS)

DEFAULT_KAMUS = ROOT / "data" / "kamus.json"


def validasi_data(
    data: dict[str, str], minimal_kata: int = 500, jumlah_kata: int | None = None
) -> list[str]:
    """Periksa kebijakan jumlah entri dan keterwakilan seluruh kategori POS."""
    masalah: list[str] = []

    if len(data) < minimal_kata:
        masalah.append(
            f"Jumlah kata kurang: ditemukan {len(data)}, minimal {minimal_kata}."
        )
    if jumlah_kata is not None and len(data) != jumlah_kata:
        masalah.append(
            f"Jumlah kata harus tepat {jumlah_kata}: ditemukan {len(data)}."
        )

    pos_ditemukan = set(data.values()) & POS_VALID
    pos_tidak_ada = POS_VALID - pos_ditemukan
    if pos_tidak_ada:
        masalah.append(
            "Kategori POS belum terwakili: " + ", ".join(sorted(pos_tidak_ada)) + "."
        )

    return masalah


def muat_dan_validasi(
    path: Path, minimal_kata: int = 500, jumlah_kata: int | None = None
) -> tuple[dict[str, str], list[str]]:
    try:
        records = muat_record_kamus(path)
        data = proyeksi_lemma_pos(records)
    except KesalahanKamusKanonis as error:
        return {}, [str(error)]

    return data, validasi_data(data, minimal_kata, jumlah_kata)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validasi kebijakan dataset kamus NLP-Chat.")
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
