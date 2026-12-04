#!/usr/bin/env python3
"""Tampilkan contoh kandidat secara seimbang tanpa membuat salinan atau file baru."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def ambil_sampel(path: Path, per_group: int = 3, seed: int = 42):
    if per_group < 1:
        raise ValueError("per_group harus minimal 1.")
    rng = random.Random(seed)
    samples: dict[str, list[dict]] = {}
    seen: dict[str, int] = {}

    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            group = record.get("candidate_group")
            if not isinstance(group, str):
                continue
            seen[group] = seen.get(group, 0) + 1
            bucket = samples.setdefault(group, [])
            item = {
                "source_line": record.get("source_line"),
                "utterances": record.get("utterances"),
            }
            if len(bucket) < per_group:
                bucket.append(item)
            else:
                position = rng.randrange(seen[group])
                if position < per_group:
                    bucket[position] = item

    return {
        group: {"total_candidates": seen[group], "examples": samples[group]}
        for group in sorted(samples)
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Tampilkan sampel seimbang kandidat dialog; tidak membuat file."
    )
    parser.add_argument(
        "source",
        nargs="?",
        type=Path,
        default=Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl",
    )
    parser.add_argument("--per-group", type=int, default=3)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")

    result = ambil_sampel(args.source, args.per_group)
    print("PRATINJAU KANDIDAT DIALOG (SAMPEL ACAK SEIMBANG)")
    for group, details in result.items():
        print(f"\n[{group}] total={details['total_candidates']}")
        for index, example in enumerate(details["examples"], start=1):
            print(f"  {index}. baris {example['source_line']}")
            print(f"     A: {example['utterances'][0]}")
            print(f"     B: {example['utterances'][1]}")
    print("\nTidak ada file baru yang dibuat; data sumber tidak diubah.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
