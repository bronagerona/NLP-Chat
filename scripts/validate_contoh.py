"""Validasi contoh kalimat terhadap kamus dan tokenizer proyek."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.tokenizer import tokenisasi

KAMUS_PATH = ROOT / "data" / "kamus.json"
CONTOH_PATH = ROOT / "data" / "contoh_kalimat.json"


def validasi_contoh(kamus: dict, contoh: dict) -> list[str]:
    """Kembalikan daftar masalah pada data contoh kalimat."""
    masalah = []
    if not isinstance(contoh, dict):
        return ["Data contoh harus berupa objek JSON."]

    for kata, daftar_kalimat in contoh.items():
        if kata not in kamus:
            masalah.append(f"Kata '{kata}' tidak ditemukan di kamus.")
            continue
        if not isinstance(daftar_kalimat, list) or not daftar_kalimat:
            masalah.append(f"Contoh untuk '{kata}' harus berupa daftar yang tidak kosong.")
            continue

        for nomor, kalimat in enumerate(daftar_kalimat, start=1):
            if not isinstance(kalimat, str) or not kalimat.strip():
                masalah.append(f"Contoh ke-{nomor} untuk '{kata}' harus berupa teks yang tidak kosong.")
                continue
            token = [bagian.casefold() for bagian in tokenisasi(kalimat)]
            if kata.casefold() not in token:
                masalah.append(
                    f"Kata '{kata}' tidak ditemukan sebagai token pada contoh ke-{nomor}: {kalimat}"
                )
    return masalah


def main() -> int:
    with KAMUS_PATH.open("r", encoding="utf-8") as file:
        kamus = json.load(file)
    with CONTOH_PATH.open("r", encoding="utf-8") as file:
        contoh = json.load(file)

    masalah = validasi_contoh(kamus, contoh)
    if masalah:
        for item in masalah:
            print(f"ERROR: {item}")
        return 1

    print(f"Valid: {len(contoh)} kata memiliki contoh kalimat yang sesuai.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
