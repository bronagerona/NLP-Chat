#!/usr/bin/env python3
"""Create a local, human-readable review report for audited dialog candidates.

The report joins locally extracted pairs with compact audit metadata. It does
not modify either input and must not be committed with private/copyrighted data.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

RELATION_LABELS = (
    "literal_repeat_candidate",
    "social_exchange_candidate",
    "confirmation_candidate",
    "perspective_shift_candidate",
    "social_exchange_candidate",
    "unclassified_similarity_candidate",
)


def _read_audit_flags(path: Path) -> dict[int, dict[str, object]]:
    selected: dict[int, dict[str, object]] = {}
    with path.open("r", encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, start=1):
            if not raw.strip():
                continue
            try:
                row = json.loads(raw)
                source_line = row["source_line"]
                if not isinstance(source_line, int):
                    raise ValueError("source_line harus berupa integer.")
                if source_line in selected:
                    raise ValueError(f"source_line duplikat: {source_line}")
                selected[source_line] = row
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                raise ValueError(
                    f"Baris audit {line_number} tidak valid: {error}"
                ) from error
    return selected


def build_review_report(
    pairs_path: Path,
    flags_path: Path,
    output_path: Path,
    category: str | None = None,
    limit: int | None = None,
) -> dict[str, int]:
    if category is not None and category not in RELATION_LABELS:
        raise ValueError(f"Kategori tidak dikenal: {category}")
    if limit is not None and limit < 1:
        raise ValueError("limit harus minimal 1.")

    flags_by_line = _read_audit_flags(flags_path)
    grouped: dict[str, list[tuple[int, list[str], list[str]]]] = defaultdict(list)
    found: set[int] = set()

    with pairs_path.open("r", encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, start=1):
            if not raw.strip():
                continue
            try:
                row = json.loads(raw)
                source_line = row["source_line"]
                utterances = row["utterances"]
                if not isinstance(source_line, int):
                    raise ValueError("source_line harus berupa integer.")
                if (
                    not isinstance(utterances, list)
                    or len(utterances) != 2
                    or not all(isinstance(item, str) for item in utterances)
                ):
                    raise ValueError("utterances harus berisi tepat dua teks.")
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                raise ValueError(
                    f"Baris kandidat {line_number} tidak valid: {error}"
                ) from error

            audit = flags_by_line.get(source_line)
            if audit is None:
                continue
            relations = audit.get("relation_candidates", [])
            if not isinstance(relations, list):
                raise ValueError(
                    f"relation_candidates pada source_line {source_line} tidak valid."
                )
            matching = [
                label for label in relations
                if label in RELATION_LABELS and (category is None or label == category)
            ]
            if not matching:
                continue
            found.add(source_line)
            for label in matching:
                grouped[label].append(
                    (source_line, utterances, audit.get("flags", []))
                )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "LAPORAN PEMERIKSAAN KANDIDAT DIALOG",
        "Petunjuk heuristik saja; bukan penetapan makna atau fungsi dialog.",
        "Data sumber dan berkas audit tidak diubah.",
        "",
    ]
    counts: dict[str, int] = {}
    labels = [category] if category else RELATION_LABELS
    total_written = 0
    for label in labels:
        entries = sorted(grouped.get(label, []), key=lambda item: item[0])
        if limit is not None:
            entries = entries[:limit]
        counts[label] = len(entries)
        if not entries:
            continue
        lines.extend([f"## {label} ({len(entries)})", ""])
        for source_line, utterances, flags in entries:
            lines.append(f"Baris sumber: {source_line}")
            lines.append(f"Penanda audit: {', '.join(flags) if flags else '-'}")
            lines.append(f"Dialog: {utterances[0]}  →  {utterances[1]}")
            lines.append("")
            total_written += 1

    if total_written == 0:
        lines.append("Tidak ditemukan kandidat untuk kategori yang dipilih.")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    counts["dialog_entries_written"] = total_written
    counts["audit_rows_without_matching_pair"] = len(set(flags_by_line) - found)
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Buat laporan lokal untuk memeriksa isi kandidat dialog."
    )
    parser.add_argument("pairs", type=Path, help="File dialog_pairs.jsonl.")
    parser.add_argument("flags", type=Path, help="File candidate_audit_flags.jsonl.")
    parser.add_argument("--category", choices=RELATION_LABELS)
    parser.add_argument("--limit", type=int, help="Maksimum dialog per kategori.")
    parser.add_argument(
        "--output", type=Path,
        help="Lokasi laporan teks; default di samping file pasangan.",
    )
    args = parser.parse_args()
    if not args.pairs.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.pairs}")
    if not args.flags.is_file():
        parser.error(f"File audit tidak ditemukan: {args.flags}")
    output = args.output or args.pairs.parent / "candidate_dialog_review.txt"
    try:
        counts = build_review_report(
            args.pairs, args.flags, output, args.category, args.limit
        )
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1
    print("LAPORAN PEMERIKSAAN DIBUAT")
    for key, value in counts.items():
        print(f"{key}: {value}")
    print(f"Hasil: {output}")
    print("runtime_use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
