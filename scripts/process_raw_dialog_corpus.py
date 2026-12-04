#!/usr/bin/env python3
"""Stream a raw subtitle/dialog corpus and extract conservative dialogue candidates.

The source corpus is never modified. A single './' delimiter is recorded as a
candidate pair only; speaker identity and correctness are not inferred.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import TextIO


def process_corpus(
    source: Path,
    output_dir: Path,
    limit: int | None = None,
) -> dict[str, int | str]:
    if limit is not None and limit < 1:
        raise ValueError("limit harus lebih besar dari nol.")

    output_dir.mkdir(parents=True, exist_ok=True)
    pairs_path = output_dir / "dialog_pairs.jsonl"
    report_path = output_dir / "corpus_report.json"

    stats: dict[str, int | str] = {
        "source": str(source),
        "lines_read": 0,
        "blank_lines": 0,
        "slash_lines": 0,
        "pair_candidates": 0,
        "ambiguous_pair_lines": 0,
        "pipe_lines": 0,
        "tab_lines": 0,
        "other_slash_lines": 0,
        "limit_reached": False,
        "runtime_use": False,
    }

    with source.open("r", encoding="utf-8", errors="replace") as input_stream, pairs_path.open(
        "w", encoding="utf-8"
    ) as pairs_stream:
        for line_number, raw_line in enumerate(input_stream, start=1):
            if limit is not None and stats["lines_read"] >= limit:
                stats["limit_reached"] = True
                break

            stats["lines_read"] += 1
            line = raw_line.rstrip("\r\n")

            if not line.strip():
                stats["blank_lines"] += 1
                continue
            if "/" in line:
                stats["slash_lines"] += 1
            if "|" in line:
                stats["pipe_lines"] += 1
            if "\t" in line:
                stats["tab_lines"] += 1

            delimiter_count = line.count("./")
            if delimiter_count == 1:
                left, right = line.split("./", 1)
                left, right = left.strip(), right.strip()
                if left and right:
                    record = {
                        "source_line": line_number,
                        "delimiter": "./",
                        "status": "candidate_unverified",
                        "speaker_assignment": None,
                        "utterances": [left, right],
                        "source_text": line,
                    }
                    pairs_stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                    stats["pair_candidates"] += 1
                else:
                    stats["other_slash_lines"] += 1
            elif delimiter_count > 1:
                stats["ambiguous_pair_lines"] += 1
            elif "/" in line:
                stats["other_slash_lines"] += 1

    report = {
        "report_version": "1.0",
        "purpose": "offline_raw_corpus_inspection",
        **stats,
        "outputs": {
            "dialog_pairs": str(pairs_path),
            "report": str(report_path),
        },
        "notes": [
            "Pasangan ./ adalah kandidat, bukan anotasi dialog yang telah diverifikasi.",
            "Identitas pembicara tidak ditebak.",
            "Baris lain tetap berada di korpus sumber dan tidak disalin atau dibuang.",
            "Hasil ini tidak boleh digunakan sebagai bank jawaban runtime.",
        ],
    }
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ekstrak kandidat pasangan dialog dari korpus secara streaming."
    )
    parser.add_argument("source", type=Path, help="Path ke file korpus sumber.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.home() / "indo_gru_processed",
        help="Folder hasil (default: ~/indo_gru_processed).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Batasi jumlah baris untuk uji awal; tanpa opsi ini semua baris diproses.",
    )
    args = parser.parse_args()

    if not args.source.is_file():
        parser.error(f"File sumber tidak ditemukan: {args.source}")

    try:
        report = process_corpus(args.source, args.output_dir, args.limit)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1

    print("PEMROSESAN KORPUS SELESAI")
    for key in (
        "lines_read",
        "pair_candidates",
        "ambiguous_pair_lines",
        "pipe_lines",
        "tab_lines",
        "blank_lines",
    ):
        print(f"{key}: {report[key]}")
    print(f"Hasil: {args.output_dir}")
    print("runtime_use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
