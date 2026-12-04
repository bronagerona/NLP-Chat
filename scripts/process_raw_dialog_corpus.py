#!/usr/bin/env python3
"""Stream a raw subtitle/dialog corpus and classify conservative pair candidates.

The source corpus is never modified. Extracted pairs remain unverified.
Classification uses visible surface cues only; it does not infer meaning,
speaker identity, or ready-made responses.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ACKNOWLEDGEMENT_CUES = {
    "ya", "iya", "yap", "benar", "betul", "baik", "oke", "ok",
    "setuju", "tentu", "pastinya",
}
NEGATION_CUES = {
    "tidak", "tak", "bukan", "jangan", "belum", "enggak", "nggak",
    "gak", "ga",
}


def _first_word(text: str) -> str:
    match = re.match(r"[^\W\d_]+", text.casefold(), flags=re.UNICODE)
    return match.group(0) if match else ""


def classify_pair(left: str, right: str) -> dict[str, object]:
    """Attach transparent surface-cue labels, never semantic ground truth."""
    left_question = left.rstrip().endswith("?")
    right_question = right.rstrip().endswith("?")
    right_first_word = _first_word(right)
    left_first_word = _first_word(left)
    acknowledgement_cue = right_first_word in ACKNOWLEDGEMENT_CUES
    negation_cue = (
        left_first_word in NEGATION_CUES or right_first_word in NEGATION_CUES
    )

    if left_question and right_question:
        group = "both_turns_question_marked"
    elif left_question:
        group = "first_turn_question_marked"
    elif right_question:
        group = "second_turn_question_marked"
    elif acknowledgement_cue:
        group = "possible_acknowledgement_or_confirmation"
    elif negation_cue:
        group = "negation_cue_present"
    else:
        group = "no_explicit_surface_cue"

    cues = []
    if left_question:
        cues.append("first_turn_ends_with_question_mark")
    if right_question:
        cues.append("second_turn_ends_with_question_mark")
    if acknowledgement_cue:
        cues.append("second_turn_starts_with_acknowledgement_word")
    if negation_cue:
        cues.append("negation_word_at_start_of_a_turn")

    return {
        "candidate_group": group,
        "surface_cues": cues,
        "classification_status": "heuristic_unverified",
    }


def process_corpus(
    source: Path,
    output_dir: Path,
    limit: int | None = None,
    start_line: int = 1,
    max_data_bytes: int = 90 * 1024 * 1024,
) -> dict[str, int | str | bool]:
    if limit is not None and limit < 1:
        raise ValueError("limit harus lebih besar dari nol.")
    if start_line < 1:
        raise ValueError("start_line harus minimal 1.")
    if not 1 <= max_data_bytes <= 90 * 1024 * 1024:
        raise ValueError("Batas data harus antara 1 dan 90 MiB.")

    output_dir.mkdir(parents=True, exist_ok=True)
    pairs_path = output_dir / "dialog_pairs.jsonl"
    report_path = output_dir / "corpus_report.json"

    stats: dict[str, int | str | bool] = {
        "source": str(source),
        "start_line": start_line,
        "lines_read": 0,
        "blank_lines": 0,
        "slash_lines": 0,
        "pair_candidates": 0,
        "ambiguous_pair_lines": 0,
        "pipe_lines": 0,
        "tab_lines": 0,
        "other_slash_lines": 0,
        "limit_reached": False,
        "output_limit_reached": False,
        "output_data_bytes": 0,
        "max_data_bytes": max_data_bytes,
        "runtime_use": False,
    }
    group_counts: dict[str, int] = {}

    with source.open("r", encoding="utf-8", errors="replace") as input_stream, pairs_path.open(
        "w", encoding="utf-8"
    ) as pairs_stream:
        for line_number, raw_line in enumerate(input_stream, start=1):
            if line_number < start_line:
                continue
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
            if "\\t" in line:
                stats["tab_lines"] += 1

            delimiter_count = line.count("./")
            if delimiter_count == 1:
                left, right = line.split("./", 1)
                left, right = left.strip(), right.strip()
                if left and right:
                    classification = classify_pair(left, right)
                    group = str(classification["candidate_group"])
                    group_counts[group] = group_counts.get(group, 0) + 1
                    record = {
                        "source_line": line_number,
                        "delimiter": "./",
                        "status": "candidate_unverified",
                        "speaker_assignment": None,
                        "utterances": [left, right],
                        **classification,
                    }
                    encoded_record = (
                        json.dumps(record, ensure_ascii=False) + "\n"
                    ).encode("utf-8")
                    next_size = int(stats["output_data_bytes"]) + len(encoded_record)
                    if next_size > max_data_bytes:
                        stats["output_limit_reached"] = True
                        break
                    pairs_stream.write(encoded_record.decode("utf-8"))
                    stats["output_data_bytes"] = next_size
                    stats["pair_candidates"] += 1
                else:
                    stats["other_slash_lines"] += 1
            elif delimiter_count > 1:
                stats["ambiguous_pair_lines"] += 1
            elif "/" in line:
                stats["other_slash_lines"] += 1

    report = {
        "report_version": "1.2",
        "purpose": "offline_raw_corpus_inspection",
        **stats,
        "candidate_group_counts": group_counts,
        "classification_note": (
            "Kelompok hanya berdasarkan petunjuk permukaan; bukan anotasi makna "
            "atau kebenaran hubungan dialog."
        ),
        "outputs": {
            "dialog_pairs": str(pairs_path),
            "report": str(report_path),
        },
        "notes": [
            "Pasangan ./ adalah kandidat, bukan anotasi dialog yang telah diverifikasi.",
            "Identitas pembicara tidak ditebak.",
            "Label klasifikasi adalah heuristik permukaan dan wajib diverifikasi.",
            "Baris lain tetap berada di korpus sumber dan tidak disalin atau dibuang.",
            "Hasil ini tidak boleh digunakan sebagai bank jawaban runtime.",
            "source_text tidak disalin ulang agar ukuran keluaran lebih hemat.",
            "Data utama dibatasi maksimal 90 MiB; seluruh keluaran proses maksimal 100 MiB.",
        ],
    }
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    total_output_bytes = pairs_path.stat().st_size + report_path.stat().st_size
    if total_output_bytes > 100 * 1024 * 1024:
        pairs_path.unlink(missing_ok=True)
        report_path.unlink(missing_ok=True)
        raise ValueError("Batas keras 100 MiB terlampaui; keluaran proses dibatalkan.")
    report["total_output_bytes"] = total_output_bytes
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if pairs_path.stat().st_size + report_path.stat().st_size > 100 * 1024 * 1024:
        pairs_path.unlink(missing_ok=True)
        report_path.unlink(missing_ok=True)
        raise ValueError("Batas keras 100 MiB terlampaui; keluaran proses dibatalkan.")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ekstrak dan kelompokkan kandidat dialog secara streaming."
    )
    parser.add_argument("source", type=Path, help="Path ke file korpus sumber.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.home() / "indo_gru_learning",
        help="Satu folder hasil lokal (default: ~/indo_gru_learning).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Batasi jumlah baris yang diproses.",
    )
    parser.add_argument(
        "--max-data-mb",
        type=int,
        default=90,
        help="Batas data utama dalam MiB (1-90; default: 90).",
    )
    parser.add_argument(
        "--start-line",
        type=int,
        default=1,
        help="Mulai membaca dari nomor baris ini (default: 1).",
    )
    args = parser.parse_args()

    if not args.source.is_file():
        parser.error(f"File sumber tidak ditemukan: {args.source}")

    try:
        report = process_corpus(
            args.source, args.output_dir, args.limit, args.start_line,
            args.max_data_mb * 1024 * 1024
        )
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1

    print("PEMROSESAN KORPUS SELESAI")
    for key in (
        "start_line",
        "lines_read",
        "pair_candidates",
        "ambiguous_pair_lines",
        "pipe_lines",
        "tab_lines",
        "blank_lines",
        "output_data_bytes",
        "output_limit_reached",
    ):
        print(f"{key}: {report[key]}")
    print("candidate_group_counts:")
    for group, count in report["candidate_group_counts"].items():
        print(f"  {group}: {count}")
    print(f"Hasil: {args.output_dir}")
    print("runtime_use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
