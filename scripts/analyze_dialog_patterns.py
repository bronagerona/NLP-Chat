#!/usr/bin/env python3
"""Analyze dialogue-pair structure in one streaming pass.

The report contains aggregate counts only: no utterance text, extracted quotes,
answer bank, or runtime data. All classifications are heuristic observations,
not semantic ground truth.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import TextIO

WORD_RE = re.compile(r"[^\W\d_]+", flags=re.UNICODE)
NEGATION = {"tidak", "tak", "bukan", "jangan", "belum", "enggak", "nggak", "gak", "ga"}
ACKNOWLEDGEMENT = {"ya", "iya", "yap", "benar", "betul", "baik", "oke", "ok", "setuju", "tentu"}
QUESTION_START = {"apa", "siapa", "kapan", "di", "ke", "dari", "mengapa", "kenapa", "bagaimana", "berapa", "apakah"}
OUTPUT_LIMIT = 5 * 1024 * 1024


def words(text: str) -> list[str]:
    return WORD_RE.findall(text.casefold())


def length_bucket(size: int) -> str:
    if size == 0:
        return "0"
    if size == 1:
        return "1"
    if size <= 3:
        return "2-3"
    if size <= 7:
        return "4-7"
    if size <= 15:
        return "8-15"
    return "16+"


def analyze_stream(stream: TextIO) -> dict[str, object]:
    totals: Counter[str] = Counter()
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    left_lengths: Counter[str] = Counter()
    right_lengths: Counter[str] = Counter()
    turn_shapes: Counter[str] = Counter()
    lexical_overlap: Counter[str] = Counter()
    validation_errors = 0

    for line_no, raw in enumerate(stream, start=1):
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
            utterances = record["utterances"]
            if not isinstance(utterances, list) or len(utterances) != 2:
                raise ValueError("utterances harus berisi dua tuturan")
            left, right = utterances
            if not isinstance(left, str) or not isinstance(right, str):
                raise ValueError("tuturan harus berupa teks")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            validation_errors += 1
            continue

        lw, rw = words(left), words(right)
        lf, rf = (lw[0] if lw else ""), (rw[0] if rw else "")
        left_q = left.rstrip().endswith(("?", "？"))
        right_q = right.rstrip().endswith(("?", "？"))
        left_neg = lf in NEGATION
        right_neg = rf in NEGATION
        right_ack = rf in ACKNOWLEDGEMENT
        right_q_start = rf in QUESTION_START
        left_fragment = left.rstrip().endswith((",", "...", "…", "-", "—")) or left.lstrip().startswith(("...", "…"))
        right_fragment = right.rstrip().endswith((",", "...", "…", "-", "—")) or right.lstrip().startswith(("...", "…"))

        totals["records_analyzed"] += 1
        group = str(record.get("candidate_group", "unknown"))
        groups[group]["records"] += 1
        left_lengths[length_bucket(len(lw))] += 1
        right_lengths[length_bucket(len(rw))] += 1

        if left_q and right_q:
            shape = "question_to_question"
        elif left_q:
            shape = "question_to_statement_or_fragment"
        elif right_q:
            shape = "statement_or_fragment_to_question"
        else:
            shape = "non_question_marked_pair"
        turn_shapes[shape] += 1
        groups[group][shape] += 1

        if right_ack:
            totals["second_turn_acknowledgement_opening"] += 1
            groups[group]["second_turn_acknowledgement_opening"] += 1
        if left_neg or right_neg:
            totals["negation_opening_present"] += 1
            groups[group]["negation_opening_present"] += 1
        if right_q_start:
            totals["second_turn_question_word_opening"] += 1
            groups[group]["second_turn_question_word_opening"] += 1
        if left_fragment:
            totals["first_turn_possible_fragment"] += 1
        if right_fragment:
            totals["second_turn_possible_fragment"] += 1
        if len(lw) <= 2:
            totals["first_turn_short_le_2_words"] += 1
        if len(rw) <= 2:
            totals["second_turn_short_le_2_words"] += 1

        left_set, right_set = set(lw), set(rw)
        union = left_set | right_set
        jaccard = len(left_set & right_set) / len(union) if union else 0.0
        if jaccard == 0:
            overlap = "0"
        elif jaccard < 0.25:
            overlap = "0-0.24"
        elif jaccard < 0.5:
            overlap = "0.25-0.49"
        elif jaccard < 0.75:
            overlap = "0.50-0.74"
        else:
            overlap = "0.75-1"
        lexical_overlap[overlap] += 1

    result: dict[str, object] = {
        "report_version": "1.0",
        "purpose": "aggregate_dialog_structure_analysis",
        "records_analyzed": totals["records_analyzed"],
        "invalid_records": validation_errors,
        "turn_shape_counts": dict(sorted(turn_shapes.items())),
        "first_turn_word_count_buckets": dict(sorted(left_lengths.items())),
        "second_turn_word_count_buckets": dict(sorted(right_lengths.items())),
        "lexical_set_overlap_buckets": dict(sorted(lexical_overlap.items())),
        "aggregate_features": dict(sorted(totals.items())),
        "candidate_group_features": {
            group: dict(sorted(counts.items()))
            for group, counts in sorted(groups.items())
        },
        "interpretation_limits": [
            "Analisis hanya menghitung bentuk permukaan dan ciri leksikal sederhana.",
            "Bentuk pertanyaan bukan bukti bahwa pasangan merupakan tanya-jawab.",
            "Kemiripan leksikal bukan bukti hubungan semantik.",
            "Tidak ada identitas pembicara, makna, atau jawaban yang ditebak.",
            "Laporan tidak menyimpan teks dialog dan bukan data runtime Joni.",
        ],
        "runtime_use": False,
        "contains_dialog_text": False,
    }
    return result


def analyze_file(source: Path, output: Path) -> dict[str, object]:
    with source.open("r", encoding="utf-8") as stream:
        report = analyze_stream(stream)
    encoded = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(encoded) > OUTPUT_LIMIT:
        raise ValueError("Laporan melampaui batas keras 5 MiB.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(encoded)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Analisis massal struktur kandidat dialog tanpa anotasi manual."
    )
    parser.add_argument(
        "source", nargs="?", type=Path,
        default=Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl",
    )
    parser.add_argument(
        "--output", type=Path,
        default=Path.home() / "indo_gru_learning" / "dialog_pattern_report.json",
    )
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    try:
        report = analyze_file(args.source, args.output)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1
    print("ANALISIS POLA DIALOG SELESAI")
    print(f"records_analyzed: {report['records_analyzed']}")
    print(f"invalid_records: {report['invalid_records']}")
    print(f"turn_shape_counts: {report['turn_shape_counts']}")
    print(f"aggregate_features: {report['aggregate_features']}")
    print(f"Hasil ringkas: {args.output}")
    print("contains_dialog_text: false")
    print("runtime_use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
