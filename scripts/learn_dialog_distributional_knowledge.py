"""Belajar asosiasi distribusional dari korpus tanpa memakai Parser.

Learner ini tidak menganggap dua ujaran sebagai pasangan dialog yang tervalidasi.
Ia mengekstrak keterdekatan token di dalam ujaran dan asosiasi lintas dua
kolom ujaran sebagai sinyal statistik. Identitas token di artefak di-hash:
tidak ada teks dialog, kata, lemma, atau jawaban mentah yang disimpan.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from typing import TextIO

DEFAULT_SOURCE = Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl"
DEFAULT_OUTPUT = Path.home() / "indo_gru_learning" / "dialog_distributional_knowledge.json"
MAX_ARTIFACT_BYTES = 10 * 1024 * 1024
MAX_FOLDER_BYTES = 90 * 1024 * 1024
MAX_TOKENS_PER_TURN = 12
MAX_PAIRS_PER_TURN = 90
MAX_UNIQUE_ASSOCIATIONS = 75_000
MAX_RETAINED_ASSOCIATIONS = 50_000
_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


def token_id(token: str) -> str:
    """ID stabil lintas proses tanpa menyimpan bentuk leksikal aslinya."""
    normalized = token.casefold().strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def _tokens(text: str) -> list[str]:
    if not isinstance(text, str):
        return []
    # Deduplicasi mempertahankan urutan; token sangat umum tetap dihitung
    # sebagai frekuensi, tetapi tidak menghasilkan ledakan pasangan.
    seen = set()
    result = []
    for item in _TOKEN.findall(text.casefold()):
        if len(item) < 2 or item in seen:
            continue
        seen.add(item)
        result.append(item)
        if len(result) >= MAX_TOKENS_PER_TURN:
            break
    return result


def _pair_key(left: str, right: str) -> str:
    a, b = sorted((token_id(left), token_id(right)))
    return a + ":" + b


def _within_pairs(tokens: list[str]) -> set[str]:
    pairs = set()
    for index, left in enumerate(tokens):
        for right in tokens[index + 1:index + 5]:
            if left != right:
                pairs.add(_pair_key(left, right))
                if len(pairs) >= MAX_PAIRS_PER_TURN:
                    return pairs
    return pairs


def _bounded_update(counter: Counter, pairs: set[str]) -> int:
    """Batasi memori agregasi; pasangan baru di luar kapasitas dihitung terpisah."""
    dropped = 0
    for pair in sorted(pairs):
        if pair in counter:
            counter[pair] += 1
        elif len(counter) < MAX_UNIQUE_ASSOCIATIONS:
            counter[pair] = 1
        else:
            dropped += 1
    return dropped


def learn_stream(
    stream: TextIO,
    min_support: int = 3,
    max_associations: int = MAX_RETAINED_ASSOCIATIONS,
) -> dict:
    """Agregasikan asosiasi token tanpa parser atau label semantik."""
    if min_support < 1:
        raise ValueError("min_support harus minimal 1.")
    if not 1 <= max_associations <= MAX_RETAINED_ASSOCIATIONS:
        raise ValueError("max_associations berada di luar batas yang diizinkan.")

    within = Counter()
    cross = Counter()
    records = invalid = turns = tokens_seen = 0
    train_records = holdout_records = 0
    within_dropped = cross_dropped = 0
    holdout_within_dropped = holdout_cross_dropped = 0
    unique_tokens = set()
    within_token_turn_frequency = Counter()
    cross_first_frequency = Counter()
    cross_second_frequency = Counter()
    training_turns = 0
    holdout_within = Counter()
    holdout_cross = Counter()

    for raw in stream:
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
            utterances = row["utterances"]
            if (
                not isinstance(utterances, list)
                or len(utterances) != 2
                or not all(isinstance(item, str) for item in utterances)
            ):
                raise ValueError("utterances harus berupa dua string.")
            first, second = (_tokens(item) for item in utterances)
            if not first and not second:
                invalid += 1
                continue
            records += 1
            turns += 2
            tokens_seen += len(first) + len(second)
            unique_tokens.update(token_id(item) for item in first + second)
            is_holdout = (records % 5 == 0)
            within_pairs = _within_pairs(first) | _within_pairs(second)
            if is_holdout:
                holdout_records += 1
                holdout_within_dropped += _bounded_update(holdout_within, within_pairs)
            else:
                train_records += 1
                training_turns += 2
                within_dropped += _bounded_update(within, within_pairs)
                within_token_turn_frequency.update(token_id(item) for item in first)
                within_token_turn_frequency.update(token_id(item) for item in second)
                cross_first_frequency.update(token_id(item) for item in first)
                cross_second_frequency.update(token_id(item) for item in second)
            # Pasangan lintas giliran hanyalah asosiasi pada batas record.
            # Bukan bukti adjacency, speaker, tanya-jawab, atau kausalitas.
            cross_pairs = {
                _pair_key(left, right)
                for left in first for right in second if left != right
            }
            if is_holdout:
                holdout_cross_dropped += _bounded_update(holdout_cross, cross_pairs)
            else:
                cross_dropped += _bounded_update(cross, cross_pairs)

        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            invalid += 1

    def retain(counter: Counter) -> list[dict]:
        candidates = [
            (pair, count) for pair, count in counter.items()
            if count >= min_support
        ]
        candidates.sort(key=lambda item: (-item[1], item[0]))
        return [
            {"token_pair": pair, "support": count}
            for pair, count in candidates[:max_associations]
        ]

    within_retained = retain(within)
    cross_retained = retain(cross)

    def evaluate_holdout(heldout: Counter, trained: Counter) -> dict:
        tracked = sum(heldout.values())
        covered = sum(
            count for pair, count in heldout.items()
            if trained.get(pair, 0) >= min_support
        )
        eligible = sum(
            1 for pair in heldout
            if trained.get(pair, 0) >= min_support
        )
        return {
            "unique_pairs_tracked": len(heldout),
            "pair_occurrences_tracked": tracked,
            "pairs_supported_by_training": eligible,
            "occurrence_coverage": round(covered / tracked, 6) if tracked else 0.0,
            "unique_pairs_not_tracked": holdout_within_dropped if heldout is holdout_within else holdout_cross_dropped,
        }

    def evaluate_score_buckets(heldout: Counter, trained: Counter, relation: str) -> dict:
        """Uji apakah lift training memeringkat pasangan yang berulang di held-out."""
        buckets = {
            "lift_below_1": {"unique_pairs": 0, "occurrences": 0},
            "lift_1_to_2": {"unique_pairs": 0, "occurrences": 0},
            "lift_2_to_5": {"unique_pairs": 0, "occurrences": 0},
            "lift_5_or_more": {"unique_pairs": 0, "occurrences": 0},
        }
        scored_unique = scored_occurrences = 0
        for pair, occurrences in heldout.items():
            support = trained.get(pair, 0)
            if support < min_support:
                continue
            a, b = pair.split(":")
            if relation == "within_turn":
                fa = within_token_turn_frequency.get(a, 0)
                fb = within_token_turn_frequency.get(b, 0)
                expected = (fa * fb) / training_turns if training_turns else 0
            else:
                expected = (
                    cross_first_frequency.get(a, 0) * cross_second_frequency.get(b, 0)
                    + cross_first_frequency.get(b, 0) * cross_second_frequency.get(a, 0)
                ) / train_records if train_records else 0
            if expected <= 0:
                continue
            lift = support / expected
            if lift < 1:
                key = "lift_below_1"
            elif lift < 2:
                key = "lift_1_to_2"
            elif lift < 5:
                key = "lift_2_to_5"
            else:
                key = "lift_5_or_more"
            buckets[key]["unique_pairs"] += 1
            buckets[key]["occurrences"] += occurrences
            scored_unique += 1
            scored_occurrences += occurrences
        return {
            "scored_unique_pairs": scored_unique,
            "scored_pair_occurrences": scored_occurrences,
            "buckets": buckets,
            "interpretation": "descriptive_heldout_recurrence_by_training_lift_not_semantic_accuracy",
        }

    within_evaluation = evaluate_holdout(holdout_within, within)
    cross_evaluation = evaluate_holdout(holdout_cross, cross)
    within_lift_evaluation = evaluate_score_buckets(holdout_within, within, "within_turn")
    cross_lift_evaluation = evaluate_score_buckets(holdout_cross, cross, "cross_turn")
    return {
        "schema_version": "1.1",
        "artifact_type": "hashed_distributional_associations",
        "source_records_analyzed": records,
        "training_records": train_records,
        "heldout_records": holdout_records,
        "split_method": "every_fifth_valid_record_held_out",
        "invalid_records": invalid,
        "turns_analyzed": turns,
        "unique_tokens_observed": len(unique_tokens),
        "token_occurrences_observed": tokens_seen,
        "training_turns": training_turns,
        "within_token_turn_frequency": dict(sorted(within_token_turn_frequency.items())),
        "cross_first_frequency": dict(sorted(cross_first_frequency.items())),
        "cross_second_frequency": dict(sorted(cross_second_frequency.items())),
        "within_turn_unique_pairs_tracked": len(within),
        "cross_turn_unique_pairs_tracked": len(cross),
        "within_turn_unique_pairs_not_tracked": within_dropped,
        "cross_turn_unique_pairs_not_tracked": cross_dropped,
        "within_turn_holdout_evaluation": within_evaluation,
        "cross_turn_holdout_evaluation": cross_evaluation,
        "within_turn_holdout_lift_evaluation": within_lift_evaluation,
        "cross_turn_holdout_lift_evaluation": cross_lift_evaluation,
        "within_turn_retained": len(within_retained),
        "cross_turn_retained": len(cross_retained),
        "min_support": min_support,
        "max_associations_per_relation": max_associations,
        "max_unique_pairs_tracked_per_relation": MAX_UNIQUE_ASSOCIATIONS,
        "within_turn": within_retained,
        "cross_turn": cross_retained,
        "supervision": "unsupervised_token_cooccurrence",
        "runtime_use": False,
        "contains_dialog_text": False,
        "contains_lexical_items": False,
        "contains_raw_tokens": False,
        "limitations": [
            "A record boundary does not prove speaker identity or conversational adjacency.",
            "Co-occurrence is an association signal, not a semantic relation or factual claim.",
            "Association scores are normalized statistical evidence, not semantic confidence.",
            "The artifact must be evaluated on held-out examples before it can influence answer selection.",
        ],
    }


def _folder_size(folder: Path, exclude: set[Path]) -> int:
    if not folder.exists():
        return 0
    return sum(
        item.stat().st_size for item in folder.rglob("*")
        if item.is_file() and item not in exclude
    )


def write_artifact(
    report: dict,
    output: Path,
    max_folder_bytes: int = MAX_FOLDER_BYTES,
) -> int:
    encoded = (
        json.dumps(report, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("utf-8")
    if len(encoded) > MAX_ARTIFACT_BYTES:
        raise ValueError("Artefak belajar melebihi batas 10 MiB.")
    output.parent.mkdir(parents=True, exist_ok=True)
    existing = _folder_size(output.parent, {output})
    if existing + len(encoded) > max_folder_bytes:
        raise ValueError("Penyimpanan akan melewati batas total folder 90 MiB.")
    fd, temporary = tempfile.mkstemp(
        prefix=".distributional-", suffix=".tmp", dir=output.parent
    )
    try:
        with os.fdopen(fd, "wb") as target:
            target.write(encoded)
            target.flush()
            os.fsync(target.fileno())
        Path(temporary).replace(output)
    except Exception:
        Path(temporary).unlink(missing_ok=True)
        raise
    return len(encoded)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Belajar asosiasi distribusional korpus tanpa Parser."
    )
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--min-support", type=int, default=3)
    parser.add_argument("--max-associations", type=int, default=MAX_RETAINED_ASSOCIATIONS)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"Korpus kandidat tidak ditemukan: {args.source}")
    with args.source.open("r", encoding="utf-8", errors="replace") as source:
        report = learn_stream(source, args.min_support, args.max_associations)
    size = write_artifact(report, args.output)
    print("PEMBELAJARAN DISTRIBUSIONAL SELESAI")
    for key in (
        "source_records_analyzed", "invalid_records", "turns_analyzed",
        "training_records", "heldout_records", "unique_tokens_observed",
        "token_occurrences_observed", "within_turn_unique_pairs_tracked",
        "cross_turn_unique_pairs_tracked",
        "within_turn_unique_pairs_not_tracked",
        "cross_turn_unique_pairs_not_tracked", "within_turn_retained",
        "cross_turn_retained",
    ):
        print(f"{key}: {report[key]}")
    print(f"within_turn_holdout_evaluation: {report['within_turn_holdout_evaluation']}")
    print(f"cross_turn_holdout_evaluation: {report['cross_turn_holdout_evaluation']}")
    print(f"within_turn_holdout_lift_evaluation: {report['within_turn_holdout_lift_evaluation']}")
    print(f"cross_turn_holdout_lift_evaluation: {report['cross_turn_holdout_lift_evaluation']}")
    print(f"artifact_bytes: {size}")
    print(f"artifact: {args.output}")
    print("runtime_use: false")
    print("contains_dialog_text: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
