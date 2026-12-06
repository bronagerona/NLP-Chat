#!/usr/bin/env python3
"""Uji simulasi chat berbasis memori dialog Joni hasil belajar 500 pasangan."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.dialog_retriever import DialogRetriever


def main() -> int:
    memory_path = Path("data/pengetahuan_dialog.json")
    data = json.loads(memory_path.read_text(encoding="utf-8"))
    retriever = DialogRetriever(memory_path)

    stats = data.get("stats", {})
    if stats.get("source_pairs") != 500:
        raise SystemExit(
            f"GAGAL: memori bukan hasil dari 500 pasangan: {stats.get('source_pairs')}"
        )

    samples = data.get("examples", [])[:5]
    if len(samples) < 5:
        raise SystemExit("GAGAL: memori memiliki kurang dari 5 contoh.")

    print("SIMULASI CHAT JONI — MEMORI 500 DIALOG")
    print(f"Sumber: {stats['source_pairs']} pasangan")
    print(f"Dialog unik: {stats.get('unique_dialogs')}")
    print()

    for number, sample in enumerate(samples, start=1):
        question = sample["instruction"]
        expected = sample["response"]
        answer = retriever.answer(question, threshold=0.99)
        if answer != expected:
            print(f"GAGAL {number}")
            print(f"Kamu: {question}")
            print(f"Joni: {answer!r}")
            raise SystemExit(1)
        print(f"Kamu: {question}")
        print(f"Joni: {answer}")
        print()

    unknown = "zxqv blorpt krzzn 847261"
    if retriever.answer(unknown) is not None:
        raise SystemExit("GAGAL: Joni menjawab pertanyaan tanpa kecocokan.")
    print("UJI PERTANYAAN TANPA KECocokan: LULUS (Joni tidak mengarang jawaban)")
    print("HASIL: 5/5 contoh cocok dan 1/1 pertanyaan asing ditolak.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
