#!/usr/bin/env python3
"""Uji simulasi chat berbasis memori dialog Joni hasil proses belajar."""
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
    source_pairs = stats.get("source_pairs", 0)
    unique_dialogs = stats.get("unique_dialogs", 0)
    examples = data.get("examples", [])

    if not isinstance(source_pairs, int) or source_pairs <= 0:
        raise SystemExit(
            f"GAGAL: jumlah pasangan sumber tidak valid: {source_pairs!r}"
        )
    if unique_dialogs != len(examples):
        raise SystemExit(
            "GAGAL: jumlah pasangan unik tidak cocok dengan indeks contoh: "
            f"{unique_dialogs} != {len(examples)}"
        )

    samples = examples[:5]
    if len(samples) < 5:
        raise SystemExit("GAGAL: memori memiliki kurang dari 5 contoh.")

    print("SIMULASI CHAT JONI — MEMORI DIALOG")
    print(f"Sumber: {source_pairs} pasangan")
    print(f"Dialog unik: {unique_dialogs}")
    print()

    for number, sample in enumerate(samples, start=1):
        question = sample["instruction"]
        expected = sample["response"]
        results = retriever.search(question, limit=1)
        answer = results[0]["response"] if results else None
        if answer != expected:
            print(f"GAGAL {number}")
            print(f"Kamu: {question}")
            print(f"Joni: {answer!r}")
            raise SystemExit(1)
        print(f"Kamu: {question}")
        print(f"Joni: {answer}")
        print()

    probes = [
        (
            "Tetanggaku memutar musik terlalu keras.",
            "Tetanggaku memutar musik terlalu keras.",
        ),
        (
            "Aku bingung membagi tugas rumah dengan pasangan.",
            "Aku bingung membagi tugas rumah dengan teman sekamar.",
        ),
    ]
    for query, expected_question in probes:
        results = retriever.search(query, limit=1)
        if not results or results[0]["instruction"] != expected_question:
            raise SystemExit(
                f"GAGAL: pencarian tidak tepat untuk {query!r}; "
                f"hasil: {results[:1]!r}"
            )

    conversation_results = retriever.search_conversations("Raka sarapan pagi", limit=1)
    if not conversation_results or not any(
        "sarapan" in turn["text"].casefold()
        for turn in conversation_results[0]["turns"]
    ):
        raise SystemExit("GAGAL: pencarian percakapan keluarga tidak relevan.")

    unknown = "zxqv blorpt krzzn 847261"
    if retriever.search(unknown) or retriever.answer(unknown) is not None:
        raise SystemExit("GAGAL: pencarian mengembalikan hasil untuk teks asing.")
    context = retriever.context_for("Tetanggaku memutar musik terlalu keras.")
    if not context["examples"] or not context["conversations"]:
        raise SystemExit("GAGAL: konteks pembelajaran tidak disiapkan untuk generator.")
    print("UJI RELEVANSI: LULUS (tetangga dan pembagian tugas rumah)")
    print("UJI PERCAKAPAN UTUH: LULUS (konteks sarapan keluarga)")
    print("UJI PERTANYAAN TANPA KECOCOKAN: LULUS")
    print("HASIL: 5/5 contoh cocok; 2/2 uji relevansi; 1/1 teks asing ditolak.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
