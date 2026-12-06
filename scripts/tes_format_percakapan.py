#!/usr/bin/env python3
"""Tes parser dan penyimpanan percakapan multi-giliran Joni."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.belajar_dialog import parse_conversations
from src.dialog_retriever import DialogRetriever

SOURCE = ROOT / "data/dialog_keluarga_alami_joni_batch6.txt"
MEMORY = ROOT / "data/pengetahuan_dialog.json"


def main() -> int:
    conversations = parse_conversations(SOURCE)
    if not conversations:
        raise SystemExit("GAGAL: tidak ada percakapan yang terbaca.")

    total_turns = sum(len(item["turns"]) for item in conversations)
    if total_turns < len(conversations) * 2:
        raise SystemExit(f"GAGAL: jumlah giliran tidak masuk akal: {total_turns}")

    for item in conversations:
        if len(item["turns"]) < 2:
            raise SystemExit(f"GAGAL: percakapan terlalu pendek: {item['title']}")
        if any(not turn["speaker"] or not turn["text"] for turn in item["turns"]):
            raise SystemExit(f"GAGAL: ada giliran kosong: {item['title']}")

    data = json.loads(MEMORY.read_text(encoding="utf-8"))
    stats = data.get("stats", {})
    if stats.get("source_conversations") != len(conversations):
        raise SystemExit(
            "GAGAL: jumlah percakapan di JSON tidak sesuai sumber: "
            f"{stats.get('source_conversations')} != {len(conversations)}"
        )
    if stats.get("conversation_turns") != total_turns:
        raise SystemExit(
            "GAGAL: jumlah giliran di JSON tidak sesuai sumber: "
            f"{stats.get('conversation_turns')} != {total_turns}"
        )

    retriever = DialogRetriever(MEMORY)
    if len(retriever.conversations) != len(conversations):
        raise SystemExit(
            "GAGAL: retriever tidak memuat semua percakapan: "
            f"{len(retriever.conversations)} != {len(conversations)}"
        )
    results = retriever.search_conversations("Raka sarapan pagi", limit=1)
    if not results or len(results[0]["turns"]) < 2:
        raise SystemExit("GAGAL: pencarian tidak mengembalikan transkrip utuh.")

    print("TES FORMAT PERCAKAPAN: LULUS")
    print(f"Percakapan terbaca: {len(conversations)}")
    print(f"Total giliran dipertahankan: {total_turns}")
    print(f"Percakapan dalam JSON: {len(retriever.conversations)}")
    print("Pencarian mengembalikan seluruh giliran, bukan satu jawaban template.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
