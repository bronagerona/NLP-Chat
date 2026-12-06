#!/usr/bin/env python3
"""Bangun indeks pengetahuan dialog Joni dari pasangan Instruction/Response.

Tidak memakai Gemma, llama.cpp, GPU, dependensi eksternal, atau model generatif.
Hasilnya adalah memori dialog yang dapat dicari kembali (retrieval).
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

TOKEN_RE = re.compile(r"[\\w]+", re.UNICODE)
PAIR_RE = re.compile(
    r"^Instruction:\\s*(.*?)\\s*\\nResponse:\\s*(.*)$", re.DOTALL
)


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.casefold())


def parse_pairs(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8-sig")
    pairs = []
    malformed = []
    for number, block in enumerate(re.split(r"\\n\\s*\\n", text), start=1):
        block = block.strip()
        if not block or block.startswith("#"):
            continue
        match = PAIR_RE.fullmatch(block)
        if not match:
            malformed.append(number)
            continue
        instruction, response = (part.strip() for part in match.groups())
        if instruction and response:
            pairs.append({"instruction": instruction, "response": response})
        else:
            malformed.append(number)
    if malformed:
        raise ValueError(f"Blok dialog tidak valid (urutan blok): {malformed[:10]}")
    if not pairs:
        raise ValueError("Tidak ada pasangan dialog yang ditemukan.")
    return pairs


def build_index(pairs: list[dict[str, str]]) -> dict:
    # Dedup berdasarkan instruksi yang dinormalisasi; pertahankan urutan pertama.
    unique = []
    seen = set()
    for pair in pairs:
        key = " ".join(tokenize(pair["instruction"]))
        if key and key not in seen:
            unique.append(pair)
            seen.add(key)

    docs = [tokenize(item["instruction"]) for item in unique]
    df = Counter(token for doc in docs for token in set(doc))
    total = len(docs)
    idf = {
        token: round(math.log(1 + (total - count + 0.5) / (count + 0.5)), 8)
        for token, count in sorted(df.items())
    }
    examples = []
    for index, (pair, tokens) in enumerate(zip(unique, docs), start=1):
        tf = Counter(tokens)
        examples.append({
            "id": index,
            "instruction": pair["instruction"],
            "response": pair["response"],
            "tokens": dict(sorted(tf.items())),
        })
    return {
        "format": "joni-dialog-memory",
        "version": 1,
        "method": "tf-idf-retrieval",
        "description": (
            "Indeks pencarian pasangan dialog. Ini bukan model bahasa generatif "
            "dan tidak mengarang jawaban baru."
        ),
        "stats": {
            "source_pairs": len(pairs),
            "unique_dialogs": len(unique),
            "vocabulary_size": len(idf),
        },
        "idf": idf,
        "examples": examples,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/dialog_alami_joni_216.txt")
    parser.add_argument("--output", default="data/pengetahuan_dialog.json")
    args = parser.parse_args()
    source, target = Path(args.input), Path(args.output)
    pairs = parse_pairs(source)
    memory = build_index(pairs)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(
        json.dumps(memory, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )
    temporary.replace(target)
    stats = memory["stats"]
    print(
        "Belajar dialog selesai: "
        f"{stats['source_pairs']} pasangan dibaca, "
        f"{stats['unique_dialogs']} dialog unik, "
        f"{stats['vocabulary_size']} kata indeks."
    )
    print(f"Memori tersimpan: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
