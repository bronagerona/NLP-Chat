#!/usr/bin/env python3
"""Audit extracted dialog-pair candidates without treating them as dialogue truth.

Reads JSONL incrementally and writes aggregate statistics plus compact review
flags. It never changes the source corpus or creates runtime answers.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

WORD_RE = re.compile(r"[^\W\d_]+", flags=re.UNICODE)
NON_WORD_RE = re.compile(r"[^\w]+", flags=re.UNICODE)


def normalize(text: str) -> str:
    return NON_WORD_RE.sub("", text.casefold())


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text.casefold()))


def length_bucket(count: int) -> str:
    if count == 0:
        return "0"
    if count == 1:
        return "1"
    if count <= 5:
        return "2-5"
    if count <= 15:
        return "6-15"
    if count <= 30:
        return "16-30"
    return "31+"


def pair_similarity(left: str, right: str) -> tuple[bool, bool, float]:
    left_normalized = normalize(left)
    right_normalized = normalize(right)
    if left_normalized == right_normalized:
        return True, False, 1.0
    if not left_normalized or not right_normalized:
        return False, False, 0.0
    ratio = SequenceMatcher(
        None, left_normalized, right_normalized, autojunk=False
    ).ratio()
    same_scale = abs(word_count(left) - word_count(right)) <= 1
    return False, ratio >= 0.88 and same_scale, ratio


def _has_question_mark(text: str) -> bool:
    return bool(re.search(r"[?？]\s*$", text))


SOCIAL_CUES = (
    "hai",
    "halo",
    "hallo",
    "selamat pagi",
    "selamat siang",
    "selamat sore",
    "selamat malam",
    "selamat natal",
    "terima kasih",
    "sama sama",
    "senang bertemu",
    "sampai jumpa",
    "selamat tinggal",
    "bersulang",
)


def _has_social_cue(text: str) -> bool:
    normalized = " ".join(WORD_RE.findall(text.casefold()))
    return any(
        re.search(rf"(?<!\w){re.escape(cue)}(?!\w)", normalized)
        for cue in SOCIAL_CUES
    )


def _is_perspective_shift(left: str, right: str) -> bool:
    left_words = WORD_RE.findall(left.casefold())
    right_words = WORD_RE.findall(right.casefold())
    replacements = {"kau": "aku", "kamu": "aku", "aku": "kau"}
    swapped_left = [replacements.get(word, word) for word in left_words]
    swapped_right = [replacements.get(word, word) for word in right_words]
    return swapped_left == right_words or swapped_right == left_words


def relation_candidates(
    left: str, right: str, exact: bool, near: bool
) -> list[str]:
    candidates: list[str] = []
    question_echo = _has_question_mark(right) and (exact or near)
    if question_echo:
        candidates.append("confirmation_candidate")
    if not exact and _has_social_cue(left) and _has_social_cue(right):
        candidates.append("social_exchange_candidate")
    if near and _is_perspective_shift(left, right):
        candidates.append("perspective_shift_candidate")
    if exact and not question_echo:
        candidates.append("literal_repeat_candidate")
    if near and not candidates:
        candidates.append("unclassified_similarity_candidate")
    return candidates


def _fragment_like(text: str) -> bool:
    stripped = text.strip()
    return (
        stripped.startswith(("...", "..", "…", "—"))
        or stripped.endswith((",", "...", "..", "…", "—", "-"))
    )


def audit_candidates(
    source: Path,
    output_dir: Path,
    short_word_limit: int = 1,
    long_word_limit: int = 30,
) -> dict[str, object]:
    if short_word_limit < 0:
        raise ValueError("short_word_limit tidak boleh negatif.")
    if long_word_limit < 1:
        raise ValueError("long_word_limit harus minimal 1.")

    output_dir.mkdir(parents=True, exist_ok=True)
    flags_path = output_dir / "candidate_audit_flags.jsonl"
    report_path = output_dir / "candidate_audit_report.json"

    flag_counts: Counter[str] = Counter()
    left_lengths: Counter[str] = Counter()
    right_lengths: Counter[str] = Counter()
    ordered_pairs: Counter[tuple[str, str]] = Counter()
    total = 0
    exact_internal = 0
    near_internal = 0
    relation_counts: Counter[str] = Counter()

    with source.open("r", encoding="utf-8") as input_stream, flags_path.open(
        "w", encoding="utf-8"
    ) as flags_stream:
        for line_number, raw_line in enumerate(input_stream, start=1):
            if not raw_line.strip():
                continue
            try:
                record = json.loads(raw_line)
                utterances = record["utterances"]
                if (
                    not isinstance(utterances, list)
                    or len(utterances) != 2
                    or not all(isinstance(item, str) for item in utterances)
                ):
                    raise ValueError("utterances harus berisi tepat dua teks.")
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                raise ValueError(
                    f"Baris JSONL {line_number} tidak valid: {error}"
                ) from error

            left, right = utterances
            total += 1
            left_words = word_count(left)
            right_words = word_count(right)
            left_lengths[length_bucket(left_words)] += 1
            right_lengths[length_bucket(right_words)] += 1
            ordered_pairs[(normalize(left), normalize(right))] += 1

            exact, near, similarity = pair_similarity(left, right)
            relations = relation_candidates(left, right, exact, near)
            relation_counts.update(relations)
            flags: list[str] = []
            if left_words <= short_word_limit or right_words <= short_word_limit:
                flags.append("very_short_turn")
            if left_words > long_word_limit or right_words > long_word_limit:
                flags.append("very_long_turn")
            if _fragment_like(left) or _fragment_like(right):
                flags.append("possible_incomplete_fragment")
            if exact:
                exact_internal += 1
                flags.append("turns_identical_after_normalization")
            elif near:
                near_internal += 1
                flags.append("turns_near_identical")

            for flag in flags:
                flag_counts[flag] += 1
            if flags or relations:
                flags_stream.write(
                    json.dumps(
                        {
                            "source_line": record.get("source_line", line_number),
                            "flags": flags,
                            "left_word_count": left_words,
                            "right_word_count": right_words,
                            "character_similarity": round(similarity, 4),
                            "relation_candidates": relations,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )

    duplicate_groups = sum(count > 1 for count in ordered_pairs.values())
    duplicate_records = sum(
        count - 1 for count in ordered_pairs.values() if count > 1
    )
    report: dict[str, object] = {
        "report_version": "1.0",
        "purpose": "offline_dialog_candidate_quality_audit",
        "input": str(source),
        "records_audited": total,
        "duplicate_pair_groups": duplicate_groups,
        "duplicate_pair_records_beyond_first": duplicate_records,
        "internally_identical_turn_pairs": exact_internal,
        "internally_near_identical_turn_pairs": near_internal,
        "left_turn_word_count_distribution": dict(left_lengths),
        "right_turn_word_count_distribution": dict(right_lengths),
        "review_flag_counts": dict(flag_counts),
        "relation_candidate_counts": dict(relation_counts),
        "thresholds": {
            "very_short_turn_at_most_words": short_word_limit,
            "very_long_turn_over_words": long_word_limit,
            "near_identical_character_similarity": 0.88,
            "near_identical_word_count_difference_at_most": 1,
            "relation_labels_are_heuristic": True,
        },
        "outputs": {
            "review_flags": str(flags_path),
            "report": str(report_path),
        },
        "notes": [
            "Audit hanya menandai ciri bentuk; tidak menetapkan makna atau fungsi dialog.",
            "Pasangan identik atau mirip bukan otomatis duplikasi yang salah.",
            "Penanda fragmen adalah petunjuk pemeriksaan manual, bukan keputusan.",
            "Baris relasi kandidat ikut ditulis meskipun tidak memiliki penanda kualitas.",
            "Tidak ada teks kandidat yang dijadikan jawaban runtime.",
            "Korpus sumber tidak diubah.",
        ],
        "runtime_use": False,
    }
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit kualitas kandidat dialog hasil ekstraksi."
    )
    parser.add_argument("source", type=Path, help="File dialog_pairs.jsonl.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.home() / "indo_gru_audit",
        help="Folder laporan audit.",
    )
    parser.add_argument("--short-word-limit", type=int, default=1)
    parser.add_argument("--long-word-limit", type=int, default=30)
    args = parser.parse_args()

    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    try:
        report = audit_candidates(
            args.source,
            args.output_dir,
            args.short_word_limit,
            args.long_word_limit,
        )
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1

    print("AUDIT KANDIDAT SELESAI")
    for key in (
        "records_audited",
        "duplicate_pair_groups",
        "duplicate_pair_records_beyond_first",
        "internally_identical_turn_pairs",
        "internally_near_identical_turn_pairs",
    ):
        print(f"{key}: {report[key]}")
    print(f"review_flag_counts: {report['review_flag_counts']}")
    print(f"Hasil: {args.output_dir}")
    print("runtime_use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
